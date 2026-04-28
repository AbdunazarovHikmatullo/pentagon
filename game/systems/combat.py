from __future__ import annotations

from game.entities import Microbot
from game.unit_manager import UnitManager


class CombatSystem:
    def __init__(self, unit_manager: UnitManager) -> None:
        self.unit_manager = unit_manager

    def update(self, dt: float) -> None:
        del dt

        units = list(self.unit_manager.units)
        for attacker in units:
            if not attacker.is_alive:
                continue

            target = self._find_closest_enemy_in_range(attacker)
            if target is None or not attacker.can_attack():
                continue

            target.take_damage(attacker.damage)
            attacker.reset_attack_cooldown()

        self.unit_manager.remove_dead_units()

    def _find_closest_enemy_in_range(self, attacker: Microbot) -> Microbot | None:
        closest_target: Microbot | None = None
        closest_distance = float("inf")

        for candidate in self.unit_manager.units:
            if not candidate.is_alive or candidate.empire_id == attacker.empire_id:
                continue

            distance = attacker.position.distance_to(candidate.position)
            effective_range = attacker.attack_range + attacker.radius + candidate.radius
            if distance > effective_range or distance >= closest_distance:
                continue

            closest_target = candidate
            closest_distance = distance

        return closest_target
