"""
Classes or Structs:
    DuelRules: Keeps everybody else out of a duel.

Purpose:
    This module makes a duel a fight between exactly two.
    The others stand and watch, and the hero can't hurt them either.
    Bosses never stand aside, so a duel can't be used to switch one off.

Description:
    DuelRules is a stateless helper asked by the MonsterBrain, the HitGuard and MoveCommand.
    The duel buff on the hero counts the turns, and the FaithComponent names the opponent.
    The FaithSystem calls settle after every action to end a duel whose opponent is gone.
"""

from __future__ import annotations

from aog.components.faith_component import NOBODY
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.faith.constants import DUEL, DUEL_TURNS


class DuelRules:
    @staticmethod
    def begin(world: World, opponent: Entity) -> None:
        hero = world.hero
        assert hero.faith is not None
        hero.faith.duel = opponent.eid
        hero.status.buffs[DUEL] = DUEL_TURNS

    @staticmethod
    def watches(world: World, monster: Entity) -> bool:
        """The monster only watches: it doesn't act and can't be hit."""
        hero = world.hero
        if DUEL not in hero.status.buffs or hero.faith is None:
            return False
        return monster.eid != hero.faith.duel and not BossRules.is_boss(monster)

    @staticmethod
    def end(world: World) -> None:
        world.hero.status.buffs.pop(DUEL, None)
        if world.hero.faith is not None:
            world.hero.faith.duel = NOBODY

    @classmethod
    def settle(cls, world: World) -> None:
        """End a duel that has run out or lost its opponent."""
        faith = world.hero.faith
        if faith is None or faith.duel == NOBODY:
            return
        fighting = any(m.eid == faith.duel for m in world.monsters())
        if fighting and DUEL in world.hero.status.buffs:
            return
        cls.end(world)
        world.log("The duel is over.")
