"""
Classes or Structs:
    HexAbility: Blood Warlock curse that makes an enemy bleed and take more damage.

Purpose:
    This module gives the warlock a way to mark one enemy for death.
    A hexed monster takes 30% more damage from every source and bleeds.
    It pays for itself with health, like all of the warlock's spells.

Description:
    HexAbility implements the BaseAbility Strategy with an hp_cost_pct blood price.
    It sets the hex buff from MONSTER_BUFFS and bleed stacks on the target's StatusComponent.
    OutgoingDamageRules reads the hex, and StatusSystem ticks the monster's bleeding.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.constants import HEX_BLEED, MONSTER_BUFFS
from aog.systems.stats_system import StatsSystem

HEX_RANGE = 7


class HexAbility(BaseAbility):
    key = "hex"
    display_name = "Hex"
    cooldown = 12
    hp_cost_pct = 5
    description = "Hex: costs 5% health, the nearest enemy bleeds and takes 30% more damage"
    glyph = "HX"
    icon_color = (170, 60, 200)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def unavailable(self, world: World, player: Entity) -> str | None:
        if AbilityTargeting.nearest_visible(world, player, HEX_RANGE):
            return None
        return "No enemy in sight"

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        target = AbilityTargeting.nearest_visible(world, player, HEX_RANGE)
        assert target is not None
        turns = MONSTER_BUFFS["hex"].turns
        target.status.buffs["hex"] = turns
        target.status.bleed += HEX_BLEED
        target.status.bleed_turns = turns
        target.awareness.notice(player.position.point)
        events.append(StatusAppliedEvent(target.eid, "hex", turns))
        world.log(f"You hex the {target.name}. Its blood runs freely.")
        return self._stats.move_time(player)
