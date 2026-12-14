"""Core guarantees the time-manipulation hook depends on."""

import random

import numpy as np
import tcod

from granth.game import new_game, perform
from granth.mapgen import FLOOR
from granth.data import CLASSES, ITEMS
from granth.game import Entity, bleed_damage, derived, perform
from granth.mapgen import BUILDERS, STAIRS, STAIRS_UP, generate_level
from granth.timeline import Timeline

DIRS = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)]


def play(tl: Timeline, n: int, seed: int = 0) -> None:
    r = random.Random(seed)
    for _ in range(n):
        if not tl.state.player.alive:
            break
        tl.step(("move", *r.choice(DIRS)) if r.random() < 0.85 else ("wait",))


def test_same_seed_same_world():
    a, b = new_game(123), new_game(123)
    assert a.fingerprint() == b.fingerprint()
    assert np.array_equal(a.level.tiles, b.level.tiles)


def test_replay_reproduces_state():
    tl = Timeline(5)
    play(tl, 200)
    again = Timeline.from_json(tl.to_json())
    assert again.state.fingerprint() == tl.state.fingerprint()


def test_rewind_restores_exact_state_and_costs_sand():
    tl = Timeline(9)
    play(tl, 30)
    before = tl.state.fingerprint()
    sand = tl.sand
    tl.step(("wait",))
    assert tl.rewind(1)
    assert tl.state.fingerprint() == before
    assert tl.sand == sand - 1


def test_rewind_needs_sand():
    tl = Timeline(9)
    play(tl, 5)
    tl.sand = 0
    assert not tl.rewind(1)


def test_peek_matches_the_real_future():
    tl = Timeline(21)
    play(tl, 20)
    frames = tl.peek(3)
    for frame in frames:
        tl.step(("wait",))
        assert frame["player_hp"] == tl.state.player.hp
        assert frame["positions"] == {m.eid: (m.x, m.y) for m in tl.state.monsters()}


def test_invalid_action_does_not_pass_a_turn():
    state = new_game(1)
    fp = state.fingerprint()
    assert perform(state, ("pickup",)) is None or (state.player.x, state.player.y) in state.floor_items
    assert perform(state, ("bogus",)) is None
    assert state.fingerprint() == fp


def test_every_floor_tile_is_reachable():
    for seed in range(25):
        g = new_game(seed)
        lvl, p = g.level, g.player
        dist = tcod.path.maxarray(lvl.tiles.shape, dtype=np.int32)
        dist[p.x, p.y] = 0
        tcod.path.dijkstra2d(dist, lvl.walkable.astype(np.int32), 1, 1, out=dist)
        unreachable = np.isin(lvl.tiles, (FLOOR, STAIRS, STAIRS_UP)) & (dist == np.iinfo(np.int32).max)
        assert not unreachable.any(), f"seed {seed} has unreachable floor"


def test_sand_starts_at_three():
    for cls in CLASSES:
        tl = Timeline(1, cls)
        assert tl.sand == tl.max_sand == 3


def test_peek_shows_one_turn_per_sand():
    tl = Timeline(3)
    assert len(tl.peek()) == 3
    tl.sand = 1
    assert len(tl.peek()) == 1
    tl.sand = 0
    assert tl.peek() == []


def test_sand_items_raise_max_sand():
    tl = Timeline(3)
    p = tl.state.player
    p.equipment["amulet"] = "chrono_hourglass"
    p.equipment["ring1"] = "ring_borrowed_time"
    assert tl.max_sand == 6


def test_classes_differ():
    w = derived(Timeline(1, "warrior").state.player)
    r = derived(Timeline(1, "rogue").state.player)
    assert w["max_hp"] > r["max_hp"]
    assert r["dodge"] > w["dodge"] and r["crit"] > w["crit"]


def _give(tl: Timeline, key: str) -> None:
    """Put an item under the player and pick it up (a real, replayable action)."""
    p = tl.state.player
    tl.state.floor_items[(p.x, p.y)] = key
    assert tl.step(("pickup",)) is not None


def test_inventory_actions_and_free_moves():
    tl = Timeline(2, "rogue")
    _give(tl, "leather_boots")
    turn = tl.state.turn
    assert tl.step(("inv_move", 0, 7)) is not None
    assert tl.state.turn == turn  # sorting the bag is free
    assert tl.step(("equip", 7, "boots")) is not None
    assert tl.state.player.equipment["boots"] == "leather_boots"
    assert tl.state.turn == turn + 1
    assert tl.step(("equip", 0, "helmet")) is None  # empty cell
    assert tl.step(("slot_swap", "hand1", "ring1")) is None  # a dagger isn't a ring
    assert tl.step(("slot_swap", "hand1", "hand2")) is not None
    assert tl.step(("unequip", "boots", -1)) is not None
    assert tl.state.player.inventory[0] == "leather_boots"


def test_rewind_steps_back_a_whole_turn():
    tl = Timeline(2)
    tl.step(("wait",))
    _give(tl, "copper_ring")
    tl.step(("inv_move", 0, 5))
    tl.rewind(1)  # undoes the pickup turn and the free move after it
    assert tl.state.player.inventory[5] is None
    assert tl.state.turn == 1


def test_descending_makes_a_new_floor_and_refills_sand():
    tl = Timeline(8)
    lvl = tl.state.level
    p = tl.state.player
    p.x, p.y = lvl.stairs
    tl.sand = 0
    events = tl.step(("descend",))
    assert events and tl.state.floor == 2 and tl.state.level is not lvl
    assert tl.sand == tl.max_sand
    assert tl.state.level.tiles[lvl.stairs] is not None
    tl.sand = 1
    tl.rewind(1)
    assert tl.state.floor == 1


def test_all_items_fit_their_slots():
    for it in ITEMS.values():
        assert it.slots, it.key


def test_every_layout_is_connected():
    import granth.data as d
    biome = d.BIOMES[0]
    original = biome.layouts
    try:
        for name in BUILDERS:
            object.__setattr__(biome, "layouts", ((name, 1, 1, 99),))
            for seed in range(4):
                lvl = generate_level(random.Random(seed), 0, 6, up=True, down=True)
                dist = lvl.distances_from(*lvl.start)
                assert not (lvl.walkable & (dist == np.iinfo(np.int32).max)).any(), (name, seed)
                assert lvl.stairs and lvl.stairs_up, name
    finally:
        object.__setattr__(biome, "layouts", original)


def test_floors_persist_when_you_go_back_up():
    tl = Timeline(8)
    s = tl.state
    floor1 = s.level
    victim = s.monsters()[0]
    victim.hp = 1
    s.player.x, s.player.y = s.level.stairs
    tl.step(("stairs",))
    assert tl.state.floor == 2
    floor2 = tl.state.level
    p = tl.state.player
    p.x, p.y = floor2.stairs_up
    tl.sand = 0
    tl.step(("stairs",))
    s = tl.state
    assert s.floor == 1 and s.level is floor1
    assert (s.player.x, s.player.y) == floor1.stairs
    assert any(m.hp == 1 for m in s.monsters())  # same monsters, same wounds
    assert tl.sand == 0  # no free refill for revisiting


def test_whole_biome_generated_up_front_and_same_for_same_seed():
    a, b = Timeline(11).state, Timeline(11).state
    assert set(a.floors) == set(range(1, 11))
    for n in a.floors:
        assert np.array_equal(a.floors[n].level.tiles, b.floors[n].level.tiles)


def test_speed_fast_player_moves_twice_per_slow_monster_turn():
    tl = Timeline(3, "rogue")
    s = tl.state
    p = s.player
    p.stats["spd"] = 20  # twice normal speed
    assert p.move_time == 50
    goblin = s._make_monster("goblin", 1, (0, 0), 99)
    assert goblin.move_time == 100
    hunter = s._make_monster("hunter", 1, (0, 0), 98)
    assert hunter.attack_time > hunter.move_time > goblin.move_time


def test_two_handed_weapon_frees_off_hand():
    tl = Timeline(3, "warrior")
    _give(tl, "greatsword")
    assert tl.step(("equip", 0, "hand1")) is not None
    eq = tl.state.player.equipment
    assert eq["hand1"] == "greatsword" and "hand2" not in eq
    assert "buckler" in tl.state.player.inventory and "rusty_sword" in tl.state.player.inventory
    assert derived(tl.state.player)["attack_time"] == 150


def test_poison_stacks_and_bleed_scales_with_max_hp():
    tl = Timeline(3)
    s = tl.state
    p = s.player
    adder = s._make_monster("deathadder", 1, (p.x + 1, p.y), len(s.entities))
    s.entities.append(adder)
    from granth.game import _monster_attack
    s.player.stats["dex"] = 0
    for _ in range(3):
        _monster_attack(s, adder, p, [])
    assert p.poison == 9  # 3 + 3 + 3: each bite adds on top
    p.bleed = 2
    small = bleed_damage(p)
    p.stats["vit"] += 40
    assert bleed_damage(p) > small
