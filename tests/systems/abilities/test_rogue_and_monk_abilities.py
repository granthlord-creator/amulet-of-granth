"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the two light heroes.
    Kunai return over time, blade poison follows steps, and throws use one enemy on another.
    They also cover attacks that Flowing Water turns back.

Description:
    The kit fixture supplies loaded content and wired rules.
    Worlds are open fields, so walls never get in the way.
    Enemies get plenty of health, so they survive what is being measured.
"""

from __future__ import annotations

from itertools import product

from aog.ecs.projectile import Projectile


def field(kit, klass: str, race: str = "human", seed: int = 7):
    world = kit.open_field(kit.world(seed, klass, race))
    world.player.health.hp = kit.rules.stats.max_hp(world.player)
    return world


def foe(kit, world, dx: int, dy: int = 0, kind: str = "orc", hp: int = 500):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = hp
    monster.awareness.notice((x, y))
    return monster


def test_kunai_take_half_a_turn_and_return(kit):
    world = field(kit, "rogue")
    target = foe(kit, world, 3)
    player, before = world.player, world.time
    move = kit.rules.stats.move_time(player)
    assert kit.perform(world, "ability", "kunai", *target.position.point) is not None
    assert world.time - before == move // 2
    assert player.craft.kunai == 2
    target.alive = False
    for _ in range(8):
        kit.perform(world, "wait")
    assert player.craft.kunai == 3


def test_kunai_run_out(kit):
    world = field(kit, "rogue")
    target = foe(kit, world, 4)
    for _ in range(3):
        assert kit.perform(world, "ability", "kunai", *target.position.point) is not None
    assert kit.rules.abilities.unavailable(world, world.player, "kunai") == "No Kunai left"


def test_kunai_hurt_more_from_the_shadows(kit):
    dealt = {True: 0, False: 0}
    for aware, seed in product((True, False), range(8)):
        world = field(kit, "rogue")
        world.rng.seed(seed)
        target = foe(kit, world, 2, kind="rat")
        if not aware:
            target.awareness.forget()
        world.player.progression.stats["dex"] = 40
        tile = target.position.point
        knife = Projectile(1, world.player.eid, "kunai", tile, (tile,), 12, power=10)
        kit.rules.projectiles.payloads.get("kunai").on_hit(world, knife, target, [])
        dealt[aware] += 500 - target.health.hp
    assert dealt[False] > dealt[True] * 2


def test_blade_poison_bites_with_every_step(kit):
    lost = {}
    for walks in (True, False):
        world = field(kit, "rogue")
        target = foe(kit, world, 1)
        player = world.player
        player.progression.stats["dex"] = 60
        player.status.buffs["poisoned_blade"] = 1
        while "blade_poison" not in target.status.dots:
            kit.rules.combat.player_attack(world, player, target, [])
        assert "poisoned_blade" not in player.status.buffs
        target.health.hp = 500
        x, y = target.position.point
        for step in range(4):
            if walks:
                target.position.move_to(x + step + 1, y)
            kit.rules.status.tick(world, [])
        lost[walks] = 500 - target.health.hp
    assert lost[True] > lost[False] > 0


def test_throw_moves_an_enemy_into_another(kit):
    world = field(kit, "monk")
    world.player.progression.stats["dex"] = 60
    thrown, struck = foe(kit, world, 1), foe(kit, world, 4)
    tile = struck.position.point
    assert kit.rules.abilities.preview(world, world.player, "throw", tile).valid
    kit.rules.abilities.get("throw").activate(world, world.player, [], tile)
    assert thrown.position.distance_to(struck.position) == 1
    assert thrown.health.hp < 500 and struck.health.hp < 500


def test_throw_lands_on_free_ground(kit):
    world = field(kit, "monk")
    thrown = foe(kit, world, 1)
    x, y = world.player.position.point
    kit.rules.abilities.get("throw").activate(world, world.player, [], (x + 4, y))
    assert thrown.position.point == (x + 4, y)
    assert not kit.rules.abilities.preview(world, world.player, "throw", (x + 9, y)).valid


def test_a_troll_is_vaulted_over(kit):
    world = field(kit, "monk")
    troll = foe(kit, world, 1, kind="troll")
    x, y = world.player.position.point
    kit.rules.abilities.get("throw").activate(world, world.player, [], troll.position.point)
    assert troll.position.point == (x + 1, y)
    assert world.player.position.point[0] == x + 2


def test_flowing_water_turns_one_blow_a_turn(kit):
    world = field(kit, "monk")
    player = world.player
    first, second = foe(kit, world, 1), foe(kit, world, -1)
    player.status.buffs["flowing_water"] = 3
    hp = player.health.hp
    kit.rules.combat.monster_attack(world, first, player, [])
    assert player.health.hp == hp and second.health.hp < 500
    assert player.craft.flow_tick == world.ticks
    player.progression.stats["dex"] = -50
    for _ in range(5):
        kit.rules.combat.monster_attack(world, first, player, [])
    assert player.health.hp < hp
