from __future__ import annotations

from dataclasses import dataclass

import pygame
from pygame.math import Vector2

from config import COLORS, POLICE_SIZE, POLICE_SPEED


@dataclass
class Police:
    pos: Vector2
    vel: Vector2
    fire_cd: float = 0.0
    alive: bool = True

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.pos.x - POLICE_SIZE / 2), int(self.pos.y - POLICE_SIZE / 2), POLICE_SIZE, POLICE_SIZE)

    def update(self, dt: float, target: Vector2, obstacle_rects: list[pygame.Rect], speed_scale: float = 1.0) -> None:
        if not self.alive:
            return
        desired = target - self.pos
        if desired.length_squared() > 0:
            desired = desired.normalize() * (POLICE_SPEED * speed_scale)
        steer = desired - self.vel
        if steer.length_squared() > 0:
            steer.scale_to_length(min(300.0, steer.length()))
        self.vel += steer * dt
        if self.vel.length() > POLICE_SPEED * 1.3 * speed_scale:
            self.vel.scale_to_length(POLICE_SPEED * 1.3 * speed_scale)

        next_pos = self.pos + self.vel * dt
        nrect = self.rect.copy()
        nrect.center = (next_pos.x, next_pos.y)
        if any(nrect.colliderect(ob) for ob in obstacle_rects):
            self.vel = self.vel.rotate(90) * 0.5
        else:
            self.pos = next_pos
        self.fire_cd = max(0.0, self.fire_cd - dt)

    def draw(self, surface: pygame.Surface, camera) -> None:
        if not self.alive:
            return
        p = camera.world_to_screen(self.pos)
        pygame.draw.circle(surface, COLORS["police"], (int(p.x), int(p.y)), max(5, int((POLICE_SIZE // 2) * camera.zoom)))
