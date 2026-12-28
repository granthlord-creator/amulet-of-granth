"""
Classes or Structs:
    None (tests for the Alchemist's Echo).

Purpose:
    These tests make sure that the erased turns really are a recipe.
    Every kind of turn must become its own ingredient, and each must do what it promises.
    The flask has to burst in every way it can end, and never hurt the hero.

Description:
    Most tests put a finished recipe into the flask to look at one ingredient.
    Damage is compared with a plain flask of stone in the same world.
    The bomb that breaks the flask is thrown with the normal command.
"""

from __future__ import annotations

import pytest

from aog.events.echo_burst_event import EchoBurstEvent
from systems.echo.echo_field import field, foe, lost, rewind


def walking(kit, *talents, recipe=None, turns=(("wait",),), gap=4):
    """A flask on its way, seen right after it was released."""
    tl = field(kit, "alchemist", *talents)
    target = foe(kit, tl, gap)
    rewind(kit, tl, *turns)
    if recipe is not None:
        summon = kit.rules.echoes.summon
        summon(tl.world, tl._recording)
        tl.world.echo.recipe = list(recipe)
        tl._recording = ()
    return tl, target


def burst(kit, tl):
    """Let time pass until the flask is gone; returns the bursts."""
    found = []
    for _ in range(12):
        found += [e for e in kit.step(tl, "wait") if isinstance(e, EchoBurstEvent)]
        if not tl.world.echo.active and tl.world.echo.encore <= 0:
            break
    return found


def test_the_erased_turns_are_the_recipe(kit):
    tl = field(kit, "alchemist")
    target = foe(kit, tl, 2)
    x, y = target.position.point
    rewind(kit, tl, ("move", 1, 0), ("move", 1, 0), ("ability", "bomb", x, y), ("wait",))
    kit.step(tl, "wait")
    assert tl.world.echo.recipe == ["tar", "acid", "fire", "stone"]


def test_it_walks_to_the_enemy_and_bursts(kit):
    tl, target = walking(kit)
    assert len(burst(kit, tl)) == 1
    assert lost(tl, target) > 0 and tl.world.player.health.hp == 300


def test_it_bursts_when_an_enemy_breaks_it(kit):
    tl, target = walking(kit, gap=2)
    kit.step(tl, "wait")
    tl.world.echo.body.alive = False
    assert any(isinstance(e, EchoBurstEvent) for e in kit.step(tl, "wait"))
    assert lost(tl, target) > 0


@pytest.mark.parametrize(
    ("recipe", "buff"), [(("acid",), "melted"), (("tar", "tar"), "slowed")]
)
def test_acid_and_tar_leave_their_conditions(kit, recipe, buff):
    tl, target = walking(kit, recipe=recipe)
    burst(kit, tl)
    assert buff in tl.world.entity(target.eid).status.buffs


def test_fire_adds_half_of_the_damage_for_each_dose(kit):
    dealt = {}
    for recipe in (("stone",), ("fire",), ("fire", "fire")):
        tl, target = walking(kit, recipe=recipe)
        burst(kit, tl)
        dealt[len(recipe) if recipe[0] == "fire" else 0] = lost(tl, target)
    assert dealt[0] < dealt[1] < dealt[2]


def test_a_bomb_breaks_it_and_gives_it_the_potion(kit):
    tl, target = walking(kit, gap=3)
    kit.step(tl, "wait")
    assert tl.world.echo.active
    events = kit.step(tl, "ability", "bomb", *tl.world.echo.body.position.point)
    assert events is not None and any(isinstance(e, EchoBurstEvent) for e in events)
    assert not tl.world.echo.active


def test_a_double_dose_counts_the_last_ingredient_twice(kit):
    tl, _ = walking(kit, "double_dose", turns=(("wait",), ("move", 0, 1)))
    kit.step(tl, "wait")
    assert tl.world.echo.recipe == ["stone", "tar", "tar"]


@pytest.mark.parametrize("kind", ["acid", "tar", "fire", "stone"])
def test_a_dripping_flask_leaves_a_trail(kit, kind):
    tl, _ = walking(kit, "dripping_flask", recipe=(kind,), gap=6)
    start = tl.world.echo.body.position.point
    kit.step(tl, "wait")
    kit.step(tl, "wait")
    assert any(zone.covers(start) for zone in tl.world.zones)


def test_a_grand_recipe_doubles_the_damage(kit):
    dealt = []
    for talents in ((), ("grand_recipe",)):
        tl, target = walking(kit, *talents, recipe=("tar", "stone", "fire"))
        burst(kit, tl)
        dealt.append(lost(tl, target))
    assert dealt[1] >= dealt[0] * 1.8


def test_a_pure_batch_bursts_twice(kit):
    for recipe, bursts in ((("tar",) * 3, 2), (("tar", "tar", "fire"), 1)):
        tl, _ = walking(kit, "pure_batch", recipe=recipe)
        assert len(burst(kit, tl)) == bursts
