"""
Classes or Structs:
    None

Purpose:
    This module tests what monsters do before they notice the player.
    Sleepers, patrols, workers and arguing pairs each give the player a different way in.
    It also checks that every one of them rewinds and replays exactly.

Description:
    Rule tests place monsters by hand on an open field and set their pastime directly.
    Floor tests read the pastimes that PastimeAssigner gave to whole generated dungeons.
    The rewind test compares world fingerprints before and after erasing a turn.
"""

from __future__ import annotations

from collections import Counter

import pytest

from aog.content.constants import (
    ARGUING,
    GUARDING,
    PASTIMES,
    PATROLLING,
    SLEEPING,
    WORKING,
)
from aog.events.monster_spoke_event import MonsterSpokeEvent
from aog.systems.constants import FIGHT_NOISE_RANGE, WITNESS_RANGE
from aog.systems.noise_system import NoiseSystem
from aog.systems.ranged.missile_strike import MissileStrike
from aog.systems.witness_system import WitnessSystem
from aog.timeline.world_fingerprint import WorldFingerprint


@pytest.fixture
def field(kit):
    world = kit.open_field(kit.world(7, "rogue"))
    world.player.health.hp = world.player.health.base_max_hp = 500
    return world


def put(kit, world, kind, dx, dy=0, doing=GUARDING, **details):
    px, py = world.player.position.point
    monster = kit.place(world, kind, (px + dx, py + dy))
    monster.monster.pastime.kind = doing
    for name, value in details.items():
        setattr(monster.monster.pastime, name, value)
    return monster


def patrol(kit, world, dx, dy, length):
    px, py = world.player.position.point
    route = tuple((px + dx, py + dy + i) for i in range(length))
    return put(kit, world, "goblin", dx, dy, PATROLLING, route=route)


def pair(kit, world, dx):
    first = put(kit, world, "goblin", dx, 0, ARGUING, script=0)
    second = put(kit, world, "goblin", dx, 1, ARGUING, script=0)
    first.monster.pastime.partner = second.eid
    second.monster.pastime.partner = first.eid
    return first, second


@pytest.mark.parametrize("doing", [SLEEPING, ARGUING])
def test_distracted_monsters_notice_half_as_easily(kit, field, doing):
    goblin = put(kit, field, "goblin", 3)
    alert = kit.rules.stealth.notice_chance(field, goblin)
    goblin.monster.pastime.kind = doing
    assert kit.rules.stealth.notice_chance(field, goblin) == pytest.approx(alert / 2)


def test_a_busy_monster_cannot_see_behind_its_back(kit, field):
    chance = kit.rules.stealth.notice_chance
    goblin = put(kit, field, "goblin", 3, 0, WORKING, facing=(1, 0))
    assert chance(field, goblin) == 0
    for facing in ((-1, 0), (0, 1)):
        goblin.monster.pastime.facing = facing
        assert chance(field, goblin) > 0


def test_a_loud_noise_wakes_only_sleepers_in_earshot_and_they_attack(kit, field):
    px, py = field.player.position.point
    near = put(kit, field, "goblin", FIGHT_NOISE_RANGE, 0, SLEEPING)
    far = put(kit, field, "goblin", FIGHT_NOISE_RANGE + 1, 0, SLEEPING)
    guard = put(kit, field, "goblin", 2)
    NoiseSystem.ring(field, (px, py), [])
    assert near.awareness.aware and near.awareness.last_seen == (px, py)
    assert near.monster.pastime.kind == GUARDING
    assert not far.awareness.aware and not guard.awareness.aware


def test_blows_are_loud_but_backstabs_and_arrows_are_not(kit, field):
    victim = put(kit, field, "goblin", 1)
    victim.health.hp = victim.health.base_max_hp = 900
    sleeper = put(kit, field, "goblin", 3, 0, SLEEPING)
    combat, player = kit.rules.combat, field.player
    combat.player_attack(field, player, victim, [])
    combat.spell_hit(field, player, victim, 1, [], loud=False)
    assert victim.awareness.aware and not sleeper.awareness.aware
    combat.player_attack(field, player, victim, [])
    assert sleeper.awareness.aware


def test_damaging_spells_and_monster_blows_are_loud(kit, field):
    victim = put(kit, field, "goblin", 1)
    for blow in ("spell", "monster"):
        sleeper = put(kit, field, "goblin", 3, 0, SLEEPING)
        for _ in range(40):
            if blow == "spell":
                kit.rules.combat.spell_hit(field, field.player, victim, 1, [])
            else:
                kit.rules.combat.monster_attack(field, victim, field.player, [])
            if sleeper.awareness.aware:
                break
        assert sleeper.awareness.aware, blow
        sleeper.alive = False


def test_busy_monsters_that_see_a_death_attack(kit, field):
    victim = put(kit, field, "goblin", 1)
    busy = [
        put(kit, field, "goblin", 3, dy, doing)
        for dy, doing in enumerate((WORKING, ARGUING, PATROLLING, GUARDING))
    ]
    sleeper = put(kit, field, "goblin", 3, -1, SLEEPING)
    far = put(kit, field, "goblin", 1 + WITNESS_RANGE + 1)
    hidden = put(kit, field, "goblin", 1, 3)
    field.game_map.transparent[victim.position.x, victim.position.y + 1] = False
    kit.rules.combat.spell_hit(field, field.player, victim, 9999, [], loud=False)
    assert not victim.alive
    assert all(monster.awareness.aware for monster in busy)
    assert not any(monster.awareness.aware for monster in (sleeper, far, hidden))


@pytest.mark.parametrize("silent", [True, False])
@pytest.mark.parametrize("weapon", ["blade", "arrow"])
def test_only_backstab_kills_go_unseen(kit, field, weapon, silent):
    victim = put(kit, field, "goblin", 1)
    victim.health.hp = 1
    if not silent:
        victim.awareness.notice(field.player.position.point)
    guard = put(kit, field, "goblin", 3)
    player, events = field.player, []
    if weapon == "blade":
        kit.rules.combat.player_attack(field, player, victim, events)
    else:
        rules = kit.rules
        missiles = MissileStrike(rules.combat, rules.stats, rules.combat._death)
        quiet = missiles.is_silent(player, victim)
        missiles.hit(field, player, victim, 50, 0, "arrow", events)
        missiles.finish(field, player, victim, events, quiet)
    assert not victim.alive and guard.awareness.aware is not silent


def test_nobody_finds_a_hidden_killer(kit, field):
    victim, guard = put(kit, field, "goblin", 1), put(kit, field, "goblin", 3)
    WitnessSystem.alarm(field, victim, [])
    assert guard.awareness.aware
    guard.awareness.forget()
    field.player.status.buffs["hidden"] = 3
    WitnessSystem.alarm(field, victim, [])
    assert not guard.awareness.aware


def test_a_patrol_walks_slowly_to_the_end_and_back(kit, field):
    field.player.status.buffs["hidden"] = 99
    goblin = patrol(kit, field, 4, 0, 4)
    seen = []
    for _ in range(24):
        kit.perform(field, "wait")
        seen.append(goblin.monster.pastime.step)
    assert max(seen) == 3 and 0 in seen[seen.index(3) :]
    assert seen.index(3) >= 4
    assert not goblin.awareness.aware


def test_a_blocked_patrol_turns_around_and_a_pushed_one_gives_up(kit, field):
    field.player.status.buffs["hidden"] = 99
    goblin = patrol(kit, field, 4, 0, 6)
    put(kit, field, "skeleton", 4, 3)
    steps = []
    for _ in range(20):
        kit.perform(field, "wait")
        steps.append(goblin.monster.pastime.step)
    assert max(steps) == 2 and 0 in steps[steps.index(2) :]
    goblin.position.move_to(goblin.position.x + 3, goblin.position.y)
    for _ in range(3):
        kit.perform(field, "wait")
    assert goblin.monster.pastime.kind == GUARDING


def test_arguments_are_heard_line_by_line_and_end(kit, field):
    field.player.status.buffs["hidden"] = 99
    first, second = pair(kit, field, 5)
    spoken = [
        e
        for _ in range(30)
        for e in kit.perform(field, "wait")
        if isinstance(e, MonsterSpokeEvent)
    ]
    assert tuple(e.text for e in spoken) == kit.content.arguments[0].lines
    assert [e.eid for e in spoken[:2]] == [first.eid, second.eid]
    assert any(spoken[0].text in line for line in field.messages.lines)


def test_an_argument_ends_when_one_side_is_gone(kit, field):
    field.player.status.buffs["hidden"] = 99
    first, second = pair(kit, field, 5)
    second.alive = False
    for _ in range(2):
        kit.perform(field, "wait")
    assert first.monster.pastime.kind == GUARDING


def test_a_monster_that_noticed_you_never_goes_back_to_sleep(kit, field):
    goblin = put(kit, field, "goblin", 5, 0, SLEEPING)
    goblin.awareness.notice(field.player.position.point)
    kit.perform(field, "wait")
    kit.perform(field, "wait")
    goblin.awareness.forget()
    assert goblin.monster.pastime.kind == GUARDING


def test_lingering_damage_ends_a_nap(kit, field):
    goblin = put(kit, field, "goblin", 5, 0, SLEEPING)
    kit.rules.afflictions.apply_dot(goblin, "burn", 1, 3, [])
    kit.perform(field, "wait")
    kit.perform(field, "wait")
    assert goblin.monster.pastime.kind == GUARDING


def test_floors_get_the_agreed_mix_and_every_pastime_makes_sense(kit):
    count = Counter()
    for seed in range(4):
        world = kit.world(seed)
        for state in world.floors.values():
            by_id = {m.eid: m for m in state.monsters}
            spots = [m.position.point for m in state.monsters]
            assert len(set(spots)) == len(spots)
            stairs = {state.game_map.stairs_up, state.game_map.stairs_down}
            for monster in state.monsters:
                pastime = monster.monster.pastime
                count[pastime.kind] += 1
                template = kit.content.monsters[monster.monster.kind]
                assert pastime.kind in template.pastimes
                if pastime.kind == PATROLLING:
                    assert pastime.route[0] == monster.position.point
                    assert not stairs & set(pastime.route)
                    assert all(state.game_map.walkable[p] for p in pastime.route)
                if pastime.kind == ARGUING:
                    partner = by_id[pastime.partner]
                    assert partner.monster.pastime.partner == monster.eid
                    assert monster.position.distance_to(partner.position) == 1
                if pastime.kind == WORKING:
                    assert pastime.facing != (0, 0)
    share = {kind: count[kind] / count.total() for kind in PASTIMES}
    assert 0.2 < share[SLEEPING] < 0.36 and 0.2 < share[PATROLLING] < 0.36, share
    assert 0.17 < share[WORKING] < 0.33 and 0.04 < share[ARGUING] < 0.16, share
    assert share[GUARDING] < 0.22, share


def test_a_real_floor_with_pastimes_rewinds_exactly(kit):
    timeline = kit.timeline(5, "rogue")
    moved = False
    for _ in range(25):
        timeline.sand = 3
        before = WorldFingerprint.of(timeline.world)
        spots = [m.position.point for m in timeline.world.monsters()]
        kit.step(timeline, "wait")
        after = WorldFingerprint.of(timeline.world)
        moved |= spots != [m.position.point for m in timeline.world.monsters()]
        assert timeline.rewind()
        assert WorldFingerprint.of(timeline.world) == before
        timeline.world.echo = None
        kit.step(timeline, "wait")
        assert after[0] == WorldFingerprint.of(timeline.world)[0]
    assert moved
