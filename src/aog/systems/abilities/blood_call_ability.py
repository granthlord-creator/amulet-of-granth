"""
Classes or Structs:
    BloodCallAbility: Drags every enemy nearby into a close fight.

Purpose:
    This module lets a Berserker bring the fight to themselves.
    Enemies in sight forget their tricks and their bows, and come to trade blows.
    More enemies up close means more kills, which is what a Rampage feeds on.

Description:
    BloodCallAbility gives each enemy the goaded buff, which MonsterBrain obeys.
    Champions shake it off after half the time, and bosses never listen.
    The call is loud, so sleepers wake up, and Come and Die breaks everyone's armour.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.constants import MONSTER_BUFFS
from aog.systems.crafts.constants import SUNDERED
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem

CALL_RANGE = 5
GOADED = "goaded"


class BloodCallAbility(BaseAbility):
    key = "blood_call"
    display_name = "Blood Call"
    summary = "Enemies must fight you up close."
    cooldown = 20
    description = "Every enemy nearby must come and fight you up close."
    glyph = "BC"
    icon_color = (240, 150, 60)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(MONSTER_BUFFS["goaded"].turns),)

    def reach_text(self, player: Entity) -> str:
        return FactText.tiles(CALL_RANGE)

    @staticmethod
    def _listeners(world: World, player: Entity) -> list[Entity]:
        near = AbilityTargeting.visible_within(world, player, CALL_RANGE)
        return [m for m in near if not BossRules.is_boss(m)]

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if self._listeners(world, player) else "Nobody to call"

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        breaks = self._stats.modifiers.of(player).has(mk.COME_AND_DIE)
        for monster in self._listeners(world, player):
            champion = monster.monster is not None and monster.monster.champion is not None
            turns = MONSTER_BUFFS[GOADED].turns // (2 if champion else 1)
            # The status clock runs once before the first monster turn is over.
            monster.status.buffs[GOADED] = turns + 1
            monster.awareness.notice(player.position.point)
            if monster.monster is not None:
                monster.monster.brain.interrupt()
            events.append(StatusAppliedEvent(monster.eid, GOADED, turns))
            if breaks and monster.combat.base_defense > 0:
                monster.status.buffs[SUNDERED] = turns + 1
                events.append(StatusAppliedEvent(monster.eid, SUNDERED, turns))
        world.log("You roar for blood! Your enemies come running.")
        return self._stats.move_time(player)
