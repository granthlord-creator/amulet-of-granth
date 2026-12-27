"""
Classes or Structs:
    ChampionHits: What a Champion gains or leaves behind when it attacks.

Purpose:
    This module covers the powers that depend on hurting the hero.
    Vampires heal, frenzied monsters calm down and Sandthieves fill their pockets.
    Echoing blows also mark the tile that will be struck again.

Description:
    ChampionHits is a service called by melee attacks and by monster spells.
    Stolen Sands are only counted here, because the Timeline works out what is left to spend.
    Repeated blows are ground zones created through the ZoneSystem.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.champions.constants import (
    ECHO_COLOR,
    ECHO_TURNS,
    ECHO_ZONE,
    STOLEN_SAND_MAX,
    VAMPIRIC_PCT,
)
from aog.systems.zones.zone_system import ZoneSystem


class ChampionHits:
    def __init__(self, zones: ZoneSystem) -> None:
        self._zones = zones

    def on_swing(
        self, world: World, monster: Entity, victim: Entity, events: list[BaseEvent]
    ) -> None:
        """Hit or miss, an echoing blow comes back to the same tile."""
        if ChampionRules.has(monster, "echoing"):
            tiles = (victim.position.point,)
            self._zones.create(
                world, monster, ECHO_ZONE, tiles, ECHO_TURNS, events, color=ECHO_COLOR
            )

    @staticmethod
    def on_hurt(
        world: World, monster: Entity, victim: Entity, damage: int, events: list[BaseEvent]
    ) -> None:
        champion = monster.monster.champion if monster.monster is not None else None
        if champion is None or damage <= 0 or not monster.alive:
            return
        champion.pace = 0
        if victim.is_echo:
            return
        if champion.has("vampiric"):
            ChampionHits._drink(monster, damage, events)
        if champion.has("sandthief") and champion.sand < STOLEN_SAND_MAX:
            champion.sand += 1
            world.log(f"The {monster.name} grabs at your Sands of Time!")
            events.append(StatusAppliedEvent(monster.eid, "sand_stolen", 0))

    @staticmethod
    def _drink(monster: Entity, damage: int, events: list[BaseEvent]) -> None:
        """Bank hundredths of a health point, so small hits heal fairly too."""
        assert monster.monster is not None and monster.monster.champion is not None
        champion, health, status = monster.monster.champion, monster.health, monster.status
        if status.bleed or "blood" in status.dots or health.hp >= health.base_max_hp:
            champion.leech = 0
            return
        whole, champion.leech = divmod(champion.leech + damage * VAMPIRIC_PCT, 100)
        healed = min(whole, health.base_max_hp - health.hp)
        if healed:
            health.hp += healed
            events.append(EntityHealedEvent(monster.eid, healed))
