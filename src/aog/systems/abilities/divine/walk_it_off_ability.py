"""
Classes or Structs:
    WalkItOffAbility: Ulla's first gift, which ends every ailment.

Purpose:
    This module lets the hero shake off what the last enemies left behind.
    It also gives back half of what the last blow took.
    Using it right after a terrible blow is worth the most.

Description:
    WalkItOffAbility clears poison, bleeding, burning and everything that holds the hero.
    The size of the last blow comes from the FaithComponent, which DeedWatch keeps.
    Each blow can only be walked off once.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.crafts.shrug_off import ShrugOff
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.faith import constants as c
from aog.systems.stats_system import StatsSystem


class WalkItOffAbility(BaseAbility):
    key = c.WALK_IT_OFF
    display_name = "Walk It Off"
    summary = "End ailments, undo half a blow."
    cooldown = 25
    description = (
        "Ends poison, bleeding, burning, slows and roots, "
        "and gives back half of what the last blow took."
    )
    glyph = "WO"
    icon_color = (224, 110, 90)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def _healed(self, player: Entity) -> int:
        blow = player.faith.last_blow if player.faith is not None else 0
        return max(0, min(blow // 2, self._stats.max_hp(player) - player.health.hp))

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Heals", str(self._healed(player))),)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert player.faith is not None
        status, healed = player.status, self._healed(player)
        ShrugOff.free(player)
        status.clear_bleed()
        status.dots.clear()
        for key in ("weakened", "skirmish_rest"):
            status.buffs.pop(key, None)
        player.faith.last_blow = 0
        player.health.hp += healed
        if healed:
            events.append(EntityHealedEvent(player.eid, healed))
        events.append(StatusAppliedEvent(player.eid, c.WALK_IT_OFF, 0))
        world.log("You walk it off. Ulla nods.")
        return self._stats.move_time(player)
