"""
Classes or Structs:
    SkirmishRules: Gives a Skirmisher a quick shot right after moving.

Purpose:
    This module rewards a Ranger who keeps walking between shots.
    The shot after a move takes half the time, and then the hero needs a short rest.
    Without the rest, stepping back and forth would double the number of shots.

Description:
    SkirmishRules is stateless and keeps its two marks among the hero's buffs.
    BaseCommand calls settle after every action that takes time.
    RangedSystem asks for the time of a shot, which also uses up the mark.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.systems.ranged.constants import (
    SKIRMISH,
    SKIRMISH_REST,
    SKIRMISH_REST_TURNS,
    SKIRMISH_TIME_PCT,
)
from aog.systems.traits.modifiers import Modifiers


class SkirmishRules:
    @staticmethod
    def settle(player: Entity, mods: Modifiers, moved: bool) -> None:
        """Remember whether the last action moved the hero."""
        buffs = player.status.buffs
        if moved and mods.has(mk.SKIRMISHER) and SKIRMISH_REST not in buffs:
            buffs[SKIRMISH] = 1
        else:
            buffs.pop(SKIRMISH, None)

    @staticmethod
    def shot_time(player: Entity, usual: int) -> int:
        """The time this shot takes; a quick one starts the rest."""
        buffs = player.status.buffs
        if buffs.pop(SKIRMISH, None) is None:
            return usual
        buffs[SKIRMISH_REST] = SKIRMISH_REST_TURNS
        return max(1, usual * SKIRMISH_TIME_PCT // 100)
