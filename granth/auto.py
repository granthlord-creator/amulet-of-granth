"""Auto-explore and auto-attack: helpers that pick the player's next step.

They only *choose* actions; the game still performs them one at a time, so
everything stays replayable and rewindable like normal moves.
"""

from __future__ import annotations

import numpy as np
import tcod

from .game import GameState, chebyshev


def visible_monsters(state: GameState) -> list:
    return [m for m in state.monsters() if state.visible[m.x, m.y]]


def _step_towards(state: GameState, dist: np.ndarray) -> tuple[int, int] | None:
    """The neighbouring step that goes downhill on a distance map."""
    p = state.player
    best, best_d = None, dist[p.x, p.y]
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == dy == 0:
                continue
            x, y = p.x + dx, p.y + dy
            if not state.level.in_bounds(x, y) or state.blocker_at(x, y) is not None:
                continue
            if dist[x, y] < best_d:
                best, best_d = (dx, dy), dist[x, y]
    return best


def explore_step(state: GameState, explored: np.ndarray, ignore_items: set) -> tuple:
    """Next auto-explore move.

    Returns ("move", dx, dy), or ("stop", reason). Walks to the nearest item
    you haven't stopped on yet, otherwise to the nearest unexplored area.
    """
    p = state.player
    if visible_monsters(state):
        return ("stop", "enemy")
    lvl = state.level
    if (p.x, p.y) in state.floor_items and (p.x, p.y) not in ignore_items:
        return ("stop", "item")
    walk = lvl.walkable & explored
    # Frontier: explored floor next to something never seen.
    unseen = ~explored
    near_unseen = np.zeros_like(unseen)
    near_unseen[1:, :] |= unseen[:-1, :]
    near_unseen[:-1, :] |= unseen[1:, :]
    near_unseen[:, 1:] |= unseen[:, :-1]
    near_unseen[:, :-1] |= unseen[:, 1:]
    goals = walk & near_unseen
    for t in state.floor_items:
        if explored[t] and t not in ignore_items:
            goals[t] = True
    if not goals.any():
        return ("stop", "done")
    cost = walk.astype(np.int32)
    dist = tcod.path.maxarray(walk.shape, dtype=np.int32)
    dist[goals] = 0
    tcod.path.dijkstra2d(dist, cost, 2, 3, out=dist)
    if dist[p.x, p.y] >= np.iinfo(np.int32).max:
        return ("stop", "done")
    step = _step_towards(state, dist)
    if step is None:
        return ("stop", "blocked")
    return ("move", *step)


def attack_step(state: GameState) -> tuple | None:
    """Attack the nearest visible enemy, or walk towards it. None if there's nobody."""
    p = state.player
    foes = visible_monsters(state)
    if not foes:
        return None
    lvl = state.level
    cost = lvl.walkable.astype(np.int8)
    for m in state.monsters():
        cost[m.x, m.y] = 0

    def path_len(m):
        if chebyshev(m, p) == 1:
            return 1, []
        c = cost.copy()
        c[m.x, m.y] = 1
        path = tcod.path.AStar(c, diagonal=1.41).get_path(p.x, p.y, m.x, m.y)
        return (len(path) if path else 10**6), path

    best = min(foes, key=lambda m: (path_len(m)[0], chebyshev(m, p)))
    n, path = path_len(best)
    if n == 1:
        return ("move", best.x - p.x, best.y - p.y)
    if not path:
        return None
    nx, ny = path[0]
    return ("move", nx - p.x, ny - p.y)
