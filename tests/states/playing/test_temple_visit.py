"""
Classes or Structs:
    None

Purpose:
    This module tests a visit to the temple the way a player makes it.
    The prompt, the travel list and the Enter key all have to know about portals.
    A player who walks in must always find the way out again.

Description:
    A real playing state is moved to Dungeon 12 and gets a portal under the hero.
    Keys go through the whole state, and the atlas is read like the travel window does.
    Everything is also drawn once, so a missing picture would fail here.
"""

from __future__ import annotations

import pygame

from aog.commands.move_command import MoveCommand
from aog.content.places import TEMPLE
from aog.states.playing.floor_atlas import FloorAtlas
from aog.states.playing.playing_state import PlayingState
from aog.ui.portal_names import PortalNames
from tests.states.playing.test_screen_modes import advance, machine, press  # noqa: F401

HOME = 12


def at_the_portal(machine) -> PlayingState:  # noqa: F811
    state = advance(machine, PlayingState)
    world = state.session.world
    for monster in world.monsters():
        monster.alive = False
    world.floors[HOME] = world.floors.pop(world.floor)
    world.visited = {HOME}
    world.floor = HOME
    world.portals[world.player.position.point] = TEMPLE
    state.session.sync(snap=True)
    return state


def places(state: PlayingState) -> dict[str, bool]:
    floors = FloorAtlas(state.session).floors()
    return {place.label: place.reachable for floor in floors for place in floor.places}


def test_enter_leads_in_and_out_again(machine):  # noqa: F811
    state = at_the_portal(machine)
    world, home = state.session.world, state.session.world.player.position.point
    assert PortalNames.label(world, home) == "Portal to the Polytheistic Temple"
    press(state, pygame.K_RETURN)
    world = state.session.world
    assert world.in_temple and world.visible[world.game_map.walkable].all()
    assert PortalNames.label(world, world.player.position.point) == "Portal to Dungeon 12"
    state.draw(pygame.display.set_mode((1280, 720)))
    press(state, pygame.K_RETURN)
    world = state.session.world
    assert world.floor == HOME and world.player.position.point == home


def test_a_portal_gives_no_sands_and_can_be_rewound(machine):  # noqa: F811
    state = at_the_portal(machine)
    timeline = state.session.timeline
    timeline.owned_sand, dreams = 1, timeline.dreams
    press(state, pygame.K_RETURN)
    assert timeline.owned_sand == 1 and timeline.dreams == dreams
    assert state.session.rewind()
    assert state.session.world.floor == HOME


def test_travel_lists_the_portal_and_finds_the_way_home(machine):  # noqa: F811
    state = at_the_portal(machine)
    assert places(state) == {"Temple": True}
    press(state, pygame.K_RETURN)
    for _ in range(3):
        assert state.session.act(MoveCommand(0, -1))
    listed = {floor.arrival.floor: floor for floor in FloorAtlas(state.session).floors()}
    assert listed[HOME].arrival.reachable and len(listed[TEMPLE].places) == 8
    assert state.controller.travel.way_out() in state.session.world.portals
    press(state, pygame.K_RETURN)
    for _ in range(200):
        state.update(0.1)
    assert state.session.world.player.position.point in state.session.world.portals
