from __future__ import annotations

from dataclasses import dataclass, field

import pygame
from pygame.math import Vector2

from config import COLORS, PLAYER_HEALTH, PLAYER_SIZE, PLAYER_SPEED
from systems.weapon_system import WeaponSystem


@dataclass
class Player:
    pos: Vector2
    health: int = PLAYER_HEALTH
    move_speed: float = PLAYER_SPEED
    weapon_system: WeaponSystem = field(default_factory=WeaponSystem)
    in_vehicle: bool = False
    vehicle_ref: object | None = None
    anim_time: float = 0.0

    @property
    def rect(self) -> pygame.Rect:
        s = PLAYER_SIZE
        return pygame.Rect(int(self.pos.x - s / 2), int(self.pos.y - s / 2), s, s)

    def update_walk(self, dt: float, move_dir: Vector2) -> None:
        self.pos += move_dir * self.move_speed * dt
        if move_dir.length_squared() > 0:
            self.anim_time += dt * 12

    def draw(self, surface: pygame.Surface, camera) -> None:
        p = camera.world_to_screen(self.pos)
        pulse = int(self.anim_time) % 2
        color = COLORS["player_alt"] if pulse else COLORS["player"]
        radius = max(6, int((PLAYER_SIZE // 2) * camera.zoom))
        pygame.draw.circle(surface, color, (int(p.x), int(p.y)), radius)
        pygame.draw.circle(surface, (20, 20, 30), (int(p.x), int(p.y)), radius, max(1, int(2 * camera.zoom)))
