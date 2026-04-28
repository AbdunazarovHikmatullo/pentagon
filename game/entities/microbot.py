from __future__ import annotations

import pygame

from game.unit_types import UnitArchetype


class Microbot:
    def __init__(
        self,
        position: pygame.Vector2,
        archetype: UnitArchetype,
        empire_id: str = "player",
        color: tuple[int, int, int] = (255, 255, 255),
        ai_mode: str = "manual",
        home_position: pygame.Vector2 | None = None,
    ) -> None:
        self.position = position
        self.archetype = archetype
        self.empire_id = empire_id
        self.color = color
        self.radius = archetype.stats.radius
        self.speed = archetype.stats.speed
        self.max_health = archetype.stats.max_health
        self.health = float(self.max_health)
        self.damage = archetype.stats.damage
        self.attack_range = archetype.stats.attack_range
        self.attack_cooldown = archetype.stats.attack_cooldown
        self.attack_cooldown_remaining = 0.0
        self.ai_mode = ai_mode
        self.behavior_mode = "defend"
        self.home_position = home_position.copy() if home_position is not None else position.copy()
        self.target_position = position.copy()
        self.last_commanded_target = position.copy()
        self.attack_target: Microbot | None = None
        self.is_selected = False

    def contains_point(self, point: pygame.Vector2) -> bool:
        return self.position.distance_to(point) <= self.radius

    def set_target(self, target: pygame.Vector2, remember: bool = True) -> None:
        self.target_position = target
        if remember:
            self.last_commanded_target = target.copy()

    def set_attack_target(self, target: Microbot, remember: bool = True) -> None:
        self.attack_target = target
        self.set_target(target.position, remember=remember)

    def clear_attack_target(self) -> None:
        self.attack_target = None

    def update(self, dt: float) -> None:
        self.attack_cooldown_remaining = max(0.0, self.attack_cooldown_remaining - dt)

        offset = self.target_position - self.position
        distance = offset.length()

        if distance == 0:
            return

        step = self.speed * dt
        if distance <= step:
            self.position = self.target_position.copy()
            return

        self.position += offset.normalize() * step

    def can_attack(self) -> bool:
        return self.attack_cooldown_remaining <= 0.0

    def take_damage(self, damage: float) -> None:
        self.health = max(0.0, self.health - damage)

    def reset_attack_cooldown(self) -> None:
        self.attack_cooldown_remaining = self.attack_cooldown

    @property
    def is_alive(self) -> bool:
        return self.health > 0.0

    def render(
        self,
        surface: pygame.Surface,
        camera_position: pygame.Vector2,
        selection_color: tuple[int, int, int],
        zoom: float,
    ) -> None:
        screen_position = (self.position - camera_position) * zoom
        center = (round(screen_position.x), round(screen_position.y))
        scaled_radius = max(6, round(self.radius * zoom))

        pygame.draw.circle(surface, self.color, center, scaled_radius)

        heading = self.target_position - self.position
        if heading.length_squared() > 1:
            direction = heading.normalize()
            eye_center = screen_position + direction * (scaled_radius * 0.35)
            eye_offset = pygame.Vector2(-direction.y, direction.x) * max(2, round(4 * zoom))
            left_eye = eye_center - eye_offset
            right_eye = eye_center + eye_offset
            pygame.draw.circle(
                surface,
                (20, 20, 20),
                (round(left_eye.x), round(left_eye.y)),
                max(1, round(2 * zoom)),
            )
            pygame.draw.circle(
                surface,
                (20, 20, 20),
                (round(right_eye.x), round(right_eye.y)),
                max(1, round(2 * zoom)),
            )

        if self.is_selected:
            pygame.draw.circle(
                surface,
                selection_color,
                center,
                scaled_radius + max(4, round(6 * zoom)),
                max(1, round(2 * zoom)),
            )
            pygame.draw.circle(
                surface,
                selection_color,
                (
                    round((self.target_position.x - camera_position.x) * zoom),
                    round((self.target_position.y - camera_position.y) * zoom),
                ),
                max(4, round(7 * zoom)),
                1,
            )

        self._render_health_bar(surface, center, scaled_radius)

    def _render_health_bar(
        self,
        surface: pygame.Surface,
        center: tuple[int, int],
        scaled_radius: int,
    ) -> None:
        bar_width = max(18, scaled_radius * 2)
        bar_height = 4
        bar_left = center[0] - bar_width // 2
        bar_top = center[1] - scaled_radius - 12
        health_ratio = max(0.0, min(self.health / self.max_health, 1.0))
        health_width = round(bar_width * health_ratio)

        pygame.draw.rect(surface, (35, 35, 35), (bar_left, bar_top, bar_width, bar_height))
        pygame.draw.rect(surface, (90, 220, 120), (bar_left, bar_top, health_width, bar_height))
