from __future__ import annotations

from pathlib import Path

import pygame


class AssetLoader:
    """Optional loader: returns None if sprite is missing, allowing primitive fallback rendering."""

    def __init__(self, root: str = "assets") -> None:
        self.root = Path(root)
        self.cache: dict[str, pygame.Surface] = {}

    def load_image(self, rel_path: str) -> pygame.Surface | None:
        if rel_path in self.cache:
            return self.cache[rel_path]

        path = self.root / rel_path
        if not path.exists():
            return None
        image = pygame.image.load(path.as_posix()).convert_alpha()
        self.cache[rel_path] = image
        return image
