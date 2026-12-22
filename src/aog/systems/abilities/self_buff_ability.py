"""
Classes or Structs:
    SelfBuffAbility: An ability that gives the player a timed buff, built from a SelfBuffSpec.

Purpose:
    This module runs every ability whose whole effect is a buff on the player.
    Rage, Elven Grace, Iron Will, Bloodlust, Mist Form, Statue Form and others share it.
    The buffs themselves are read by stats, combat and status rules while they last.

Description:
    SelfBuffAbility implements the BaseAbility Strategy and copies its identity from the spec.
    Activating it may cleanse poison and bleeding, then sets the buff and logs the message.
    It returns the spec's number of moves as its time cost using the injected StatsSystem.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.constants import TICK
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.abilities.self_buff_spec import SelfBuffSpec
from aog.systems.constants import BUFFS
from aog.systems.stats_system import StatsSystem


class SelfBuffAbility(BaseAbility):
    def __init__(self, spec: SelfBuffSpec, stats: StatsSystem) -> None:
        self._spec = spec
        self._stats = stats
        self.key = spec.key
        self.display_name = spec.display_name
        self.description = spec.description
        self.cooldown = spec.cooldown
        self.per_floor = spec.per_floor
        self.glyph = spec.glyph
        self.icon_color = spec.icon_color

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        spec = self._spec
        if spec.cleanse:
            player.status.clear_poison()
            player.status.clear_bleed()
        turns = spec.turns or BUFFS[spec.buff].turns
        player.status.buffs[spec.buff] = max(turns, player.status.buffs.get(spec.buff, 0))
        events.append(StatusAppliedEvent(player.eid, spec.buff, turns))
        world.log(spec.message)
        if spec.channelled:
            return TICK * spec.time_turns
        return self._stats.move_time(player) * spec.time_turns

    def finish(self, world: World, player: Entity) -> None:
        if self._spec.channelled:
            player.status.buffs.pop(self._spec.buff, None)
