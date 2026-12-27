"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the drawings of the hero, the gear and the monsters.
    Every wearable item must change the hero, and every monster must have a picture.
    A new item without a drawing should fail here and not in front of a player.

Description:
    The painter runs with the real content, and pictures are compared as bytes.
    Rings and ammunition are left out, because they are too small to see.
    Poses must differ from standing and leave the weapon out.
"""

from __future__ import annotations

import pygame

from aog.rendering.hero_pose import HeroPose
from aog.rendering.sprites.art_sheet import ArtSheet
from aog.rendering.sprites.gear_layers import gear_layer
from aog.rendering.sprites.hero_painter import HeroPainter
from aog.rendering.sprites.prop_painter import PropPainter
from aog.world.prop_type import PropType

TUNIC = (120, 60, 60)
UNSEEN = ("ring", "ammo")


def pixels(surface: pygame.Surface) -> bytes:
    return pygame.image.tobytes(surface, "RGBA")


def test_every_worn_item_shows_on_the_hero(kit):
    painter = HeroPainter(kit.content)
    plain = pixels(painter.sprite({}, TUNIC))
    for key, item in kit.content.items.items():
        if item.consumable or item.kind in UNSEEN:
            continue
        assert gear_layer(item) in ArtSheet("gear").names, key
        assert pixels(painter.sprite({item.slots[0]: key}, TUNIC)) != plain, key


def test_every_monster_has_a_picture(kit):
    sheet = ArtSheet("monsters")
    for kind in kit.content.monsters:
        assert pygame.mask.from_surface(sheet.cell(kind)).count() > 25, kind


def test_every_body_and_prop_has_a_picture(kit):
    bodies, props = ArtSheet("monsters"), PropPainter()
    for kind in {m.remains for m in kit.content.monsters.values() if m.remains}:
        assert pygame.mask.from_surface(bodies.cell(f"body_{kind}")).count() > 25, kind
    for prop in PropType:
        if prop is not PropType.NONE:
            assert pygame.mask.from_surface(props.prop(prop)).count() > 25, prop


def test_poses_free_the_hands(kit):
    painter = HeroPainter(kit.content)
    gear = {"hand1": "steel_sword"}
    looks = {pose: pixels(painter.sprite(gear, TUNIC, pose=pose)) for pose in HeroPose}
    assert len(set(looks.values())) == len(HeroPose)
    assert looks[HeroPose.CAST] == pixels(painter.sprite({}, TUNIC, pose=HeroPose.CAST))
