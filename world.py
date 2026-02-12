from __future__ import annotations

from dataclasses import dataclass
from collections import defaultdict

import pygame

from config import COLORS, GRID_CELL_SIZE, WORLD_HEIGHT, WORLD_WIDTH


@dataclass
class SpatialHash:
    cell_size: int

    def __post_init__(self) -> None:
        self.cells: dict[tuple[int, int], list[pygame.Rect]] = defaultdict(list)

    def _keys_for_rect(self, rect: pygame.Rect) -> list[tuple[int, int]]:
        x0 = rect.left // self.cell_size
        y0 = rect.top // self.cell_size
        x1 = rect.right // self.cell_size
        y1 = rect.bottom // self.cell_size
        return [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]

    def insert(self, rect: pygame.Rect) -> None:
        for key in self._keys_for_rect(rect):
            self.cells[key].append(rect)

    def query(self, rect: pygame.Rect) -> list[pygame.Rect]:
        result: list[pygame.Rect] = []
        seen: set[int] = set()
        for key in self._keys_for_rect(rect):
            for item in self.cells.get(key, []):
                obj_id = id(item)
                if obj_id not in seen:
                    seen.add(obj_id)
                    result.append(item)
        return result


class World:
    def __init__(self) -> None:
        self.width = WORLD_WIDTH
        self.height = WORLD_HEIGHT
        self.road_rects: list[pygame.Rect] = []
        self.sidewalk_rects: list[pygame.Rect] = []
        self.building_rects: list[pygame.Rect] = []
        self.collision_hash = SpatialHash(GRID_CELL_SIZE)
        self._build_city()

    def _build_city(self) -> None:
        block = 420
        road_w = 120
        margin = 80
        for x in range(margin, self.width, block):
            self.road_rects.append(pygame.Rect(x, 0, road_w, self.height))
        for y in range(margin, self.height, block):
            self.road_rects.append(pygame.Rect(0, y, self.width, road_w))

        for x in range(0, self.width, block):
            for y in range(0, self.height, block):
                b = pygame.Rect(x + 130, y + 130, 170, 170)
                if b.right < self.width - 60 and b.bottom < self.height - 60:
                    self.building_rects.append(b)
                    self.collision_hash.insert(b)
                    sidewalk = b.inflate(60, 60)
                    self.sidewalk_rects.append(sidewalk)

    def clamp_point(self, p: pygame.Vector2) -> None:
        p.x = max(0, min(self.width, p.x))
        p.y = max(0, min(self.height, p.y))

    def resolve_solid_collision(self, rect: pygame.Rect, old_center: tuple[float, float]) -> pygame.Rect:
        nearby = self.collision_hash.query(rect)
        for b in nearby:
            if rect.colliderect(b):
                rect.center = (int(old_center[0]), int(old_center[1]))
                break
        return rect

    def query_obstacles(self, rect: pygame.Rect) -> list[pygame.Rect]:
        return self.collision_hash.query(rect)

    def draw(self, surface: pygame.Surface, camera) -> None:
        surface.fill(COLORS["grass"])
        view = camera.rect.inflate(240, 240)

        for road in self.road_rects:
            if road.colliderect(view):
                r = pygame.Rect(
                    int((road.x - camera.pos.x) * camera.zoom),
                    int((road.y - camera.pos.y) * camera.zoom),
                    int(road.w * camera.zoom),
                    int(road.h * camera.zoom),
                )
                pygame.draw.rect(surface, COLORS["road"], r)

        for sw in self.sidewalk_rects:
            if sw.colliderect(view):
                r = pygame.Rect(int((sw.x - camera.pos.x) * camera.zoom), int((sw.y - camera.pos.y) * camera.zoom), int(sw.w * camera.zoom), int(sw.h * camera.zoom))
                pygame.draw.rect(surface, COLORS["sidewalk"], r, border_radius=8)

        for b in self.building_rects:
            if b.colliderect(view):
                r = pygame.Rect(
                    int((b.x - camera.pos.x) * camera.zoom),
                    int((b.y - camera.pos.y) * camera.zoom),
                    int(b.w * camera.zoom),
                    int(b.h * camera.zoom),
                )
                pygame.draw.rect(surface, COLORS["building"], r, border_radius=10)
                pygame.draw.rect(surface, (80, 60, 45), r, max(1, int(2 * camera.zoom)), border_radius=10)
