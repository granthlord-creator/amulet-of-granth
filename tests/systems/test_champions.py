"""
Classes or Structs:
    None

Purpose:
    This module tests every power and modifier that a Champion can have.
    The player is told exactly what each of them does, so each promise gets a check.
    Rewinding and saving are covered too, because Champions remember a lot.

Description:
    Scenes are open fields with one crowned monster placed by hand.
    Hits go through the real combat, spell and time systems.
    The Sand tests use a Timeline, since that is where Sands are spent.
"""

from __future__ import annotations

import pytest

from aog.content.character_choice import CharacterChoice
from aog.core.item_key import ItemKey
from aog.factories.champion_promoter import ChampionPromoter
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.systems.champions.constants import BURST_ZONE, ECHO_ZONE
from aog.timeline.world_fingerprint import WorldFingerprint


@pytest.fixture
def field(kit):
    world = kit.open_field(kit.world(7))
    world.player.health.hp = world.player.health.base_max_hp = 900
    return world


def crown(kit, world, kind, power, *modifiers, at=(1, 0), floor=8):
    px, py = world.player.position.point
    monster = kit.place(world, kind, (px + at[0], py + at[1]))
    ChampionPromoter(kit.content).crown(monster, floor, power, modifiers)
    monster.awareness.notice((px, py))
    return monster


def beat(kit, world, monster, tries=80):
    """Let the monster swing until it hurts the hero; returns the damage and the events."""
    for _ in range(tries):
        before, events = world.player.health.hp, []
        kit.rules.combat.monster_attack(world, monster, world.player, events)
        if world.player.health.hp < before:
            return before - world.player.health.hp, events
    raise AssertionError("never hit")


def test_modifiers_change_the_numbers(kit, field):
    plain = kit.place(field, "orc", (3, 3))
    champion = crown(kit, field, "orc", "volatile", "swift")
    assert champion.name == "Swift Volatile Orc"
    assert champion.health.hp == round(plain.health.hp * 1.3)
    assert kit.rules.stats.speed(champion) == kit.rules.stats.speed(plain) * 120 // 100
    hardy = crown(kit, field, "orc", "volatile", "hardy", at=(2, 0))
    assert hardy.health.base_max_hp == round(plain.health.hp * 1.7)
    for floor, bonus in ((2, 1), (5, 2), (8, 3)):
        brutal = crown(kit, field, "orc", "volatile", "brutal", "armored", floor=floor)
        assert brutal.combat.base_attack == plain.combat.base_attack + bonus
        assert brutal.combat.base_defense == plain.combat.base_defense + 3 * bonus


def test_watchful_precise_warded_and_unshaken(kit, field):
    plain = kit.place(field, "orc", (3, 3))
    orc = crown(kit, field, "orc", "volatile", "watchful", "precise", "warded", "unshaken")
    assert kit.rules.stealth._perception(orc) > kit.rules.stealth._perception(plain)
    field.player.progression.stats["dex"] = 26
    stats = kit.rules.stats.derive(field.player)

    def dodged(monster):
        avoid = kit.rules.combat._incoming.avoid
        misses = [avoid(field.rng, monster, field.player, stats) for _ in range(4000)]
        return sum(m is not None and "dodge" in m for m in misses) / 4000

    assert dodged(orc) == pytest.approx(dodged(plain) / 2, abs=0.04)
    guard = kit.rules.combat.guard
    assert guard.soften(field, field.player, orc, 10, [], magic=True) == 7
    assert guard.soften(field, field.player, orc, 10, []) == 10
    for target, turns in ((orc, 2), (plain, 4)):
        kit.rules.afflictions.apply_condition(target, "slowed", 4, [])
        assert target.status.buffs["slowed"] == turns


def test_a_volatile_burst_weakens_only_a_hero_who_stays(kit, field):
    for stays in (True, False):
        orc = crown(kit, field, "orc", "volatile")
        bystander = kit.place(field, "goblin", (orc.position.x + 1, orc.position.y))
        health = field.player.health.hp
        kit.rules.combat.spell_hit(field, field.player, orc, 9999, [])
        assert [z.effect_key for z in field.zones] == [BURST_ZONE]
        for _ in range(2):
            kit.rules.zones.tick(field, [])
            assert "weakened" not in field.player.status.buffs
        if not stays:
            field.player.position.move_to(field.player.position.x - 1, field.player.position.y)
        kit.rules.zones.tick(field, [])
        assert ("weakened" in field.player.status.buffs) == stays
        assert field.player.health.hp >= health and not bystander.status.buffs
        bystander.alive = False
        field.player.status.buffs.clear()


def test_weakened_lowers_damage(kit, field):
    before = kit.rules.stats.derive(field.player).damage_pct
    field.player.status.buffs["weakened"] = 6
    assert kit.rules.stats.derive(field.player).damage_pct == before - 25


def test_a_vampire_heals_a_third_and_bleeding_stops_it(kit, field):
    orc = crown(kit, field, "orc", "vampiric")
    dealt = healed = 0
    for _ in range(30):
        orc.health.hp = 5
        damage, _ = beat(kit, field, orc)
        dealt, healed = dealt + damage, healed + orc.health.hp - 5
    assert healed == pytest.approx(dealt * 0.3, abs=2)
    orc.health.hp, orc.status.bleed = 5, 1
    beat(kit, field, orc)
    assert orc.health.hp == 5


def test_frenzy_builds_up_and_a_hit_calms_it(kit, field):
    orc = crown(kit, field, "orc", "frenzied", at=(4, 0))
    normal = kit.rules.stats.speed(orc)
    for _ in range(8):
        kit.rules.status.tick(field, [])
    assert kit.rules.stats.speed(orc) == normal * 175 // 100
    beat(kit, field, orc)
    assert kit.rules.stats.speed(orc) == normal


def test_shielding_guards_friends_but_not_itself(kit, field):
    champion = crown(kit, field, "orc", "shielding")
    friend = kit.place(field, "goblin", (champion.position.x + 2, champion.position.y))
    guard = kit.rules.combat.guard
    assert guard.soften(field, field.player, friend, 10, []) == 5
    assert guard.soften(field, field.player, champion, 10, []) == 10
    friend.position.move_to(champion.position.x + 5, champion.position.y)
    assert guard.soften(field, field.player, friend, 10, []) == 10


def test_bonded_pain_is_shared_with_friends(kit, field):
    champion = crown(kit, field, "orc", "bonded")
    x, y = champion.position.point
    friends = [kit.place(field, "goblin", (x + 1, y + i)) for i in range(2)]
    before = [f.health.hp for f in friends]
    assert kit.rules.combat.guard.soften(field, field.player, champion, 11, []) == 6
    assert [b - f.health.hp for b, f in zip(before, friends)] == [3, 2]
    kit.rules.combat.guard.soften(field, field.player, champion, 400, [])
    assert not any(f.alive for f in friends) and field.kills == 2
    assert kit.rules.combat.guard.soften(field, field.player, champion, 10, []) == 10


def test_an_echoing_blow_returns_to_the_same_tile(kit, field):
    for stays in (True, False):
        orc = crown(kit, field, "orc", "echoing")
        beat(kit, field, orc)
        field.zones[:] = field.zones[-1:]
        assert field.zones[0].effect_key == ECHO_ZONE
        health = field.player.health.hp
        kit.rules.zones.tick(field, [])
        if not stays:
            field.player.position.move_to(field.player.position.x - 1, field.player.position.y)
        kit.rules.zones.tick(field, [])
        assert (field.player.health.hp < health) == stays
        orc.alive = False


def test_a_dead_champion_has_no_echo(kit, field):
    orc = crown(kit, field, "orc", "echoing")
    beat(kit, field, orc)
    orc.alive = False
    health = field.player.health.hp
    for _ in range(3):
        kit.rules.zones.tick(field, [])
    assert field.player.health.hp == health


def test_a_timeworn_champion_dies_twice(kit, field):
    orc = crown(kit, field, "orc", "timeworn", at=(5, 0))
    field.floor_items.clear()
    start, full = orc.position.point, orc.health.base_max_hp
    kit.rules.status.tick(field, [])
    orc.position.move_to(start[0] - 3, start[1])
    for _ in range(2):
        kit.rules.status.tick(field, [])
    kit.rules.afflictions.apply_dot(orc, "burn", 1, 5, [])
    kit.rules.combat.spell_hit(field, field.player, orc, 9999, [])
    assert orc.alive and field.kills == 0 and not field.floor_items
    assert orc.position.point == start and orc.health.hp == full // 2
    assert not orc.status.dots
    kit.rules.combat.spell_hit(field, field.player, orc, 9999, [])
    assert not orc.alive and field.kills == 1


def test_dying_from_several_effects_at_once_is_safe(kit, field):
    orc = crown(kit, field, "orc", "timeworn")
    for kind in ("blood", "burn", "venom"):
        kit.rules.afflictions.apply_dot(orc, kind, 999, 5, [])
    kit.rules.status.tick(field, [])
    assert orc.alive and orc.monster.champion.returned


def test_champions_pay_triple_and_always_drop_better_gear(kit):
    for seed in range(12):
        world = kit.open_field(kit.world(seed))
        world.floor_items.clear()
        xp = []
        for champion in (False, True):
            orc = kit.place(world, "orc", (5, 5))
            if champion:
                ChampionPromoter(kit.content).crown(orc, 1, "vampiric", ())
            before, world.floor_items = world.player.progression.xp, {}
            kit.rules.combat.spell_hit(world, world.player, orc, 9999, [])
            xp.append(world.player.progression.xp - before)
        assert abs(xp[1] - xp[0] * 3) <= 1
        (key,) = world.floor_items.values()
        parsed = ItemKey.parse(key)
        item = kit.content.item(key)
        jewel = item.kind in ("ring", "amulet")
        assert item.slots and ((parsed.plus > 0) != bool(parsed.element)) != jewel


def sandy(kit):
    timeline = kit.timeline(7, "warrior")
    world = kit.open_field(timeline.world)
    world.player.health.hp = 900
    thief = crown(kit, world, "goblin", "sandthief")
    return timeline, thief


def test_stolen_sands_come_back_when_the_thief_dies(kit):
    timeline, thief = sandy(kit)
    full = timeline.sand
    beat(kit, timeline.world, thief)
    assert timeline.sand == full - 1
    for _ in range(9):
        beat(kit, timeline.world, thief)
    assert timeline.sand == 0 and not timeline.can_rewind()
    kit.rules.combat.spell_hit(timeline.world, timeline.world.player, thief, 9999, [])
    assert timeline.sand == full


def test_rewinding_undoes_the_theft_for_the_usual_price(kit):
    timeline, thief = sandy(kit)
    full = timeline.sand
    for _ in range(40):
        kit.step(timeline, "wait")
        if timeline.sand < full:
            break
    held = full - timeline.sand
    assert held > 0
    if timeline.can_rewind():
        assert timeline.rewind()
        assert timeline.sand == full - 1
    assert kit.serializer.to_record(timeline).sand == timeline.owned_sand


@pytest.mark.parametrize("power", ["vampiric", "frenzied", "echoing", "timeworn", "volatile"])
def test_fights_with_champions_rewind_exactly(kit, power):
    timeline = ArenaTimelineFactory(kit.rules).create(3, CharacterChoice("rogue"))
    world = timeline.world
    world.player.health.hp = world.player.health.base_max_hp = 400
    crown(kit, world, "orc", power, "brutal", at=(3, 0))
    crown(kit, world, "goblin", "bonded", "swift", at=(3, 1))
    for turn in range(16):
        timeline.sand = 3
        before = WorldFingerprint.of(timeline.world)
        action = ("wait",) if turn % 3 else ("move", 1, 0)
        kit.step(timeline, *action)
        after = WorldFingerprint.of(timeline.world)
        if after == before:
            continue
        assert timeline.rewind()
        assert WorldFingerprint.of(timeline.world) == before
        kit.step(timeline, "wait")
