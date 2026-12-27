"""
Classes or Structs:
    FocusHabit: Makes the next magic stronger after a turn of standing still.

Purpose:
    This module gives the staff its slow and heavy way of casting.
    A turn without moving and without magic gathers Focus, and the next magic uses it up.
    Casting every turn gives nothing, so waiting is a real choice.

Description:
    FocusHabit is stateless and keeps the quiet turns as a waiting buff of the hero.
    StatsSystem reads the bonus, so spells and abilities that grow with Intelligence both get it.
    Focus fades after the turn of the cast has passed, so missiles in flight still carry it.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.systems.traits.modifiers import Modifiers

FOCUS = "focus"
FOCUS_USED = "focus_used"
FOCUS_STEP = 15


class FocusHabit:
    @staticmethod
    def pct(player: Entity, mods: Modifiers) -> int:
        turns, base = player.status.buffs.get(FOCUS, 0), mods.get(mk.FOCUS)
        if not turns or not base:
            return 0
        return max(base, min(mods.get(mk.UNMOVING), base + FOCUS_STEP * (turns - 1)))

    @staticmethod
    def settle(player: Entity, mods: Modifiers, moved: bool, cast: bool) -> None:
        """Note what the hero has just done."""
        status = player.status
        if cast:
            status.stamps[FOCUS_USED] = 1
        elif moved or not mods.has(mk.FOCUS):
            status.buffs.pop(FOCUS, None)
        else:
            status.buffs[FOCUS] = status.buffs.get(FOCUS, 0) + 1

    @staticmethod
    def fade(player: Entity) -> None:
        if player.status.stamps.pop(FOCUS_USED, 0):
            player.status.buffs.pop(FOCUS, None)
