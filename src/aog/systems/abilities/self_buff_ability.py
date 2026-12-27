"""
Classes or Structs:
    SelfBuffAbility: Ability that gives the hero a temporary effect described by a spec.

Purpose:
    This module turns a SelfBuffSpec into a working ability.
    It spares the game a class for every simple effect.
    The effect starts at once and takes one turn to call up.

Description:
    SelfBuffAbility copies the texts and numbers of its spec into the BaseAbility fields.
    Activating it writes the buff into the StatusComponent and reports it with an event.
    A buff that is still running is only ever made longer, never shorter.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.abilities.self_buff_spec import SelfBuffSpec
from aog.systems.constants import BUFFS
from aog.systems.crafts.blade_venom import BladeVenom
from aog.systems.crafts.constants import BLADE_POISON_TURNS, POISONED_BLADE
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem


class SelfBuffAbility(BaseAbility):
    def __init__(self, spec: SelfBuffSpec, stats: StatsSystem) -> None:
        self._spec = spec
        self._stats = stats
        self.key = spec.key
        self.display_name = spec.display_name
        self.summary = spec.summary
        self.description = spec.description
        self.cooldown = spec.cooldown
        self.glyph = spec.glyph
        self.icon_color = spec.icon_color

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        if self._spec.buff == POISONED_BLADE:
            power = BladeVenom.power(self._stats.derive(player))
            return (FactText.lingering("Poison", power, BLADE_POISON_TURNS),)
        return (FactText.duration(BUFFS[self._spec.buff].turns),)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        spec, buffs = self._spec, player.status.buffs
        turns = BUFFS[spec.buff].turns
        buffs[spec.buff] = max(turns, buffs.get(spec.buff, 0))
        events.append(StatusAppliedEvent(player.eid, spec.buff, turns))
        world.log(spec.message)
        return self._stats.move_time(player)
