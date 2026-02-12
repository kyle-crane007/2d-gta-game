from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import random

import pygame
from pygame.math import Vector2

from config import GRID_CELL_SIZE, MAX_NPC_NEAR_CAMERA, MAX_VEHICLES, MIN_NPC_NEAR_CAMERA
from entities.npc import NPC
from entities.vehicle import Vehicle


@dataclass
class DynamicSpatialHash:
    cell_size: int

    def rebuild(self, items: list[object], rect_getter: str = "rect") -> None:
        self.cells: dict[tuple[int, int], list[object]] = defaultdict(list)
        for item in items:
            rect = getattr(item, rect_getter)
            x0, y0 = rect.left // self.cell_size, rect.top // self.cell_size
            x1, y1 = rect.right // self.cell_size, rect.bottom // self.cell_size
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1):
                    self.cells[(x, y)].append(item)

    def query(self, rect: pygame.Rect) -> list[object]:
        found: list[object] = []
        seen: set[int] = set()
        x0, y0 = rect.left // self.cell_size, rect.top // self.cell_size
        x1, y1 = rect.right // self.cell_size, rect.bottom // self.cell_size
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for item in self.cells.get((x, y), []):
                    i = id(item)
                    if i not in seen:
                        seen.add(i)
                        found.append(item)
        return found


class SpawnSystem:
    def __init__(self) -> None:
        self.entity_hash = DynamicSpatialHash(GRID_CELL_SIZE)

    def _random_point_around(self, center: Vector2, min_dist: float, max_dist: float, world_w: int, world_h: int) -> Vector2:
        angle = random.uniform(0, 360)
        dist = random.uniform(min_dist, max_dist)
        p = center + Vector2(dist, 0).rotate(angle)
        p.x = max(20, min(world_w - 20, p.x))
        p.y = max(20, min(world_h - 20, p.y))
        return p

    def maintain_npcs(self, npcs: list[NPC], camera_rect: pygame.Rect, world) -> None:
        alive = [n for n in npcs if n.alive]
        npcs[:] = alive
        target = random.randint(MIN_NPC_NEAR_CAMERA, MAX_NPC_NEAR_CAMERA)
        near_count = sum(1 for n in npcs if camera_rect.inflate(300, 300).colliderect(n.rect))
        missing = max(0, target - near_count)

        for _ in range(missing):
            p = self._random_point_around(Vector2(camera_rect.center), 500, 900, world.width, world.height)
            npcs.append(NPC(pos=p, vel=Vector2()))

    def spawn_vehicles(self, world, amount: int = MAX_VEHICLES) -> list[Vehicle]:
        vehicles: list[Vehicle] = []
        for _ in range(amount):
            road = random.choice(world.road_rects)
            p = Vector2(random.uniform(road.left + 20, road.right - 20), random.uniform(road.top + 20, road.bottom - 20))
            vehicles.append(Vehicle(pos=p, angle=random.uniform(0, 6.28), color=(random.randint(90, 240), random.randint(70, 230), random.randint(70, 230))))
        return vehicles

    def rebuild_hash(self, entities: list[object]) -> None:
        self.entity_hash.rebuild(entities)
