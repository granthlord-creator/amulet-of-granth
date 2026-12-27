"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests cover the Scrolls of Fear, Poison and Acquirement.
    Each must touch only the enemies or items that its text promises.
    Acquirement must turn up exactly once in every branch.

Description:
    Heroes stand on an open field with enemies at chosen distances.
    Offers are checked for many seeds, because a single roll proves little.
    Whole branches are built once per seed to count the treasure.
"""

from __future__ import annotations

from aog.factories.treasure_planner import TreasurePlanner

GIFT = "scroll_acquirement"


def field(kit, seed: int = 3, klass: str = "warrior", race: str = "human"):
    world = kit.open_field(kit.world(seed, klass, race))
    world.visible[:] = True
    return world


def foe(kit, world, dx: int, dy: int = 0, key: str = "orc"):
    x, y = world.player.position.point
    monster = kit.place(world, key, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = 900
    return monster


def read(kit, world, key: str) -> None:
    kit.rules.items.use(world, world.player, kit.put(world, key), (), [])


def test_fear_reaches_everyone_in_sight(kit):
    world = field(kit)
    near, far, hidden = foe(kit, world, 1), foe(kit, world, 7), foe(kit, world, 5)
    world.visible[hidden.position.point] = False
    read(kit, world, "scroll_fear")
    assert near.status.buffs["fear"] == far.status.buffs["fear"] == 6
    assert "fear" not in hidden.status.buffs
    before = near.position.distance_to(world.player.position)
    kit.perform(world, "wait")
    kit.perform(world, "wait")
    assert near.position.distance_to(world.player.position) > before


def test_poison_stays_within_two_tiles_and_grows_with_depth(kit):
    for floor, power in ((1, 2), (12, 5), (24, 8)):
        world = field(kit)
        close, edge, outside = foe(kit, world, 1), foe(kit, world, 2, 2), foe(kit, world, 3)
        world.floor = floor
        read(kit, world, "scroll_poison")
        assert close.status.dots["venom"] == edge.status.dots["venom"] == [power, 6]
        assert not outside.status.dots and not world.player.status.dots


def test_acquirement_offers_three_awakened_items(kit):
    for seed in range(25):
        world = field(kit, seed, "berserker", "minotaur")
        world.floor = 1 + seed % 24
        read(kit, world, GIFT)
        assert world.choice_waiting
        weapon, armour, trinket = (kit.content.item(key) for key in world.item_offers[0])
        assert weapon.kind == "weapon" and armour.kind != "weapon" and armour.tier
        assert trinket.kind in ("ring", "amulet", "cape", "belt")
        assert armour.rank == trinket.rank == "awakened"
        assert weapon.rank == "awakened" or "~" in world.item_offers[0][0]
        assert not armour.shield and armour.kind != "helmet"


def test_only_the_chosen_item_is_handed_over(kit):
    tl = kit.timeline(5)
    kit.put(tl.world, GIFT)
    index = tl.world.player.inventory.cells.index(GIFT)
    assert kit.step(tl, "use", index) is not None
    offer, time = tl.world.item_offers[0], tl.world.time
    assert kit.step(tl, "take", 3) is None
    assert kit.step(tl, "take", 1) is not None
    cells = tl.world.player.inventory.cells
    assert offer[1] in cells and offer[0] not in cells and offer[2] not in cells
    assert tl.world.time == time and not tl.world.choice_waiting


def test_a_full_bag_puts_the_item_on_the_floor(kit):
    world = field(kit)
    cells = world.player.inventory.cells
    cells[:] = [f"{GIFT}*2", *["iron_dagger"] * (len(cells) - 1)]
    kit.rules.items.use(world, world.player, 0, (), [])
    offer = world.item_offers[0]
    assert kit.perform(world, "take", 0) is not None
    assert offer[0] in world.floor_items.values() and cells[0] == GIFT


def test_acquirement_is_always_recognised_and_never_misread(kit):
    world = field(kit, race="orc")
    assert kit.rules.naming.is_known(world, GIFT)
    for _ in range(40):
        assert kit.rules.items._rules.effect_key(world, world.player, GIFT) == GIFT


def test_every_branch_holds_exactly_one(kit):
    planner, spots = TreasurePlanner(kit.content), set()
    for seed in range(60):
        for start in (1, 16):
            floors = [n for n in kit.content.branch_floors(start) if planner.on_floor(seed, n)]
            assert len(floors) == 1
            spots.add(floors[0])
    assert len(spots) > 15
    dungeon = kit.rules.floors._dungeon.build_biome(7, "dungeon", set())
    found = [
        key
        for state in dungeon.values()
        for key in (*state.items.values(), *state.coffins.values())
        if key == GIFT
    ]
    assert len(found) == 1
