"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the two heroes who pay with something other than mana.
    Poured potions change bombs, and curses share pain and pay back blood.
    They also cover the debt that Blood Harvest spends.

Description:
    The kit fixture supplies loaded content and wired rules.
    Worlds are open fields, so walls never get in the way.
    Enemies get plenty of health, so they survive what is being measured.
"""

from __future__ import annotations

from aog.systems.crafts.constants import BREWS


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


def test_a_bomb_hits_a_group(kit):
    world = field(kit, "alchemist")
    group = [foe(kit, world, 4, dy) for dy in (-1, 0, 1)]
    beyond = foe(kit, world, 4, 3)
    x, y = world.player.position.point
    assert kit.perform(world, "ability", "bomb", x + 4, y) is not None
    assert all(m.health.hp < 500 for m in group) and beyond.health.hp == 500


def test_poured_potions_change_three_bombs(kit):
    world = field(kit, "alchemist")
    index = kit.put(world, "potion_purity")
    assert kit.perform(world, "pour", index) is not None
    craft = world.player.craft
    assert world.player.inventory.cells[index] is None
    assert (craft.brew, craft.brew_bombs) == ("potion_purity", 3)
    target = foe(kit, world, 3)
    before = kit.rules.stats.defense(target)
    kit.rules.abilities.get("bomb").activate(world, world.player, [], target.position.point)
    assert before > 0 == kit.rules.stats.defense(target)
    for _ in range(2):
        kit.rules.abilities.get("bomb").activate(world, world.player, [], target.position.point)
    assert (craft.brew, craft.brew_bombs) == ("", 0)


def test_every_brew_does_something(kit):
    for key in BREWS:
        world = field(kit, "alchemist")
        target = foe(kit, world, 3)
        kit.rules.brews.pour(world.player, key)
        world.rng.seed(4)
        cost = kit.rules.abilities.get("bomb").activate(
            world, world.player, [], target.position.point
        )
        lost = 500 - target.health.hp
        world = field(kit, "alchemist")
        plain = foe(kit, world, 3)
        world.rng.seed(4)
        usual = kit.rules.abilities.get("bomb").activate(
            world, world.player, [], plain.position.point
        )
        marks = target.status.dots or target.status.buffs
        stopped = target.energy.energy < plain.energy.energy
        assert marks or stopped or cost < usual or lost > 500 - plain.health.hp, key


def test_only_alchemists_pour_and_healing_stays_a_drink(kit):
    world = field(kit, "alchemist")
    assert kit.perform(world, "pour", kit.put(world, "potion_healing")) is None
    world = field(kit, "warrior")
    assert kit.perform(world, "pour", kit.put(world, "potion_might")) is None


def test_cursed_enemies_share_pain(kit):
    world = field(kit, "blood_warlock")
    player = world.player
    first, second, third = (foe(kit, world, dx, dy) for dx, dy in ((1, 0), (3, 0), (0, 3)))
    curse = kit.rules.abilities.get("blood_curse")
    for target in (first, second):
        curse.activate(world, player, [], target.position.point)
    kit.rules.combat.spell_hit(world, player, first, 40, [])
    dealt = 500 - first.health.hp
    assert 500 - second.health.hp == dealt // 2 and third.health.hp == 500


def test_blood_magic_owes_and_is_repaid(kit):
    world = field(kit, "blood_warlock")
    player = world.player
    target = foe(kit, world, 2)
    full = player.health.hp
    assert kit.perform(world, "ability", "blood_curse", *target.position.point) is not None
    paid = full - player.health.hp
    assert paid > 0 and player.craft.debt == paid
    kit.rules.combat._death.kill(world, target, [])
    assert player.health.hp > full - paid and player.craft.debt < paid


def test_blood_harvest_ends_curses_and_grows_with_debt(kit):
    dealt = {}
    for debt in (0, 12):
        world = field(kit, "blood_warlock")
        target = foe(kit, world, 2)
        kit.rules.abilities.get("blood_curse").activate(
            world, world.player, [], target.position.point
        )
        world.player.craft.debt, world.player.craft.debt_turns = debt, 10
        world.rng.seed(2)
        kit.rules.abilities.get("blood_harvest").activate(world, world.player, [])
        assert "blood_curse" not in target.status.dots
        dealt[debt] = 500 - target.health.hp
    assert dealt[12] > dealt[0] > 0


def test_a_curse_alone_does_not_kill_a_goblin(kit):
    world = field(kit, "blood_warlock")
    target = foe(kit, world, 5, kind="goblin", hp=11)
    curse = kit.rules.abilities.get("blood_curse")
    curse.activate(world, world.player, [], target.position.point)
    for _ in range(12):
        kit.rules.afflictions.tick_dots(world, target, [])
    assert target.health.hp == 3 and "blood_curse" not in target.status.dots


def test_blood_harvest_grows_with_the_number_of_cursed(kit):
    hits = []
    for count in (1, 2, 3):
        world = field(kit, "blood_warlock")
        group = [foe(kit, world, 3, dy) for dy in range(count)]
        for target in group:
            kit.rules.abilities.get("blood_curse").activate(
                world, world.player, [], target.position.point
            )
        kit.rules.abilities.get("blood_harvest").activate(world, world.player, [])
        lost = {500 - target.health.hp for target in group}
        assert len(lost) == 1
        hits += lost
    assert hits == [7, 10, 13]


def test_the_warlock_has_no_mana_and_casts_from_blood(kit):
    world = field(kit, "blood_warlock")
    player = world.player
    target = foe(kit, world, 3)
    assert kit.rules.mana.max_mana(player) == 0
    player.spellbook.learn("blood_lance")
    player.spellbook.learn("frost_bolt")
    for key in ("blood_lance", "frost_bolt"):
        before = player.health.hp
        assert kit.perform(world, "cast", key, *target.position.point) is not None, key
        assert player.health.hp < before, key
