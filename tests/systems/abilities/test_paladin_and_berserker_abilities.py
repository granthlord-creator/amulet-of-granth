"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the two heroes who want to stand in the middle of a fight.
    Holy Ground, Aegis, Rampage and Blood Call all change what taking damage means.
    They also cover the Paladin's oath and forbidden gear.

Description:
    The kit fixture supplies loaded content and wired rules.
    Worlds are open fields, so walls never get in the way.
    Enemies get plenty of health, so they survive what is being measured.
"""

from __future__ import annotations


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


def test_holy_ground_burns_the_unholy_most_and_protects(kit):
    world = field(kit, "paladin")
    orc, bones = foe(kit, world, 1), foe(kit, world, -1, kind="skeleton")
    assert kit.perform(world, "ability", "holy_ground") is not None
    lost_orc, lost_bones = 500 - orc.health.hp, 500 - bones.health.hp
    assert 0 < lost_orc < lost_bones
    assert [zone.effect_key for zone in world.zones] == ["holy_ground"]


def test_the_oath_breaks_with_poison(kit):
    world = field(kit, "paladin")
    assert kit.perform(world, "use", kit.put(world, "potion_poison")) is not None
    reason = kit.rules.abilities.unavailable(world, world.player, "holy_ground")
    assert reason == "Your oath is broken"


def test_a_venom_weapon_breaks_the_oath(kit):
    world = field(kit, "paladin")
    assert kit.perform(world, "equip", kit.put(world, "iron_sword~venom"), "hand1") is not None
    assert kit.rules.abilities.unavailable(world, world.player, "holy_ground") is not None


def test_oaths_and_curses_forbid_gear(kit):
    demon = next(k for k in kit.content.items if k.startswith("demonic_") and "sword" in k)
    holy = next(k for k in kit.content.items if k.startswith("heavenly_") and "sword" in k)
    for klass, key, allowed in (
        ("paladin", demon, False),
        ("paladin", holy, True),
        ("blood_warlock", holy, False),
        ("blood_warlock", demon, True),
    ):
        world = field(kit, klass)
        why = kit.rules.gear_rules.forbidden(world.player, key)
        assert (why is None) == allowed, (klass, key)


def test_aegis_strikes_back_with_the_pain(kit):
    world = field(kit, "paladin")
    player = world.player
    target = foe(kit, world, 1)
    kit.rules.abilities.get("aegis").activate(world, player, [])
    assert player.craft.aegis_up and player.status.ward > 0
    player.progression.stats["dex"] = -50
    for _ in range(12):
        kit.perform(world, "wait")
        if not player.craft.aegis_up:
            break
    assert not player.craft.aegis_up and target.health.hp < 500


def test_a_quiet_aegis_does_nothing(kit):
    world = field(kit, "paladin")
    kit.perform(world, "ability", "aegis")
    for _ in range(9):
        kit.perform(world, "wait")
    assert not world.player.craft.aegis_up and not world.player.craft.aegis_blast


def test_rampage_doubles_fury_and_kills_give_free_moves(kit):
    world = field(kit, "berserker")
    player = world.player
    assert kit.perform(world, "ability", "rampage") is not None
    target = foe(kit, world, 1, kind="rat", hp=1)
    player.progression.stats["dex"] = 60
    while target.alive:
        kit.perform(world, "move", 1, 0)
    assert "free_move" in player.status.buffs
    before = world.time
    assert kit.perform(world, "move", 0, 1) is not None
    assert world.time == before and "free_move" not in player.status.buffs
    scroll = kit.put(world, "scroll_teleport")
    assert kit.perform(world, "use", scroll) is None


def test_blood_call_goads_everyone_near(kit):
    world = field(kit, "berserker")
    near, far = foe(kit, world, 3, kind="goblin_archer"), foe(kit, world, 7)
    assert kit.perform(world, "ability", "blood_call") is not None
    assert "goaded" in near.status.buffs and "goaded" not in far.status.buffs
    before = near.position.distance_to(world.player.position)
    kit.perform(world, "wait")
    assert near.position.distance_to(world.player.position) < max(before, 2)
