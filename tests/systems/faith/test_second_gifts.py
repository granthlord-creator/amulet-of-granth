"""
Classes or Structs:
    None

Purpose:
    These tests check every ability that a god can lend.
    Each one is used in a small scene and its limits are tried.
    Duel and Silence have their own file.

Description:
    Abilities are used through the real command, like a player would.
    The hero gets enough Favour for both abilities of the god.
    Monsters get plenty of health when they should survive.
"""

from __future__ import annotations

from aog.content.constants import SLEEPING, WORKING
from aog.events.ability_used_event import AbilityUsedEvent
from aog.systems.constants import SLOTH_SPEED
from aog.systems.ranged.constants import BLINDED
from aog.world.line_of_fire import LineOfFire
from tests.systems.faith.test_faith import field, slay, victim


def sturdy(kit, world, dx: int, dy: int = 0, aware: bool = True, kind: str = "orc"):
    monster = victim(kit, world, dx, dy, aware, kind)
    monster.health.hp = monster.health.base_max_hp = 500
    monster.combat.base_attack = 1
    return monster


def use(kit, world, key: str, *tile: int):
    world.cooldowns[key] = 0
    return kit.perform(world, "ability", key, *tile)


def near(world, dx: int, dy: int = 0) -> tuple[int, int]:
    return world.player.position.x + dx, world.player.position.y + dy


def test_the_anvil_blocks_and_catches(kit):
    world = field(kit, "gorrum", 50)
    orc, ground = sturdy(kit, world, 1), world.game_map
    spot = near(world, 2)
    stats = kit.rules.stats.derive(world.hero)
    boost = kit.rules.combat.outgoing.boost
    before = boost(world, world.hero, orc, stats, True).factor
    assert use(kit, world, "set_the_anvil", *near(world, 1)) is None
    assert use(kit, world, "set_the_anvil", *spot) is not None
    assert not world.game_map.walkable[spot] and ground.walkable[spot]
    here = world.player.position.point
    assert not LineOfFire.clear_shot(world.game_map, here, spot, 9)
    assert boost(world, world.hero, orc, stats, True).factor == before * 1.5
    for _ in range(8):
        kit.perform(world, "wait")
    assert world.game_map is ground


def test_temper_counts_blows(kit):
    world = field(kit, "gorrum", 50)
    plain = kit.rules.stats.derive(world.hero).defense
    use(kit, world, "temper")
    world.hero.faith.tempered = 2
    assert kit.rules.stats.derive(world.hero).defense == plain + 6
    shown = kit.rules.breakdown.breakdown(world, "defense")
    assert any(s.amount == 6 for s in shown.sources)


def test_forget_ends_the_chase(kit):
    world = field(kit, "hush", 50)
    orc = sturdy(kit, world, 3)
    assert use(kit, world, "forget", *orc.position.point) is not None
    assert not orc.awareness.aware
    for _ in range(2):
        kit.perform(world, "wait")
    assert not orc.awareness.aware
    boss = sturdy(kit, world, 4, 1)
    boss.monster.boss = True
    use(kit, world, "forget", *boss.position.point)
    assert boss.awareness.aware


def test_supper_heals_slowly(kit):
    world = field(kit, "veshka", 50)
    most = kit.rules.stats.max_hp(world.hero)
    assert use(kit, world, "supper") is None or world.hero.health.hp == most
    speed = kit.rules.stats.derive(world.hero).speed
    world.hero.status.buffs.clear()
    world.hero.health.hp = 2
    assert use(kit, world, "supper") is not None
    assert speed - kit.rules.stats.derive(world.hero).speed <= SLOTH_SPEED
    while "supper" in world.hero.status.buffs:
        kit.perform(world, "wait")
    assert abs(world.hero.health.hp - 2 - most // 4) <= 4


def test_the_thicket_cuts_everybody(kit):
    world = field(kit, "veshka", 50)
    world.hero.health.hp = 40
    assert use(kit, world, "thicket", *near(world, 1)) is not None
    assert len([z for z in world.zones if z.effect_key == "thicket"]) == 5
    kit.perform(world, "move", 1, 0)
    assert world.hero.health.hp < 40 and world.hero.status.bleed
    orc = sturdy(kit, world, 1)
    world.player.position.move_to(*near(world, -3))
    for _ in range(4):
        kit.perform(world, "wait")
    assert orc.health.hp < 500 and orc.status.bleed


def test_flare_blinds_who_is_near(kit):
    world = field(kit, "aldren", 50)
    orc, far = sturdy(kit, world, 3), sturdy(kit, world, 7)
    assert use(kit, world, "flare") is not None
    assert BLINDED in orc.status.buffs and BLINDED not in far.status.buffs


def test_a_candle_draws_the_idle_but_not_sleepers(kit):
    world = field(kit, "aldren", 50)
    world.hero.status.buffs["hidden"] = 99
    worker, sleeper = (sturdy(kit, world, 9, dy, aware=False) for dy in (0, 2))
    worker.monster.pastime.kind, sleeper.monster.pastime.kind = WORKING, SLEEPING
    bed = sleeper.position.point
    spot = near(world, 3)
    assert use(kit, world, "leave_a_light", *spot) is not None
    for _ in range(8):
        kit.perform(world, "wait")
    x, y = worker.position.point
    assert max(abs(x - spot[0]), abs(y - spot[1])) <= 1 and sleeper.position.point == bed


def test_never_mind_cancels_a_slam(kit):
    world = field(kit, "ozmund", 50)
    ogre = sturdy(kit, world, 1, kind="ogre")
    assert use(kit, world, "never_mind") is None
    for _ in range(8):
        world.hero.health.hp = 40
        kit.perform(world, "wait")
        if any(z.owner_eid == ogre.eid for z in world.zones):
            break
    assert any(z.owner_eid == ogre.eid for z in world.zones)
    assert use(kit, world, "never_mind") is not None


def test_a_footnote_repeats_at_half_strength(kit):
    world = field(kit, "ozmund", 50, "berserker")
    orc = sturdy(kit, world, 1)
    assert use(kit, world, "footnote") is None
    key = "skullsplitter" if "skullsplitter" in kit.rules.abilities.for_player(world.hero) else ""
    key = key or next(
        k
        for k in kit.rules.abilities.for_player(world.hero)
        if k not in ("footnote", "never_mind")
    )
    ability = kit.rules.abilities.get(key)
    tile = orc.position.point if ability.targeted else ()
    world.hero.health.hp = 500
    assert use(kit, world, key, *tile) is not None
    wait = world.cooldowns[key]
    events = use(kit, world, "footnote")
    assert events is not None
    used = [e.ability for e in events if isinstance(e, AbilityUsedEvent)]
    assert used == ["footnote", key]
    assert world.cooldowns[key] <= wait and not world.hero.faint
    assert world.hero.faith.last_power[1] == key


def test_an_encore_pays_once_and_gives_nothing_else(kit):
    world = field(kit, "hroth", 50)
    orc = victim(kit, world, 1)
    orc.health.base_max_hp = 40
    assert use(kit, world, "encore", *orc.position.point) is None
    slay(kit, world, orc)
    xp, kills = world.hero.progression.xp, world.kills
    assert use(kit, world, "encore", *orc.position.point) is not None
    assert orc.alive and orc.health.hp <= 20 and orc.monster.raised
    world.cooldowns["brace"] = 9
    slay(kit, world, orc)
    assert world.cooldowns["brace"] == 0
    assert (world.hero.progression.xp, world.kills) == (xp, kills)


def test_walk_it_off_clears_and_heals(kit):
    world = field(kit, "ulla", 50)
    status = world.hero.status
    status.poison, status.poison_turns, status.buffs["rooted"] = 3, 9, 5
    world.hero.health.hp, world.hero.faith.last_blow = 10, 8
    assert use(kit, world, "walk_it_off") is not None
    assert world.hero.health.hp == 14 and not status.poison and "rooted" not in status.buffs
    assert world.hero.faith.last_blow == 0


def test_the_story_needs_scars(kit):
    world = field(kit, "ulla", 50)
    orc = sturdy(kit, world, 2)
    world.hero.health.hp = kit.rules.stats.max_hp(world.hero)
    assert use(kit, world, "tell_the_story") is None
    world.hero.health.hp = 5
    assert use(kit, world, "tell_the_story") is not None
    assert "fear" in orc.status.buffs


def test_a_lent_turn_is_free_and_paid_back(kit):
    world = field(kit, "tamsin", 50)
    start = world.time
    assert use(kit, world, "lend_me_tomorrow") is not None
    kit.perform(world, "wait")
    assert world.time == start and "owed" in world.hero.status.buffs
    assert use(kit, world, "lend_me_tomorrow") is None
    for _ in range(5):
        kit.perform(world, "wait")
    before = world.time
    step = kit.rules.stats.move_time(world.hero)
    kit.perform(world, "wait")
    assert world.time - before == step + 100
