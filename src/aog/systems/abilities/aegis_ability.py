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

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.crafts.holy_ground_rules import HolyGroundRules
from aog.systems.crafts.pilgrim_ground import PilgrimGround
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.guard_rules import GuardRules

AEGIS_PCT = 30
AEGIS_TURNS = 8


class AegisAbility(BaseAbility):
    key = "aegis"
    display_name = "Aegis"
    summary = "Absorb damage, then strike back with it."
    cooldown = 25
    description = (
        "A shield of light. When it ends, all the damage it saw strikes the enemies around you."
    )
    glyph = "AE"
    icon_color = (255, 230, 140)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            FactText.shield(self._ward(player)),
            FactText.duration(AEGIS_TURNS),
        )

    def _ward(self, player: Entity) -> int:
        return max(1, self._stats.max_hp(player) * AEGIS_PCT // 100)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        amount = self._ward(player)
        GuardRules.raise_ward(player, amount, AEGIS_TURNS, events)
        if player.craft is not None:
            player.craft.aegis_up, player.craft.aegis_taken = True, 0
        world.log(f"A shield of light surrounds you, ready to absorb {amount}.")
        faithful = self._stats.modifiers.of(player).has(mk.FAITHFUL_SHIELD)
        if faithful:
            renewed = HolyGroundRules.renew(world, player), PilgrimGround.renew(world, player)
            if any(renewed):
                world.log("Your faith renews the Holy Ground.")
        return self._stats.move_time(player)
