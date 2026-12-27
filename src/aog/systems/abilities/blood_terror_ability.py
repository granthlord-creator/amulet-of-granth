"""
Classes or Structs:
    BloodTerrorAbility: Makes every cursed enemy run away.

Purpose:
    This module gives the Blood Warlock room to breathe while the curses do their work.
    The cursed keep bleeding and sharing pain as they run.
    Bosses don't care, and Champions get over it quickly.

Description:
    BloodTerrorAbility adds the fear condition, which FleeAi already knows how to act out.
    The terrified condition beside it keeps cornered enemies from fighting back.
    Their screams can wake others nearby, so it is not a safe way out of everything.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.crafts.constants import TERRIFIED, TERROR_CHAMPION_TURNS, TERROR_TURNS
from aog.systems.crafts.curse_rules import CurseRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.noise_system import NoiseSystem
from aog.systems.stats_system import StatsSystem


class BloodTerrorAbility(BaseAbility):
    key = "blood_terror"
    display_name = "Blood Terror"
    summary = "Your cursed enemies flee."
    cooldown = 20
    hp_cost_pct = 5
    description = "All cursed enemies flee, and cornered ones cower. Bosses ignore it."
    glyph = "BT"
    icon_color = (150, 70, 190)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(TERROR_TURNS, TERROR_CHAMPION_TURNS, "Champions"),)

    @staticmethod
    def _victims(world: World) -> list[Entity]:
        return [m for m in CurseRules.cursed(world) if not BossRules.is_boss(m)]

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if self._victims(world) else "Nobody cursed can be scared"

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        world.log("The cursed hear their own blood scream!")
        for victim in self._victims(world):
            assert victim.monster is not None
            champion = victim.monster.champion is not None
            turns = TERROR_CHAMPION_TURNS if champion else TERROR_TURNS
            buffs = victim.status.buffs
            buffs["fear"] = max(turns, buffs.get("fear", 0))
            buffs[TERRIFIED] = turns
            victim.monster.brain.interrupt()
            victim.awareness.notice(player.position.point)
            events.append(StatusAppliedEvent(victim.eid, TERRIFIED, turns))
            NoiseSystem.ring(world, victim.position.point, events)
        return self._stats.move_time(player)
