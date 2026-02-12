from __future__ import annotations

import random
import sys

import pygame
from pygame.math import Vector2

from config import FPS, MAX_VEHICLES, SCREEN_HEIGHT, SCREEN_WIDTH
from entities.bullet import Bullet
from entities.npc import NPC
from entities.player import Player
from entities.police import Police
from entities.vehicle import Vehicle
from systems.asset_loader import AssetLoader
from systems.camera import Camera
from systems.input_system import InputSystem
from systems.spawn_system import SpawnSystem
from systems.ui import UI
from systems.wanted_system import WantedSystem
from world import World


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("2D GTA-like Prototype")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()

        self.assets = AssetLoader()
        self.world = World()
        self.player = Player(pos=Vector2(self.world.width / 2, self.world.height / 2))
        self.camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT, self.world.width, self.world.height)
        self.input_system = InputSystem()
        self.spawn_system = SpawnSystem()
        self.ui = UI()
        self.wanted = WantedSystem()

        self.npcs: list[NPC] = []
        self.vehicles: list[Vehicle] = self.spawn_system.spawn_vehicles(self.world, MAX_VEHICLES)
        self.police_units: list[Police] = []
        self.bullets: list[Bullet] = []

        self.running = True
        self.debug = False
        self.crime_flash = 0.0

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
        sys.exit()

    def handle_events(self) -> None:
        events = self.input_system.process_events()
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False

        if self.input_system.state.debug_toggle:
            self.debug = not self.debug

        if self.input_system.state.switch_weapon is not None:
            self.player.weapon_system.switch_weapon(self.input_system.state.switch_weapon)

        if self.input_system.state.interact:
            self.try_vehicle_interaction()

    def try_vehicle_interaction(self) -> None:
        if self.player.in_vehicle and isinstance(self.player.vehicle_ref, Vehicle):
            car = self.player.vehicle_ref
            car.occupied = False
            self.player.in_vehicle = False
            self.player.vehicle_ref = None
            self.player.pos = car.pos + Vector2(35, 0).rotate_rad(car.angle)
            return

        for vehicle in self.vehicles:
            if vehicle.pos.distance_to(self.player.pos) < 56 and not vehicle.occupied:
                vehicle.occupied = True
                self.player.in_vehicle = True
                self.player.vehicle_ref = vehicle
                break

    def update(self, dt: float) -> None:
        self.player.weapon_system.update(dt)
        self.crime_flash = max(0.0, self.crime_flash - dt)

        if self.player.in_vehicle and isinstance(self.player.vehicle_ref, Vehicle):
            self._update_player_vehicle(dt, self.player.vehicle_ref)
        else:
            self._update_player_on_foot(dt)

        self._update_npcs(dt)
        self._update_police(dt)
        self._update_bullets(dt)
        self._update_wanted(dt)

        if self.player.health <= 0:
            self.player.health = 100
            self.player.pos = Vector2(self.world.width / 2, self.world.height / 2)
            self.wanted.stars = 0

        self.camera.update(self.player.pos, dt, in_vehicle=self.player.in_vehicle)

    def _update_player_on_foot(self, dt: float) -> None:
        move = self.input_system.state.move
        old = self.player.pos.copy()
        self.player.update_walk(dt, move)
        rect = self.player.rect
        self.world.clamp_point(self.player.pos)
        rect.center = (int(self.player.pos.x), int(self.player.pos.y))
        rect = self.world.resolve_solid_collision(rect, old)
        self.player.pos = Vector2(rect.center)

        if self.input_system.state.shooting:
            mouse_world = self.camera.screen_to_world(pygame.mouse.get_pos())
            bullet = self.player.weapon_system.shoot(self.player.pos.copy(), mouse_world - self.player.pos)
            if bullet:
                self.bullets.append(bullet)
                self._alert_nearby_npcs(bullet.pos, 260)
                self.crime_flash = 0.3

    def _update_player_vehicle(self, dt: float, vehicle: Vehicle) -> None:
        move = self.input_system.state.move
        throttle = -move.y
        steer = move.x
        old = vehicle.pos.copy()
        vehicle.update_drive(dt, throttle, steer)
        self.world.clamp_point(vehicle.pos)

        rect = vehicle.rect
        rect = self.world.resolve_solid_collision(rect, old)
        vehicle.pos = Vector2(rect.center)
        self.player.pos = vehicle.pos.copy()

        for npc in self.npcs:
            if npc.alive and vehicle.rect.colliderect(npc.rect):
                npc.alive = False
                self.wanted.add_crime(1)
                self.crime_flash = 0.5

    def _update_npcs(self, dt: float) -> None:
        self.spawn_system.maintain_npcs(self.npcs, self.camera.rect, self.world)
        for npc in self.npcs:
            query = npc.rect.inflate(80, 80)
            obstacles = self.world.query_obstacles(query)
            npc.update(dt, self.player.pos, self.world, obstacles)

    def _target_police_count(self) -> int:
        stars = self.wanted.stars
        if stars <= 0:
            return 0
        if stars == 1:
            return random.randint(1, 2)
        if stars <= 3:
            return random.randint(3, 5)
        return random.randint(6, 10)

    def _spawn_police_outside_camera(self) -> Police:
        cam = self.camera.rect
        side = random.choice(["l", "r", "t", "b"])
        padding = 220
        if side == "l":
            pos = Vector2(cam.left - padding, random.uniform(cam.top - 80, cam.bottom + 80))
        elif side == "r":
            pos = Vector2(cam.right + padding, random.uniform(cam.top - 80, cam.bottom + 80))
        elif side == "t":
            pos = Vector2(random.uniform(cam.left - 80, cam.right + 80), cam.top - padding)
        else:
            pos = Vector2(random.uniform(cam.left - 80, cam.right + 80), cam.bottom + padding)
        self.world.clamp_point(pos)
        return Police(pos=pos, vel=Vector2())

    def _update_police(self, dt: float) -> None:
        target_count = self._target_police_count()
        while len(self.police_units) < target_count:
            self.police_units.append(self._spawn_police_outside_camera())
        if target_count == 0:
            self.police_units.clear()
            return

        speed_scale = 1.0 + self.wanted.stars * 0.08
        for unit in self.police_units:
            obstacles = self.world.query_obstacles(unit.rect.inflate(100, 100))
            unit.update(dt, self.player.pos, obstacles, speed_scale=speed_scale)

            if unit.pos.distance_to(self.player.pos) < 36:
                self.player.health -= int(20 * dt * self.wanted.stars)
            if unit.fire_cd <= 0 and unit.pos.distance_to(self.player.pos) < 320:
                unit.fire_cd = max(0.25, 0.75 - 0.08 * self.wanted.stars)
                direction = self.player.pos - unit.pos
                if direction.length_squared() > 0:
                    bullet = Bullet(pos=unit.pos.copy(), vel=direction.normalize() * 540, damage=6 + self.wanted.stars * 2, ttl=1.0, owner="police")
                    self.bullets.append(bullet)

    def _alert_nearby_npcs(self, pos: Vector2, radius: float) -> None:
        rsq = radius * radius
        for npc in self.npcs:
            if npc.alive and (npc.pos - pos).length_squared() < rsq:
                npc.trigger_panic()

    def _update_bullets(self, dt: float) -> None:
        alive_bullets: list[Bullet] = []
        for bullet in self.bullets:
            bullet.update(dt)
            if bullet.ttl <= 0:
                continue
            if not (0 <= bullet.pos.x <= self.world.width and 0 <= bullet.pos.y <= self.world.height):
                continue
            if any(bullet.rect.colliderect(ob) for ob in self.world.query_obstacles(bullet.rect.inflate(20, 20))):
                continue

            hit = False
            if bullet.owner == "player":
                for npc in self.npcs:
                    if npc.alive and bullet.rect.colliderect(npc.rect):
                        npc.alive = False
                        self.wanted.add_crime(1)
                        self.crime_flash = 0.5
                        hit = True
                        break
                if not hit:
                    for cop in self.police_units:
                        if cop.alive and bullet.rect.colliderect(cop.rect):
                            cop.alive = False
                            self.wanted.add_crime(1)
                            hit = True
                            break
            else:
                if bullet.rect.colliderect(self.player.rect):
                    self.player.health -= bullet.damage
                    hit = True

            if not hit:
                alive_bullets.append(bullet)

        self.police_units = [p for p in self.police_units if p.alive]
        self.bullets = alive_bullets

    def _update_wanted(self, dt: float) -> None:
        committing = self.crime_flash > 0.0
        police_near = any(unit.pos.distance_to(self.player.pos) < 360 for unit in self.police_units)
        self.wanted.update(dt, is_committing_crime=committing, police_close=police_near)

    def draw(self) -> None:
        self.world.draw(self.screen, self.camera)

        drawables: list[tuple[float, object]] = []
        for v in self.vehicles:
            drawables.append((v.pos.y, v))
        for n in self.npcs:
            if n.alive:
                drawables.append((n.pos.y, n))
        for p in self.police_units:
            if p.alive:
                drawables.append((p.pos.y, p))
        if not self.player.in_vehicle:
            drawables.append((self.player.pos.y, self.player))

        drawables.sort(key=lambda item: item[0])
        for _, entity in drawables:
            entity.draw(self.screen, self.camera)

        for b in self.bullets:
            b.draw(self.screen, self.camera)

        self.ui.draw(
            self.screen,
            self.player,
            self.wanted,
            self.debug,
            self.clock.get_fps(),
            len([n for n in self.npcs if n.alive]),
            len([p for p in self.police_units if p.alive]),
        )

        pygame.display.flip()
