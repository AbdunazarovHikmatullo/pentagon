from __future__ import annotations

from collections import Counter
from collections.abc import Callable

from game.kingdom import Kingdom
from game.unit_manager import UnitManager


class KingdomCaptureSystem:
    def __init__(
        self,
        kingdoms: dict[str, Kingdom],
        unit_manager: UnitManager,
        capture_duration: float,
        on_capture: Callable[[Kingdom, str], None],
    ) -> None:
        self.kingdoms = kingdoms
        self.unit_manager = unit_manager
        self.capture_duration = capture_duration
        self.on_capture = on_capture

    def update(self, dt: float) -> None:
        for kingdom in self.kingdoms.values():
            self._update_kingdom_capture(kingdom, dt)

    def _update_kingdom_capture(self, kingdom: Kingdom, dt: float) -> None:
        nearby_units = self.unit_manager.get_units_in_radius(kingdom.position, kingdom.radius)
        owner_units = [unit for unit in nearby_units if unit.empire_id == kingdom.empire_id]
        invaders = [unit for unit in nearby_units if unit.empire_id != kingdom.empire_id]

        if owner_units or not invaders:
            kingdom.capture_progress = max(0.0, kingdom.capture_progress - dt * 1.5)
            if kingdom.capture_progress == 0.0:
                kingdom.capture_target_empire_id = None
            return

        invader_counts = Counter(unit.empire_id for unit in invaders)
        if len(invader_counts) != 1:
            kingdom.capture_progress = max(0.0, kingdom.capture_progress - dt)
            if kingdom.capture_progress == 0.0:
                kingdom.capture_target_empire_id = None
            return

        target_empire_id = next(iter(invader_counts))
        if kingdom.capture_target_empire_id != target_empire_id:
            kingdom.capture_target_empire_id = target_empire_id
            kingdom.capture_progress = 0.0

        kingdom.capture_progress += dt
        if kingdom.capture_progress < self.capture_duration:
            return

        self.on_capture(kingdom, target_empire_id)
        kingdom.reset_capture()
