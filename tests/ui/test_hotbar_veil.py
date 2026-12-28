"""
Classes or Structs:
    None

Purpose:
    This module tests that the hotbar never hides an enemy.
    Buttons in front of a monster fade, and all others stay solid.
    The camera must also keep the front row clear of everything the hero can see.

Description:
    HotbarVeil is asked with plain rectangles, and its picture is checked by colour.
    MonsterPlaces is asked about a monster in the open and one behind a wall.
    The camera test compares the farthest tile in sight with the layout.
"""

from __future__ import annotations

import pygame

from aog.rendering.camera import Camera
from aog.rendering.constants import TILE
from aog.rendering.monster_places import MonsterPlaces
from aog.rendering.visual_tracker import VisualTracker
from aog.systems.constants import SIGHT_RADIUS
from aog.ui.hotbar_layout import HotbarLayout
from aog.ui.hotbar_powers import HotbarPowers
from aog.ui.hotbar_veil import HotbarVeil


def test_only_a_button_in_the_way_fades():
    first, second = HotbarLayout.slots(HotbarPowers(("a", "b")))[:2]
    body = [pygame.Rect(first.rect.center, (4, 4))]
    assert HotbarVeil.covers(first, body, (0, 0))
    assert not HotbarVeil.covers(second, body, (0, 0))
    assert not HotbarVeil.covers(first, body, first.rect.center)


def test_the_picture_shows_through():
    screen, rect = pygame.Surface((80, 80)), pygame.Rect(10, 10, 40, 40)
    screen.fill((200, 0, 0))
    under = HotbarVeil.lift(screen, rect)
    screen.fill((0, 0, 200), rect)
    HotbarVeil.lower(screen, rect, under)
    red, _, blue, _ = screen.get_at(rect.center)
    assert red > 60 and blue > 60


def test_hidden_monsters_are_never_betrayed(kit):
    world = kit.timeline(3).world
    kit.open_field(world)
    rat, visuals = kit.spawn(world, "rat", 2), VisualTracker()
    visuals.sync(world)
    place = MonsterPlaces.on_screen(world, visuals, (0, 0))[0]
    assert place.bottomleft == (rat.position.x * TILE, (rat.position.y + 1) * TILE)
    world.visible[rat.position.point] = False
    assert not MonsterPlaces.on_screen(world, visuals, (0, 0))


def test_the_front_row_stays_below_everything_in_sight():
    camera = Camera()
    camera.snap_to_tile(20, 20)
    top = camera.offset()[1]
    row = HotbarLayout.slots(HotbarPowers(("a",)))[0].rect
    assert (20 + SIGHT_RADIUS + 1) * TILE + top <= row.top
    assert (20 - SIGHT_RADIUS) * TILE + top >= 0
    assert camera.screen_to_tile(640, (20 * TILE) + top + 1) == (20, 20)
