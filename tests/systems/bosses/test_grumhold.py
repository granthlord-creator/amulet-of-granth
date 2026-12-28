"""
Classes or Structs:
    None

Purpose:
    This module checks the fight against Old Grumhold in his own hall.
    Fire has to stop his healing, and his slam has to be avoidable.
    Boss fights must not be peeked, rewound past one Sand, rested through or worn down by stairs.

Description:
    Every test starts a real run and enters the last floor.
    The hero is placed by hand, and commands go through the timeline like in play.
    Saves and replays are compared through the world fingerprint.
"""

from __future__ import annotations

import pytest

from aog.core.fan_shape import fan_tiles
from aog.content.character_choice import CharacterChoice
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.bosses.constants import SLAM_KEY, SLAM_ZONE, SMASH_KEY
from aog.timeline.world_fingerprint import WorldFingerprint


@pytest.fixture
def hall(kit):
    timeline = kit.timeline(3)
    kit.rules.floors.enter(timeline.world, kit.content.branch_floors(1)[-1])
    timeline.world.player.health.hp = 500
    return timeline


def meet(kit, timeline, offset=(0, 1)):
    """Stand the hero near an alert Grumhold in the middle of the hall."""
    world = timeline.world
    boss = world.monsters()[0]
    boss.position.move_to(36, 20)
    world.player.position.move_to(36 + offset[0], 20 + offset[1])
    kit.rules.fov.update(world)
    boss.awareness.notice(world.player.position.point)
    return world, boss


def act(kit, world, boss):
    events = []
    rules = kit.rules
    rules.time._ai.act(world, boss, events)
    return events


def test_the_hall_holds_only_the_king(kit, hall):
    world = hall.world
    boss = world.monsters()[0]
    assert len(world.monsters()) == 1 and BossRules.is_boss(boss)
    assert boss.health.hp == kit.content.monsters["grumhold"].hp
    assert len(world.braziers) == 6 and not BossRules.fighting(world)
    assert world.game_map.stairs_up is not None and world.game_map.stairs_down is not None


def test_coals_burn_everyone_and_stop_the_healing(kit, hall):
    world, boss = meet(kit, hall)
    brazier = (30, 20)
    world.player.position.move_to(29, 20)
    boss.position.move_to(31, 20)
    boss.health.hp = 60
    boss.energy.energy = -1000
    assert kit.step(hall, "move", 1, 0) is not None
    world = hall.world
    assert brazier not in world.braziers and len(world.braziers) == 5
    assert world.player.position.point == (29, 20)
    boss = world.monsters()[0]
    assert "burn" in boss.status.dots and "burn" not in world.player.status.dots
    before = boss.health.hp
    for _ in range(4):
        kit.step(hall, "wait")
    assert hall.world.monsters()[0].health.hp < before
    assert kit.step(hall, "move", 1, 0) is None
    player = hall.world.player
    player.position.move_to(29, 24)
    assert kit.rules.braziers.kick(hall.world, player, (30, 24), [])
    player.position.move_to(*hall.world.zones[-1].tiles[0])
    kit.step(hall, "wait")
    assert "burn" in hall.world.player.status.dots


def test_the_slam_waits_a_turn_and_can_be_left(kit, hall):
    for steps_away in (False, True):
        world, boss = meet(kit, hall)
        world.zones.clear()
        boss.status.buffs.clear()
        boss.energy.energy = -1000
        act(kit, world, boss)
        zone = world.zones[0]
        assert zone.effect_key == SLAM_ZONE and world.player.position.point in zone.tiles
        assert SLAM_KEY in boss.status.buffs and act(kit, world, boss) == []
        kit.step(hall, "wait")
        before = hall.world.player.health.hp
        if steps_away:
            hall.world.player.position.move_to(38, 22)
        kit.step(hall, "wait")
        hurt = before - hall.world.player.health.hp
        assert (hurt == 0) if steps_away else hurt >= 8


def test_every_slam_leaves_a_safe_step():
    for direction in ((0, 1), (1, 1), (1, 0), (-1, 1)):
        tiles = set(fan_tiles((0, 0), direction))
        around = {
            (direction[0] + dx, direction[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
        }
        assert direction in tiles and len(around - tiles - {(0, 0)}) >= 2


def test_rage_makes_him_fast_and_smashes_braziers(kit, hall):
    world, boss = meet(kit, hall, (0, 5))
    calm = kit.rules.stats.speed(boss)
    boss.health.hp = boss.health.base_max_hp // 2
    act(kit, world, boss)
    assert boss.monster.brain.enraged and kit.rules.stats.speed(boss) > calm
    boss.position.move_to(31, 20)
    act(kit, world, boss)
    assert (30, 20) not in world.braziers and not world.zones
    assert SMASH_KEY in boss.status.buffs


def test_no_peeking_or_resting_in_the_fight(kit, hall):
    kit.step(hall, "wait")
    assert hall.can_rewind() and hall.peek_turns > 0
    meet(kit, hall)
    hall.world.player.health.hp = 20
    kit.step(hall, "wait")
    assert BossRules.fighting(hall.world)
    assert not hall.can_rewind() and not hall.rewind() and hall.peek_turns == 0
    assert kit.rules.rests.refusal(hall.world, 3) == "Can't rest in a boss fight"


def test_a_fight_allows_one_sand_and_never_goes_back_before_it(kit, hall):
    kit.step(hall, "wait")
    meet(kit, hall)
    hall.world.player.health.hp = 900
    for _ in range(2):
        kit.step(hall, "wait")
    assert hall.undoable_turns() == 1
    for _ in range(4):
        kit.step(hall, "wait")
    assert hall.rewind(5) and hall.undoable_turns() == 2
    assert hall.sand == 2 and hall.boss_sand_spent and not hall.can_rewind()
    again = kit.serializer.restore(kit.serializer.to_record(hall))
    assert again.undoable_turns() == 2 and again.boss_sand_spent and not again.can_rewind()
    kit.step(hall, "wait")
    assert not hall.can_rewind()


def test_a_merciful_hero_cannot_undo_a_death_by_a_boss(kit):
    timeline = kit.serializer.new_timeline(3, CharacterChoice("warrior", "human", True))
    kit.rules.floors.enter(timeline.world, 15)
    timeline.world.player.health.hp = 900
    meet(kit, timeline)
    for _ in range(3):
        kit.step(timeline, "wait")
    assert timeline.can_rewind()
    timeline.world.player.health.hp, timeline.world.player.alive = 0, False
    assert not timeline.can_rewind()


def test_leaving_heals_him_and_seals_the_past(kit, hall):
    world, boss = meet(kit, hall)
    boss.health.hp, boss.monster.brain.enraged = 10, True
    world.braziers.pop()
    world.player.position.move_to(*world.game_map.stairs_up)
    assert kit.step(hall, "stairs") is not None
    assert hall.world.floor == 14 and not hall.can_rewind()
    kit.rules.floors.enter(hall.world, 15)
    boss = hall.world.monsters()[0]
    assert boss.health.hp == boss.health.base_max_hp and not boss.monster.brain.enraged
    assert boss.position.point == hall.world.game_map.monster_spots[0]
    assert len(hall.world.braziers) == 6 and not BossRules.fighting(hall.world)


def test_killing_him_opens_the_way_down(kit, hall):
    _, boss = meet(kit, hall)
    boss.health.hp = 1
    boss.combat.base_defense = 0
    assert kit.step(hall, "move", 0, -1) is not None
    world = hall.world
    assert not world.won and not BossRules.fighting(world)
    world.player.position.move_to(*world.game_map.stairs_down)
    assert kit.step(hall, "stairs") is not None
    assert hall.world.content.place_name(hall.world.floor) == "Crypts 1"


def test_the_way_down_is_sealed_while_he_lives(kit, hall):
    world = hall.world
    world.player.position.move_to(*world.game_map.stairs_down)
    assert kit.step(hall, "stairs") is None


def test_the_fight_replays_exactly(kit):
    def fight():
        timeline = kit.timeline(8)
        kit.rules.floors.enter(timeline.world, 15)
        timeline.world.player.health.hp = 900
        meet(kit, timeline)
        kit.play(timeline, 60, seed=5)
        return WorldFingerprint.of(timeline.world)

    assert fight() == fight()


def test_thieves_do_not_flee_into_the_throne_hall(kit):
    from aog.systems.escape_system import EscapeSystem

    world = kit.world(2)
    kit.rules.floors.enter(world, 13)
    assert EscapeSystem.exit_of(world) is not None
    kit.rules.floors.enter(world, 14)
    assert EscapeSystem.exit_of(world) is None
