"""Procedural level generation, loosely modelled on Dungeon Crawl Stone Soup.

DCSS builds a level in two passes: a *layout* builder carves the overall
shape (rooms, caves, a city, a cross...), picked from a weighted list that
each branch defines for its depth range; then hand-made *vaults* (small
set-pieces) are stamped on top. We do the same:

1. Pick a layout from the biome's weighted table (see ``data.BIOMES``).
2. Run the layout builder to carve floor out of solid rock.
3. Stamp a few of the biome's themed vaults into open floor.
4. Keep only the largest connected area, so everything is reachable.
5. Scatter the biome's sight-blocking obstacles and cosmetic decor.
6. Place up stairs (where you arrive) and down stairs (the far end).

Obstacles are only placed on tiles whose 8 neighbours are all open floor, so
a lone obstacle can never cut the map in two (movement is 8-directional).
"""

from __future__ import annotations

import random

import numpy as np
import tcod

from .data import BIOMES, VAULTS, Biome

WALL, FLOOR, OBSTACLE, STAIRS, STAIRS_UP = 0, 1, 2, 3, 4
DECOR_NONE, DECOR_ASH, DECOR_BONES, DECOR_CRACK, DECOR_SCORCH = 0, 1, 2, 3, 4

MAP_W, MAP_H = 64, 40


class Level:
    """Immutable-after-generation terrain. Arrays are indexed [x, y]."""

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.tiles = np.full((width, height), WALL, dtype=np.int8)
        self.biome = np.zeros((width, height), dtype=np.int8)
        self.variant = np.zeros((width, height), dtype=np.int8)  # cosmetic only
        self.decor = np.zeros((width, height), dtype=np.int8)    # cosmetic only
        self.layout = ""
        self.stairs: tuple[int, int] | None = None     # down
        self.stairs_up: tuple[int, int] | None = None
        self.start: tuple[int, int] = (0, 0)
        self.loot_spots: list[tuple[int, int]] = []     # from vaults
        self.monster_spots: list[tuple[int, int]] = []  # from vaults
        self.walkable = np.zeros((width, height), dtype=bool)
        self.transparent = np.zeros((width, height), dtype=bool)

    def finalize(self) -> None:
        self.walkable = np.isin(self.tiles, (FLOOR, STAIRS, STAIRS_UP))
        self.transparent = self.walkable.copy()

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def distances_from(self, x: int, y: int) -> np.ndarray:
        dist = tcod.path.maxarray((self.width, self.height), dtype=np.int32)
        dist[x, y] = 0
        tcod.path.dijkstra2d(dist, self.walkable.astype(np.int32), 2, 3, out=dist)
        return dist


# ===================================================================== builders
# Each builder carves FLOOR into a level that starts as solid WALL. They keep a
# one-tile wall border around the map.

def _rect(level, x, y, w, h):
    level.tiles[x:x + w, y:y + h] = FLOOR


def _ellipse(level, x, y, w, h):
    cx, cy = x + (w - 1) / 2, y + (h - 1) / 2
    for ix in range(x, x + w):
        for iy in range(y, y + h):
            if ((ix - cx) / (w / 2)) ** 2 + ((iy - cy) / (h / 2)) ** 2 <= 1.0:
                level.tiles[ix, iy] = FLOOR


def _corridor(level, rng, a, b):
    (x1, y1), (x2, y2) = a, b
    corner = (x2, y1) if rng.random() < 0.5 else (x1, y2)
    for (sx, sy), (ex, ey) in (((x1, y1), corner), (corner, (x2, y2))):
        level.tiles[min(sx, ex):max(sx, ex) + 1, min(sy, ey):max(sy, ey) + 1] = FLOOR


def build_rooms(level: Level, rng: random.Random) -> None:
    """Classic halls and round chambers joined by corridors."""
    W, H = level.width, level.height
    rooms = []
    for _ in range(250):
        if len(rooms) >= 13:
            break
        w, h = rng.randint(5, 12), rng.randint(4, 9)
        x, y = rng.randint(2, W - w - 2), rng.randint(2, H - h - 2)
        if any(x - 2 < rx + rw and rx - 2 < x + w and y - 2 < ry + rh and ry - 2 < y + h for rx, ry, rw, rh in rooms):
            continue
        rooms.append((x, y, w, h))
        (_ellipse if rng.random() < 0.3 else _rect)(level, x, y, w, h)
    centers = sorted((x + w // 2, y + h // 2) for x, y, w, h in rooms)
    for a, b in zip(centers, centers[1:]):
        _corridor(level, rng, a, b)
    for _ in range(3):
        a, b = rng.sample(centers, 2)
        _corridor(level, rng, a, b)


def _maze(level: Level, rng: random.Random, x0, y0, x1, y1, braid: float = 0.1) -> None:
    """Recursive-backtracker maze on odd coordinates inside a box (iterative)."""
    cells = [(x, y) for x in range(x0, x1 + 1, 2) for y in range(y0, y1 + 1, 2)]
    if not cells:
        return
    seen = {cells[0]}
    stack = [cells[0]]
    level.tiles[cells[0]] = FLOOR
    while stack:
        x, y = stack[-1]
        nbrs = [(x + dx, y + dy) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2))
                if x0 <= x + dx <= x1 and y0 <= y + dy <= y1 and (x + dx, y + dy) not in seen]
        if not nbrs:
            stack.pop()
            continue
        nx, ny = rng.choice(nbrs)
        level.tiles[(x + nx) // 2, (y + ny) // 2] = FLOOR
        level.tiles[nx, ny] = FLOOR
        seen.add((nx, ny))
        stack.append((nx, ny))
    # Knock out some walls so the maze has loops (less backtracking, more flanking)
    for x in range(x0 + 1, x1):
        for y in range(y0 + 1, y1):
            if level.tiles[x, y] == WALL and rng.random() < braid:
                if (level.tiles[x - 1, y] == FLOOR and level.tiles[x + 1, y] == FLOOR) or \
                        (level.tiles[x, y - 1] == FLOOR and level.tiles[x, y + 1] == FLOOR):
                    level.tiles[x, y] = FLOOR


def build_maze(level: Level, rng: random.Random) -> None:
    """A sprawling labyrinth with a few chambers cut into it."""
    W, H = level.width, level.height
    _maze(level, rng, 1, 1, W - 3 if (W - 3) % 2 else W - 4, H - 3 if (H - 3) % 2 else H - 4, braid=0.12)
    for _ in range(rng.randint(2, 4)):
        w, h = rng.randint(4, 7), rng.randint(3, 6)
        _rect(level, rng.randint(2, W - w - 2), rng.randint(2, H - h - 2), w, h)


def build_roguey(level: Level, rng: random.Random) -> None:
    """A 3x3 grid of cells, like the original Rogue. Some cells hold a room,
    some a room within a room, some a little maze, some just a junction."""
    W, H = level.width, level.height
    cols, rows = 3, 3
    cw, ch = (W - 2) // cols, (H - 2) // rows
    centers = {}
    for c in range(cols):
        for r in range(rows):
            bx, by = 1 + c * cw, 1 + r * ch
            kind = rng.choices(["room", "inner", "maze", "junction"], [6, 2, 1, 1])[0]
            if kind == "junction":
                cx, cy = bx + rng.randint(2, cw - 3), by + rng.randint(2, ch - 3)
                level.tiles[cx, cy] = FLOOR
                centers[(c, r)] = (cx, cy)
                continue
            w, h = rng.randint(6, cw - 3), rng.randint(5, ch - 3)
            x, y = bx + rng.randint(1, cw - w - 1), by + rng.randint(1, ch - h - 1)
            if kind == "maze":
                _maze(level, rng, x | 1, y | 1, x + w - 1, y + h - 1, braid=0.2)
                level.tiles[x + w // 2, y:y + h] = FLOOR  # a spine so it always connects
            else:
                _rect(level, x, y, w, h)
                if kind == "inner" and w >= 8 and h >= 7:
                    level.tiles[x + 2:x + w - 2, y + 2] = WALL
                    level.tiles[x + 2:x + w - 2, y + h - 3] = WALL
                    level.tiles[x + 2, y + 2:y + h - 2] = WALL
                    level.tiles[x + w - 3, y + 2:y + h - 2] = WALL
                    level.tiles[x + w // 2, y + 2] = FLOOR  # door
            centers[(c, r)] = (x + w // 2, y + h // 2)
    # Spanning connections between neighbouring cells, plus a couple of loops
    for c in range(cols):
        for r in range(rows):
            if c + 1 < cols and (r == 0 or rng.random() < 0.6):
                _corridor(level, rng, centers[(c, r)], centers[(c + 1, r)])
            if r + 1 < rows and (c == 0 or rng.random() < 0.6):
                _corridor(level, rng, centers[(c, r)], centers[(c, r + 1)])


def build_caves(level: Level, rng: random.Random) -> None:
    """Erratic natural caverns from a cellular automaton."""
    W, H = level.width, level.height
    grid = np.array([[rng.random() < 0.47 for _ in range(H)] for _ in range(W)])  # True = wall
    grid[0, :] = grid[-1, :] = grid[:, 0] = grid[:, -1] = True
    for _ in range(5):
        padded = np.pad(grid, 1, constant_values=True)
        n = sum(np.roll(np.roll(padded, dx, 0), dy, 1) for dx in (-1, 0, 1) for dy in (-1, 0, 1))[1:-1, 1:-1]
        grid = n >= 5
        grid[0, :] = grid[-1, :] = grid[:, 0] = grid[:, -1] = True
    level.tiles[~grid] = FLOOR


def build_drunkard(level: Level, rng: random.Random) -> None:
    """Twisting tunnels dug by several random walkers."""
    W, H = level.width, level.height
    target = int(W * H * 0.38)
    x, y = W // 2, H // 2
    dug = 0
    while dug < target:
        if rng.random() < 0.02:  # jump to a random dug tile and start a new walker
            xs, ys = np.nonzero(level.tiles == FLOOR)
            if len(xs):
                i = rng.randrange(len(xs))
                x, y = int(xs[i]), int(ys[i])
        dx, dy = rng.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
        x = min(max(2, x + dx), W - 3)
        y = min(max(2, y + dy), H - 3)
        for ox, oy in ((0, 0), (1, 0), (0, 1)) if rng.random() < 0.3 else ((0, 0),):
            if level.tiles[x + ox, y + oy] == WALL:
                level.tiles[x + ox, y + oy] = FLOOR
                dug += 1


def build_hall(level: Level, rng: random.Random) -> None:
    """A vast open octagonal hall with rows of pillars."""
    W, H = level.width, level.height
    m = rng.randint(6, 10)  # corner cut
    for x in range(2, W - 2):
        for y in range(2, H - 2):
            dx = min(x - 2, W - 3 - x)
            dy = min(y - 2, H - 3 - y)
            if dx + dy >= m:
                level.tiles[x, y] = FLOOR
    step = rng.choice((4, 5, 6))
    for x in range(8, W - 8, step):
        for y in range(7, H - 7, step):
            if rng.random() < 0.65:
                level.tiles[x, y] = OBSTACLE


def build_cross(level: Level, rng: random.Random) -> None:
    """A huge cross of varying width, with rooms tucked into the corners."""
    W, H = level.width, level.height
    hw, hh = rng.randint(4, 9), rng.randint(3, 6)
    level.tiles[2:W - 2, H // 2 - hh:H // 2 + hh] = FLOOR
    level.tiles[W // 2 - hw:W // 2 + hw, 2:H - 2] = FLOOR
    for cx, cy in ((W // 5, H // 5), (W * 4 // 5, H // 5), (W // 5, H * 4 // 5), (W * 4 // 5, H * 4 // 5)):
        if rng.random() < 0.75:
            w, h = rng.randint(6, 10), rng.randint(4, 7)
            _rect(level, cx - w // 2, cy - h // 2, w, h)
            _corridor(level, rng, (cx, cy), (W // 2, cy) if rng.random() < 0.5 else (cx, H // 2))


def build_city(level: Level, rng: random.Random) -> None:
    """A ruined walled town: open streets between hollow buildings with doors."""
    W, H = level.width, level.height
    level.tiles[2:W - 2, 2:H - 2] = FLOOR
    bw, bh = rng.randint(6, 9), rng.randint(5, 7)
    for x in range(4, W - bw - 3, bw + 3):
        for y in range(4, H - bh - 3, bh + 3):
            if rng.random() < 0.2:
                continue  # an empty plaza
            w, h = bw - rng.randint(0, 2), bh - rng.randint(0, 1)
            level.tiles[x:x + w, y:y + h] = WALL
            if rng.random() < 0.85:  # hollow, with a door
                level.tiles[x + 1:x + w - 1, y + 1:y + h - 1] = FLOOR
                side = rng.randrange(4)
                if side == 0:
                    level.tiles[x + w // 2, y] = FLOOR
                elif side == 1:
                    level.tiles[x + w // 2, y + h - 1] = FLOOR
                elif side == 2:
                    level.tiles[x, y + h // 2] = FLOOR
                else:
                    level.tiles[x + w - 1, y + h // 2] = FLOOR


BUILDERS = {
    "rooms": build_rooms, "maze": build_maze, "roguey": build_roguey, "caves": build_caves,
    "tunnels": build_drunkard, "hall": build_hall, "cross": build_cross, "city": build_city,
}


# ======================================================================= vaults
def _place_vaults(level: Level, rng: random.Random, biome: Biome, floor: int) -> None:
    pool = [v for v in biome.vaults if VAULTS[v].min_floor <= floor]
    if not pool:
        return
    for _ in range(rng.randint(1, 3)):
        vault = VAULTS[rng.choice(pool)]
        rows = list(vault.rows)
        if rng.random() < 0.5:
            rows = [r[::-1] for r in rows]
        if rng.random() < 0.5:
            rows = rows[::-1]
        vh, vw = len(rows), len(rows[0])
        for _attempt in range(60):
            x = rng.randint(2, level.width - vw - 3)
            y = rng.randint(2, level.height - vh - 3)
            # needs open floor underneath plus a one-tile margin all round
            if np.all(level.tiles[x - 1:x + vw + 1, y - 1:y + vh + 1] == FLOOR):
                for j, row in enumerate(rows):
                    for i, ch in enumerate(row):
                        tx, ty = x + i, y + j
                        level.tiles[tx, ty] = {"#": WALL, "P": OBSTACLE}.get(ch, FLOOR)
                        if ch == "$":
                            level.loot_spots.append((tx, ty))
                        elif ch == "M":
                            level.monster_spots.append((tx, ty))
                        elif ch == "b":
                            level.decor[tx, ty] = DECOR_BONES
                        elif ch == "a":
                            level.decor[tx, ty] = DECOR_ASH
                break


# ======================================================================= helpers
def _keep_largest_region(level: Level) -> None:
    open_ = level.tiles == FLOOR
    labels = np.zeros(open_.shape, dtype=np.int32)
    best, best_n, n = 0, 0, 0
    for x, y in zip(*np.nonzero(open_)):
        if labels[x, y]:
            continue
        n += 1
        stack = [(x, y)]
        labels[x, y] = n
        size = 0
        while stack:
            cx, cy = stack.pop()
            size += 1
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < level.width and 0 <= ny < level.height and open_[nx, ny] and not labels[nx, ny]:
                        labels[nx, ny] = n
                        stack.append((nx, ny))
        if size > best_n:
            best, best_n = n, size
    level.tiles[(labels != best) & open_] = WALL
    # Obstacles cut off from the main area become plain wall
    for x, y in zip(*np.nonzero(level.tiles == OBSTACLE)):
        if not np.any(labels[max(0, x - 1):x + 2, max(0, y - 1):y + 2] == best):
            level.tiles[x, y] = WALL
    level.loot_spots = [p for p in level.loot_spots if level.tiles[p] == FLOOR]
    level.monster_spots = [p for p in level.monster_spots if level.tiles[p] == FLOOR]


def _scatter(level: Level, rng: random.Random, biome: Biome, density: float) -> None:
    W, H = level.width, level.height
    for x in range(2, W - 2):
        for y in range(2, H - 2):
            if level.tiles[x, y] != FLOOR:
                continue
            if rng.random() < density and np.all(level.tiles[x - 1:x + 2, y - 1:y + 2] == FLOOR) \
                    and (x, y) not in level.loot_spots and (x, y) not in level.monster_spots:
                level.tiles[x, y] = OBSTACLE
            elif level.decor[x, y] == DECOR_NONE and rng.random() < biome.decor_density:
                level.decor[x, y] = rng.choice(biome.decor)


def generate_level(rng: random.Random, biome_idx: int = 0, floor: int = 1, up: bool = False,
                   down: bool = True, width: int = MAP_W, height: int = MAP_H) -> Level:
    biome = BIOMES[biome_idx]
    for _attempt in range(20):
        level = Level(width, height)
        level.biome[:] = biome_idx
        choices = [(name, w) for name, w, lo, hi in biome.layouts if lo <= floor <= hi]
        names, weights = zip(*choices)
        level.layout = rng.choices(names, weights)[0]
        BUILDERS[level.layout](level, rng)
        _place_vaults(level, rng, biome, floor)
        _keep_largest_region(level)
        if np.count_nonzero(level.tiles == FLOOR) >= 350:
            break
    density = biome.obstacle_density * (2 if level.layout in ("caves", "hall", "city", "cross") else 1)
    if level.layout == "maze":
        density = 0.0
    _scatter(level, rng, biome, density)

    # Stairs: arrive at a random spot, leave from the far end.
    xs, ys = np.nonzero(level.tiles == FLOOR)
    i = rng.randrange(len(xs))
    level.start = (int(xs[i]), int(ys[i]))
    if up:
        level.tiles[level.start] = STAIRS_UP
        level.stairs_up = level.start
    level.finalize()
    if down:
        dist = level.distances_from(*level.start)
        dist = np.where(level.tiles == FLOOR, dist, -1)
        far = np.argwhere(dist >= np.percentile(dist[dist >= 0], 90))
        fx, fy = (int(v) for v in far[rng.randrange(len(far))])
        level.tiles[fx, fy] = STAIRS
        level.stairs = (fx, fy)
        level.finalize()

    level.variant[:] = np.array([[rng.randrange(4) for _ in range(height)] for _ in range(width)], dtype=np.int8)
    return level
