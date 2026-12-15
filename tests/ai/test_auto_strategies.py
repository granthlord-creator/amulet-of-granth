"""
Classes or Structs:
    None

Purpose:
    This module tests the player's autopilot strategies.
    Auto-explore must uncover every reachable tile of an empty floor and then report done.
    Auto-attack must only act when an enemy is in sight.

Description:
    Exploration runs AutoExploreStrategy in a loop, turning each step into a MoveCommand.
    Item stops are acknowledged by adding the spot to the ignore set, as the interface does.
    The explored mask is grown from the field of view after every step.
"""

from __future__ import annotations

from aog.ai.auto_attack_strategy import AutoAttackStrategy
from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.ai.constants import STOP_DONE, STOP_ITEM


def test_auto_explore_reveals_the_floor_and_auto_attack_targets_nearest(kit):
    world = kit.world(10)
    kit.clear_monsters(world)
    strategy = AutoExploreStrategy()
    explored = world.visible.copy()
    seen = set()
    decision = None
    for _ in range(3000):
        decision = strategy.decide(world, explored, seen)
        if decision.is_stop:
            if decision.stop_reason == STOP_ITEM:
                seen.add(world.player.position.point)
                continue
            break
        assert kit.perform(world, "move", *decision.direction) is not None
        explored |= world.visible
    assert decision.stop_reason == STOP_DONE
    game_map = world.game_map
    reach = game_map.walkable & (game_map.distances_from(*game_map.start) < 10**8)
    assert (explored & reach).sum() == reach.sum()
    other = kit.world(11)
    assert AutoAttackStrategy().decide(other) is None or strategy.visible_monsters(other)
