"""
Classes or Structs:
    None

Purpose:
    This module tests the last gifts of all eight gods.
    Each of them comes at 80 Favour and works once per floor, or once in a run.
    A gift that came too often would make its god the only choice.

Description:
    Every test builds the trouble that its gift waits for.
    It then checks the help and that the same floor gives no second one.
    The helpers come from the tests of the gods themselves.
"""

from __future__ import annotations

from aog.content.constants import HAND_SLOTS
from aog.systems.faith.constants import LAST_FAVOUR
from tests.systems.faith.test_faith import field, slay, victim
from tests.systems.faith.test_second_gifts import near, sturdy, use


def chosen(kit, god: str, favour: int = LAST_FAVOUR, klass: str = "warrior"):
    world = field(kit, god, favour, klass)
    world.hero.faith.relic_offered = True
    return world


def test_every_god_has_exactly_one_last_gift(kit):
    for god in kit.content.gods.values():
        buttons = [power for power in god.powers if power.favour == LAST_FAVOUR]
        assert (god.last is not None) + len(buttons) == 1


def test_gorrum_finishes_one_piece_in_a_run(kit):
    world = chosen(kit, "gorrum")
    hand = HAND_SLOTS[0]
    world.hero.equipment.slots.update({hand: "iron_sword+2", "helmet": "iron_helm"})
    assert kit.perform(world, "finish", hand) is not None
    item = kit.content.item(world.hero.equipment.slots[hand])
    assert (item.tier, item.rank, item.base) == (3, "legendary", "sword")
    assert world.hero.equipment.slots[hand].endswith("+2")
    assert kit.perform(world, "finish", "helmet") is None


def test_gorrum_keeps_the_trait_of_an_awakened_piece(kit):
    world = chosen(kit, "gorrum")
    finishing = kit.rules.faith.finishing
    ranker, item = finishing._ranker, kit.content.item("iron_sword")
    key = ranker.of_rank(item, "awakened", world.rng)
    made = finishing.finish(key, world.rng)
    old, new = kit.content.item(key), kit.content.item(made)
    assert new.tier == 3 and new.trait == old.trait
    worn = kit.rules.modifiers.of(world.hero)
    assert not finishing.wanted(world.hero, worn, "void_sword")
    assert not finishing.wanted(world.hero, worn, "ring_of_vigor")


def test_unwitnessed(kit):
    world = chosen(kit, "hush")
    orc = victim(kit, world, 1)
    kit.perform(world, "wait")
    slay(kit, world, orc)
    for _ in range(4):
        kit.perform(world, "wait")
    assert "hidden" in world.hero.status.buffs
    other = sturdy(kit, world, 1, aware=False)
    assert kit.rules.stealth.notice_chance(world, other) == 0
    kit.perform(world, "move", 1, 0)
    assert "hidden" not in world.hero.status.buffs


def test_second_helping_comes_once(kit):
    world = chosen(kit, "veshka")
    world.hero.health.hp = 5
    kit.perform(world, "wait")
    assert "supper" in world.hero.status.buffs and "sloth" not in world.hero.status.buffs
    world.hero.status.buffs.clear()
    world.hero.health.hp = 5
    kit.perform(world, "wait")
    assert "supper" not in world.hero.status.buffs


def test_dawn_burns_the_undead_and_wakes_everybody(kit):
    world = chosen(kit, "aldren")
    orc, bones = sturdy(kit, world, 3, aware=False), sturdy(kit, world, -3, kind="skeleton")
    assert use(kit, world, "dawn") is not None
    assert orc.awareness.aware and bones.health.hp < 500 and orc.health.hp == 500
    assert use(kit, world, "dawn") is None


def test_the_first_spell_stops_all_waiting(kit):
    world = chosen(kit, "ozmund")
    sturdy(kit, world, 1)
    use(kit, world, "first_spell")
    power = kit.rules.abilities.get("never_mind")
    for waits in (False, False, False, True):
        kit.rules.abilities.spend(world, world.hero, power)
        assert (world.cooldowns["never_mind"] > 0) is waits
        kit.perform(world, "wait")


def test_standing_ovation(kit):
    world = chosen(kit, "hroth")
    for spot in ((1, 0), (-1, 0), (0, 1)):
        sturdy(kit, world, *spot)
    kit.perform(world, "wait")
    hero = world.hero
    assert "ovation" in hero.status.buffs
    assert sum(bool(cell) and cell.startswith("potion") for cell in hero.inventory.cells) >= 1
    kit.rules.afflictions.apply_condition(hero, "rooted", 3, [])
    kit.rules.afflictions.apply_condition(hero, "slowed", 3, [])
    assert not {"rooted", "sloth"} & set(hero.status.buffs)


def test_one_more_scar(kit):
    world = chosen(kit, "ulla")
    death = kit.rules.combat._death
    world.hero.health.hp = -4
    death.kill(world, world.hero, [])
    assert world.hero.alive and world.hero.health.hp == 1
    world.hero.health.hp = 0
    death.kill(world, world.hero, [])
    assert not world.hero.alive


def test_the_day_that_was(kit):
    world = chosen(kit, "tamsin")
    start, health = world.hero.position.point, world.hero.health.hp
    assert kit.perform(world, "ability", "day_that_was") is None
    kit.perform(world, "wait")
    for _ in range(4):
        kit.perform(world, "move", 1, 0)
    world.hero.health.hp = 3
    assert use(kit, world, "day_that_was") is not None
    assert world.hero.position.point == start and world.hero.health.hp >= health - 1
    assert near(world, 0) == start and use(kit, world, "day_that_was") is None
