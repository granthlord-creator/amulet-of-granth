"""
Classes or Structs:
    None

Purpose:
    This package holds the behaviour Strategies that choose what to do next.
    Monsters use them to chase the player, and the player's autopilot uses them to explore and
    fight.
    Choosing is kept apart from doing, so every choice still becomes a normal replayable command.

Description:
    BaseMonsterAi and ChaseAi decide monster actions inside a turn.
    AutoExploreStrategy and AutoAttackStrategy pick the player's next command for the autopilot.
    PathFinder wraps the tcod pathfinding they all share.
"""

from __future__ import annotations
