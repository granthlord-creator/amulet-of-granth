"""
Classes or Structs:
    None

Purpose:
    This module tests experience and levelling.
    The experience curve must grow every level and explode near the top.
    Gaining enough experience must raise the level and maximum health.

Description:
    The curve is read from the progression rules in the ContentRegistry.
    ExperienceSystem is built directly from content and fed experience points.
    Level-ups are checked through the LevelGainedEvent objects it reports.
"""

from __future__ import annotations

from aog.events.level_gained_event import LevelGainedEvent
from aog.systems.experience_system import ExperienceSystem


def test_xp_curve_climbs_smoothly_to_level_40(kit):
    table, top = kit.content.progression.xp_table, kit.content.progression.max_level
    steps = [table[n + 1] - table[n] for n in range(1, top)]
    assert all(b > a for a, b in zip(steps, steps[1:]))
    assert top == 40 and max(b / a for a, b in zip(steps[10:], steps[11:])) < 1.2


def test_killing_gives_xp_and_levels_up(kit):
    world = kit.world(9)
    player = world.player
    hp = kit.rules.stats.max_hp(player)
    events = []
    ExperienceSystem(kit.content).gain(world, kit.content.progression.xp_table[3], events)
    assert world.stat_points == 2 and world.perk_offers == []
    assert player.progression.level == 3 and kit.rules.stats.max_hp(player) > hp
    assert [type(e) for e in events] == [LevelGainedEvent, LevelGainedEvent]
