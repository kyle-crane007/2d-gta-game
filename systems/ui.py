from __future__ import annotations

import pygame

from config import COLORS, SCREEN_WIDTH


class UI:
    def __init__(self) -> None:
        self.font = pygame.font.SysFont("consolas", 22)
        self.small = pygame.font.SysFont("consolas", 18)

    def draw(self, surface: pygame.Surface, player, wanted, debug: bool, fps: float, npc_count: int, police_count: int) -> None:
        hp_back = pygame.Rect(24, 24, 260, 22)
        pygame.draw.rect(surface, COLORS["ui_hp_back"], hp_back, border_radius=6)
        hp_fill = hp_back.copy()
        hp_fill.w = int(hp_back.w * max(0.0, player.health / 100))
        pygame.draw.rect(surface, COLORS["ui_hp"], hp_fill, border_radius=6)

        weapon_text = f"Weapon: {player.weapon_system.current.name}  Ammo: {player.weapon_system.magazines[player.weapon_system.current_index]}/∞"
        surface.blit(self.small.render(weapon_text, True, COLORS["white"]), (24, 58))
        surface.blit(self.small.render("E: enter/exit car   1/2 or wheel: weapon", True, COLORS["white"]), (24, 82))

        stars = "★" * wanted.stars + "☆" * (5 - wanted.stars)
        srf = self.font.render(stars, True, COLORS["star"])
        surface.blit(srf, (SCREEN_WIDTH - srf.get_width() - 24, 24))
        hide = self.small.render(f"Hide: {wanted.hide_timer:04.1f}s", True, COLORS["white"])
        surface.blit(hide, (SCREEN_WIDTH - hide.get_width() - 24, 54))

        if debug:
            lines = [
                f"FPS: {fps:.1f}",
                f"NPC: {npc_count}",
                f"Police: {police_count}",
                f"Player HP: {player.health}",
                f"In vehicle: {player.in_vehicle}",
            ]
            y = 110
            for line in lines:
                surface.blit(self.small.render(line, True, COLORS["white"]), (24, y))
                y += 20
