from __future__ import annotations

import pygame
from pygame.math import Vector2


class Camera:
    def __init__(self, width: int, height: int, world_w: int, world_h: int) -> None:
        self.size = Vector2(width, height)
        self.world_size = Vector2(world_w, world_h)
        self.pos = Vector2(0, 0)
        self.zoom = 1.0

    def update(self, target_world_pos: Vector2, dt: float, in_vehicle: bool = False) -> None:
        target_zoom = 0.9 if in_vehicle else 1.0
        self.zoom += (target_zoom - self.zoom) * min(1.0, dt * 5.0)
        desired = target_world_pos - self.size / (2 * self.zoom)
        self.pos += (desired - self.pos) * min(1.0, dt * 7.0)
        self.pos.x = max(0.0, min(self.pos.x, self.world_size.x - self.size.x / self.zoom))
        self.pos.y = max(0.0, min(self.pos.y, self.world_size.y - self.size.y / self.zoom))

    def world_to_screen(self, world_pos: Vector2) -> Vector2:
        return (world_pos - self.pos) * self.zoom

    def screen_to_world(self, screen_pos: tuple[int, int]) -> Vector2:
        return Vector2(screen_pos) / self.zoom + self.pos

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.pos.x), int(self.pos.y), int(self.size.x / self.zoom), int(self.size.y / self.zoom))
