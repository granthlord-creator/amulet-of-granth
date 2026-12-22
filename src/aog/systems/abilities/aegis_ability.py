"""
Classes or Structs:
    AegisAbility: Paladin ability that raises a shield absorbing incoming damage.

Purpose:
    This module keeps the paladin standing without healing, which is left to potions.
    The shield soaks a share of maximum health before any wound is taken.
    It rewards raising it just before a dangerous fight instead of after one.

Description:
    AegisAbility implements the BaseAbility Strategy with a plain cooldown.
    GuardRules stores the shield as ward points on the player's StatusComponent.
    The shield fades after AEGIS_TURNS or breaks once every point is spent.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.guard_rules import GuardRules

AEGIS_PCT = 30
AEGIS_TURNS = 8


class AegisAbility(BaseAbility):
    key = "aegis"
    display_name = "Aegis"
    cooldown = 25
    description = "Aegis: a shield absorbs damage worth 30% of your health for 8 turns"
    glyph = "AE"
    icon_color = (255, 230, 140)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        amount = max(1, self._stats.max_hp(player) * AEGIS_PCT // 100)
        GuardRules.raise_ward(player, amount, AEGIS_TURNS, events)
        world.log(f"A shield of light surrounds you, ready to absorb {amount}.")
        return self._stats.move_time(player)
