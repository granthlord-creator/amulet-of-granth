"""
Classes or Structs:
    None

Purpose:
    These tests keep the moving figures in order.
    Every monster must be drawn in every motion without leaving its drawing board.
    A figure at rest must look like the drawing it was made from.

Description:
    The plans of the real data file are used, so a wrong box is found here.
    Each motion is drawn at several moments and in both directions.
    Fixtures come from the shared conftest.
"""

from __future__ import annotations

import pygame
import pytest

from aog.rendering.constants import SKIN
from aog.rendering.puppets import Motion, Performance
from aog.rendering.puppets.bow_string import BowString
from aog.rendering.puppets.bodies.techniques import TECHNIQUES
from aog.rendering.puppets.constants import BOARD, GAIT_LIMIT, HAND, MAX_FRAMES
from aog.rendering.puppets.part_cutter import PartCutter
from aog.rendering.puppets.performance import WALK_GRACE
from aog.rendering.puppets.plan_book import PlanBook
from aog.rendering.puppets.puppet_pose import PuppetPose
from aog.rendering.sprites.hero_painter import HeroPainter
from aog.rendering.sprites.sprite_atlas import SpriteAtlas

KINDS = PlanBook.shared().kinds
STILL = ("bone_pile",)
MOMENTS = (0.0, 0.05, 0.1, 0.2, 0.4)


@pytest.fixture(scope="module")
def atlas(kit):
    return SpriteAtlas(kit.content)


def acting(motion, age=0.0, facing=1):
    return Performance(motion, age, facing)


def test_every_monster_has_a_plan_or_is_meant_to_lie_still(kit):
    missing = {kind for kind in kit.content.monsters if kind not in KINDS}
    assert {kind for kind in missing if not kind.startswith("body_")} <= set(STILL)


@pytest.mark.parametrize("kind", KINDS)
def test_a_monster_can_do_everything(atlas, kind):
    for motion in Motion:
        for age in MOMENTS:
            look = atlas.moving_monster(kind, acting(motion, age), age)
            assert 4 < look.image.get_width() < BOARD * 2
            assert 2 < look.image.get_height() < BOARD * 2


@pytest.mark.parametrize("kind", KINDS)
def test_a_resting_monster_keeps_its_colours(atlas, kind):
    """Only the dark outline may differ by a few pixels from the drawing."""
    atlas.moving_monster(kind, acting(Motion.STAND), 0.0)
    rest = atlas._puppets._monsters[kind].draw(PuppetPose(), 1)
    drawn = atlas.monster(kind)[0]
    left, top = rest.left + (drawn.get_width() - 32) // 2, rest.top + drawn.get_height() - 32
    for x in range(0, drawn.get_width(), 2):
        for y in range(0, drawn.get_height(), 2):
            color = drawn.get_at((x, y))
            if color.a and sum(color[:3]) >= 45:
                assert rest.image.get_at((x - left, y - top)) == color


@pytest.mark.parametrize("motion", [*TECHNIQUES, Motion.STRIKE, Motion.FALL])
def test_the_hero_has_every_move(atlas, motion):
    gear = {"hand1": "rusty_sword", "hand2": "rusty_buckler"}
    pictures = {
        atlas.moving_hero(gear, (120, 90, 60), SKIN, acting(motion, age), 0.0) for age in MOMENTS
    }
    assert len(pictures) > 1


def test_a_figure_that_looks_left_is_mirrored_around_its_tile(atlas):
    right = atlas.moving_monster("wolf", acting(Motion.STAND), 0.0)
    left = atlas.moving_monster("wolf", acting(Motion.STAND, facing=-1), 0.0)
    assert left.left == 32 - right.left - right.image.get_width() and left.top == right.top
    flipped = pygame.transform.flip(right.image, True, False)
    assert pygame.image.tobytes(flipped, "RGBA") == pygame.image.tobytes(left.image, "RGBA")


def test_equal_moments_share_one_picture_and_old_ones_are_forgotten(atlas):
    one = atlas.moving_monster("orc", acting(Motion.STRIKE, 0.101), 1.0)
    assert one is atlas.moving_monster("orc", acting(Motion.STRIKE, 0.102), 7.0)
    assert len(atlas._puppets._frames) <= MAX_FRAMES


def test_a_blow_does_not_hide_an_attack_that_has_just_begun():
    act = Performance()
    act.start(Motion.STRIKE, 1)
    act.advance(0.05)
    act.start(Motion.HURT, -1)
    assert act.motion is Motion.STRIKE and act.facing == 1
    act.advance(1.0)
    act.start(Motion.HURT, -1)
    assert act.motion is Motion.HURT


def test_an_ability_keeps_its_move_and_death_is_the_last_one():
    act = Performance()
    act.start(Motion.SPIN)
    act.start(Motion.STRIKE)
    assert act.motion is Motion.SPIN
    act.start(Motion.FALL)
    act.start(Motion.STRIKE)
    assert act.motion is Motion.FALL
    act.rise()
    assert act.motion is Motion.STAND


def test_walking_turns_the_figure_and_ends_soon_after_the_last_step():
    act = Performance()
    act.travel(-0.2, 0)
    assert act.walking and act.facing == -1
    act.advance(WALK_GRACE)
    assert not act.walking


@pytest.mark.parametrize("facing", [1, -1])
def test_a_drawn_bow_shows_its_arrow_and_the_shot_pops(atlas, facing):
    gear = {"hand1": "cracked_shortbow"}

    def look(motion, age):
        return atlas.moving_hero(gear, (90, 90, 90), SKIN, acting(motion, age, facing), 0.0)

    early, full, shot = look(Motion.BOW, 0.01), look(Motion.BOW, 0.15), look(Motion.BOW, 0.2)
    assert len({id(early), id(full), id(shot)}) == 3
    assert look(Motion.AIM, 9.0) is look(Motion.AIM, 0.5)
    assert shot.image.get_width() > look(Motion.STAND, 0.0).image.get_width()


def test_only_bows_have_a_string(kit):
    painter = HeroPainter(kit.content)
    for key, item in kit.content.items.items():
        if item.kind != "weapon":
            continue
        layer = painter.layers({"hand1": key}, (90, 90, 90)).main_hand
        part = PartCutter.place(HAND, layer, (8, 15), (13, 12))
        assert (BowString.of(part) is not None) == (item.launcher == "bow"), key


def test_an_arrow_keeps_the_bow_drawn_until_it_flies():
    act = Performance()
    act.aim(True)
    act.advance(2.0)
    act.aim(True)
    assert act.motion is Motion.AIM and act.age == 2.0
    act.aim(False)
    assert act.motion is Motion.LOOSE


def test_feet_keep_their_pace_however_fast_the_figure_goes():
    slow, fast = Performance(), Performance()
    for act, tiles in ((slow, 0.1), (fast, 3.0)):
        act.travel(tiles, 0)
        act.advance(0.1)
    assert slow.stride == pytest.approx(0.1) and fast.stride == pytest.approx(0.1 * GAIT_LIMIT)


def test_every_race_and_class_can_be_dressed(kit, atlas):
    for key in kit.content.classes:
        timeline = kit.timeline(1, key)
        slots = dict(timeline.world.player.equipment.slots)
        assert atlas.moving_hero(slots, (90, 90, 90), SKIN, Performance(), 0.0).image
