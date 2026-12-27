"""
Classes or Structs:
    BraceAbility: Lets a Warrior stand firm for a few turns.

Purpose:
    This module gives the Warrior a way to survive heavy blows.
    A shield stops more, while two free hands keep the feet on the ground.
    Switching weapons in the middle changes the kind of guard as well.

Description:
    BraceAbility gives one of two buffs that GuardRules turns into less damage.
    The guard method chooses the buff from the GearProfile, and WeaponSets asks it again.
    The brace_firm buff also stops pushes, pulls and stuns.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.constants import BUFFS, GUARD_BUFFS
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HELP, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.gear_profile import GearProfile

SHIELDED, FIRM = "brace", "brace_firm"


class BraceAbility(BaseAbility):
    key = "brace"
    display_name = "Brace"
    summary = "Take less damage for 5 turns."
    cooldown = 20
    description = (
        "You take less damage. With a shield it stops more, without one nothing can push or stun "
        "you."
    )
    glyph = "BR"
    icon_color = (190, 190, 210)

    def __init__(self, content: ContentRegistry, stats: StatsSystem) -> None:
        self._content = content
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        shielded, firm = GUARD_BUFFS[SHIELDED], GUARD_BUFFS[FIRM]
        buff = self.guard(self._content, player)
        return (
            Fact("With a shield"),
            Fact("Damage taken", f"-{shielded}%", HELP),
            Fact("Without a shield"),
            Fact("Damage taken", f"-{firm}% and can't be pushed or stunned.", HELP),
            FactText.duration(BUFFS[buff].turns),
        )

    @staticmethod
    def guard(content: ContentRegistry, player: Entity) -> str:
        return SHIELDED if GearProfile.of(player, content).shield else FIRM

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        buff = self.guard(self._content, player)
        turns = BUFFS[buff].turns
        player.status.buffs[buff] = turns
        events.append(StatusAppliedEvent(player.eid, buff, turns))
        world.log("You set your feet and brace.")
        return self._stats.move_time(player)
