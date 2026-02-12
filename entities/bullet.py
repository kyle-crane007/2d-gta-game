from __future__ import annotations

from dataclasses import dataclass

import pygame
from pygame.math import Vector2

from config import BULLET_RADIUS, COLORS


@dataclass
class Bullet:
    pos: Vector2
    vel: Vector2
    damage: int
    ttl: float
    owner: str

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(
            int(self.pos.x - BULLET_RADIUS),
            int(self.pos.y - BULLET_RADIUS),
            BULLET_RADIUS * 2,
            BULLET_RADIUS * 2,
        )

    def update(self, dt: float) -> None:
        self.pos += self.vel * dt
        self.ttl -= dt

    def draw(self, surface: pygame.Surface, camera) -> None:
        p = camera.world_to_screen(self.pos)
        pygame.draw.circle(surface, COLORS["bullet"], (int(p.x), int(p.y)), max(1, int(BULLET_RADIUS * camera.zoom)))
