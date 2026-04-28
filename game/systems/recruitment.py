from __future__ import annotations

import pygame

from game.kingdom import Kingdom
from game.unit_manager import UnitManager


class RecruitmentSystem:
    def __init__(self, kingdoms: dict[str, Kingdom], unit_manager: UnitManager) -> None:
        self.kingdoms = kingdoms
        self.unit_manager = unit_manager
        self.enemy_purchase_interval = 1.25
        self.enemy_purchase_progress: dict[str, float] = {
            kingdom.kingdom_id: 0.0 for kingdom in kingdoms.values()
        }

    def recruit_player_unit(self, kingdom: Kingdom, unit_type_id: str) -> bool:
        archetype = self.unit_manager.get_archetype(unit_type_id)
        if not kingdom.wallet.spend(archetype.cost):
            return False

        self.unit_manager.create_unit(
            kingdom.empire_id,
            kingdom.position + pygame.Vector2(120, 0),
            unit_type_id=unit_type_id,
            ai_mode="manual",
            home_position=kingdom.position,
        )
        return True

    def update_enemy_recruitment(self, kingdom: Kingdom, dt: float) -> None:
        self.enemy_purchase_progress[kingdom.kingdom_id] += dt
        if self.enemy_purchase_progress[kingdom.kingdom_id] < self.enemy_purchase_interval:
            return

        self.enemy_purchase_progress[kingdom.kingdom_id] -= self.enemy_purchase_interval

        enemy_unit_counts = {
            "guardian": 0,
            "raider": 0,
            "soldier": 0,
            "worker": 0,
        }
        for unit in self.unit_manager.units:
            if unit.empire_id != kingdom.empire_id:
                continue
            enemy_unit_counts[unit.archetype.unit_type_id] = enemy_unit_counts.get(unit.archetype.unit_type_id, 0) + 1

        if enemy_unit_counts["guardian"] <= enemy_unit_counts["raider"]:
            purchase_order = ("guardian", "raider", "soldier", "worker")
        else:
            purchase_order = ("raider", "guardian", "soldier", "worker")

        for unit_type_id in purchase_order:
            archetype = self.unit_manager.get_archetype(unit_type_id)
            if not kingdom.wallet.can_afford(archetype.cost):
                continue

            enemy_mode = "defense" if unit_type_id == "guardian" else "attack"
            spawn_offset = pygame.Vector2(-120, 0) if enemy_mode == "defense" else pygame.Vector2(-180, 80)
            kingdom.wallet.spend(archetype.cost)
            self.unit_manager.create_unit(
                kingdom.empire_id,
                kingdom.position + spawn_offset,
                unit_type_id=unit_type_id,
                ai_mode=enemy_mode,
                home_position=kingdom.position,
            )
            return
