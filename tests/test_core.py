"""Core guarantees the time-manipulation hook depends on."""

import random

import numpy as np
import tcod

from granth.game import new_game, perform
from granth.mapgen import FLOOR
from granth.data import CLASSES, ITEMS
from granth.game import derived
from granth.mapgen import STAIRS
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
        unreachable = ((lvl.tiles == FLOOR) | (lvl.tiles == STAIRS)) & (dist == np.iinfo(np.int32).max)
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
