from __future__ import annotations

import pygame


class BaseScene:
    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle a single pygame event."""

    def update(self, dt: float) -> None:
        """Update scene state."""

    def render(self, surface: pygame.Surface) -> None:
        """Draw the scene."""
