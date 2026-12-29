"""
Classes or Structs:
    None

Purpose:
    This module tests that a death can be explained.
    Every wound must name its source, its type, its size and the health that was left.
    Poison has to remember who caused it, and an escape from death must not count as one.

Description:
    Tests hurt the hero through the real systems and read the WoundBook and DeathReport.
    Rewinding and saving are covered too, because the book is part of the world.
    A last test plays whole fights and checks that no health disappears without a wound.
"""

from __future__ import annotations

import pytest

from aog.ecs.wound import Wound
from aog.ecs.wound_book import MAX_WOUNDS, WoundBook
from aog.persistence.save_record import SaveRecord
from aog.systems.facts.death_report import ROWS, DeathReport
from aog.systems.wound_rules import YOURSELF, WoundRules


def wound(before, amount, turn=1, source="Orc", **more):
    return Wound(turn, source, "Attack", "physical", amount, before, **more)


def report(kit, world):
    return DeathReport.of(world, kit.content, 2)


@pytest.fixture
def arena(kit):
    timeline = kit.timeline(5, "warrior", "orc")
    kit.clear_monsters(timeline.world)
    timeline.world.player.progression.race_key = "human"  # an orc would refuse to die
    return timeline.world


def test_a_blow_is_told_with_everything_that_matters(kit, arena):
    hero, orc = arena.hero, kit.spawn(arena, "orc", 1)
    orc.combat.base_attack = 500
    while hero.alive:
        kit.rules.combat.monster_attack(arena, orc, hero, [])
    last = arena.wounds.recent(ROWS)[0]
    assert (last.source, last.sprite, last.kind, last.left) == ("Orc", "orc", "physical", 0)
    told = report(kit, arena)
    assert told.killer == "Slain by an Orc" and told.sprite == "orc"
    assert f"did {last.amount} physical damage. You had {last.before} health." in told.blow
    assert told.facts[0] == "Level 1 Human Warrior"
    assert told.facts[1].startswith("Dungeon 1, turn ") and told.facts[1].endswith("2 Time Sands left")


def test_poison_names_whoever_caused_it(kit, arena):
    hero, snake = arena.hero, kit.spawn(arena, "deathadder", 1)
    hero.health.hp, hero.status.poison, hero.status.poison_turns = 5, 3, 9
    WoundRules.infect(arena, hero, "poison", snake)
    kit.rules.status.tick(arena, [])
    kit.rules.status.tick(arena, [])
    assert not hero.alive
    (row,) = report(kit, arena).rows
    assert (row.count, row.amount, row.before, row.left) == (2, 6, 5, 0)
    assert report(kit, arena).killer == "Killed by poison from a Deathadder"


def test_spells_bombs_and_bosses_have_names(kit, arena):
    hero, boss = arena.hero, kit.spawn(arena, "grumhold", 2)
    hero.health.hp = 400
    harm = kit.rules.afflictions.harm
    harm(arena, boss, hero, 3, [], "Slam")
    harm(arena, hero, hero, 4, [], "Bomb")
    slam, bomb = arena.wounds.wounds
    assert (slam.source, slam.cause) == ("Old Grumhold", "Slam") and bomb.source == YOURSELF
    hero.health.hp = 2
    harm(arena, boss, hero, 9, [], "Slam")
    assert report(kit, arena).killer == "Slain by Old Grumhold"


def test_refusing_to_die_is_not_the_end(kit):
    world = kit.timeline(5, "warrior", "orc").world
    hero, orc = world.hero, kit.spawn(world, "orc", 1)
    hero.health.hp = 4
    kit.rules.afflictions.harm(world, orc, hero, 50, [])
    assert hero.alive and world.wounds.fatal is None
    assert world.wounds.wounds[-1].left == hero.health.hp == 1


def test_the_first_deadly_wound_is_the_killer():
    book = WoundBook()
    for item in (wound(20, 5), wound(15, 15, source="Troll"), wound(0, 3, source="Rat")):
        book.add(item)
    assert book.fatal == 1
    assert [w.source for w in book.recent(9)] == ["Troll", "Orc"]


def test_only_equal_ticks_in_a_row_are_added_up():
    book = WoundBook()
    book.add(wound(20, 2, tick=True))
    book.add(wound(18, 2, turn=2, tick=True))
    book.add(wound(18, 2, turn=3, tick=True))  # healed in between
    book.add(wound(16, 2, turn=4))
    assert [(w.turn, w.amount, w.count, w.left) for w in book.recent(9)] == [
        (4, 2, 1, 14),
        (3, 2, 1, 16),
        (2, 4, 2, 16),
    ]
    for _ in range(50):
        book.add(wound(900, 1))
    assert len(book.wounds) == MAX_WOUNDS and len(book.recent(ROWS)) == ROWS


def test_a_death_without_a_wound_still_has_a_story(kit, arena):
    arena.hero.alive = False
    assert report(kit, arena).rows == () and report(kit, arena).killer


def test_no_monster_takes_health_without_a_wound(kit):
    """Every monster of the game fights a hero who never falls."""
    timeline, hurt_by = kit.timeline(8), set()
    for kind in kit.content.monsters:
        kit.clear_monsters(timeline.world)
        monster = kit.spawn(timeline.world, kind, 2)
        monster.awareness.notice(timeline.world.hero.position.point)
        for _ in range(25):
            world = timeline.world
            world.hero.health.hp = full = 900
            newest = world.wounds.wounds[-1:]
            kit.step(timeline, "wait")
            taken = [w for w in world.wounds.wounds if w not in newest and w.turn >= world.turn - 1]
            if world.hero.health.hp < full:
                assert taken and all(w.source for w in taken), kind
                assert taken[-1].left <= world.hero.health.hp + 5, kind
                hurt_by.add(kind)
    assert len(hurt_by) > 25


def test_rewinding_takes_wounds_back(kit):
    timeline = kit.timeline(8)
    kit.clear_monsters(timeline.world)
    kit.spawn(timeline.world, "orc", 1).awareness.notice(timeline.world.hero.position.point)
    while not timeline.world.wounds.wounds:
        kit.step(timeline, "wait")
    timeline.undo_turns(timeline.undoable_turns())
    assert timeline.world.wounds.wounds == []


def test_a_save_keeps_the_wounds(kit):
    timeline = kit.timeline(8)
    kit.clear_monsters(timeline.world)
    hero = timeline.world.hero
    kit.rules.afflictions.harm(timeline.world, hero, hero, 3, [], "Bomb")
    kit.step(timeline, "wait")
    record = SaveRecord.from_json(kit.serializer.to_record(timeline).to_json())
    again = kit.serializer.restore(record)
    assert again.world.wounds.wounds == timeline.world.wounds.wounds != []
