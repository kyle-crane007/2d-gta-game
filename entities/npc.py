from __future__ import annotations

from dataclasses import dataclass
import random

import pygame
from pygame.math import Vector2

from config import COLORS, NPC_PANIC_SPEED, NPC_SIZE, NPC_WALK_SPEED


@dataclass
class NPC:
    pos: Vector2
    vel: Vector2
    alive: bool = True
    panic_timer: float = 0.0
    wander_target: Vector2 | None = None

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.pos.x - NPC_SIZE / 2), int(self.pos.y - NPC_SIZE / 2), NPC_SIZE, NPC_SIZE)

    def trigger_panic(self) -> None:
        self.panic_timer = 4.0

    def update(self, dt: float, player_pos: Vector2, world, nearby_obstacles: list[pygame.Rect]) -> None:
        if not self.alive:
            return

        self.panic_timer = max(0.0, self.panic_timer - dt)
        speed = NPC_PANIC_SPEED if self.panic_timer > 0 else NPC_WALK_SPEED

        if self.panic_timer > 0:
            direction = self.pos - player_pos
            if direction.length_squared() == 0:
                direction = Vector2(random.uniform(-1, 1), random.uniform(-1, 1))
            direction = direction.normalize()
            self.vel += direction * speed * 2.6 * dt
        else:
            if self.wander_target is None or self.pos.distance_to(self.wander_target) < 20:
                self.wander_target = self.pos + Vector2(random.uniform(-220, 220), random.uniform(-220, 220))
                self.wander_target.x = max(40, min(world.width - 40, self.wander_target.x))
                self.wander_target.y = max(40, min(world.height - 40, self.wander_target.y))
            to_target = self.wander_target - self.pos
            if to_target.length_squared() > 0:
                self.vel += to_target.normalize() * speed * dt

        if self.vel.length() > speed:
            self.vel.scale_to_length(speed)
        next_pos = self.pos + self.vel * dt
        next_rect = self.rect.copy()
        next_rect.center = (next_pos.x, next_pos.y)

        if any(next_rect.colliderect(ob) for ob in nearby_obstacles):
            self.vel *= -0.4
        else:
            self.pos = next_pos
            self.vel *= 0.92

    def draw(self, surface: pygame.Surface, camera) -> None:
        if not self.alive:
            return
        p = camera.world_to_screen(self.pos)
        color = COLORS["npc_panic"] if self.panic_timer > 0 else COLORS["npc"]
        pygame.draw.circle(surface, color, (int(p.x), int(p.y)), max(5, int((NPC_SIZE // 2) * camera.zoom)))
