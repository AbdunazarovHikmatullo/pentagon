from __future__ import annotations

import pygame

from game.currency import CurrencyWallet
from game.empire import Empire
from game.kingdom import Kingdom
from game.settings import DisplaySettings
from game.systems.ai import EnemyAISystem
from game.systems.capture import KingdomCaptureSystem
from game.systems.combat import CombatSystem
from game.systems.economy import EconomySystem
from game.systems.formation import FormationSystem
from game.systems.friendly_ai import FriendlyAISystem
from game.systems.recruitment import RecruitmentSystem
from game.systems.selection import SelectionSystem
from game.unit_manager import UnitManager


class GameWorld:
    def __init__(self, settings: DisplaySettings) -> None:
        self.settings = settings
        self.world_size = pygame.Vector2(settings.world_size)
        self.empires = self._create_empires()
        self.unit_manager = UnitManager(self.empires, player_empire_id="player")
        self.kingdoms = self._create_kingdoms()
        self.selection = SelectionSystem(self.unit_manager, self.world_size)
        self.friendly_ai = FriendlyAISystem(
            self.unit_manager,
            defense_radius=260.0,
            attack_radius=settings.enemy_attack_radius,
        )
        self.enemy_ai = EnemyAISystem(
            self.unit_manager,
            settings.enemy_defense_radius,
            settings.enemy_attack_radius,
        )
        self.capture = KingdomCaptureSystem(
            self.kingdoms,
            self.unit_manager,
            settings.kingdom_capture_duration,
            self._capture_kingdom,
        )
        self.combat = CombatSystem(self.unit_manager)
        self.formation = FormationSystem(self.unit_manager)
        self.economy = EconomySystem(self.kingdoms)
        self.recruitment = RecruitmentSystem(self.kingdoms, self.unit_manager)
        self._spawn_initial_units()

    @property
    def player_kingdom(self) -> Kingdom | None:
        return self.get_primary_kingdom("player")

    @property
    def enemy_kingdom(self) -> Kingdom | None:
        return self.get_primary_kingdom("enemy")

    def update(self, dt: float) -> None:
        self.economy.update(dt)
        for kingdom in self.get_owned_kingdoms("enemy"):
            self.recruitment.update_enemy_recruitment(kingdom, dt)

        enemy_primary = self.enemy_kingdom
        player_primary = self.player_kingdom
        if enemy_primary is not None:
            self.friendly_ai.update(enemy_primary.position)
        if player_primary is not None:
            self.enemy_ai.update(player_primary.position)
        self.unit_manager.update(dt)
        self.formation.update()
        self.combat.update(dt)
        self.capture.update(dt)

    def recruit_player_unit(self, unit_type_id: str) -> bool:
        player_primary = self.player_kingdom
        if player_primary is None:
            return False
        return self.recruitment.recruit_player_unit(player_primary, unit_type_id)

    def get_owned_kingdoms(self, empire_id: str) -> list[Kingdom]:
        return [kingdom for kingdom in self.kingdoms.values() if kingdom.empire_id == empire_id]

    def get_primary_kingdom(self, empire_id: str) -> Kingdom | None:
        owned_kingdoms = self.get_owned_kingdoms(empire_id)
        if not owned_kingdoms:
            return None
        return owned_kingdoms[0]

    def _spawn_initial_units(self) -> None:
        self.unit_manager.spawn_cluster(
            "player",
            self.player_kingdom.position + pygame.Vector2(140, 0),
            count=5,
            unit_type_id="soldier",
            ai_mode="manual",
            home_position=self.player_kingdom.position,
        )
        self.unit_manager.spawn_cluster(
            "enemy",
            self.enemy_kingdom.position + pygame.Vector2(-140, 0),
            count=3,
            unit_type_id="guardian",
            ai_mode="defense",
            home_position=self.enemy_kingdom.position,
        )
        self.unit_manager.spawn_cluster(
            "enemy",
            self.enemy_kingdom.position + pygame.Vector2(-250, 120),
            count=3,
            unit_type_id="raider",
            ai_mode="attack",
            home_position=self.enemy_kingdom.position,
        )

    def _create_empires(self) -> dict[str, Empire]:
        player = Empire(
            empire_id="player",
            name="White Tribe",
            color=(255, 255, 255),
            relations={"enemy": "enemy"},
        )
        enemy = Empire(
            empire_id="enemy",
            name="Red Tribe",
            color=(220, 70, 70),
            relations={"player": "enemy"},
        )
        return {
            player.empire_id: player,
            enemy.empire_id: enemy,
        }

    def _create_kingdoms(self) -> dict[str, Kingdom]:
        world_center = self.world_size / 2
        player_kingdom = Kingdom(
            kingdom_id="player_keep",
            empire_id="player",
            name="White Kingdom",
            position=world_center + pygame.Vector2(-700, 0),
            color=(255, 255, 255),
            wallet=CurrencyWallet(copper=self.settings.kingdom_starting_budget_copper),
            base_budget_per_second=self.settings.kingdom_base_budget_per_second,
            captured_kingdom_count=1,
            economic_bases_count=1,
            economic_base_positions=(
                world_center + pygame.Vector2(-840, -80),
            ),
        )
        enemy_kingdom = Kingdom(
            kingdom_id="enemy_keep",
            empire_id="enemy",
            name="Red Kingdom",
            position=world_center + pygame.Vector2(700, 0),
            color=(220, 70, 70),
            wallet=CurrencyWallet(copper=self.settings.kingdom_starting_budget_copper),
            base_budget_per_second=self.settings.kingdom_base_budget_per_second,
            captured_kingdom_count=1,
            economic_bases_count=1,
            economic_base_positions=(
                world_center + pygame.Vector2(840, 80),
            ),
        )
        return {
            "player": player_kingdom,
            "enemy": enemy_kingdom,
        }

    def _capture_kingdom(self, kingdom: Kingdom, new_empire_id: str) -> None:
        if kingdom.empire_id == new_empire_id:
            return

        new_empire = self.empires[new_empire_id]
        kingdom.empire_id = new_empire_id
        kingdom.color = new_empire.color
        kingdom.name = f"{new_empire.name} Kingdom"

        for unit in self.unit_manager.units:
            if unit.empire_id != new_empire_id:
                continue
            if unit.home_position.distance_to(kingdom.position) > kingdom.radius + 220:
                continue
            unit.home_position = kingdom.position.copy()

        self._refresh_captured_kingdom_counts()

    def _refresh_captured_kingdom_counts(self) -> None:
        player_count = len(self.get_owned_kingdoms("player"))
        enemy_count = len(self.get_owned_kingdoms("enemy"))
        for kingdom in self.kingdoms.values():
            if kingdom.empire_id == "player":
                kingdom.captured_kingdom_count = player_count
            elif kingdom.empire_id == "enemy":
                kingdom.captured_kingdom_count = enemy_count
