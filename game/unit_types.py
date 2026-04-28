from __future__ import annotations

from dataclasses import dataclass

from game.currency import UnitCost


@dataclass(frozen=True)
class UnitStats:
    max_health: int
    speed: float
    radius: int
    damage: float
    attack_range: float
    attack_cooldown: float


@dataclass(frozen=True)
class UnitArchetype:
    unit_type_id: str
    name: str
    stats: UnitStats
    cost: UnitCost


DEFAULT_UNIT_ARCHETYPES: dict[str, UnitArchetype] = {
    "worker": UnitArchetype(
        unit_type_id="worker",
        name="Worker Bot",
        stats=UnitStats(
            max_health=80,
            speed=210.0,
            radius=16,
            damage=8.0,
            attack_range=24.0,
            attack_cooldown=0.9,
        ),
        cost=UnitCost(silver=2, copper=5),
    ),
    "soldier": UnitArchetype(
        unit_type_id="soldier",
        name="Soldier Bot",
        stats=UnitStats(
            max_health=120,
            speed=240.0,
            radius=18,
            damage=14.0,
            attack_range=28.0,
            attack_cooldown=0.7,
        ),
        cost=UnitCost(silver=6, copper=5),
    ),
    "guardian": UnitArchetype(
        unit_type_id="guardian",
        name="Guardian Bot",
        stats=UnitStats(
            max_health=180,
            speed=180.0,
            radius=22,
            damage=20.0,
            attack_range=30.0,
            attack_cooldown=1.0,
        ),
        cost=UnitCost(gold=1, silver=8),
    ),
    "raider": UnitArchetype(
        unit_type_id="raider",
        name="Raider Bot",
        stats=UnitStats(
            max_health=95,
            speed=285.0,
            radius=15,
            damage=11.0,
            attack_range=26.0,
            attack_cooldown=0.45,
        ),
        cost=UnitCost(gold=1, silver=2),
    ),
}
