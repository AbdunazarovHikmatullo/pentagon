from __future__ import annotations

import pygame

from game.entities import Microbot
from game.unit_manager import UnitManager


class SelectionSystem:
    def __init__(self, unit_manager: UnitManager, world_size: pygame.Vector2) -> None:
        self.unit_manager = unit_manager
        self.world_size = world_size

    def clear(self) -> None:
        self.unit_manager.clear_selection()

    def select_unit(self, unit: Microbot) -> None:
        self.unit_manager.select_unit(unit)

    def select_units_in_rect(self, world_rect: pygame.Rect) -> list[Microbot]:
        units = self.unit_manager.get_units_in_rect(world_rect)
        self.unit_manager.select_units(units)
        return units

    def try_select_clicked_unit(self, world_point: pygame.Vector2) -> Microbot | None:
        clicked_unit = self.unit_manager.get_unit_at_point(world_point)
        if clicked_unit is None:
            return None

        if self.unit_manager.is_friendly(clicked_unit):
            self.select_unit(clicked_unit)
        return clicked_unit

    def command_move_selected(self, target: pygame.Vector2) -> None:
        clamped_target = pygame.Vector2(
            max(0.0, min(target.x, self.world_size.x)),
            max(0.0, min(target.y, self.world_size.y)),
        )
        self.unit_manager.command_move_selected(clamped_target, self.world_size)

    def command_attack_selected(self, target: Microbot) -> None:
        self.unit_manager.command_attack_selected(target)

    def set_selected_behavior_mode(self, behavior_mode: str) -> None:
        self.unit_manager.set_selected_behavior_mode(behavior_mode)

    def set_all_friendly_behavior_mode(self, behavior_mode: str) -> None:
        self.unit_manager.set_all_friendly_behavior_mode(behavior_mode)
