"""
Classes or Structs:
    Entity: A creature in the world, made of components.

Purpose:
    This module defines the thing that moves, fights and dies, whether player or monster.
    An entity is only an id, a name and its components, with no rules of its own.
    Systems decide what entities do by reading and changing their components.

Description:
    Entity is a mutable slotted dataclass in the Entity-Component-System style.
    Every entity has position, health, combat stats, energy, status and awareness components.
    Monsters add a MonsterComponent, and the player and their Echo add gear, spells and the rest.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.components.awareness_component import AwarenessComponent
from aog.components.combat_stats_component import CombatStatsComponent
from aog.components.craft_component import CraftComponent
from aog.components.energy_component import EnergyComponent
from aog.components.equipment_component import EquipmentComponent
from aog.components.faith_component import FaithComponent
from aog.components.health_component import HealthComponent
from aog.components.inventory_component import InventoryComponent
from aog.components.mana_component import ManaComponent
from aog.components.monster_component import MonsterComponent
from aog.components.position_component import PositionComponent
from aog.components.progression_component import ProgressionComponent
from aog.components.spellbook_component import SpellbookComponent
from aog.components.status_component import StatusComponent


@dataclass(slots=True)
class Entity:
    eid: int
    name: str
    position: PositionComponent
    health: HealthComponent
    combat: CombatStatsComponent = field(default_factory=CombatStatsComponent)
    energy: EnergyComponent = field(default_factory=EnergyComponent)
    status: StatusComponent = field(default_factory=StatusComponent)
    awareness: AwarenessComponent = field(default_factory=AwarenessComponent)
    alive: bool = True
    is_echo: bool = False
    echo_pct: int = 50
    faint: bool = False
    monster: MonsterComponent | None = None
    progression: ProgressionComponent | None = None
    equipment: EquipmentComponent | None = None
    inventory: InventoryComponent | None = None
    spellbook: SpellbookComponent | None = None
    mana: ManaComponent | None = None
    craft: CraftComponent | None = None
    faith: FaithComponent | None = None

    @property
    def is_player(self) -> bool:
        return self.monster is None
