from __future__ import annotations

from dataclasses import dataclass


CURRENCY_VALUES = {
    "diamond": 1000,
    "gold": 100,
    "silver": 10,
    "copper": 1,
}

CURRENCY_ORDER = ("diamond", "gold", "silver", "copper")


@dataclass(frozen=True)
class UnitCost:
    diamond: int = 0
    gold: int = 0
    silver: int = 0
    copper: int = 0

    def total_copper_value(self) -> int:
        return (
            self.diamond * CURRENCY_VALUES["diamond"]
            + self.gold * CURRENCY_VALUES["gold"]
            + self.silver * CURRENCY_VALUES["silver"]
            + self.copper * CURRENCY_VALUES["copper"]
        )


@dataclass
class CurrencyWallet:
    diamond: int = 0
    gold: int = 0
    silver: int = 0
    copper: int = 0

    def total_copper_value(self) -> int:
        return (
            self.diamond * CURRENCY_VALUES["diamond"]
            + self.gold * CURRENCY_VALUES["gold"]
            + self.silver * CURRENCY_VALUES["silver"]
            + self.copper * CURRENCY_VALUES["copper"]
        )

    def add_copper_value(self, copper_value: float) -> None:
        if copper_value <= 0:
            return

        total = self.total_copper_value() + int(copper_value)
        self._set_from_total_copper(total)

    def can_afford(self, cost: UnitCost) -> bool:
        return self.total_copper_value() >= cost.total_copper_value()

    def spend(self, cost: UnitCost) -> bool:
        if not self.can_afford(cost):
            return False

        remaining = self.total_copper_value() - cost.total_copper_value()
        self._set_from_total_copper(remaining)
        return True

    def snapshot(self) -> dict[str, int]:
        return {
            "diamond": self.diamond,
            "gold": self.gold,
            "silver": self.silver,
            "copper": self.copper,
        }

    def _set_from_total_copper(self, total_copper: int) -> None:
        remaining = max(0, total_copper)
        self.diamond = remaining // CURRENCY_VALUES["diamond"]
        remaining %= CURRENCY_VALUES["diamond"]
        self.gold = remaining // CURRENCY_VALUES["gold"]
        remaining %= CURRENCY_VALUES["gold"]
        self.silver = remaining // CURRENCY_VALUES["silver"]
        remaining %= CURRENCY_VALUES["silver"]
        self.copper = remaining
