"""
Classes or Structs:
    AbsorbAbility: Waits for an enemy spell or arrow and turns it into mana.

Purpose:
    This module protects a frail caster from the shots it fears most.
    The hero waits for a few turns and swallows the first spell or arrow that comes.
    The mana it gives pays for the answer.

Description:
    The ability only starts a buff that runs out by itself.
    AbsorbRules swallows the spell and gives the mana.
    Blows in melee go through as always.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.constants import BUFFS
from aog.systems.elements.absorb_rules import AbsorbRules
from aog.systems.elements.constants import ABSORB
from aog.systems.stats_system import StatsSystem


class AbsorbAbility(BaseAbility):
    key = ABSORB
    display_name = "Absorb"
    summary = "Swallow a spell or an arrow."
    cooldown = 15
    description = (
        "Absorb: for 5 turns, the next enemy spell or arrow that would hit you does nothing "
        "and gives you a quarter of your maximum mana"
    )
    glyph = "AB"
    icon_color = (197, 138, 255)

    def __init__(self, stats: StatsSystem, rules: AbsorbRules) -> None:
        self._stats = stats
        self._rules = rules

    def note(self, player: Entity) -> str:
        return f"Gives {self._rules.gain(player)} mana."

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        turns = BUFFS[ABSORB].turns
        player.status.buffs[ABSORB] = turns
        events.append(StatusAppliedEvent(player.eid, ABSORB, turns))
        world.log("You open yourself to the magic around you.")
        return self._stats.move_time(player)
