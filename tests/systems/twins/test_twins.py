"""
Classes or Structs:
    None

Purpose:
    This module checks the pact of the Grave Twins.
    One fallen twin must return, and two fallen twins must stay down and pay out once each.
    Nothing may break, eat or raise the body of a twin that is only waiting.

Description:
    The tests link two twins and kill them through the real DeathSystem.
    Turns pass in the ZoneSystem, which counts down to the return.
    One test replays a fight, because rewinding must restore a waiting twin.
"""

from __future__ import annotations

import pytest

from aog.ecs.state_copier import StateCopier
from aog.factories.twin_linker import TwinLinker
from aog.systems.twins.twin_rules import TwinRules
from aog.timeline.world_fingerprint import WorldFingerprint


@pytest.fixture
def field(kit):
    world = kit.world(5)
    kit.rules.floors.enter(world, 16)
    kit.open_field(world)
    x, y = world.player.position.point
    pair = [kit.place(world, "grave_twin", (x + 3, y + dy)) for dy in (0, 2)]
    TwinLinker.link(pair)
    return world, pair


def kill(kit, world, twin):
    kit.rules.combat._death.kill(world, twin, [])


def pass_turns(kit, world, turns):
    for _ in range(turns):
        kit.rules.zones.tick(world, [])


def test_a_fallen_twin_returns_with_half_its_health(kit, field):
    world, (one, other) = field
    kills = world.kills
    kill(kit, world, one)
    assert not one.alive and TwinRules.is_down(one) and world.kills == kills
    assert not world.remains()
    pass_turns(kit, world, 3)
    assert not one.alive
    pass_turns(kit, world, 1)
    assert one.alive and one.health.hp == one.health.base_max_hp // 2
    assert one in world.monsters() and other.alive


def test_it_returns_every_time(kit, field):
    world, (one, _) = field
    for _ in range(3):
        kill(kit, world, one)
        pass_turns(kit, world, 4)
        assert one.alive


def test_both_down_stay_down_and_count_as_two(kit, field):
    world, (one, other) = field
    kills = world.kills
    kill(kit, world, one)
    pass_turns(kit, world, 2)
    kill(kit, world, other)
    pass_turns(kit, world, 6)
    assert not one.alive and not other.alive and world.kills == kills + 2
    assert not TwinRules.is_down(one) and not TwinRules.is_down(other)


def test_a_blocked_grave_pushes_the_twin_beside_it(kit, field):
    world, (one, _) = field
    spot = one.position.point
    kill(kit, world, one)
    kit.place(world, "orc", spot)
    pass_turns(kit, world, 4)
    assert one.alive and one.position.distance_to(world.player.position) <= 4
    assert one.position.point != spot


def test_nobody_waits_on_another_floor(kit, field):
    world, (one, _) = field
    kill(kit, world, one)
    kit.rules.floors.enter(world, 17)
    kit.rules.floors.enter(world, 16)
    back = world.actor(one.eid)
    assert back.alive and not TwinRules.is_down(back)


def test_a_waiting_twin_survives_a_rewind(kit):
    timeline = kit.timeline(5)
    kit.open_field(timeline.world)
    x, y = timeline.world.player.position.point
    pair = [kit.place(timeline.world, "grave_twin", (x + 6, y + dy)) for dy in (0, 1)]
    TwinLinker.link(pair)
    kill(kit, timeline.world, pair[0])
    before = StateCopier.copy(timeline.world)
    pass_turns(kit, timeline.world, 4)
    assert pair[0].alive
    twin = before.actor(pair[0].eid)
    assert TwinRules.is_down(twin)
    pass_turns(kit, before, 4)
    assert twin.alive and WorldFingerprint.of(before) == WorldFingerprint.of(timeline.world)
