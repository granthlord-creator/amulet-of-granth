"""
Classes or Structs:
    WarCryAbility: Berserker ability that frightens nearby enemies into fleeing.

Purpose:
    This module gives the berserker breathing room when surrounded.
    Frightened monsters run instead of attacking until the fear wears off.
    Cornered monsters still fight, so it is a tool and not a full escape.

Description:
    WarCryAbility implements the BaseAbility Strategy using AbilityTargeting for nearby enemies.
    It sets the fear buff from MONSTER_BUFFS on each one, which ChaseAi turns into FleeAi.
    A StatusAppliedEvent per monster shows the fear above their heads.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.constants import MONSTER_BUFFS
from aog.systems.stats_system import StatsSystem

WAR_CRY_RANGE = 3


class WarCryAbility(BaseAbility):
    key = "war_cry"
    display_name = "War Cry"
    cooldown = 20
    description = "War Cry: enemies within 3 tiles flee for 5 turns"
    glyph = "WC"
    icon_color = (240, 150, 60)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def unavailable(self, world: World, player: Entity) -> str | None:
        if AbilityTargeting.visible_within(world, player, WAR_CRY_RANGE):
            return None
        return "No one to frighten"

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        turns = MONSTER_BUFFS["fear"].turns
        for monster in AbilityTargeting.visible_within(world, player, WAR_CRY_RANGE):
            monster.status.buffs["fear"] = ChampionRules.control(monster, turns)
            monster.awareness.notice(player.position.point)
            events.append(StatusAppliedEvent(monster.eid, "fear", turns))
        world.log("You roar! Your enemies scatter.")
        return self._stats.move_time(player)
