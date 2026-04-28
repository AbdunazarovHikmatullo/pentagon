from __future__ import annotations

import pygame

from game.scenes import SandboxScene
from game.settings import DisplaySettings


class GameApp:
    def __init__(self) -> None:
        self.settings = DisplaySettings()
        self.is_running = False

    def run(self) -> None:
        pygame.init()
        pygame.display.set_caption(self.settings.caption)

        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        clock = pygame.time.Clock()
        scene = SandboxScene(self.settings, screen.get_size())

        self.is_running = True
        while self.is_running:
            dt = clock.tick(self.settings.target_fps) / 1000.0

            for event in pygame.event.get():
                self._handle_event(event)
                scene.handle_event(event)

            scene.update(dt)
            scene.render(screen)
            pygame.display.flip()

        pygame.quit()

    def _handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.is_running = False
            return

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.is_running = False
