from __future__ import annotations

import pygame

from game.currency import CURRENCY_ORDER
from game.scenes.base import BaseScene
from game.settings import DisplaySettings
from game.world import GameWorld


class SandboxScene(BaseScene):
    DRAG_SELECTION_THRESHOLD = 8

    def __init__(self, settings: DisplaySettings, screen_size: tuple[int, int]) -> None:
        self.settings = settings
        self.screen_size = pygame.Vector2(screen_size)
        self.world_size = pygame.Vector2(settings.world_size)
        self.camera_position = pygame.Vector2()
        self.zoom = settings.default_zoom
        self.camera_locked_to_microbot = True
        self.is_dragging_minimap = False
        self.is_dragging_camera = False
        self.is_left_mouse_down = False
        self.is_drag_selecting = False
        self.last_drag_mouse_position = pygame.Vector2()
        self.left_mouse_down_screen_position = pygame.Vector2()
        self.font = pygame.font.SysFont("arial", 20)
        self.button_font = pygame.font.SysFont("arial", 18)
        self.minimap_rect = pygame.Rect(
            round(self.screen_size.x) - settings.minimap_size[0] - settings.minimap_margin,
            settings.minimap_margin,
            settings.minimap_size[0],
            settings.minimap_size[1],
        )
        self.attack_all_button_rect = pygame.Rect(24, 130, 130, 36)
        self.defend_all_button_rect = pygame.Rect(164, 130, 130, 36)
        self.recruit_button_rects = {
            "worker": pygame.Rect(24, 176, 130, 34),
            "soldier": pygame.Rect(164, 176, 130, 34),
            "raider": pygame.Rect(24, 218, 130, 34),
            "guardian": pygame.Rect(164, 218, 130, 34),
        }
        self.world = GameWorld(settings)
        self._center_camera_on(self.world.world_size / 2)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            self._handle_key_down(event)
            return

        if event.type == pygame.MOUSEWHEEL:
            self._apply_zoom(event.y)
            return

        if event.type == pygame.MOUSEBUTTONDOWN:
            self._handle_mouse_button_down(event)
            return

        if event.type == pygame.MOUSEBUTTONUP:
            self._handle_mouse_button_up(event)
            return

        if event.type == pygame.MOUSEMOTION:
            self._handle_mouse_motion(event)

    def update(self, dt: float) -> None:
        self.world.update(dt)
        primary_unit = self.world.unit_manager.primary_selected_unit
        if self.camera_locked_to_microbot and primary_unit is not None:
            self._center_camera_on(primary_unit.position)

    def render(self, surface: pygame.Surface) -> None:
        surface.fill(self.settings.background_color)
        self._draw_grid(surface)
        self._draw_kingdoms(surface)
        self._draw_selected_paths(surface)
        self.world.unit_manager.render(surface, self.camera_position, self.settings.selection_color, self.zoom)
        self._draw_selection_box(surface)
        self._draw_minimap(surface)
        self._draw_hud(surface)

    def _draw_grid(self, surface: pygame.Surface) -> None:
        step = self.settings.grid_step
        start_x = int(self.camera_position.x // step) * step
        end_x = int(self.camera_position.x + self.screen_size.x / self.zoom) + step
        start_y = int(self.camera_position.y // step) * step
        end_y = int(self.camera_position.y + self.screen_size.y / self.zoom) + step

        for x in range(start_x, end_x, step):
            screen_x = round((x - self.camera_position.x) * self.zoom)
            pygame.draw.line(
                surface,
                self.settings.grid_color,
                (screen_x, 0),
                (screen_x, round(self.screen_size.y)),
            )

        for y in range(start_y, end_y, step):
            screen_y = round((y - self.camera_position.y) * self.zoom)
            pygame.draw.line(
                surface,
                self.settings.grid_color,
                (0, screen_y),
                (round(self.screen_size.x), screen_y),
            )

    def _screen_to_world(self, point: pygame.Vector2) -> pygame.Vector2:
        return point / self.zoom + self.camera_position

    def _center_camera_on(self, position: pygame.Vector2) -> None:
        self._set_camera_center(position)

    def _clamp_to_world(self, point: pygame.Vector2) -> pygame.Vector2:
        return pygame.Vector2(
            max(0.0, min(point.x, self.world_size.x)),
            max(0.0, min(point.y, self.world_size.y)),
        )

    def _apply_zoom(self, direction: int) -> None:
        if direction == 0:
            return

        new_zoom = self.zoom + self.settings.zoom_step * direction
        self.zoom = max(self.settings.zoom_min, min(new_zoom, self.settings.zoom_max))
        primary_unit = self.world.unit_manager.primary_selected_unit
        if self.camera_locked_to_microbot and primary_unit is not None:
            self._center_camera_on(primary_unit.position)
        else:
            self._clamp_camera_position()

    def _focus_camera_from_minimap(self, point: pygame.Vector2) -> None:
        relative_x = (point.x - self.minimap_rect.left) / self.minimap_rect.width
        relative_y = (point.y - self.minimap_rect.top) / self.minimap_rect.height
        world_point = pygame.Vector2(
            relative_x * self.world_size.x,
            relative_y * self.world_size.y,
        )
        self._set_camera_center(world_point)

    def _draw_minimap(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, self.settings.minimap_background_color, self.minimap_rect, border_radius=8)
        pygame.draw.rect(surface, self.settings.minimap_border_color, self.minimap_rect, 2, border_radius=8)

        scale_x = self.minimap_rect.width / self.world_size.x
        scale_y = self.minimap_rect.height / self.world_size.y

        for kingdom in self.world.kingdoms.values():
            kingdom_x = self.minimap_rect.left + round(kingdom.position.x * scale_x)
            kingdom_y = self.minimap_rect.top + round(kingdom.position.y * scale_y)
            pygame.draw.circle(surface, kingdom.color, (kingdom_x, kingdom_y), 6)
            pygame.draw.circle(surface, self.settings.kingdom_border_color, (kingdom_x, kingdom_y), 6, 1)

        for unit in self.world.unit_manager.units:
            bot_x = self.minimap_rect.left + round(unit.position.x * scale_x)
            bot_y = self.minimap_rect.top + round(unit.position.y * scale_y)
            pygame.draw.circle(surface, unit.color, (bot_x, bot_y), 3)

        visible_world_size = pygame.Vector2(
            self.screen_size.x / self.zoom,
            self.screen_size.y / self.zoom,
        )
        viewport_rect = pygame.Rect(
            self.minimap_rect.left + round(self.camera_position.x * scale_x),
            self.minimap_rect.top + round(self.camera_position.y * scale_y),
            max(8, round(visible_world_size.x * scale_x)),
            max(8, round(visible_world_size.y * scale_y)),
        )
        viewport_rect.clamp_ip(self.minimap_rect)
        pygame.draw.rect(surface, self.settings.minimap_viewport_color, viewport_rect, 1)

    def _draw_selection_box(self, surface: pygame.Surface) -> None:
        if not self.is_drag_selecting:
            return

        selection_rect = self._make_screen_rect(
            self.left_mouse_down_screen_position,
            self.last_drag_mouse_position,
        )
        pygame.draw.rect(surface, self.settings.selection_color, selection_rect, 1)

    def _set_camera_center(self, position: pygame.Vector2) -> None:
        half_screen = self.screen_size / (2 * self.zoom)
        target = position - half_screen
        self.camera_position = target
        self._clamp_camera_position()

    def _clamp_camera_position(self) -> None:
        max_x = max(0.0, self.world_size.x - self.screen_size.x / self.zoom)
        max_y = max(0.0, self.world_size.y - self.screen_size.y / self.zoom)
        self.camera_position.x = max(0.0, min(self.camera_position.x, max_x))
        self.camera_position.y = max(0.0, min(self.camera_position.y, max_y))

    def _handle_mouse_button_down(self, event: pygame.event.Event) -> None:
        mouse_position = pygame.Vector2(event.pos)

        if event.button == 1:
            if self.attack_all_button_rect.collidepoint(event.pos):
                self.world.selection.set_all_friendly_behavior_mode("attack")
                self.camera_locked_to_microbot = False
                return

            if self.defend_all_button_rect.collidepoint(event.pos):
                self.world.selection.set_all_friendly_behavior_mode("defend")
                self.camera_locked_to_microbot = False
                return

            for unit_type_id, rect in self.recruit_button_rects.items():
                if rect.collidepoint(event.pos):
                    self.world.recruit_player_unit(unit_type_id)
                    self.camera_locked_to_microbot = False
                    return

            if self.minimap_rect.collidepoint(event.pos):
                self.camera_locked_to_microbot = False
                self.is_dragging_minimap = True
                self._focus_camera_from_minimap(mouse_position)
                return

            self.is_left_mouse_down = True
            self.is_drag_selecting = False
            self.left_mouse_down_screen_position = mouse_position
            self.last_drag_mouse_position = mouse_position
            return

        if event.button == 2:
            self.camera_locked_to_microbot = False
            self.is_dragging_camera = True
            self.last_drag_mouse_position = mouse_position
            return

        if event.button == 3:
            self.world.selection.clear()
            self.camera_locked_to_microbot = False

    def _handle_mouse_button_up(self, event: pygame.event.Event) -> None:
        if event.button == 1:
            self.is_dragging_minimap = False
            if self.is_left_mouse_down:
                self._handle_left_click_release(pygame.Vector2(event.pos))
            self.is_left_mouse_down = False
            self.is_drag_selecting = False
            return

        if event.button == 2:
            self.is_dragging_camera = False

    def _handle_mouse_motion(self, event: pygame.event.Event) -> None:
        mouse_position = pygame.Vector2(event.pos)
        previous_mouse_position = self.last_drag_mouse_position

        if self.is_dragging_minimap:
            self._focus_camera_from_minimap(mouse_position)
            self.last_drag_mouse_position = mouse_position
            return

        if self.is_left_mouse_down:
            drag_distance = mouse_position.distance_to(self.left_mouse_down_screen_position)
            if drag_distance >= self.DRAG_SELECTION_THRESHOLD:
                self.is_drag_selecting = True

        if self.is_dragging_camera:
            delta = (mouse_position - previous_mouse_position) / self.zoom
            self.camera_position -= delta
            self._clamp_camera_position()

        self.last_drag_mouse_position = mouse_position

    def _handle_left_click_release(self, mouse_position: pygame.Vector2) -> None:
        if self.is_drag_selecting:
            world_start = self._screen_to_world(self.left_mouse_down_screen_position)
            world_end = self._screen_to_world(mouse_position)
            world_rect = self._make_world_rect(world_start, world_end)
            selected_units = self.world.selection.select_units_in_rect(world_rect)
            self.camera_locked_to_microbot = bool(selected_units)
            return

        world_point = self._screen_to_world(mouse_position)
        clicked_unit = self.world.selection.try_select_clicked_unit(world_point)
        if clicked_unit is not None:
            if self.world.unit_manager.is_friendly(clicked_unit):
                self.camera_locked_to_microbot = True
            elif self.world.unit_manager.selected_units:
                self.world.selection.command_attack_selected(clicked_unit)
                self.camera_locked_to_microbot = True
            else:
                self.camera_locked_to_microbot = False
            return

        if self.world.unit_manager.selected_units:
            self.camera_locked_to_microbot = False
            self.world.selection.command_move_selected(world_point)
        else:
            self.camera_locked_to_microbot = False

    def _draw_kingdoms(self, surface: pygame.Surface) -> None:
        for kingdom in self.world.kingdoms.values():
            screen_position = (kingdom.position - self.camera_position) * self.zoom
            center = (round(screen_position.x), round(screen_position.y))
            base_radius = max(18, round(kingdom.radius * self.zoom))
            inner_radius = max(10, round(base_radius * 0.55))
            pulse_radius = base_radius + min(round(kingdom.budget_per_second / 4), 16)

            pygame.draw.circle(surface, kingdom.color, center, inner_radius)
            pygame.draw.circle(surface, self.settings.kingdom_border_color, center, base_radius, 3)
            pygame.draw.circle(surface, kingdom.color, center, pulse_radius, 1)

            for base_position in kingdom.economic_base_positions:
                base_screen_position = (base_position - self.camera_position) * self.zoom
                base_rect = pygame.Rect(
                    round(base_screen_position.x) - 10,
                    round(base_screen_position.y) - 10,
                    20,
                    20,
                )
                pygame.draw.rect(surface, self.settings.kingdom_economic_base_color, base_rect)
                pygame.draw.rect(surface, self.settings.kingdom_border_color, base_rect, 2)

            label = f"{kingdom.name} [{round(kingdom.budget_per_second, 1)}/s]"
            label_surface = self.font.render(label, True, self.settings.kingdom_label_color)
            label_position = (
                center[0] - label_surface.get_width() // 2,
                center[1] - base_radius - 28,
            )
            surface.blit(label_surface, label_position)
            self._draw_capture_progress(surface, kingdom, center, base_radius)

    def _make_screen_rect(self, start: pygame.Vector2, end: pygame.Vector2) -> pygame.Rect:
        left = round(min(start.x, end.x))
        top = round(min(start.y, end.y))
        width = round(abs(end.x - start.x))
        height = round(abs(end.y - start.y))
        return pygame.Rect(left, top, width, height)

    def _make_world_rect(self, start: pygame.Vector2, end: pygame.Vector2) -> pygame.Rect:
        left = round(min(start.x, end.x))
        top = round(min(start.y, end.y))
        width = max(1, round(abs(end.x - start.x)))
        height = max(1, round(abs(end.y - start.y)))
        return pygame.Rect(left, top, width, height)

    def _draw_selected_unit_stats(self, surface: pygame.Surface) -> None:
        primary_unit = self.world.unit_manager.primary_selected_unit
        if primary_unit is None:
            return

        lines = [
            f"Unit: {primary_unit.archetype.name}",
            f"HP: {round(primary_unit.health)}/{primary_unit.max_health}",
            f"Speed: {round(primary_unit.speed)}",
            f"Size: {primary_unit.radius}",
            f"Damage: {round(primary_unit.damage)}",
            f"Mode: {primary_unit.behavior_mode}",
        ]

        start_y = 24
        for index, line in enumerate(lines):
            text_surface = self.font.render(line, True, self.settings.kingdom_label_color)
            surface.blit(text_surface, (24, start_y + index * 22))

    def _draw_global_command_buttons(self, surface: pygame.Surface) -> None:
        self._draw_button(
            surface,
            self.attack_all_button_rect,
            "All Attack",
            fill_color=(120, 52, 52),
            border_color=(220, 90, 90),
        )
        self._draw_button(
            surface,
            self.defend_all_button_rect,
            "All Defend",
            fill_color=(40, 74, 54),
            border_color=(90, 190, 130),
        )
        self._draw_recruitment_buttons(surface)

    def _draw_recruitment_buttons(self, surface: pygame.Surface) -> None:
        player_kingdom = self.world.player_kingdom
        for unit_type_id, rect in self.recruit_button_rects.items():
            archetype = self.world.unit_manager.get_archetype(unit_type_id)
            can_afford = player_kingdom is not None and player_kingdom.wallet.can_afford(archetype.cost)
            fill_color = (52, 62, 78) if can_afford else (40, 40, 40)
            border_color = (135, 160, 210) if can_afford else (90, 90, 90)
            self._draw_button(surface, rect, archetype.name, fill_color, border_color)
            cost_surface = self.button_font.render(
                self._format_cost(archetype.cost),
                True,
                (210, 215, 220) if can_afford else (120, 120, 120),
            )
            cost_position = (
                rect.centerx - cost_surface.get_width() // 2,
                rect.bottom + 2,
            )
            surface.blit(cost_surface, cost_position)

    def _draw_button(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        label: str,
        fill_color: tuple[int, int, int],
        border_color: tuple[int, int, int],
    ) -> None:
        pygame.draw.rect(surface, fill_color, rect, border_radius=8)
        pygame.draw.rect(surface, border_color, rect, 2, border_radius=8)
        text_surface = self.button_font.render(label, True, (240, 240, 240))
        text_position = (
            rect.centerx - text_surface.get_width() // 2,
            rect.centery - text_surface.get_height() // 2,
        )
        surface.blit(text_surface, text_position)

    def _draw_selected_paths(self, surface: pygame.Surface) -> None:
        selected_units = self.world.unit_manager.selected_units
        if not selected_units:
            return

        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        path_color = (*self.settings.selection_color, 110)
        marker_color = (*self.settings.selection_color, 150)

        for unit in selected_units:
            if unit.position.distance_to(unit.target_position) < 12:
                continue

            start = (unit.position - self.camera_position) * self.zoom
            end = (unit.target_position - self.camera_position) * self.zoom
            start_point = (round(start.x), round(start.y))
            end_point = (round(end.x), round(end.y))

            pygame.draw.line(overlay, path_color, start_point, end_point, 2)
            pygame.draw.circle(overlay, marker_color, end_point, 6)

        surface.blit(overlay, (0, 0))

    def _handle_key_down(self, event: pygame.event.Event) -> None:
        if event.key == pygame.K_a:
            self.world.selection.set_selected_behavior_mode("attack")
            return

        if event.key == pygame.K_d:
            self.world.selection.set_selected_behavior_mode("defend")
            return

    def _draw_hud(self, surface: pygame.Surface) -> None:
        player_kingdom = self.world.player_kingdom
        enemy_kingdom = self.world.enemy_kingdom
        help_text = (
            "LMB enemy: attack  |  A: attack mode  |  D: defend mode  |  RMB: clear  |  MMB drag: camera"
        )
        text_surface = self.font.render(help_text, True, (215, 220, 225))
        text_position = (24, round(self.screen_size.y) - 40)
        surface.blit(text_surface, text_position)
        player_income = round(player_kingdom.budget_per_second, 1) if player_kingdom is not None else 0.0
        enemy_income = round(enemy_kingdom.budget_per_second, 1) if enemy_kingdom is not None else 0.0
        kingdom_text = (
            f"Your income: {player_income}/s  |  "
            f"Enemy income: {enemy_income}/s"
        )
        kingdom_surface = self.font.render(kingdom_text, True, self.settings.kingdom_label_color)
        surface.blit(kingdom_surface, (24, round(self.screen_size.y) - 72))

        player_wallet = player_kingdom.wallet.snapshot() if player_kingdom is not None else {
            currency: 0 for currency in CURRENCY_ORDER
        }
        wallet_label = "  ".join(
            f"{currency[:3].upper()}: {player_wallet[currency]}"
            for currency in CURRENCY_ORDER
        )
        wallet_surface = self.font.render(wallet_label, True, self.settings.kingdom_label_color)
        surface.blit(wallet_surface, (24, 100))

        self._draw_global_command_buttons(surface)
        self._draw_selected_unit_stats(surface)

    def _format_cost(self, cost) -> str:
        parts: list[str] = []
        for currency in CURRENCY_ORDER:
            value = getattr(cost, currency)
            if value > 0:
                parts.append(f"{value}{currency[0].upper()}")
        return " ".join(parts) if parts else "Free"

    def _draw_capture_progress(
        self,
        surface: pygame.Surface,
        kingdom,
        center: tuple[int, int],
        base_radius: int,
    ) -> None:
        if kingdom.capture_target_empire_id is None or kingdom.capture_progress <= 0:
            return

        progress_ratio = min(1.0, kingdom.capture_progress / self.settings.kingdom_capture_duration)
        bar_width = max(48, base_radius * 2)
        bar_height = 6
        bar_left = center[0] - bar_width // 2
        bar_top = center[1] + base_radius + 12
        fill_width = round(bar_width * progress_ratio)
        target_color = self.world.empires[kingdom.capture_target_empire_id].color

        pygame.draw.rect(
            surface,
            self.settings.kingdom_capture_bar_background,
            (bar_left, bar_top, bar_width, bar_height),
        )
        pygame.draw.rect(surface, target_color, (bar_left, bar_top, fill_width, bar_height))
