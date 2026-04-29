from __future__ import annotations

import random

import pygame

from game.empire import Empire
from game.entities import Microbot
from game.unit_types import DEFAULT_UNIT_ARCHETYPES, UnitArchetype


class UnitManager:
    def __init__(self, empires: dict[str, Empire], player_empire_id: str) -> None:
        self.empires = empires
        self.player_empire_id = player_empire_id
        self.unit_archetypes = DEFAULT_UNIT_ARCHETYPES
        self.units: list[Microbot] = []
        self.selected_units: list[Microbot] = []

    def create_unit(
        self,
        empire_id: str,
        position: pygame.Vector2,
        unit_type_id: str = "soldier",
        ai_mode: str = "manual",
        home_position: pygame.Vector2 | None = None,
    ) -> Microbot:
        empire = self.empires[empire_id]
        archetype = self.get_archetype(unit_type_id)
        unit = Microbot(
            position=position,
            archetype=archetype,
            empire_id=empire_id,
            color=empire.color,
            ai_mode=ai_mode,
            home_position=home_position,
        )
        self.units.append(unit)
        return unit

    def spawn_cluster(
        self,
        empire_id: str,
        center: pygame.Vector2,
        count: int,
        spread: float = 140.0,
        unit_type_id: str = "soldier",
        ai_mode: str = "manual",
        home_position: pygame.Vector2 | None = None,
    ) -> list[Microbot]:
        spawned_units: list[Microbot] = []
        for _ in range(count):
            offset = pygame.Vector2(
                random.uniform(-spread, spread),
                random.uniform(-spread, spread),
            )
            spawned_units.append(
                self.create_unit(
                    empire_id,
                    center + offset,
                    unit_type_id=unit_type_id,
                    ai_mode=ai_mode,
                    home_position=home_position if home_position is not None else center,
                )
            )
        return spawned_units

    def update(self, dt: float) -> None:
        for unit in self.units:
            unit.update(dt)

    def update_friendly_ai(
        self,
        enemy_kingdom_position: pygame.Vector2,
        defense_radius: float,
        attack_radius: float,
    ) -> None:
        for unit in self.units:
            if not self.is_friendly(unit):
                continue

            # Selected units keep manual control unless they have an explicit attack target.
            if unit.is_selected and unit.attack_target is None:
                continue

            nearest_enemy = self.find_nearest_enemy(unit.position)
            if nearest_enemy is not None:
                distance_to_enemy = unit.position.distance_to(nearest_enemy.position)
            else:
                distance_to_enemy = float("inf")

            if unit.behavior_mode == "attack":
                if unit.attack_target is not None and unit.attack_target.is_alive:
                    unit.set_target(unit.attack_target.position, remember=False)
                    continue

                if nearest_enemy is not None and distance_to_enemy <= attack_radius:
                    unit.set_attack_target(nearest_enemy, remember=False)
                else:
                    unit.clear_attack_target()
                    fallback_target = unit.last_commanded_target
                    if fallback_target.distance_to(unit.position) > 10:
                        unit.set_target(fallback_target, remember=False)
                    else:
                        unit.set_target(enemy_kingdom_position, remember=False)
                continue

            if nearest_enemy is not None and distance_to_enemy <= defense_radius:
                unit.set_attack_target(nearest_enemy, remember=False)
            else:
                unit.clear_attack_target()
                unit.set_target(unit.last_commanded_target, remember=False)

    def update_enemy_ai(
        self,
        player_kingdom_position: pygame.Vector2,
        defense_radius: float,
        attack_radius: float,
    ) -> None:
        for unit in self.units:
            if not self.is_enemy(unit):
                continue

            nearest_friendly = self.find_nearest_friendly(unit.position)
            if nearest_friendly is not None:
                distance_to_enemy = unit.position.distance_to(nearest_friendly.position)
            else:
                distance_to_enemy = float("inf")

            if unit.ai_mode == "defense":
                if nearest_friendly is not None and distance_to_enemy <= defense_radius:
                    unit.set_target(nearest_friendly.position, remember=False)
                elif unit.position.distance_to(unit.home_position) > 20:
                    unit.set_target(unit.home_position, remember=False)
                continue

            if unit.ai_mode == "attack":
                if nearest_friendly is not None and distance_to_enemy <= attack_radius:
                    unit.set_target(nearest_friendly.position, remember=False)
                else:
                    unit.set_target(player_kingdom_position, remember=False)

    def render(
        self,
        surface: pygame.Surface,
        camera_position: pygame.Vector2,
        selection_color: tuple[int, int, int],
        zoom: float,
    ) -> None:
        for unit in self.units:
            unit.render(surface, camera_position, selection_color, zoom)

    def get_unit_at_point(self, point: pygame.Vector2) -> Microbot | None:
        for unit in reversed(self.units):
            if unit.contains_point(point):
                return unit
        return None

    def clear_selection(self) -> None:
        for unit in self.selected_units:
            unit.is_selected = False
        self.selected_units = []

    def select_unit(self, unit: Microbot) -> None:
        self.clear_selection()
        self.selected_units = [unit]
        unit.is_selected = True

    def select_units(self, units: list[Microbot]) -> None:
        self.clear_selection()
        self.selected_units = units
        for unit in self.selected_units:
            unit.is_selected = True

    def get_units_in_rect(self, world_rect: pygame.Rect) -> list[Microbot]:
        selected: list[Microbot] = []
        for unit in self.units:
            if not self.is_friendly(unit):
                continue
            if world_rect.collidepoint(unit.position.x, unit.position.y):
                selected.append(unit)
        return selected

    def get_all_units_in_rect(self, world_rect: pygame.Rect) -> list[Microbot]:
        units_in_rect: list[Microbot] = []
        for unit in self.units:
            if world_rect.collidepoint(unit.position.x, unit.position.y):
                units_in_rect.append(unit)
        return units_in_rect

    def command_move_selected(
        self,
        target: pygame.Vector2,
        world_size: pygame.Vector2 | None = None,
    ) -> None:
        if not self.selected_units:
            return

        if len(self.selected_units) == 1:
            self.selected_units[0].clear_attack_target()
            self.selected_units[0].set_target(target)
            return

        formation_columns = max(1, round(len(self.selected_units) ** 0.5))
        spacing = 42.0
        total_rows = (len(self.selected_units) + formation_columns - 1) // formation_columns
        formation_size = pygame.Vector2(
            (formation_columns - 1) * spacing,
            (total_rows - 1) * spacing,
        )
        top_left = target - formation_size / 2

        for index, unit in enumerate(self.selected_units):
            row = index // formation_columns
            column = index % formation_columns
            unit_target = top_left + pygame.Vector2(column * spacing, row * spacing)
            if world_size is not None:
                unit_target.x = max(0.0, min(unit_target.x, world_size.x))
                unit_target.y = max(0.0, min(unit_target.y, world_size.y))
            unit.clear_attack_target()
            unit.set_target(unit_target)

    @property
    def primary_selected_unit(self) -> Microbot | None:
        if not self.selected_units:
            return None
        return self.selected_units[0]

    def is_friendly(self, unit: Microbot) -> bool:
        return self.relation_to_player(unit) == "self"

    def is_enemy(self, unit: Microbot) -> bool:
        return self.relation_to_player(unit) == "enemy"

    def relation_to_player(self, unit: Microbot) -> str:
        player_empire = self.empires[self.player_empire_id]
        return player_empire.relation_to(unit.empire_id)

    def find_nearest_friendly(self, position: pygame.Vector2) -> Microbot | None:
        nearest_unit: Microbot | None = None
        nearest_distance = float("inf")

        for unit in self.units:
            if not self.is_friendly(unit):
                continue

            distance = position.distance_to(unit.position)
            if distance < nearest_distance:
                nearest_distance = distance
                nearest_unit = unit

        return nearest_unit

    def find_nearest_enemy(self, position: pygame.Vector2) -> Microbot | None:
        nearest_unit: Microbot | None = None
        nearest_distance = float("inf")

        for unit in self.units:
            if not self.is_enemy(unit):
                continue

            distance = position.distance_to(unit.position)
            if distance < nearest_distance:
                nearest_distance = distance
                nearest_unit = unit

        return nearest_unit

    def resolve_unit_overlap(self) -> None:
        for index, unit in enumerate(self.units):
            for other_unit in self.units[index + 1:]:
                delta = other_unit.position - unit.position
                distance = delta.length()
                minimum_distance = unit.radius + other_unit.radius + 4.0

                if distance == 0:
                    delta = pygame.Vector2(1, 0)
                    distance = 1.0

                if distance >= minimum_distance:
                    continue

                push_direction = delta / distance
                overlap = minimum_distance - distance
                push = push_direction * (overlap / 2)
                unit.position -= push
                other_unit.position += push

    def get_units_in_radius(self, position: pygame.Vector2, radius: float) -> list[Microbot]:
        units_in_radius: list[Microbot] = []
        for unit in self.units:
            if unit.position.distance_to(position) <= radius:
                units_in_radius.append(unit)
        return units_in_radius

    def get_archetype(self, unit_type_id: str) -> UnitArchetype:
        return self.unit_archetypes[unit_type_id]

    def set_selected_behavior_mode(self, behavior_mode: str) -> None:
        for unit in self.selected_units:
            unit.behavior_mode = behavior_mode
            if behavior_mode == "defend":
                unit.clear_attack_target()

    def set_all_friendly_behavior_mode(self, behavior_mode: str) -> None:
        for unit in self.units:
            if not self.is_friendly(unit):
                continue
            unit.behavior_mode = behavior_mode
            if behavior_mode == "defend":
                unit.clear_attack_target()

    def command_attack_selected(self, target: Microbot) -> None:
        for unit in self.selected_units:
            unit.behavior_mode = "attack"
            unit.set_attack_target(target)

    def remove_dead_units(self) -> None:
        dead_units = [unit for unit in self.units if not unit.is_alive]
        if not dead_units:
            return

        dead_unit_ids = {id(unit) for unit in dead_units}
        self.units = [unit for unit in self.units if unit.is_alive]
        self.selected_units = [unit for unit in self.selected_units if id(unit) not in dead_unit_ids]

        for unit in dead_units:
            unit.is_selected = False
