"""Core guarantees the time-manipulation hook depends on."""

import random

import numpy as np
import tcod

from granth.game import new_game, perform
from granth.mapgen import FLOOR
from granth.timeline import MAX_SAND, Timeline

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
        lvl = new_game(seed).level
        p = new_game(seed).player
        dist = tcod.path.maxarray(lvl.tiles.shape, dtype=np.int32)
        dist[p.x, p.y] = 0
        tcod.path.dijkstra2d(dist, lvl.walkable.astype(np.int32), 1, 1, out=dist)
        unreachable = (lvl.tiles == FLOOR) & (dist == np.iinfo(np.int32).max)
        assert not unreachable.any(), f"seed {seed} has unreachable floor"


def test_sand_starts_full():
    assert Timeline(1).sand == MAX_SAND
