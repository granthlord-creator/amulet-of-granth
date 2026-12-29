"""
Classes or Structs:
    None (tests for the bat, slime, bomber, shaman, chainman and spider).

Purpose:
    These tests check what makes each of the newer Dungeon monsters special.
    They also check that every one of them can be beaten by its intended answer.
    A mixed fight checks that rewinding restores all of their hidden state.

Description:
    Most tests place monsters on an open field and let MonsterBrain act for them.
    Bombs are resolved by ticking the zone system directly.
    The rewind test uses a real timeline and compares world fingerprints.
"""
from __future__ import annotations

import pytest

from aog.content.character_choice import CharacterChoice
from aog.events.bomb_exploded_event import BombExplodedEvent
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.systems.bombs.constants import BOMB_ZONE
from aog.systems.combat_system import CombatSystem
from aog.timeline.world_fingerprint import WorldFingerprint


@pytest.fixture
def field(kit):
    world = kit.open_field(kit.world(7))
    world.player.health.hp = world.player.health.base_max_hp = 900
    return world


def put(kit, world, kind, dx, dy=0):
    px, py = world.player.position.point
    monster = kit.place(world, kind, (px + dx, py + dy))
    monster.awareness.notice((px, py))
    return monster


def act(kit, world, monster):
    events = []
    rules = kit.rules
    rules.time._ai.act(world, monster, events)
    return events


def distance(world, monster):
    return monster.position.distance_to(world.player.position)


def test_a_bat_bites_flies_off_and_comes_back(kit, field):
    bat = put(kit, field, "cave_bat", 1)
    path = []
    for _ in range(6):
        act(kit, field, bat)
        path.append(distance(field, bat))
    assert path == [1, 2, 3, 2, 1, 1]


def test_a_cornered_bat_keeps_biting(kit, field):
    bat = put(kit, field, "cave_bat", 1)
    field.game_map.walkable[:] = False
    field.game_map.walkable[bat.position.point] = True
    for _ in range(4):
        act(kit, field, bat)
        assert distance(field, bat) == 1


def test_only_a_heavy_blow_splits_a_slime(kit, field):
    slime = put(kit, field, "slime", 4)
    full = slime.health.hp
    for _ in range(3):
        slime.health.hp -= full // 5
        act(kit, field, slime)
    assert slime.monster.kind == "slime" and len(field.monsters()) == 1
    slime = put(kit, field, "slime", 6)
    slime.health.hp = full // 2 + 1
    act(kit, field, slime)
    halves = [m for m in field.monsters() if m.monster.kind == "small_slime"]
    assert len(halves) == 2 and sum(m.health.hp for m in halves) == full // 2 + 1
    assert len({m.eid for m in field.entities}) == len(field.entities)
    halves[0].health.hp = 1
    act(kit, field, halves[0])
    assert len(field.monsters()) == 3


@pytest.mark.parametrize("fire", ["burn", "scorched"])
def test_a_burning_slime_stays_whole(kit, field, fire):
    slime = put(kit, field, "slime", 4)
    slime.health.hp //= 2
    if fire == "burn":
        kit.rules.afflictions.apply_dot(slime, "burn", 1, 3, [])
    else:
        slime.status.buffs["scorched"] = 3
    act(kit, field, slime)
    assert slime.monster.kind == "slime" and len(field.monsters()) == 1


def test_a_split_slime_is_worth_as_much_as_a_whole_one(kit):
    monsters = kit.content.monsters
    assert monsters["small_slime"].xp * 2 == monsters["slime"].xp


def test_walking_away_at_once_escapes_a_bomb(kit, field):
    bomber = put(kit, field, "goblin_bomber", 5)
    while not field.zones:
        kit.perform(field, "wait")
    bomber.alive = False
    assert [z.effect_key for z in field.zones] == [BOMB_ZONE] and len(field.zones[0].tiles) == 9
    events = kit.perform(field, "move", -1, 0)
    assert field.zones and not any(isinstance(e, BombExplodedEvent) for e in events)
    events = kit.perform(field, "move", -1, 0)
    assert any(isinstance(e, BombExplodedEvent) for e in events)
    assert field.player.health.hp == 900


def test_a_bomb_hurts_the_player_and_monsters_even_without_its_thrower(kit, field):
    bomber, friend = put(kit, field, "goblin_bomber", 5), put(kit, field, "goblin", 1)
    act(kit, field, bomber)
    bomber.alive = False
    before = friend.health.hp
    for _ in range(3):
        kit.rules.zones.tick(field, [])
    assert field.player.health.hp < 900 and friend.health.hp < before


def test_a_bomber_never_bombs_itself(kit, field):
    bomber = put(kit, field, "goblin_bomber", 1)
    bomber.monster.brain.retreats = 99
    act(kit, field, bomber)
    assert not field.zones


def test_a_shaman_heals_and_shields_only_goblins(kit, field):
    shaman = put(kit, field, "goblin_shaman", 4)
    orc, goblin = put(kit, field, "orc", 3, 1), put(kit, field, "goblin", 2)
    orc.health.hp = 1
    act(kit, field, shaman)
    assert orc.health.hp == 1 and "spirit_ward" in goblin.status.buffs
    assert kit.rules.combat.guard.soften(field, field.player, goblin, 10, []) == 6
    shaman.status.buffs.clear()
    goblin.health.hp = 2
    act(kit, field, shaman)
    healed = goblin.health.hp
    assert healed > 2
    act(kit, field, shaman)
    assert goblin.health.hp == healed, "it needs to rest between spells"


def test_a_lone_shaman_keeps_away_and_throws_bolts(kit, field):
    shaman = put(kit, field, "goblin_shaman", 4)
    for _ in range(12):
        act(kit, field, shaman)
        shaman.status.buffs.clear()
        assert distance(field, shaman) == 4
    assert {p.payload_key for p in field.projectiles} and len(field.projectiles) >= 3


@pytest.mark.parametrize("weapon, doubles", [("rusty_sword", 0), ("rusty_axe", 0),
                                             ("rusty_greatsword", 8), ("rusty_greataxe", 11)])
def test_only_a_heavy_weapon_gives_a_spider_time_for_a_second_bite(
    kit, field, monkeypatch, weapon, doubles
):
    bites = []
    monkeypatch.setattr(CombatSystem, "monster_attack", lambda *_, **__: bites.append(1))
    slots = field.player.equipment.slots
    slots.pop("hand2", None)
    slots["hand1"] = weapon
    spider = put(kit, field, "cave_spider", 1)
    spider.health.hp = spider.health.base_max_hp = 5000
    counts = []
    for _ in range(20):
        bites.clear()
        assert kit.perform(field, "move", 1, 0) is not None
        counts.append(len(bites))
    assert max(counts) <= 2
    assert counts.count(2) == pytest.approx(doubles, abs=1 if doubles else 0)


def drag(kit, world):
    for _ in range(3):
        kit.rules.projectiles.release(world)
        kit.rules.projectiles.advance(world, 100, [])


def test_a_chain_drags_the_player_next_to_the_orc(kit, field):
    orc = put(kit, field, "orc_chainman", 4)
    act(kit, field, orc)
    assert field.projectiles
    drag(kit, field)
    assert distance(field, orc) == 1 and field.player.health.hp < 900


def test_a_chain_needs_a_clear_line_and_time_between_throws(kit, field):
    orc = put(kit, field, "orc_chainman", 4)
    px, py = field.player.position.point
    walls = (px + 2, slice(py - 3, py + 4))
    field.game_map.walkable[walls] = field.game_map.transparent[walls] = False
    kit.rules.fov.update(field)
    act(kit, field, orc)
    assert not field.projectiles
    field.game_map.walkable[walls] = field.game_map.transparent[walls] = True
    kit.rules.fov.update(field)
    orc.position.move_to(px + 4, py)
    act(kit, field, orc)
    assert len(field.projectiles) == 1
    drag(kit, field)
    x, y = orc.position.point
    field.player.position.move_to(x - 3, y)
    act(kit, field, orc)
    assert not field.projectiles


@pytest.mark.parametrize("seed", range(3))
def test_a_mixed_fight_rewinds_exactly(kit, seed):
    timeline = ArenaTimelineFactory(kit.rules).create(seed, CharacterChoice("warrior"))
    timeline.world.player.health.hp = timeline.world.player.health.base_max_hp = 400
    px, py = timeline.world.player.position.point
    kinds = ("cave_bat", "slime", "goblin_bomber", "goblin_shaman", "orc_chainman", "goblin")
    for i, kind in enumerate(kinds):
        assert kit.step(timeline, "debug_spawn", kind, px + 3 + i % 2, py - 3 + i) is not None
    for turn in range(20):
        timeline.sand = 3
        for slime in (m for m in timeline.world.monsters() if m.monster.kind == "slime"):
            slime.health.hp -= 7 if turn == 3 else 0
        before = WorldFingerprint.of(timeline.world)
        kit.step(timeline, "wait")
        assert timeline.rewind()
        assert WorldFingerprint.of(timeline.world) == before
        kit.step(timeline, "wait")
