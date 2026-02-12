from __future__ import annotations

from dataclasses import dataclass
import math

import pygame
from pygame.math import Vector2

from config import COLORS, VEHICLE_ACCEL, VEHICLE_FRICTION, VEHICLE_MAX_SPEED, VEHICLE_SIZE, VEHICLE_TURN_RATE


@dataclass
class Vehicle:
    pos: Vector2
    angle: float = 0.0
    speed: float = 0.0
    occupied: bool = False
    color: tuple[int, int, int] = (220, 80, 80)

    @property
    def rect(self) -> pygame.Rect:
        w, h = VEHICLE_SIZE
        return pygame.Rect(int(self.pos.x - w / 2), int(self.pos.y - h / 2), w, h)

    def update_drive(self, dt: float, throttle: float, steer: float) -> None:
        self.angle += steer * VEHICLE_TURN_RATE * dt * (0.5 + min(1.0, abs(self.speed) / VEHICLE_MAX_SPEED))
        self.speed += throttle * VEHICLE_ACCEL * dt
        self.speed = max(-VEHICLE_MAX_SPEED * 0.45, min(VEHICLE_MAX_SPEED, self.speed))
        self.speed *= VEHICLE_FRICTION ** (dt * 60.0)

        heading = Vector2(math.cos(self.angle), math.sin(self.angle))
        self.pos += heading * self.speed * dt

    def draw(self, surface: pygame.Surface, camera) -> None:
        w, h = VEHICLE_SIZE
        sprite = pygame.Surface((w, h), pygame.SRCALPHA)
        sprite.fill(self.color)
        pygame.draw.rect(sprite, (40, 40, 45), (6, 5, w - 12, h - 10), border_radius=6)
        pygame.draw.rect(sprite, COLORS["white"], (w - 12, h // 2 - 3, 8, 6), border_radius=2)
        rot = pygame.transform.rotate(sprite, -math.degrees(self.angle))
        screen_pos = camera.world_to_screen(self.pos)
        scaled = pygame.transform.smoothscale(rot, (max(6, int(rot.get_width() * camera.zoom)), max(4, int(rot.get_height() * camera.zoom))))
        rect = scaled.get_rect(center=(int(screen_pos.x), int(screen_pos.y)))
        surface.blit(scaled, rect)
