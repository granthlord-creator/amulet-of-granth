"""
Classes or Structs:
    None

Purpose:
    This package holds the pure data components that entities are built from.
    Splitting entity data by concern lets each system touch only what it needs.
    Components contain no game rules, so they are trivial to copy for rewind snapshots.

Description:
    Every component is a mutable slotted dataclass with plain fields.
    Systems in aog.systems read and change them, and factories in aog.factories create them.
    The module re-exports every component for callers.
"""

from __future__ import annotations

from aog.components.awareness_component import AwarenessComponent
from aog.components.combat_stats_component import CombatStatsComponent
from aog.components.energy_component import EnergyComponent
from aog.components.equipment_component import EquipmentComponent
from aog.components.health_component import HealthComponent
from aog.components.inventory_component import InventoryComponent
from aog.components.monster_component import MonsterComponent
from aog.components.position_component import PositionComponent
from aog.components.progression_component import ProgressionComponent
from aog.components.status_component import StatusComponent

__all__ = [
    "AwarenessComponent",
    "CombatStatsComponent",
    "EnergyComponent",
    "EquipmentComponent",
    "HealthComponent",
    "InventoryComponent",
    "MonsterComponent",
    "PositionComponent",
    "ProgressionComponent",
    "StatusComponent",
]
