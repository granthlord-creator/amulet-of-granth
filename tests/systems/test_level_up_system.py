"""
Classes or Structs:
    None

Purpose:
    This module tests that the player decides how their hero grows.
    Every level must give one point, and every point must go exactly where it was put.
    Choices must survive saving, and rewinding past a choice must give the point back.

Description:
    Points come from real experience through ExperienceSystem or are set on the world.
    Choices are made with the stat command record so they go through the Timeline.
    Previews are compared with the numbers after the choice is really made.
"""

from __future__ import annotations

from aog.content.constants import LEVEL_UP_STATS
from aog.persistence.save_record import SaveRecord
from aog.timeline.world_fingerprint import WorldFingerprint


def test_a_point_raises_only_the_chosen_stat(kit):
    for key in LEVEL_UP_STATS:
        timeline = kit.timeline(5, "monk")
        world = timeline.world
        world.stat_points = 1
        time, before = world.time, kit.rules.stats.derive(world.player)
        assert world.choice_waiting and kit.step(timeline, "stat", key) is not None
        after = kit.rules.stats.derive(world.player)
        for other in LEVEL_UP_STATS:
            assert after.attribute(other) == before.attribute(other) + (other == key)
        assert world.time == time and world.stat_points == 0 and not world.choice_waiting


def test_points_cannot_be_forged_or_spent_on_speed(kit):
    timeline = kit.timeline(5)
    assert kit.step(timeline, "stat", "str") is None
    timeline.world.stat_points = 1
    assert kit.step(timeline, "stat", "spd") is None and timeline.world.stat_points == 1


def test_vitality_also_heals_what_it_adds(kit):
    world = kit.world(5)
    world.stat_points, hp = 1, world.player.health.hp
    before = kit.rules.stats.max_hp(world.player)
    kit.rules.level_ups.choose(world, "vit")
    gained = kit.rules.stats.max_hp(world.player) - before
    assert gained > 0 and world.player.health.hp == hp + gained


def test_preview_matches_the_real_result_and_changes_nothing(kit):
    world = kit.world(5, "rogue")
    fingerprint = WorldFingerprint.of(world)
    preview = kit.rules.level_ups.preview(world.player, "dex")
    changes = {label: new for label, _, new in preview}
    assert WorldFingerprint.of(world) == fingerprint
    world.stat_points = 1
    kit.rules.level_ups.choose(world, "dex")
    derived = kit.rules.stats.derive(world.player)
    assert changes["Crit"] == f"{derived.crit}%" and changes["Stealth"] == str(derived.stealth)


def test_choices_are_saved_and_rewound(kit):
    timeline = kit.timeline(9)
    kit.clear_monsters(timeline.world)
    goblin = kit.spawn(timeline.world, "goblin")
    goblin.health.hp = 1
    timeline.world.player.progression.xp = kit.content.progression.xp_table[2] - 1
    px, py = timeline.world.player.position.point
    gx, gy = goblin.position.point
    while timeline.world.stat_points == 0:
        assert kit.step(timeline, "move", gx - px, gy - py) is not None
    assert kit.step(timeline, "stat", "int") is not None
    assert timeline.world.player.progression.level_ups == {"int": 1}
    record = SaveRecord.from_json(kit.serializer.to_record(timeline).to_json())
    assert ("stat", "int") in record.actions
    assert timeline.rewind()
    world = timeline.world
    assert world.stat_points == 0 and world.player.progression.level_ups == {}
    assert world.player.progression.level == 1
