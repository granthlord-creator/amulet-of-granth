"""
Classes or Structs:
    None

Purpose:
    These tests check what each god likes and hates.
    Every taste is tried in a small scene, because a god who reacts to the wrong thing feels
    broken.
    The scenes use the same helpers as the other tests of this package.

Description:
    Most tests put the hero into an open field and perform real commands.
    Kills are staged directly where the way of dying matters.
    Nothing is random except for the seeded world.
"""

from __future__ import annotations

import random

import pytest

from aog.content.constants import SLEEPING
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.element_burst_event import ElementBurstEvent
from aog.systems.faith.harm_reader import HarmReader
from aog.world.tile_type import TileType
from tests.systems.faith.test_faith import crowd, field, slay, victim


def change(world, before: int = 40) -> int:
    return world.hero.faith.favour - before


def on_stairs(world, tile=TileType.STAIRS_DOWN):
    world.game_map.tiles[world.player.position.point] = tile


def doomed(kit, world, source: str, kind: str = "orc"):
    """Somebody who dies of this kind of damage."""
    monster = victim(kit, world, 1, kind=kind)
    monster.health.hp = 0
    kit.rules.combat._death.kill(world, monster, [DamageTickedEvent(monster.eid, 3, source)])
    return monster


def test_gorrum_likes_each_better_material_once(kit):
    world = field(kit, "gorrum", 40)
    kit.rules.faith.ledger.god_of(world.hero.faith)
    world.hero.faith.best = {"armor": 0}
    armors = [i for i in kit.content.items.values() if i.kind == "armor" and not i.rank]
    better = sorted({i.tier: i for i in armors if i.min_floor}.values(), key=lambda i: i.tier)[-1]
    index = kit.put(world, better.key)
    assert kit.perform(world, "equip", index, "armor") is not None
    assert change(world) == 1
    kit.perform(world, "unequip", "armor")
    index = world.hero.inventory.cells.index(better.key)
    kit.perform(world, "equip", index, "armor")
    assert change(world) == 1


def ranked_gear(kit) -> str:
    factory, rng = kit.rules.loot.factory, random.Random(3)
    keys = (factory.champion_gear(9, rng) for _ in range(99))
    return next(k for k in keys if kit.content.item(k).kind in ("weapon", "armor", "helmet"))


def test_gorrum_takes_good_gear_and_nothing_else(kit):
    world = field(kit, "gorrum", 40)
    index = kit.put(world, "potion_healing")
    assert kit.perform(world, "offer", index) is None
    world.hero.inventory.cells[index] = ranked_gear(kit)
    assert kit.perform(world, "offer", index) is not None
    assert world.hero.inventory.cells[index] is None and change(world) == 1
    world.hero.faith.god = "ulla"
    world.hero.inventory.cells[index] = ranked_gear(kit)
    assert kit.perform(world, "offer", index) is None


def test_gorrum_dislikes_an_unused_enchanting_scroll(kit):
    for known, expected in ((True, -2), (False, 0)):
        world = field(kit, "gorrum", 40)
        kit.put(world, "scroll_enchant_armor")
        world.identification.known.discard("scroll_enchant_armor")
        if known:
            world.identification.learn("scroll_enchant_armor")
        on_stairs(world)
        kit.perform(world, "stairs")
        assert change(world) == expected


def test_veshka_looks_at_the_last_damage(kit):
    for source, expected in (("poison", 1), ("bleed", 1), ("burn", -25), ("storm", 0)):
        world = field(kit, "veshka", 40)
        doomed(kit, world, source)
        assert change(world) == expected


def test_a_burst_of_fire_counts_as_fire(kit):
    world = field(kit, "veshka", 40)
    orc = victim(kit, world, 1)
    events = [
        ElementBurstEvent(0, "fire", orc.position.point),
        AttackHitEvent(0, orc.eid, 5, False, 5),
    ]
    assert HarmReader.last(world, orc.eid, events) == "fire"
    assert HarmReader.last(world, orc.eid, events[1:]) == ""


def test_veshka_likes_healing_and_loves_full_health(kit):
    world = field(kit, "veshka", 40)
    world.hero.health.hp = 5
    kit.perform(world, "use", kit.put(world, "potion_healing"))
    assert change(world) == 1
    world.hero.health.hp = kit.rules.stats.max_hp(world.hero)
    on_stairs(world)
    kit.perform(world, "stairs")
    assert change(world) == 4


def test_veshka_dislikes_killing_the_frightened(kit):
    world = field(kit, "veshka", 40)
    orc = victim(kit, world, 1)
    orc.status.buffs["fear"] = 3
    slay(kit, world, orc)
    assert change(world) == -2


def test_aldren_likes_two_undead_per_floor(kit):
    world = field(kit, "aldren", 40)
    for _ in range(4):
        doomed(kit, world, "", "skeleton_archer")
    assert change(world) == 2


@pytest.mark.parametrize(("asleep", "expected"), [(True, -25), (False, -2)])
def test_aldren_tells_sleepers_from_the_unaware(kit, asleep, expected):
    world = field(kit, "aldren", 40)
    orc = victim(kit, world, 1, aware=False)
    if asleep:
        orc.monster.pastime.kind = SLEEPING
    kit.perform(world, "move", 1, 0)
    assert not orc.alive and change(world) == expected


def test_a_fair_fight_needs_two_who_saw_you_coming(kit):
    for first_blow, expected in ((False, 1), (True, 0)):
        world = field(kit, "aldren", 40)
        pair = crowd(kit, world, 2)
        for orc in pair:
            orc.awareness.ambushed = first_blow
            slay(kit, world, orc)
        for _ in range(5):
            kit.perform(world, "wait")
        assert change(world) == expected


def test_somebody_hit_before_they_looked_was_ambushed(kit):
    world = field(kit, "aldren", 40)
    orc = victim(kit, world, 1, aware=False)
    orc.health.hp = 500
    orc.health.base_max_hp = 501
    kit.perform(world, "move", 1, 0)
    assert orc.awareness.aware and orc.awareness.ambushed


def test_ozmund_likes_new_things_and_hates_repetition(kit):
    world = field(kit, "ozmund", 40, "monk")
    foe = victim(kit, world, 1)
    foe.health.hp = 9999
    key = kit.rules.abilities.for_player(world.hero)[1]
    world.hero.health.hp = 9999
    for number in range(1, 5):
        world.cooldowns[key] = 0
        world.hero.health.hp = 9999
        foe.position.move_to(world.player.position.x + 1, world.player.position.y)
        ability = kit.rules.abilities.get(key)
        tile = foe.position.point if ability.targeted else ()
        assert kit.perform(world, "ability", key, *tile) is not None
        assert change(world) == (1 if number < 4 else -24)


def test_ozmund_likes_variety_and_dislikes_unread_scrolls(kit):
    world = field(kit, "ozmund", 40)
    orc = victim(kit, world, 1)
    world.hero.faith.uses = {"a": 1, "b": 1, "c": 1}
    slay(kit, world, orc)
    for _ in range(5):
        kit.perform(world, "wait")
    assert change(world) == 1
    kit.put(world, "scroll_fog")
    world.identification.known.discard("scroll_fog")
    on_stairs(world)
    kit.perform(world, "stairs")
    assert change(world) == -1


def test_ulla_counts_heavy_blows_and_close_wins(kit):
    world = field(kit, "ulla", 40)
    orc = victim(kit, world, 1)
    orc.health.hp = 500
    most = kit.rules.stats.max_hp(world.hero)
    orc.combat.base_attack = most // 2
    world.hero.health.hp = most
    for _ in range(20):
        kit.perform(world, "wait")
        if world.hero.faith.last_blow:
            break
        world.hero.health.hp = most
    assert change(world) == 1 and world.hero.alive
    world.hero.health.hp = 3
    orc.combat.base_attack = 0
    world.hero.faith.low = True
    slay(kit, world, orc)
    for _ in range(5):
        kit.perform(world, "wait")
    assert change(world) == 2


def test_ulla_dislikes_potions_in_a_fight_and_hates_early_rest(kit):
    world = field(kit, "ulla", 40)
    world.hero.health.hp = 5
    orc = victim(kit, world, 4)
    world.identification.learn("potion_healing")
    kit.perform(world, "use", kit.put(world, "potion_healing"))
    assert change(world) == -2
    kit.clear_monsters(world)
    most = kit.rules.stats.max_hp(world.hero)
    world.hero.health.hp = most // 4
    assert kit.perform(world, "rest") is not None
    assert change(world) == -2
    world.hero.health.hp = most - 1
    assert kit.perform(world, "rest") is not None
    assert change(world) == -27 and orc is not None


def test_a_summoned_or_raised_enemy_pleases_nobody(kit):
    world = field(kit, "aldren", 40)
    orc = victim(kit, world, 1, kind="skeleton_archer")
    orc.monster.raised = True
    slay(kit, world, orc)
    assert change(world) == 0
