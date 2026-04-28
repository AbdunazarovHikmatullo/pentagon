import pygame

from game.scenes.base import BaseScene
from game.settings import DisplaySettings


class EmptyScene(BaseScene):
    def __init__(self, settings: DisplaySettings) -> None:
        self.settings = settings

    def render(self, surface: pygame.Surface) -> None:
        surface.fill(self.settings.background_color)
