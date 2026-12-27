"""
Classes or Structs:
    None (pytest test functions for what a creature's body shows).

Purpose:
    This module makes sure that every status can be seen now that no word names it.
    A status without a look, a sign or particles would be invisible to the player.
    Drawing must also never change the run.

Description:
    Statuses are put on an orc by hand and drawn onto a plain surface.
    Pictures are compared with the picture of a healthy orc.
    The signs are checked against the names that Ailments can return.
"""

from __future__ import annotations

import pygame
import pytest

from aog.rendering.ailments import AilmentRenderer, Ailments, CoatRenderer, WoundRenderer
from aog.rendering.ailments.ailment_signs import AilmentSigns
from aog.rendering.ailments.ailments import FIRE, ICE, SIGNS, STONE
from aog.rendering.visual_tracker import VisualTracker

BODIES = ("frozen", "slowed")
AROUND = ("rooted", *SIGNS)


def victim(kit):
    world = kit.open_field(kit.world(1))
    x, y = world.player.position.point
    orc = kit.place(world, "orc", (x + 2, y))
    orc.awareness.aware = True
    return world, orc


def picture(world, clock=0.5):
    visuals = VisualTracker()
    visuals.sync(world, snap=True)
    px, py = world.player.position.point
    surface = pygame.Surface((320, 160))
    AilmentRenderer.draw(surface, world, visuals, (64 - px * 32, 64 - py * 32), clock)
    return pygame.image.tobytes(surface, "RGB")


@pytest.mark.parametrize("status", AROUND)
def test_every_lasting_effect_can_be_seen(kit, status):
    world, orc = victim(kit)
    healthy = picture(world)
    orc.status.buffs[status] = 3
    assert picture(world) != healthy, status


def test_a_stunned_enemy_sees_stars_until_it_acts(kit):
    world, orc = victim(kit)
    healthy = picture(world)
    orc.energy.energy = -50
    assert picture(world) != healthy
    orc.energy.energy = 0
    assert picture(world) == healthy


def test_the_strongest_look_covers_the_body(kit):
    _, orc = victim(kit)
    assert Ailments.coat(orc) == ""
    orc.status.dots["burn"] = [2, 3]
    assert Ailments.coat(orc) == FIRE
    orc.status.buffs["frozen"] = 2
    assert Ailments.coat(orc) == ICE and Ailments.is_still(orc)
    del orc.status.buffs["frozen"]
    orc.status.buffs["stone_proof"], orc.energy.energy = 5, -10
    assert Ailments.coat(orc) == STONE
    orc.energy.energy = 0
    assert Ailments.coat(orc) == FIRE


@pytest.mark.parametrize("coat", ("ice", "stone", "fire", "venom", "chill"))
def test_coats_stay_on_the_body_except_for_the_ice_block(coat):
    pygame.init()
    pygame.display.set_mode((8, 8))
    sprite = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.rect(sprite, (90, 140, 60, 255), (8, 8, 16, 20))
    white = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.rect(white, (255, 255, 255, 255), (8, 8, 16, 20))
    screen = pygame.Surface((32, 32))
    CoatRenderer().draw(screen, coat, sprite, white, (0, 0), 0.3)
    assert screen.get_at((16, 24))[:3] != (0, 0, 0)
    assert screen.get_at((1, 1))[:3] == (0, 0, 0)
    assert coat == ICE or screen.get_at((5, 16))[:3] == (0, 0, 0)


def test_every_sign_has_a_picture():
    assert set(SIGNS.values()) <= set(AilmentSigns.names)
    pictures = {pygame.image.tobytes(AilmentSigns.of(name), "RGBA") for name in AilmentSigns.names}
    assert len(pictures) == len(AilmentSigns.names)


def test_blood_runs_on_the_body_and_never_in_the_air():
    pygame.init()
    white = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.rect(white, (255, 255, 255, 255), (8, 8, 16, 20))
    for clock in (0.0, 0.4, 1.1):
        screen = pygame.Surface((32, 32))
        WoundRenderer.cuts(screen, white, (0, 0), clock)
        body = pygame.Rect(8, 8, 16, 20)
        red = [(x, y) for x in range(32) for y in range(32) if screen.get_at((x, y))[0] > 90]
        assert len(red) > 20
        assert all(body.collidepoint(point) for point in red)
