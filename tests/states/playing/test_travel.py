"""
Classes or Structs:
    None

Purpose:
    This module tests walking by map click and by the stairs key.
    Trips must reach the spot the player picked, even when the click is a little off.
    Every trip must stop as soon as a new enemy comes into view.

Description:
    A real GameSession is driven through PlayerController and AutoPilot without a window.
    The floor is opened up and fully explored, so the routes are predictable.
    Monsters are placed by the shared test kit, and unaware ones must stop a trip too.
"""

from __future__ import annotations

import random

import pytest

from aog.ai.auto_attack_strategy import AutoAttackStrategy
from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.core.event_bus import EventBus
from aog.effects.effects_layer import EffectsLayer
from aog.effects.impact_tracker import ImpactTracker
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.game_session import GameSession
from aog.states.playing.player_controller import PlayerController


@pytest.fixture
def controller(kit) -> PlayerController:
    timeline = kit.timeline(5)
    kit.open_field(timeline.world)
    timeline.world.floor_items.clear()
    rng = random.Random(0)
    session = GameSession(timeline, EventBus(), EffectsLayer(rng), ImpactTracker(rng))
    session.explored[:] = True
    autopilot = AutoPilot(session, AutoExploreStrategy())
    session.floor_listeners.append(autopilot.reset)
    return PlayerController(session, autopilot, AutoAttackStrategy())


def walk(controller: PlayerController, steps: int = 200) -> None:
    for _ in range(steps):
        if not controller.autopilot.path:
            return
        controller.autopilot.update(1.0)
    raise AssertionError("the walk never ended")


def test_a_click_walks_to_the_tile(controller):
    x, y = controller.world.player.position.point
    controller.travel_to((x + 12, y))
    walk(controller)
    assert controller.world.player.position.point == (x + 12, y)


def test_a_click_on_a_wall_uses_the_nearest_floor(controller):
    x, y = controller.world.player.position.point
    controller.world.game_map.walkable[x + 6 :, :] = False
    controller.travel_to((x + 7, y))
    walk(controller)
    assert controller.world.player.position.point == (x + 5, y)


def test_unexplored_ground_is_refused(controller):
    x, y = controller.world.player.position.point
    controller.session.explored[x + 9 :, :] = False
    controller.travel_to((x + 15, y))
    assert not controller.autopilot.path


def test_a_click_beside_an_item_goes_to_the_item(controller):
    x, y = controller.world.player.position.point
    controller.world.floor_items[(x + 6, y)] = "iron_dagger"
    assert controller.travel.route_near((x + 6, y + 1))[-1] == (x + 6, y)
    assert "agger" in controller.travel.name_near((x + 6, y + 1))


def test_a_new_unaware_enemy_stops_the_trip(controller, kit):
    x, y = controller.world.player.position.point
    rat = kit.place(controller.world, "rat", (x + 14, y + 3))
    rat.energy.energy = -(10**6)
    assert not controller.world.is_visible(x + 14, y + 3)
    controller.travel_to((x + 14, y))
    walk(controller)
    world = controller.world
    seen = {m.eid for m in world.monsters() if world.is_visible(*m.position.point)}
    assert rat.eid in seen
    assert world.player.position.x < x + 14


def test_the_stairs_key_walks_and_then_descends(controller):
    controller.session.explored[:] = False
    controller.session.sync()
    controller.world.visible[:] = False
    stairs = controller.world.game_map.stairs_down
    controller.session.explored[stairs] = False
    controller.use_stairs()
    assert not controller.autopilot.path
    controller.session.explored[:] = True
    controller.use_stairs()
    walk(controller)
    assert controller.world.player.position.point == stairs
    controller.use_stairs()
    assert controller.world.floor == 2
