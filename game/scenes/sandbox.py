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
        self.mouse_pos = pygame.Vector2()
        self.font = pygame.font.SysFont("arial", 20)
        self.button_font = pygame.font.SysFont("arial", 18)
        self.small_font = pygame.font.SysFont("arial", 14)
        
        self.minimap_rect = pygame.Rect(
            round(self.screen_size.x) - settings.minimap_size[0] - settings.minimap_margin,
            settings.minimap_margin,
            settings.minimap_size[0],
            settings.minimap_size[1],
        )
        
        # HUD Panels (Glass positions)
        self.top_left_panel_rect = pygame.Rect(16, 16, 480, 42)
        
        # Bottom center panel for recruitment
        recruit_panel_width = 800
        self.bottom_panel_rect = pygame.Rect(
            (self.screen_size.x - recruit_panel_width) // 2,
            self.screen_size.y - 110,
            recruit_panel_width,
            90
        )
        
        # Command buttons (integrated or nearby)
        self.attack_all_button_rect = pygame.Rect(self.bottom_panel_rect.left + 16, self.bottom_panel_rect.top + 16, 110, 32)
        self.defend_all_button_rect = pygame.Rect(self.bottom_panel_rect.left + 16, self.bottom_panel_rect.top + 52, 110, 32)
        
        btn_start_x = self.bottom_panel_rect.left + 140
        btn_y = self.bottom_panel_rect.top + 16
        btn_w = 150
        btn_h = 42
        
        self.recruit_button_rects = {
            "worker": pygame.Rect(btn_start_x, btn_y, btn_w, btn_h),
            "soldier": pygame.Rect(btn_start_x + btn_w + 12, btn_y, btn_w, btn_h),
            "raider": pygame.Rect(btn_start_x + (btn_w + 12) * 2, btn_y, btn_w, btn_h),
            "guardian": pygame.Rect(btn_start_x + (btn_w + 12) * 3, btn_y, btn_w, btn_h),
        }
        self.world = GameWorld(settings)
        self._center_camera_on(self.world.world_size / 2)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEMOTION:
            self.mouse_pos = pygame.Vector2(event.pos)
            self._handle_mouse_motion(event)
            return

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
            base_size = max(18, round(kingdom.radius * self.zoom))
            inner_size = max(10, round(base_size * 0.45))
            
            # Kingdom Square Area
            rect = pygame.Rect(center[0] - base_size, center[1] - base_size, base_size * 2, base_size * 2)
            
            # Semi-transparent background for the zone
            zone_overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            zone_color = (*kingdom.color, 30) # Very subtle
            pygame.draw.rect(zone_overlay, zone_color, (0, 0, rect.width, rect.height))
            surface.blit(zone_overlay, rect.topleft)

            # Main square (Core)
            inner_rect = pygame.Rect(center[0] - inner_size, center[1] - inner_size, inner_size * 2, inner_size * 2)
            pygame.draw.rect(surface, kingdom.color, inner_rect)
            
            # Border
            pygame.draw.rect(surface, self.settings.kingdom_border_color, rect, 3)
            
            # Decorative pulsing outer border
            pulse_offset = min(round(kingdom.budget_per_second / 3), 20)
            pulse_size = base_size + pulse_offset
            pulse_rect = pygame.Rect(center[0] - pulse_size, center[1] - pulse_size, pulse_size * 2, pulse_size * 2)
            pygame.draw.rect(surface, (*kingdom.color, 150), pulse_rect, 1)

            for base_position in kingdom.economic_base_positions:
                base_screen_position = (base_position - self.camera_position) * self.zoom
                b_size = round(14 * self.zoom)
                base_rect = pygame.Rect(
                    round(base_screen_position.x) - b_size,
                    round(base_screen_position.y) - b_size,
                    b_size * 2,
                    b_size * 2,
                )
                pygame.draw.rect(surface, self.settings.kingdom_economic_base_color, base_rect)
                pygame.draw.rect(surface, self.settings.kingdom_border_color, base_rect, 2)

            label = f"{kingdom.name.upper()} [{round(kingdom.budget_per_second, 1)}/s]"
            label_surface = self.font.render(label, True, self.settings.kingdom_label_color)
            label_position = (
                center[0] - label_surface.get_width() // 2,
                center[1] - base_size - 32,
            )
            surface.blit(label_surface, label_position)
            self._draw_capture_progress(surface, kingdom, center, base_size)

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

    def _draw_hud(self, surface: pygame.Surface) -> None:
        # Draw Glass Panels
        self._draw_glass_panel(surface, self.top_left_panel_rect)
        self._draw_glass_panel(surface, self.bottom_panel_rect)

        player_kingdom = self.world.player_kingdom
        
        # Draw Wallet (Top Left Panel)
        if player_kingdom is not None:
            self._draw_wallet(surface, player_kingdom)

        # Draw Recruitment & Global Commands (Bottom Panel)
        self._draw_global_command_buttons(surface)
        
        # Unit Info Tooltip or Selected Info
        self._draw_unit_info_panels(surface)

        # Help Text (Bottom Right, subtle)
        help_text = "LMB: Drag | RMB: Move/Attack | A/D: Modes"
        text_surface = self.small_font.render(help_text, True, (140, 150, 160))
        surface.blit(text_surface, (round(self.screen_size.x) - text_surface.get_width() - 24, round(self.screen_size.y) - 24))

    def _draw_glass_panel(self, surface: pygame.Surface, rect: pygame.Rect) -> None:
        # Create a temporary surface for the glass effect
        overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(overlay, self.settings.hud_glass_bg, (0, 0, rect.width, rect.height), border_radius=12)
        
        # Inner glow / border
        pygame.draw.rect(overlay, self.settings.hud_glass_border, (0, 0, rect.width, rect.height), 2, border_radius=12)
        
        surface.blit(overlay, rect.topleft)

    def _draw_wallet(self, surface: pygame.Surface, kingdom) -> None:
        player_wallet = kingdom.wallet.snapshot()
        curr_x = self.top_left_panel_rect.left + 16
        curr_y = self.top_left_panel_rect.top + 10
        
        currency_colors = {
            "diamond": self.settings.color_diamond,
            "gold": self.settings.color_gold,
            "silver": self.settings.color_silver,
            "copper": self.settings.color_copper
        }
        
        for currency in CURRENCY_ORDER:
            amount = player_wallet[currency]
            color = currency_colors.get(currency, (200, 200, 200))
            
            # Icon (Glow circle)
            pygame.draw.circle(surface, (*color, 180), (curr_x + 8, curr_y + 10), 6)
            pygame.draw.circle(surface, (255, 255, 255, 100), (curr_x + 8, curr_y + 10), 7, 1)
            
            # Amount
            text = f"{amount}"
            text_surf = self.button_font.render(text, True, self.settings.hud_text_color)
            surface.blit(text_surf, (curr_x + 22, curr_y - 2))
            
            curr_x += text_surf.get_width() + 36

        # Income (aligned to the right of the panel)
        income_text = f"+{round(kingdom.budget_per_second, 1)}/s"
        income_surf = self.small_font.render(income_text, True, (120, 240, 160))
        surface.blit(income_surf, (self.top_left_panel_rect.right - income_surf.get_width() - 16, curr_y + 2))

    def _draw_global_command_buttons(self, surface: pygame.Surface) -> None:
        self._draw_button(
            surface,
            self.attack_all_button_rect,
            "ATTACK ALL",
            fill_color=(100, 40, 40, 120),
            border_color=(200, 100, 100, 180),
            hover_color=(140, 60, 60, 200)
        )
        self._draw_button(
            surface,
            self.defend_all_button_rect,
            "DEFEND ALL",
            fill_color=(40, 80, 60, 120),
            border_color=(100, 200, 140, 180),
            hover_color=(60, 120, 90, 200)
        )
        self._draw_recruitment_buttons(surface)

    def _draw_recruitment_buttons(self, surface: pygame.Surface) -> None:
        player_kingdom = self.world.player_kingdom
        
        for unit_type_id, rect in self.recruit_button_rects.items():
            archetype = self.world.unit_manager.get_archetype(unit_type_id)
            can_afford = player_kingdom is not None and player_kingdom.wallet.can_afford(archetype.cost)
            
            if not can_afford:
                fill = (50, 50, 60, 80)
                border = (100, 100, 110, 100)
                hover = fill
            else:
                fill = self.settings.hud_glass_bg
                border = self.settings.hud_glass_border
                hover = self.settings.hud_glass_hover

            self._draw_button(surface, rect, archetype.name.upper(), fill, border, hover)
            self._draw_unit_cost_compact(surface, archetype.cost, rect.bottom + 4, rect.centerx)

    def _draw_button(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        label: str,
        fill_color: tuple[int, int, int, int],
        border_color: tuple[int, int, int, int],
        hover_color: tuple[int, int, int, int] | None = None,
    ) -> None:
        is_hovered = rect.collidepoint(self.mouse_pos)
        actual_fill = (hover_color if is_hovered and hover_color else fill_color)
        
        # Alpha surface for button
        btn_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(btn_surf, actual_fill, (0, 0, rect.width, rect.height), border_radius=8)
        pygame.draw.rect(btn_surf, border_color, (0, 0, rect.width, rect.height), 2, border_radius=8)
        
        surface.blit(btn_surf, rect.topleft)

        text_surface = self.small_font.render(label, True, self.settings.hud_text_color)
        text_position = (
            rect.centerx - text_surface.get_width() // 2,
            rect.centery - text_surface.get_height() // 2,
        )
        surface.blit(text_surface, text_position)

    def _draw_unit_info_panels(self, surface: pygame.Surface) -> None:
        hovered_type = None
        for unit_type_id, rect in self.recruit_button_rects.items():
            if rect.collidepoint(self.mouse_pos):
                hovered_type = unit_type_id
                break
        
        if hovered_type:
            archetype = self.world.unit_manager.get_archetype(hovered_type)
            # Position tooltip above the hovered button
            tip_x = self.recruit_button_rects[hovered_type].left
            tip_y = self.recruit_button_rects[hovered_type].top - 130
            self._draw_info_tooltip(surface, archetype, (tip_x, tip_y))
        else:
            self._draw_selected_unit_stats(surface)

    def _draw_info_tooltip(self, surface: pygame.Surface, archetype, pos: tuple[int, int]) -> None:
        rect = pygame.Rect(pos[0], pos[1], 180, 110)
        self._draw_glass_panel(surface, rect)
        
        title = self.small_font.render(archetype.name.upper(), True, (255, 255, 255))
        surface.blit(title, (rect.x + 12, rect.y + 10))
        
        stats = [
            f"Health: {archetype.stats.max_health}",
            f"Damage: {archetype.stats.damage}",
            f"Range: {archetype.stats.attack_range}"
        ]
        
        for i, s in enumerate(stats):
            s_surf = self.small_font.render(s, True, (200, 210, 220))
            surface.blit(s_surf, (rect.x + 12, rect.y + 35 + i * 18))

    def _draw_selected_unit_stats(self, surface: pygame.Surface) -> None:
        primary_unit = self.world.unit_manager.primary_selected_unit
        if primary_unit is None:
            return

        rect = pygame.Rect(24, round(self.screen_size.y) - 200, 160, 110)
        self._draw_glass_panel(surface, rect)

        lines = [
            f"{primary_unit.archetype.name.upper()}",
            f"HP: {round(primary_unit.health)}/{primary_unit.max_health}",
            f"MODE: {primary_unit.behavior_mode.upper()}",
        ]

        for i, line in enumerate(lines):
            text_surf = self.small_font.render(line, True, (230, 240, 255))
            surface.blit(text_surf, (rect.x + 12, rect.y + 12 + i * 22))

    def _draw_unit_cost_compact(self, surface: pygame.Surface, cost, y: int, center_x: int) -> None:
        currency_colors = {
            "diamond": self.settings.color_diamond,
            "gold": self.settings.color_gold,
            "silver": self.settings.color_silver,
            "copper": self.settings.color_copper
        }
        
        active_costs = []
        for currency in CURRENCY_ORDER:
            val = getattr(cost, currency)
            if val > 0:
                active_costs.append((currency, val))
        
        if not active_costs:
            text = self.small_font.render("FREE", True, (150, 255, 150))
            surface.blit(text, (center_x - text.get_width() // 2, y))
            return

        total_w = 0
        renders = []
        for curr, val in active_costs:
            surf = self.small_font.render(str(val), True, (220, 230, 240))
            renders.append((surf, currency_colors[curr]))
            total_w += surf.get_width() + 14
        
        start_x = center_x - (total_w - 4) // 2
        for surf, color in renders:
            surface.blit(surf, (start_x, y))
            pygame.draw.circle(surface, color, (start_x + surf.get_width() + 6, y + 8), 4)
            start_x += surf.get_width() + 14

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

    def _draw_capture_progress(
        self,
        surface: pygame.Surface,
        kingdom,
        center: tuple[int, int],
        base_size: int,
    ) -> None:
        if kingdom.capture_target_empire_id is None or kingdom.capture_progress <= 0:
            return

        progress_ratio = min(1.0, kingdom.capture_progress / self.settings.kingdom_capture_duration)
        bar_width = max(48, base_size * 2)
        bar_height = 6
        bar_left = center[0] - bar_width // 2
        bar_top = center[1] + base_size + 12
        fill_width = round(bar_width * progress_ratio)
        target_color = self.world.empires[kingdom.capture_target_empire_id].color

        pygame.draw.rect(
            surface,
            self.settings.kingdom_capture_bar_background,
            (bar_left, bar_top, bar_width, bar_height),
        )
        pygame.draw.rect(surface, target_color, (bar_left, bar_top, fill_width, bar_height))
