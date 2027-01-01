"""
Classes or Structs:
    TellStoryAbility: Ulla's second gift, which scares everyone with old scars.

Purpose:
    This module gives a badly hurt hero some room.
    Everyone close runs away from somebody who should be dead by now.
    It only works below half health, so it can't open a fight.

Description:
    TellStoryAbility uses the same fear as the Blood Hunter's Blood Terror.
    Champions are afraid for one turn and bosses have heard better stories.
    Cornered enemies cower instead of running.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.crafts.constants import TERRIFIED
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.faith import constants as c
from aog.systems.stats_system import StatsSystem


class TellStoryAbility(BaseAbility):
    key = c.TELL_THE_STORY
    display_name = "Tell the Story"
    summary = "Your scars scare them away."
    cooldown = 25
    description = (
        "Everyone close is afraid of you. It only works below half of your health, "
        "and bosses ignore it."
    )
    glyph = "TS"
    icon_color = (200, 90, 80)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            Fact("Reach", FactText.tiles(c.STORY_RADIUS)),
            FactText.duration(c.STORY_TURNS, c.STORY_CHAMPION_TURNS, "Champions"),
        )

    def reach_text(self, player: Entity) -> str:
        return FactText.tiles(c.STORY_RADIUS)

    @staticmethod
    def _listeners(world: World, player: Entity) -> list[Entity]:
        near = AbilityTargeting.visible_within(world, player, c.STORY_RADIUS)
        return [m for m in near if not BossRules.is_boss(m)]

    def unavailable(self, world: World, player: Entity) -> str | None:
        if player.health.hp * 2 >= self._stats.max_hp(player):
            return "You aren't hurt enough"
        return None if self._listeners(world, player) else "Nobody is close enough"

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        for monster in self._listeners(world, player):
            assert monster.monster is not None
            champion = monster.monster.champion is not None
            turns = c.STORY_CHAMPION_TURNS if champion else c.STORY_TURNS
            buffs = monster.status.buffs
            buffs["fear"] = max(turns, buffs.get("fear", 0))
            buffs[TERRIFIED] = turns
            monster.monster.brain.interrupt()
            monster.awareness.notice(player.position.point)
            events.append(StatusAppliedEvent(monster.eid, c.TELL_THE_STORY, turns))
        world.log("You show them your scars and start from the beginning.")
        return self._stats.move_time(player)
