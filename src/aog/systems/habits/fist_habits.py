"""
Classes or Structs:
    FistHabits: Gives a Monk in wraps a free step after two hits in a row.

Purpose:
    This module gives bare hands a rhythm of their own.
    Two hits on the same enemy open the way for a step that takes no time.
    What a Monk wears on their hands decides which fighting style they get.

Description:
    FistHabits is stateless and counts hits in the stamps of the hero.
    The free step is a waiting buff that PaceTraits spends.
    The other two styles are a damage factor and a slower fist, which live with the stats.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.systems.derived_stats import DerivedStats
from aog.systems.habits.constants import FIST_FOE, FIST_HITS, FIST_ROW, FIST_STEP


class FistHabits:
    @staticmethod
    def count(player: Entity, target: Entity, stats: DerivedStats) -> None:
        if not stats.martial or not stats.mods.has(mk.FIST_STEP):
            return
        stamps = player.status.stamps
        same = stamps.get(FIST_FOE) == target.eid
        hits = stamps.get(FIST_HITS, 0) + 1 if same else 1
        stamps[FIST_FOE], stamps[FIST_HITS] = target.eid, hits % FIST_ROW
        if hits >= FIST_ROW:
            player.status.buffs[FIST_STEP] = 1
