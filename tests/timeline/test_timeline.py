"""
Classes or Structs:
    None

Purpose:
    This module tests the guarantees that time rewind and peek depend on.
    Rewinding must restore the exact earlier world and cost Sand.
    Peeking must show exactly the future that waiting then produces.

Description:
    Tests drive a Timeline with random replayable commands from the GameKit fixture.
    Worlds are compared with WorldFingerprint so every simulated detail is checked.
    Sand rules are checked for both classes, for gear and for new floors.
"""

from __future__ import annotations

from aog.timeline.world_fingerprint import WorldFingerprint


def test_rewind_restores_exact_state_and_costs_sand(kit):
    tl = kit.timeline(9)
    kit.play(tl, 30)
    before = WorldFingerprint.of(tl.world)
    sand = tl.sand
    kit.step(tl, "wait")
    assert tl.rewind(1)
    assert WorldFingerprint.of(tl.world) == before
    assert tl.sand == sand - 1


def test_rewind_needs_sand(kit):
    tl = kit.timeline(9)
    kit.play(tl, 5)
    tl.sand = 0
    assert not tl.rewind(1)


def test_peek_matches_the_real_future(kit):
    tl = kit.timeline(21)
    kit.play(tl, 20)
    preview = tl.peek(3)
    for frame in preview.frames:
        kit.step(tl, "wait")
        assert frame.player_hp == tl.world.player.health.hp
        assert frame.position_map() == {m.eid: m.position.point for m in tl.world.monsters()}


def test_sand_starts_at_three(kit):
    for class_key in kit.content.classes:
        tl = kit.timeline(1, class_key)
        assert tl.sand == tl.max_sand == 3


def test_peek_does_not_depend_on_sands(kit):
    tl = kit.timeline(3)
    assert len(tl.peek().frames) == 3
    tl.sand = 0
    assert len(tl.peek().frames) == 3


def test_one_sand_takes_back_up_to_three_turns(kit):
    tl = kit.timeline(9)
    for _ in range(6):
        kit.step(tl, "wait")
    for left in (2, 1, 0):
        assert tl.rewind() and (tl.sand, tl.grains) == (2, left)
    assert tl.echo_turns == 3 and tl.world.turn == 3
    assert tl.rewind() and (tl.sand, tl.grains) == (1, 2)


def test_acting_ends_the_rewind_and_loses_the_rest_of_the_sand(kit):
    tl = kit.timeline(9)
    for _ in range(4):
        kit.step(tl, "wait")
    tl.rewind()
    tl.sand = 0
    assert tl.can_rewind()
    kit.step(tl, "wait")
    assert tl.grains == 0 and not tl.can_rewind()


def test_an_open_rewind_survives_saving(kit):
    tl = kit.timeline(9)
    for _ in range(4):
        kit.step(tl, "wait")
    tl.rewind()
    again = kit.serializer.restore(kit.serializer.to_record(tl))
    assert (again.sand, again.grains, again.echo_turns) == (2, 2, 1)


def test_sand_items_raise_max_sand(kit):
    tl = kit.timeline(3)
    slots = tl.world.player.equipment.slots
    slots["ring1"] = "ring_borrowed_time"
    assert tl.max_sand == 4


def test_rewind_steps_back_a_whole_turn(kit):
    tl = kit.timeline(2)
    kit.step(tl, "wait")
    kit.give(tl, "copper_ring")
    kit.step(tl, "inv_move", 0, 5)
    tl.rewind(1)
    assert tl.world.player.inventory.cells[5] is None
    assert tl.world.turn == 1


def test_a_new_floor_gives_two_sands_only_once(kit):
    tl = kit.timeline(8)
    first = tl.world.game_map
    tl.world.player.position.move_to(*first.stairs_down)
    tl.sand = 0
    events = kit.step(tl, "descend")
    assert events and tl.world.floor == 2 and tl.world.game_map is not first
    assert tl.sand == 2
    tl.rewind(1)
    assert tl.world.floor == 1 and tl.sand == 1
    kit.step(tl, "descend")
    assert tl.world.floor == 2 and tl.sand == 1
    # Loading starts at a checkpoint, so the save itself has to know the floors.
    again = kit.serializer.restore(kit.serializer.to_record(tl))
    assert again.paid_floors == {1, 2}


def test_a_new_floor_never_gives_more_than_the_maximum(kit):
    tl = kit.timeline(8)
    tl.world.player.position.move_to(*tl.world.game_map.stairs_down)
    tl.sand = 2
    kit.step(tl, "descend")
    assert tl.world.floor == 2 and tl.sand == tl.max_sand == 3
