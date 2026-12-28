"""
Classes or Structs:
    None. This module contains tests for class paths and picking talents.

Purpose:
    These tests make sure that nobody misses a pick or gets one twice.
    A hero from an older save must be offered every missed step, lowest level first.
    Classes without a path must keep playing as before.

Description:
    Levels are set by hand, so no test has to fight for experience.
    The content test checks every talent in the data file against the abilities and icons.
    The hotbar places are read through ClosedPlace, as the interface does it.
"""

from __future__ import annotations

import dataclasses

from aog.persistence.timeline_serializer import TimelineSerializer
from aog.systems.game_rules import GameRules
from aog.ui.closed_place import ClosedPlace
from aog.ui.theme.power_icon_book import PowerIconBook


def test_missed_picks_come_one_after_the_other(kit):
    timeline = kit.timeline(3, "warrior")
    timeline.world.player.progression.level = 16
    for level, wrong, key in (
        (5, "rhythm", "lunge"),
        (8, "lunge", "swift_fate"),
        (10, "weapon_throw", "sunder"),
        (15, "zwerchhau", "execute"),
    ):
        assert timeline.world.choice_waiting and timeline.world.open_step.level == level
        assert kit.step(timeline, "talent", wrong) is None
        time = timeline.world.time
        assert kit.step(timeline, "talent", key) is not None and timeline.world.time == time
    assert not timeline.world.choice_waiting
    assert timeline.world.player.progression.talents == ["lunge", "swift_fate", "sunder", "execute"]


def test_a_class_without_a_path_has_nothing_to_pick(kit):
    rules = GameRules.build(dataclasses.replace(kit.content, paths={}))
    timeline = TimelineSerializer(rules).new_timeline(3, "warrior")
    timeline.world.player.progression.level = 30
    assert not timeline.world.choice_waiting
    assert not any(
        ClosedPlace.level(slot) for slot in ClosedPlace.bar(rules, timeline.world.player)
    )


def test_places_on_the_bar_never_move(kit):
    world = kit.world(3, "warrior")
    player = world.player
    base = ("shield_bash", "brace", "switch")
    assert ClosedPlace.bar(kit.rules, player) == (*base, "closed:5", "closed:15")
    player.progression.talents.append("lunge")
    assert ClosedPlace.bar(kit.rules, player) == (*base, "lunge", "closed:15")
    player.progression.talents += ["rhythm", "disarm"]
    assert ClosedPlace.bar(kit.rules, player) == (*base, "lunge", "disarm")
    assert ClosedPlace.level("closed:15") == 15 and ClosedPlace.level("lunge") is None


def test_upgrades_are_found_by_their_ability(kit):
    player = kit.world(3, "warrior").player
    player.progression.talents += ["rhythm", "zwerchhau"]
    found = {
        k: [t.key for t in kit.rules.talents.upgrades_of(player, k)]
        for k in ("cleave", "brace", "switch")
    }
    assert found == {"cleave": ["rhythm"], "brace": ["zwerchhau"], "switch": []}


def test_every_talent_in_the_data_file_is_real(kit):
    abilities, icons = set(kit.rules.abilities.keys), set(PowerIconBook().keys)
    for class_key, path in kit.content.paths.items():
        assert class_key in kit.content.classes
        for step in path.steps:
            assert len(step.options) == (5 if step.title else 2)
            # An Echo upgrade may be an ability of its own, like Crossing.
            assert step.echo or len({option.ability for option in step.options}) == 1
            for option in step.options:
                assert option.key in icons
                assert (option.key in abilities) is option.ability
                assert option.ability or option.mods or step.title
                assert set(option.upgrades) <= abilities
