from __future__ import annotations

import pygame

from game.unit_manager import UnitManager


class EnemyAISystem:
    def __init__(
        self,
        unit_manager: UnitManager,
        defense_radius: float,
        attack_radius: float,
    ) -> None:
        self.unit_manager = unit_manager
        self.defense_radius = defense_radius
        self.attack_radius = attack_radius

    def update(self, player_kingdom_position: pygame.Vector2) -> None:
        self.unit_manager.update_enemy_ai(
            player_kingdom_position,
            self.defense_radius,
            self.attack_radius,
        )
