from __future__ import annotations

from dataclasses import dataclass

import pygame

from game.currency import CurrencyWallet


@dataclass
class Kingdom:
    kingdom_id: str
    empire_id: str
    name: str
    position: pygame.Vector2
    color: tuple[int, int, int]
    radius: int = 160
    wallet: CurrencyWallet | None = None
    base_budget_per_second: float = 0.0
    captured_kingdom_count: int = 1
    economic_bases_count: int = 1
    economic_base_positions: tuple[pygame.Vector2, ...] = ()
    income_accumulator: float = 0.0
    capture_progress: float = 0.0
    capture_target_empire_id: str | None = None

    def __post_init__(self) -> None:
        if self.wallet is None:
            self.wallet = CurrencyWallet()

    def get_rect(self) -> pygame.Rect:
        return pygame.Rect(
            round(self.position.x - self.radius),
            round(self.position.y - self.radius),
            self.radius * 2,
            self.radius * 2,
        )

    @property
    def budget_per_second(self) -> float:
        captured_bonus = max(0, self.captured_kingdom_count - 1) * 18.0
        economic_base_bonus = self.economic_bases_count * 12.0
        return self.base_budget_per_second + captured_bonus + economic_base_bonus

    def update(self, dt: float) -> None:
        self.income_accumulator += self.budget_per_second * dt
        if self.income_accumulator < 1.0:
            return

        whole_copper = int(self.income_accumulator)
        self.wallet.add_copper_value(whole_copper)
        self.income_accumulator -= whole_copper

    def reset_capture(self) -> None:
        self.capture_progress = 0.0
        self.capture_target_empire_id = None
