from __future__ import annotations

from dataclasses import dataclass

import pygame
from pygame.math import Vector2


@dataclass
class InputState:
    move: Vector2 = Vector2()
    shooting: bool = False
    interact: bool = False
    switch_weapon: int | None = None
    debug_toggle: bool = False


class InputSystem:
    def __init__(self) -> None:
        self.state = InputState()

    def process_events(self) -> list[pygame.event.Event]:
        events = pygame.event.get()
        self.state.interact = False
        self.state.switch_weapon = None
        self.state.debug_toggle = False

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_e:
                    self.state.interact = True
                elif event.key == pygame.K_1:
                    self.state.switch_weapon = 0
                elif event.key == pygame.K_2:
                    self.state.switch_weapon = 1
                elif event.key == pygame.K_F3:
                    self.state.debug_toggle = True
            elif event.type == pygame.MOUSEWHEEL:
                if event.y > 0:
                    self.state.switch_weapon = 0
                elif event.y < 0:
                    self.state.switch_weapon = 1

        keys = pygame.key.get_pressed()
        direction = Vector2(
            float(keys[pygame.K_d]) - float(keys[pygame.K_a]),
            float(keys[pygame.K_s]) - float(keys[pygame.K_w]),
        )
        if direction.length_squared() > 0:
            direction = direction.normalize()
        self.state.move = direction

        self.state.shooting = pygame.mouse.get_pressed(num_buttons=3)[0]
        return events
