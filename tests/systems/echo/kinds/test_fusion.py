"""
Classes or Structs:
    None (tests for the Elementalist's Echo).

Purpose:
    These tests make sure that the fusion spell comes out, whatever happens to the Echo.
    Every pair of elements has its own spell, which nobody needs to have learned.
    Shields must protect the hero instead of the fading ghost.

Description:
    The hero knows two elements, and the Echo waits in the erased turns.
    The spell is recognised by the event that every cast publishes.
    Each pair is cast once to see that none of them fails.
"""

from __future__ import annotations

import pytest

from aog.events.projectile_launched_event import ProjectileLaunchedEvent
from aog.events.spell_released_event import SpellReleasedEvent
from aog.systems.echo.constants import FUSIONS
from aog.systems.elements.constants import TALENT_PREFIX
from aog.systems.elements.element_choice import ElementChoice
from systems.echo.echo_field import field, foe, lost, rewind

PAIRS = sorted(tuple(sorted(pair)) for pair in FUSIONS)


def ready(kit, *talents, pair=("fire", "lightning"), turns=2, gap=3):
    tl = field(kit, "elementalist")
    picked = [TALENT_PREFIX + element for element in pair]
    tl.world.player.progression.talents[:] = [*picked, *talents]
    assert ElementChoice.known(tl.world.player) == pair
    target = foe(kit, tl, gap)
    rewind(kit, tl, *((("wait",),) * turns))
    return tl, target


def cast(kit, tl):
    """The spells of one turn."""
    events = kit.step(tl, "wait")
    kinds = SpellReleasedEvent, ProjectileLaunchedEvent
    return {e.spell for e in events if isinstance(e, kinds) and e.spell}


@pytest.mark.parametrize("pair", PAIRS)
def test_every_pair_casts_its_fusion_on_the_last_turn(kit, pair):
    tl, _ = ready(kit, pair=pair)
    assert cast(kit, tl) == set()
    assert cast(kit, tl) == {FUSIONS[frozenset(pair)]}


def test_a_shield_goes_to_the_hero(kit):
    tl, _ = ready(kit, pair=("fire", "earth"))
    before = tl.world.player.status.ward, dict(tl.world.player.status.buffs)
    for _ in range(2):
        cast(kit, tl)
    after = tl.world.player.status
    assert (after.ward, dict(after.buffs)) != before


def test_a_dying_echo_casts_on_the_spot(kit):
    tl, target = ready(kit, turns=3)
    cast(kit, tl)
    tl.world.echo.body.alive = False
    assert cast(kit, tl) == {"plasma_storm"}
    assert cast(kit, tl) == set() and lost(tl, target) > 0


def test_quick_fusion_comes_first_and_only_once(kit):
    tl, _ = ready(kit, "quick_fusion")
    assert cast(kit, tl) == {"plasma_storm"} and cast(kit, tl) == set()


def test_twice_fused_casts_again_a_turn_later(kit):
    tl, _ = ready(kit, "twice_fused", turns=1)
    assert [cast(kit, tl) for _ in range(3)].count({"plasma_storm"}) == 2


def test_a_primer_leaves_marks(kit):
    tl, target = ready(kit, "primer", pair=("fire", "wind"), turns=1)
    cast(kit, tl)
    assert tl.world.entity(target.eid).status.buffs.keys() & {"mark_fire"}


def test_true_fusion_is_stronger(kit):
    dealt = []
    for talents in ((), ("true_fusion",)):
        tl, target = ready(kit, *talents, turns=1)
        cast(kit, tl)
        dealt.append(lost(tl, target))
    assert dealt[1] > dealt[0] > 0
