"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the Warrior's two weapon sets and the buttons that follow them.
    Switching decides what the other buttons do, so a slip here breaks the whole class.
    They also cover the guard that keeps a Warrior on their feet.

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


def test_switch_is_free_and_changes_the_other_buttons(kit):
    world = field(kit, "warrior")
    player, before = world.player, world.time
    worn = dict(player.equipment.slots)
    assert kit.perform(world, "ability", "switch") is not None
    assert world.time == before
    assert player.equipment.slots["hand1"] == "rusty_greatsword"
    assert player.equipment.spare == {h: worn[h] for h in ("hand1", "hand2")}
    assert kit.rules.abilities.for_player(player)[0] == "cleave"
    assert kit.perform(world, "ability", "switch") is None  # still recharging
    world.cooldowns.clear()
    kit.perform(world, "ability", "switch")
    assert player.equipment.slots == worn


def test_an_opening_blow_hits_harder_once(kit):
    world = field(kit, "warrior")
    target = foe(kit, world, 1)
    player = world.player
    player.status.buffs["opening_blow"] = 1
    before = target.health.hp
    while target.health.hp == before:
        kit.rules.combat.player_attack(world, player, target, [])
    assert "opening_blow" not in player.status.buffs


def test_an_opening_blow_waits(kit):
    world = field(kit, "warrior")
    world.player.status.buffs["opening_blow"] = 1
    for _ in range(5):
        kit.perform(world, "wait")
    assert "opening_blow" in world.player.status.buffs


def test_cleave_hits_everyone_and_opens_on_all(kit):
    world = field(kit, "warrior")
    kit.perform(world, "ability", "switch")
    world.player.progression.stats["dex"] = 60
    around = [foe(kit, world, dx, dy, "rat") for dx, dy in ((1, 0), (-1, 0), (0, 1))]
    far = foe(kit, world, 4)
    kit.rules.abilities.get("cleave").activate(world, world.player, [])
    assert all(m.health.hp < 500 for m in around) and far.health.hp == 500
    assert "opening_blow" not in world.player.status.buffs


def test_shield_bash_pushes_and_stuns_but_not_a_troll(kit):
    for kind, moved in (("orc", True), ("troll", False)):
        world = field(kit, "warrior")
        target = foe(kit, world, 1, kind=kind)
        start = target.position.point
        kit.rules.abilities.get("shield_bash").activate(world, world.player, [], start)
        assert (target.position.point != start) == moved, kind
        assert target.energy.energy < 0, kind


def test_shield_bash_strikes_the_enemy_that_was_chosen(kit):
    world = field(kit, "warrior")
    world.player.progression.stats["dex"] = 60
    troll, rat = foe(kit, world, 1, kind="troll"), foe(kit, world, -1, kind="rat")
    x, y = world.player.position.point
    assert kit.perform(world, "ability", "shield_bash") is None
    assert kit.perform(world, "ability", "shield_bash", x, y + 1) is None
    assert kit.perform(world, "ability", "shield_bash", *rat.position.point) is not None
    assert troll.health.hp == 500 and rat.position.point != (x - 1, y)


def test_brace_follows_the_shield(kit):
    world = field(kit, "warrior")
    player = world.player
    kit.perform(world, "ability", "brace")
    assert "brace" in player.status.buffs
    kit.perform(world, "ability", "switch")
    assert "brace_firm" in player.status.buffs and "brace" not in player.status.buffs


def test_the_second_set_is_filled_from_the_bag(kit):
    world = field(kit, "warrior")
    player = world.player
    sword = kit.put(world, "iron_sword")
    assert kit.perform(world, "store", "hand1", sword) is not None
    assert player.equipment.spare["hand1"] == "iron_sword"
    assert "rusty_greatsword" in player.inventory.cells
    assert kit.perform(world, "store", "hand1") is not None
    assert player.equipment.spare == {}
    assert kit.perform(world, "ability", "switch") is None
    helm = kit.put(world, "iron_helm")
    assert kit.perform(world, "store", "hand1", helm) is None


def test_only_warriors_carry_two_sets(kit):
    world = field(kit, "rogue")
    assert kit.perform(world, "store", "hand1", kit.put(world, "iron_sword")) is None


def test_a_two_hander_pushes_the_spare_shield_out(kit):
    world = field(kit, "warrior")
    spare = world.player.equipment.spare
    spare.clear()
    spare.update({"hand1": "iron_sword", "hand2": "iron_buckler"})
    assert kit.perform(world, "store", "hand1", kit.put(world, "iron_greatsword")) is not None
    assert spare == {"hand1": "iron_greatsword"}
    assert {"iron_sword", "iron_buckler"} <= set(world.player.inventory.cells)
