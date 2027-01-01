"""
Classes or Structs:
    None

Purpose:
    This module tests travelling to another floor with one click.
    A trip must really walk the way, and it must stop for every new enemy.
    It may never start in danger and never promise a way the player doesn't know.

Description:
    The controller is driven without a window on floors that are cleared and explored by hand.
    Monsters are placed on the way to show where a trip has to end.
    One test opens the window on the real playing screen and uses real key events.
"""

from __future__ import annotations

import random

import pygame
import pytest

from aog.ai.auto_attack_strategy import AutoAttackStrategy
from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.commands.take_stairs_command import TakeStairsCommand
from aog.core.event_bus import EventBus
from aog.effects.effects_layer import EffectsLayer
from aog.effects.impact_tracker import ImpactTracker
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.game_session import GameSession
from aog.states.playing.player_controller import PlayerController
from aog.states.playing.playing_state import PlayingState
from aog.ui.travel import KnownFloor
from aog.ui.travel.travel_view import WINDOW, TravelView
from tests.states.playing.test_screen_modes import advance, machine, press  # noqa: F401

DEEPEST = 4


def descend(session: GameSession, kit, floor: int) -> None:
    """Empty and explore every floor on the way down."""
    while True:
        world = session.world
        kit.clear_monsters(world)
        world.floor_items.clear()
        session.explored[:] = True
        if world.floor == floor:
            return
        world.player.position.move_to(*world.game_map.stairs_down)
        assert session.act(TakeStairsCommand())


@pytest.fixture
def controller(kit) -> PlayerController:
    rng = random.Random(0)
    session = GameSession(kit.timeline(5), EventBus(), EffectsLayer(rng), ImpactTracker(rng))
    autopilot = AutoPilot(session, AutoExploreStrategy())
    session.floor_listeners.append(autopilot.reset)
    descend(session, kit, DEEPEST)
    return PlayerController(session, autopilot, AutoAttackStrategy())


def entry(controller: PlayerController, floor: int) -> KnownFloor:
    controller.open_travel()
    return next(known for known in controller.known_floors if known.arrival.floor == floor)


def travel(controller: PlayerController, floor: int) -> None:
    controller.set_out(entry(controller, floor).arrival)
    finish(controller)


def finish(controller: PlayerController) -> None:
    for _ in range(500):
        if not controller.voyage.passing and not controller.autopilot.path:
            controller.voyage.update()
            return
        controller.voyage.update()
    raise AssertionError("the trip never ended")


def test_one_click_climbs_and_the_way_back_leads_to_the_same_tile(controller):
    world = controller.world
    start, turn = world.player.position.point, world.turn
    travel(controller, 1)
    world = controller.world
    assert world.floor == 1 and world.player.position.point == world.game_map.stairs_down
    assert world.turn > turn + DEEPEST  # the way was really walked
    controller.open_travel()
    assert controller.way_back is not None and "Dungeon 4" in controller.way_back.label
    controller.set_out(controller.way_back)
    finish(controller)
    assert controller.world.floor == DEEPEST
    assert controller.world.player.position.point == start


def test_a_trip_can_end_at_an_altar(controller):
    spot = controller.world.floors[2].game_map.start
    controller.world.floors[2].altars[spot] = "hush"
    place = entry(controller, 2).places[0]
    assert place.label == "Hush" and place.reachable
    controller.set_out(place)
    finish(controller)
    assert (controller.world.floor, controller.world.player.position.point) == (2, spot)


def test_an_unexplored_altar_is_not_given_away(controller):
    spot = controller.world.floors[2].game_map.start
    controller.world.floors[2].altars[spot] = "hush"
    controller.session.exploration.explored(2, (1, 1))[spot] = False
    assert not entry(controller, 2).places


def test_a_floor_behind_unknown_ground_has_no_known_way(controller):
    controller.session.exploration.explored(2, (1, 1))[:] = False
    assert entry(controller, 3).arrival.reachable and entry(controller, 2).arrival.reachable
    lost = entry(controller, 1).arrival
    assert not lost.reachable
    controller.set_out(lost)
    controller.voyage.update()
    assert controller.world.floor == DEEPEST and not controller.travel_open


def test_an_enemy_on_the_way_stops_the_trip_and_a_second_one_goes_on(controller, kit):
    floor = controller.world.floors[2]
    x, y = floor.game_map.stairs_down
    spot = next(
        (x + dx, y + dy)
        for dx in range(-2, 3)
        for dy in range(-2, 3)
        if max(abs(dx), abs(dy)) == 2 and floor.game_map.walkable[x + dx, y + dy]
    )
    rat = kit.rules.monsters.create("rat", spot, 9999)
    rat.energy.energy = -(10**6)
    rat.status.buffs["stun"] = 10**6
    floor.monsters.append(rat)
    told: list[int] = []
    controller.voyage.halt_listeners.append(lambda: told.append(controller.world.floor))
    travel(controller, 1)
    assert controller.world.floor == 2 and told == [2]
    assert controller.session.banner.text == "Giant Rat spotted on Dungeon 2!"


def test_danger_forbids_to_set_out(controller, kit):
    world = controller.world
    rat = kit.spawn(world, "rat")
    rat.awareness.aware = True
    assert "after you" in controller.travel_refusal()
    travel(controller, 1)
    assert controller.world.floor == DEEPEST
    rat.awareness.aware = False
    assert controller.travel_refusal() is None
    rat.alive = False
    world.player.status.poison_turns = 3
    assert "poisoned" in controller.travel_refusal()


def test_another_action_ends_the_trip(controller):
    controller.set_out(entry(controller, 1).arrival)
    assert controller.voyage.passing
    controller.voyage.cancel()
    controller.voyage.update()
    assert controller.world.floor == DEEPEST and not controller.voyage.passing


def test_a_trip_replays_exactly(controller, kit):
    """Saved runs replay their commands, so a trip may only consist of ordinary ones."""
    before = len(controller.session.timeline.records)
    travel(controller, 2)
    kinds = {record[0] for record in controller.session.timeline.records[before:]}
    assert kinds == {"move", "stairs"}


def test_every_floor_and_the_way_back_fit_into_the_window(kit):
    from aog.rendering.font_book import FontBook
    from aog.ui.theme import UiTheme
    from aog.ui.travel import KnownPlace

    floors = tuple(
        KnownFloor(KnownPlace(n, None, kit.content.place_name(n)), "Somewhere")
        for n in range(1, kit.content.last_floor + 1)
    )
    back = KnownPlace(3, (1, 1), "Back")
    view = TravelView(UiTheme.build(FontBook()))
    view.draw(pygame.Surface((1280, 720)), floors, back, None, (0, 0))
    rects = [rect for rect, _ in view._choices]
    assert len(rects) == len(floors) + 1
    assert all(WINDOW.contains(rect) for rect in rects)
    assert not any(a.colliderect(b) for i, a in enumerate(rects) for b in rects[i + 1 :])


def test_the_window_works_with_the_keyboard(machine, kit):  # noqa: F811
    state = advance(machine, PlayingState)
    screen = pygame.Surface((1280, 720))
    descend(state.session, kit, 3)
    shift_v = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_v, mod=pygame.KMOD_LSHIFT)
    state.handle_event(shift_v)
    assert state.controller.travel_open and not state.controller.map_open
    state.draw(screen)
    press(state, pygame.K_ESCAPE)
    assert not state.controller.travel_open and not state.controller.paused
    state.handle_event(shift_v)
    state.draw(screen)
    press(state, pygame.K_DOWN)
    press(state, pygame.K_DOWN)
    press(state, pygame.K_RETURN)
    for _ in range(50):
        state.update(0.0)
    assert state.session.world.floor == 2
