"""
Classes or Structs:
    PeekBanner: Wording of what a peek into the future shows.

Purpose:
    This module says in one sentence what happens if the player waits.
    The ghosts on the map show where monsters go, but not what they do to you.
    A deadly future is spelled out so it cannot be missed.

Description:
    The message method compares the current health with the last simulated frame.
    It returns the text and a colour, and the NoticeStack draws them.
    The preview itself is computed on a worker thread by the PeekService.
"""

from __future__ import annotations

from aog.core.types import Color
from aog.ecs.world import World
from aog.systems.bosses.boss_rules import BossRules
from aog.timeline.future_preview import FuturePreview
from aog.ui.theme.constants import LOSS, MUTED, TIME


class PeekBanner:
    @staticmethod
    def message(world: World, preview: FuturePreview) -> tuple[str, Color]:
        frames = preview.frames
        n = len(frames)
        turns = f"{n} turn{'s' * (n > 1)}"
        if BossRules.fighting(world):
            return "The future is hidden in a boss fight", MUTED
        if not frames:
            return "No Sands left: the future is hidden", MUTED
        if not frames[-1].player_alive:
            return f"If you wait {turns}, YOU DIE", LOSS
        now, later = world.player.health.hp, frames[-1].player_hp
        if later == now:
            return f"If you wait {turns}, your health stays at {now}", TIME
        return f"If you wait {turns}, your health goes from {now} to {later}", TIME
