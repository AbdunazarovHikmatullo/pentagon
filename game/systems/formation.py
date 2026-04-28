from __future__ import annotations

from game.unit_manager import UnitManager


class FormationSystem:
    def __init__(self, unit_manager: UnitManager) -> None:
        self.unit_manager = unit_manager

    def update(self) -> None:
        self.unit_manager.resolve_unit_overlap()
