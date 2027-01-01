"""
Classes or Structs:
    KillJudge: Turns a kill into the deeds that gods have an opinion about.

Purpose:
    This module asks how somebody died, and whether they saw it coming.
    The same kill can please one god and insult another.
    Raised and summoned creatures never get here, so nothing can be farmed.

Description:
    KillJudge collects every deed that is true and hands them all to the ledger.
    The ledger ignores those that the hero's god doesn't care about.
    It also keeps the toughest victim, whom Tamsin may bring back.
"""

from __future__ import annotations

from aog.content.constants import SLEEPING
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.faith import constants as c
from aog.systems.faith.favour_ledger import FavourLedger
from aog.systems.faith.foe_watch import FoeWatch
from aog.systems.faith.harm_reader import BLOOD, FIRE, POISON, HarmReader
from aog.systems.stats_system import StatsSystem

UNDEAD = "undead"


class KillJudge:
    def __init__(
        self, content: ContentRegistry, stats: StatsSystem, ledger: FavourLedger
    ) -> None:
        self._content = content
        self._stats = stats
        self._ledger = ledger

    def judge(self, world: World, victim: Entity, events: list[BaseEvent]) -> None:
        for deed in self._deeds(world, victim, events):
            self._ledger.judge(world, deed, world.floor, events)
        self._remember(world, victim)

    def _deeds(self, world: World, victim: Entity, events: list[BaseEvent]) -> list[str]:
        hero, monster, aware = world.hero, victim.monster, victim.awareness
        assert monster is not None
        harm = HarmReader.last(world, victim.eid, events)
        champion = monster.champion is not None
        asleep = aware.seen_asleep or monster.pastime.kind == SLEEPING
        bloodied = hero.health.hp * 2 < self._stats.max_hp(hero)
        answers = (
            (c.UNNOTICED_KILL, not aware.met),
            (c.SLEEPER_KILL, not aware.met and asleep),
            (c.UNAWARE_KILL, not aware.met and not asleep),
            (c.CROWDED_KILL, len(FoeWatch.after(world)) >= c.CROWDED),
            (c.CHAMPION_BEATEN, champion),
            (c.CHAMPION_FACED, champion and aware.met and not aware.ambushed),
            (c.CHAMPION_BLOODIED, champion and bloodied),
            (c.WITHERED_KILL, harm in (POISON, BLOOD)),
            (c.FIRE_KILL, harm == FIRE),
            (c.FLEEING_KILL, "fear" in victim.status.buffs or monster.brain.flee_turns > 0),
            (c.UNDEAD_KILL, self._undead_counts(world, victim)),
        )
        return [deed for deed, true in answers if true]

    def _undead_counts(self, world: World, victim: Entity) -> bool:
        """Only the first two undead of a floor, or crypts would please Aldren too fast."""
        faith = world.hero.faith
        assert faith is not None and victim.monster is not None
        if UNDEAD not in self._content.monsters[victim.monster.kind].tags:
            return False
        mark = f"{world.floor}:{UNDEAD}"
        faith.tally[mark] = faith.tally.get(mark, 0) + 1
        return faith.tally[mark] <= c.UNDEAD_PER_FLOOR

    def _remember(self, world: World, victim: Entity) -> None:
        faith, monster = world.hero.faith, victim.monster
        assert faith is not None and monster is not None
        if not monster.boss:
            worth = self._content.monsters[monster.kind].xp
            faith.toughest = max(faith.toughest, (worth, monster.kind))
