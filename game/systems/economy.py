from __future__ import annotations

from game.kingdom import Kingdom


class EconomySystem:
    def __init__(self, kingdoms: dict[str, Kingdom]) -> None:
        self.kingdoms = kingdoms

    def update(self, dt: float) -> None:
        for kingdom in self.kingdoms.values():
            kingdom.update(dt)
