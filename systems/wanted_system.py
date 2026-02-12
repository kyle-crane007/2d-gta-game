from __future__ import annotations

from dataclasses import dataclass

from config import WANTED_HIDE_SECONDS


@dataclass
class WantedSystem:
    stars: int = 0
    hide_timer: float = WANTED_HIDE_SECONDS

    def add_crime(self, level: int = 1) -> None:
        self.stars = max(0, min(5, self.stars + level))
        self.hide_timer = WANTED_HIDE_SECONDS

    def update(self, dt: float, is_committing_crime: bool, police_close: bool) -> None:
        if self.stars == 0:
            self.hide_timer = WANTED_HIDE_SECONDS
            return

        if is_committing_crime or police_close:
            self.hide_timer = WANTED_HIDE_SECONDS
            return

        self.hide_timer -= dt
        if self.hide_timer <= 0:
            self.stars -= 1
            self.hide_timer = WANTED_HIDE_SECONDS

    @property
    def hide_progress(self) -> float:
        return max(0.0, min(1.0, self.hide_timer / WANTED_HIDE_SECONDS))
