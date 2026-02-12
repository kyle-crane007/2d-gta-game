from __future__ import annotations

from dataclasses import dataclass
import random

from pygame.math import Vector2

from entities.bullet import Bullet


@dataclass(frozen=True)
class WeaponDef:
    name: str
    damage: int
    fire_rate: float
    bullet_speed: float
    spread_deg: float
    magazine_size: int


class WeaponSystem:
    def __init__(self) -> None:
        self.weapons = [
            WeaponDef("Pistol", damage=34, fire_rate=3.0, bullet_speed=780.0, spread_deg=2.0, magazine_size=12),
            WeaponDef("SMG", damage=13, fire_rate=11.0, bullet_speed=710.0, spread_deg=7.5, magazine_size=30),
        ]
        self.current_index = 0
        self.cooldown = 0.0
        self.reserve_ammo = [999, 999]
        self.magazines = [w.magazine_size for w in self.weapons]

    @property
    def current(self) -> WeaponDef:
        return self.weapons[self.current_index]

    def switch_weapon(self, index: int) -> None:
        if 0 <= index < len(self.weapons):
            self.current_index = index

    def update(self, dt: float) -> None:
        self.cooldown = max(0.0, self.cooldown - dt)

    def shoot(self, origin: Vector2, direction: Vector2, owner: str = "player") -> Bullet | None:
        weapon = self.current
        if self.cooldown > 0.0 or direction.length_squared() == 0:
            return None
        if self.magazines[self.current_index] <= 0:
            self.magazines[self.current_index] = weapon.magazine_size

        self.cooldown = 1.0 / weapon.fire_rate
        self.magazines[self.current_index] -= 1

        shot_dir = direction.normalize().rotate(random.uniform(-weapon.spread_deg, weapon.spread_deg))
        vel = shot_dir * weapon.bullet_speed
        return Bullet(pos=origin.copy(), vel=vel, damage=weapon.damage, ttl=1.4, owner=owner)
