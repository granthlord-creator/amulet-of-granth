"""
Classes or Structs:
    Yesterdays: Carries Tamsin's memory through a rewind and watches what the hero makes of it.

Purpose:
    This module makes Tamsin the one god who remembers turns that never happened.
    Her Favour survives a rewind, and so does the damage that was taken back.
    A rewind is a promise to her, and breaking it is what she can't forgive.

Description:
    Yesterdays is called by the Timeline right after a turn has been undone.
    The vow holds the health before the rewind and the moment up to which it was played.
    It only works on the FaithComponent, so a loaded save replays it exactly.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.faith.constants import NARROW_REWIND, REWOUND, TAMSIN, WORSE_REWIND
from aog.systems.faith.favour_ledger import FavourLedger
from aog.systems.stats_system import StatsSystem

NARROW_PART = 4


class Yesterdays:
    def __init__(self, ledger: FavourLedger, stats: StatsSystem) -> None:
        self._ledger = ledger
        self._stats = stats

    def rewound(self, after: World, before: World, first: bool) -> None:
        """Bring her memory from the undone world into the one the hero returns to."""
        lost, found = after.hero.faith, before.hero.faith
        if lost is None or found is None or lost.god != TAMSIN or found.god != TAMSIN:
            return
        found.favour, found.tally = lost.favour, dict(lost.tally)
        found.stuck_floor = lost.stuck_floor
        found.second_thought = first or lost.second_thought
        found.kept = 0 if first else lost.kept
        undone = max(0, before.hero.health.hp - after.hero.health.hp)
        found.kept = min(self._stats.max_hp(before.hero), found.kept + undone)
        if not first:
            found.vow = lost.vow
            return
        health = after.hero.health.hp
        found.vow = (health, after.time) if after.hero.alive and health > 0 else None
        narrow = health * NARROW_PART < self._stats.max_hp(after.hero)
        events: list[BaseEvent] = []
        self._ledger.judge(before, NARROW_REWIND if narrow else REWOUND, before.floor, events)

    def check(self, world: World, events: list[BaseEvent]) -> None:
        """Once the undone time has passed again, compare how it went."""
        faith = world.hero.faith
        if faith is None or faith.vow is None or world.time < faith.vow[1]:
            return
        health, faith.vow = faith.vow[0], None
        if faith.god == TAMSIN and world.hero.health.hp < health:
            self._ledger.judge(world, WORSE_REWIND, world.floor, events)
