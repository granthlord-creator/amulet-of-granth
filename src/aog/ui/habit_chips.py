"""
Classes or Structs:
    HabitChips: Turns the state of weapon habits into status plates.

Purpose:
    This module shows what the weapon in the hero's hands is ready to do.
    Bolts left in a magazine and a gathered Focus change what the best next move is.
    Players should see both without counting turns themselves.

Description:
    HabitChips reads the modifiers and the StatusComponent without changing them.
    It returns StatusChip values that StatusChips draws with all the others.
    Waiting effects without a number, such as a free sword hit, stay normal buffs.
"""

from __future__ import annotations

from aog.systems.habits.focus_habit import FOCUS, FocusHabit
from aog.systems.habits.magazine import Magazine
from aog.ui.faith.faith_chips import FaithChips
from aog.ui.hud_state import HudState
from aog.ui.status_chip import StatusChip
from aog.ui.theme.constants import BRASS_LIGHT, LOSS, TIME

OWN_CHIPS = frozenset({FOCUS})


class HabitChips:
    @staticmethod
    def of(hud: HudState) -> list[StatusChip]:
        world, player = hud.world, hud.world.player
        mods, chips = hud.rules.modifiers.of(player), []
        left = Magazine.left(world, player, mods)
        if left is not None:
            label = f"Bolts ready: {left}" if left else "Empty: reload"
            about = "Reloading takes a turn. 2 turns without a shot also do it."
            chips.append(StatusChip("bow", label, 0, BRASS_LIGHT if left else LOSS, about))
        chips += FaithChips.of(hud)
        focus = FocusHabit.pct(player, mods)
        if focus:
            about = "For your next spell or ability. Walking breaks it."
            chips.append(StatusChip("star", f"Focused: +{focus}% magic", 0, TIME, about))
        return chips
