"""
Classes or Structs:
    BorrowedTime: Lends the hero a turn and takes it back later.

Purpose:
    This module carries Tamsin's second gift.
    One action costs no time, and five turns later the hero has to stand still for one.
    The debt always comes, so the gift is a loan and not a present.

Description:
    BorrowedTime changes the time cost of a command before the world moves on.
    The loan and the debt are buffs, so the player sees both counting down.
    GodTurns notices when the debt is due.
"""

from __future__ import annotations

from aog.core.constants import TICK
from aog.ecs.world import World
from aog.systems.faith.constants import LENT, OWED, OWED_TURNS


class BorrowedTime:
    @staticmethod
    def cost(world: World, cost: int) -> int:
        """The time an action takes after Tamsin has had her say."""
        hero, faith = world.hero, world.hero.faith
        if cost <= 0 or faith is None:
            return cost
        if hero.status.buffs.pop(LENT, None) is not None:
            hero.status.buffs[OWED] = OWED_TURNS
            world.log("That turn was from tomorrow. Tamsin writes it down.")
            return 0
        if faith.owes_turn:
            faith.owes_turn = False
            world.log("Tamsin comes for her turn. You stand still.", heard=True)
            return cost + TICK
        return cost
