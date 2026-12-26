"""
Classes or Structs:
    CourtSystem: Moves the Queen's funeral from one stage to the next.

Purpose:
    This module runs the fight around Queen Ossaria.
    It moves the barrier, sends the waves and lets the last bell ring.
    It also ends the army together with its Queen.

Description:
    CourtSystem is a State machine over the CourtComponent, stepped by TimeSystem.
    Settle repairs any damage that slipped past the gate and reacts when a mark is reached.
    Tick counts full turns for the crawlers, and strike lets the hero break a coffin.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.coffin_struck_event import CoffinStruckEvent
from aog.events.entity_died_event import EntityDiedEvent
from aog.events.monster_tolled_event import MonsterTolledEvent
from aog.events.queen_acted_event import QueenActedEvent
from aog.factories.monster_factory import MonsterFactory
from aog.systems.court.constants import (
    BARRIER_ACT,
    BURIAL_ACT,
    CRAWL_EVERY,
    CRAWL_LIMIT,
    CRAWLERS,
    LATE_AFTER,
    LATE_CRAWLERS,
    MARKS,
    WAVES,
)
from aog.systems.court.court_muster import CourtMuster
from aog.systems.court.court_rules import CourtRules
from aog.systems.remains.remains_rules import RemainsRules


class CourtSystem:
    def __init__(self, monsters: MonsterFactory) -> None:
        self._muster = CourtMuster(monsters)
        self._remains = RemainsRules(monsters)

    def settle(self, world: World, events: list[BaseEvent]) -> None:
        """Keep the Queen at her gate, and answer when she reaches it or dies."""
        queen = CourtRules.queen(world)
        if queen is None:
            return
        if not queen.alive:
            self._bury(world, queen, events)
            return
        court, health = CourtRules.court(queen), queen.health
        if not court.seated:
            CourtRules.seat(world, queen)
        health.hp = max(health.hp, health.gate)
        if court.shielded:
            self._wash(queen)
        elif health.gate and health.hp <= health.gate:
            self._close_ranks(world, queen, events)

    def tick(self, world: World, events: list[BaseEvent]) -> None:
        """Once a turn, count down to the next of the dead that slips out of a coffin."""
        queen = CourtRules.queen(world)
        if queen is None or not queen.alive or not queen.awareness.aware:
            return
        court = CourtRules.court(queen)
        if not court.coffins:
            return
        court.until_spawn -= 1
        if court.until_spawn > 0:
            return
        court.until_spawn = CRAWL_EVERY
        alive = {m.eid for m in world.monsters()}
        court.crawlers = [eid for eid in court.crawlers if eid in alive]
        if len(court.crawlers) >= CRAWL_LIMIT:
            return
        broken = len(MARKS) - len(court.coffins)
        kind = world.rng.choice(LATE_CRAWLERS if broken >= LATE_AFTER else CRAWLERS)
        coffin = world.rng.choice(sorted(court.coffins))
        fresh = self._muster.raise_one(world, kind, coffin, False, events)
        if fresh is not None:
            court.crawlers.append(fresh.eid)

    def strike(self, world: World, tile: Point, events: list[BaseEvent]) -> bool:
        """Hit a coffin; False when there is none here or the barrier still covers it."""
        queen = CourtRules.queen(world)
        if queen is None or not queen.alive or not CourtRules.shielded(queen):
            return False
        court = CourtRules.court(queen)
        if tile not in court.coffins:
            return False
        court.coffins[tile] -= 1
        broken = court.coffins[tile] <= 0
        events.append(CoffinStruckEvent(*tile, broken))
        if broken:
            del court.coffins[tile]
            court.shielded = False
            queen.health.gate = CourtRules.next_gate(queen, court.waves)
            if not court.coffins:
                self._last_bell(world, queen, events)
        return True

    def _close_ranks(self, world: World, queen: Entity, events: list[BaseEvent]) -> None:
        """The barrier leaves the coffins for the Queen, and a wave comes out of them."""
        court = CourtRules.court(queen)
        wave, court.waves = court.waves, court.waves + 1
        court.shielded = True
        self._wash(queen)
        events.append(QueenActedEvent(queen.eid, BARRIER_ACT))
        paid = court.waves > court.paid
        court.paid = max(court.paid, court.waves)
        self._muster.wave(world, WAVES[wave], sorted(court.coffins), paid, events)

    def _last_bell(self, world: World, queen: Entity, events: list[BaseEvent]) -> None:
        events.append(MonsterTolledEvent(queen.eid))
        for body in world.remains():
            self._remains.raise_body(world, body, events)

    @staticmethod
    def _wash(queen: Entity) -> None:
        """Nothing keeps eating at her behind the barrier."""
        queen.status.dots.clear()
        queen.status.clear_poison()
        queen.status.clear_bleed()

    @staticmethod
    def _bury(world: World, queen: Entity, events: list[BaseEvent]) -> None:
        """The Queen falls into her grave, and the dead lie down for good."""
        court = CourtRules.court(queen)
        if not court.seated:
            return
        court.seated = False
        events.append(QueenActedEvent(queen.eid, BURIAL_ACT, CourtRules.grave(world)))
        for body in world.remains():
            RemainsRules.clear(body)
        for monster in world.monsters():
            monster.health.hp, monster.alive = 0, False
            events.append(EntityDiedEvent(monster.eid))
        world.zones = [zone for zone in world.zones if not zone.hurts_player]
        world.projectiles = [s for s in world.projectiles if s.owner_eid == world.hero.eid]
