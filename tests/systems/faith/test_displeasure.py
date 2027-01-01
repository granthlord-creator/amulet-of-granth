"""
Classes or Structs:
    None

Purpose:
    These tests check the scoldings and the wrath of every god.
    A punishment that does nothing would be a joke, and one that never ends would ruin a run.
    Both kinds are tried for all gods.

Description:
    Hated deeds are judged directly by the ledger.
    The effects are then read from the world or played out with real commands.
    The world is seeded, so random picks are always the same.
"""

from __future__ import annotations

import pytest

from aog.components.faith_component import FaithComponent
from aog.systems.faith.constants import PALADIN_FAVOUR
from tests.systems.faith.test_faith import at_altar, field, victim

GODS = ("gorrum", "hush", "veshka", "aldren", "ozmund", "hroth", "ulla", "tamsin")


def anger(kit, world) -> list:
    """Do what the hero's god hates, once."""
    events: list = []
    god = kit.content.gods[world.hero.faith.god]
    kit.rules.faith.ledger.judge(world, god.hate.deed, world.floor, events)
    return events


@pytest.mark.parametrize("god", GODS)
def test_every_hate_is_scolded_and_the_third_brings_the_wrath(kit, god):
    world = field(kit, god, 30, "ranger")
    world.hero.faith.toughest = (5, "orc")
    first = anger(kit, world)
    assert world.hero.faith.favour == 5
    assert [e.status for e in first if hasattr(e, "status")][-1] == f"scolded_{god}"
    anger(kit, world)
    assert world.hero.faith.favour == -20
    last = anger(kit, world)
    assert world.hero.faith.favour == 0
    assert f"wrath_{god}" in [getattr(e, "status", "") for e in last]


def test_favour_below_zero_gives_nothing(kit):
    world = field(kit, "hush", -10)
    assert kit.rules.modifiers.blessing(world.hero) is None
    assert not kit.rules.modifiers.divine(world.hero)


def test_gorrum_returns_what_he_took_on_the_next_floor(kit):
    world = field(kit, "gorrum", -10)
    before = sorted(world.hero.equipment.slots.values())
    anger(kit, world)
    taken = world.hero.faith.taken[0]
    assert taken and sorted([*world.hero.equipment.slots.values(), taken]) == before
    kit.rules.faith.arrive(world, first=True)
    assert taken in world.hero.inventory.cells and not world.hero.faith.taken[0]


def test_ozmund_swaps_two_buttons_and_later_forgets_one(kit):
    world = field(kit, "ozmund", 60, "warrior")
    before = kit.rules.abilities.for_player(world.hero)
    anger(kit, world)
    after = kit.rules.modifiers.ability_keys(world.hero)
    world.hero.status.buffs.clear()
    plain = kit.rules.modifiers.ability_keys(world.hero)
    assert sorted(after) == sorted(plain) and after != plain and before
    world.hero.faith.favour = -10
    anger(kit, world)
    gone = world.hero.faith.forgotten
    assert gone and gone not in kit.rules.modifiers.ability_keys(world.hero)
    kit.rules.faith.arrive(world, first=True)
    assert gone in kit.rules.modifiers.class_ability_keys(world.hero) + ("never_mind", "footnote")


def test_healing_is_halved_or_lost(kit):
    for buff, share in (("unhealed", 2), ("overfed", 0), ("", 1)):
        world = field(kit, "ulla", 40)
        world.hero.health.hp = 1
        if buff:
            world.hero.status.buffs[buff] = 20
        kit.perform(world, "use", kit.put(world, "potion_healing"))
        healed = world.hero.health.hp - 1
        full = kit.rules.stats.max_hp(world.hero) // 2
        assert abs(healed - (full // share if share else 0)) <= 2


def test_aldren_makes_it_dark(kit):
    world = field(kit, "aldren", 40)
    kit.rules.fov.update(world)
    lit = world.visible.sum()
    world.hero.status.buffs["dimmed"] = 5
    kit.rules.fov.update(world)
    dim = world.visible.sum()
    world.hero.faith.dark_floor = world.floor
    kit.rules.fov.update(world)
    assert lit > dim > world.visible.sum() > 9


def test_ulla_never_kills(kit):
    world = field(kit, "ulla", -10)
    world.hero.health.hp = 1
    anger(kit, world)
    assert world.hero.health.hp == 1


def test_guests_arrive_and_earn_nothing_when_they_were_dead(kit):
    world = field(kit, "tamsin", -10)
    world.hero.faith.toughest = (5, "ogre")
    anger(kit, world)
    (guest,) = world.monsters()
    assert guest.monster.kind == "ogre" and guest.monster.raised and guest.awareness.aware
    world = field(kit, "hroth", -10)
    world.floor = 6
    anger(kit, world)
    (guest,) = world.monsters()
    assert guest.monster.champion is not None


def test_a_bell_wakes_sleepers(kit):
    world = field(kit, "hush", 40)
    sleeper = victim(kit, world, 4, aware=False)
    sleeper.health.hp = 50
    sleeper.monster.pastime.kind = "sleeping"
    anger(kit, world)
    kit.perform(world, "move", 0, 1)
    assert sleeper.awareness.aware


def test_leaving_a_god_brings_the_wrath_and_keeps_its_work(kit):
    timeline = at_altar(kit, "hush")
    timeline.world.hero.faith = FaithComponent("gorrum", 60)
    kit.step(timeline, "pray", "hush")
    faith = timeline.world.hero.faith
    assert (faith.god, faith.favour) == ("hush", 10) and faith.taken[0]


def test_paladins_start_with_more_trust(kit):
    world = field(kit, "", 0, "paladin")
    world.hero.faith = None
    kit.rules.faith.join(world, kit.content.gods["aldren"], [])
    assert world.hero.faith.favour == PALADIN_FAVOUR
