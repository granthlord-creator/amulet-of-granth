"""Core turn-based game logic. No rendering here.

The whole simulation is deterministic: all randomness comes from
``GameState.rng`` (seeded), and the only way to change the world is
``perform(state, action)``. That is what makes rewinding and peeking into the
future possible (see ``timeline.py``).

Actions are small tuples so they can be saved as JSON:
    ("move", dx, dy)   move or bump-attack
    ("wait",)
    ("pickup",)        equip the item underneath you
    ("ability", name)  "cleave" | "second_wind"
"""

from __future__ import annotations

import copy
import random
from dataclasses import dataclass, field

import numpy as np
import tcod

from .data import BIOMES, FIXED_LOOT, ITEMS, MONSTERS, RANDOM_LOOT
from .mapgen import Level, generate_level

Action = tuple

ABILITIES = {
    # name: (display name, cooldown in turns)
    "cleave": ("Cleave", 5),
    "second_wind": ("Second Wind", 20),
}

PLAYER_BASE_HP = 50
PLAYER_BASE_ATTACK = 3
CRIT_CHANCE = 0.12        # player crits
MONSTER_CRIT_CHANCE = 0.05
MISS_CHANCE = 0.08
AWARE_RANGE = 7


@dataclass
class Entity:
    eid: int
    kind: str  # "player" or a monster key
    name: str
    x: int
    y: int
    hp: int
    base_max_hp: int
    base_attack: int
    base_defense: int
    alive: bool = True
    aware: bool = False
    equipment: dict[str, str] = field(default_factory=dict)  # slot -> item key

    @property
    def is_player(self) -> bool:
        return self.kind == "player"

    @property
    def max_hp(self) -> int:
        return self.base_max_hp + sum(ITEMS[k].max_hp for k in self.equipment.values())

    @property
    def attack(self) -> int:
        return self.base_attack + sum(ITEMS[k].attack for k in self.equipment.values())

    @property
    def defense(self) -> int:
        return self.base_defense + sum(ITEMS[k].defense for k in self.equipment.values())


class GameState:
    """Everything that changes during play. ``level`` is shared, never mutated."""

    def __init__(self, seed: int):
        self.seed = seed
        self.rng = random.Random(seed)
        self.level: Level = generate_level(self.rng)
        self.turn = 0
        self.kills = 0
        self.entities: list[Entity] = []
        self.floor_items: dict[tuple[int, int], str] = {}
        self.cooldowns: dict[str, int] = {k: 0 for k in ABILITIES}
        self.messages: list[str] = []
        self.visible = np.zeros((self.level.width, self.level.height), dtype=bool)
        self._populate()
        self.update_fov()

    # ------------------------------------------------------------------ setup
    def _populate(self) -> None:
        lvl, rng = self.level, self.rng
        px, py = lvl.room_center(0)
        self.entities.append(Entity(0, "player", "You", px, py, PLAYER_BASE_HP, PLAYER_BASE_HP,
                                    PLAYER_BASE_ATTACK, 0,
                                    equipment={"weapon": "rusty_sword", "armor": "jerkin"}))
        rooms = list(range(1, len(lvl.rooms)))
        for i in rooms:
            rx, ry, rw, rh = lvl.rooms[i]
            for _ in range(rng.randint(1, 3)):
                for _attempt in range(20):
                    x, y = rng.randint(rx, rx + rw - 1), rng.randint(ry, ry + rh - 1)
                    if lvl.walkable[x, y] and self.blocker_at(x, y) is None:
                        biome = BIOMES[lvl.biome[x, y]]
                        keys, weights = zip(*biome.monsters)
                        self.spawn_monster(rng.choices(keys, weights)[0], x, y)
                        break
        # Fixed uniques go in the room furthest from the start; random loot
        # is scattered elsewhere.
        far_room = max(rooms, key=lambda i: abs(lvl.room_center(i)[0] - px) + abs(lvl.room_center(i)[1] - py))
        for key in FIXED_LOOT:
            self._drop_in_room(far_room, key)
        for i in rng.sample(rooms, min(5, len(rooms))):
            self._drop_in_room(i, rng.choice(RANDOM_LOOT))

    def _drop_in_room(self, room: int, key: str) -> None:
        rx, ry, rw, rh = self.level.rooms[room]
        for _ in range(30):
            x, y = self.rng.randint(rx, rx + rw - 1), self.rng.randint(ry, ry + rh - 1)
            if self.level.walkable[x, y] and (x, y) not in self.floor_items:
                self.floor_items[(x, y)] = key
                return

    def spawn_monster(self, key: str, x: int, y: int) -> Entity:
        t = MONSTERS[key]
        e = Entity(len(self.entities), key, t.name, x, y, t.hp, t.hp, t.attack, t.defense)
        self.entities.append(e)
        return e

    # ---------------------------------------------------------------- queries
    @property
    def player(self) -> Entity:
        return self.entities[0]

    def monsters(self) -> list[Entity]:
        return [e for e in self.entities[1:] if e.alive]

    def blocker_at(self, x: int, y: int) -> Entity | None:
        for e in self.entities:
            if e.alive and e.x == x and e.y == y:
                return e
        return None

    def update_fov(self) -> None:
        p = self.player
        # radius=0 means unlimited: you see everything not behind walls or obstacles.
        self.visible = tcod.map.compute_fov(self.level.transparent, (p.x, p.y), radius=0,
                                            light_walls=True,
                                            algorithm=tcod.constants.FOV_SYMMETRIC_SHADOWCAST)

    def log(self, msg: str) -> None:
        self.messages.append(msg)
        if len(self.messages) > 50:
            del self.messages[:-50]

    def clone(self) -> "GameState":
        """Deep copy that shares the (immutable) level."""
        return copy.deepcopy(self, memo={id(self.level): self.level})

    def fingerprint(self) -> tuple:
        """Compact summary used to check two states are identical."""
        return (self.turn, self.rng.getstate(),
                tuple((e.x, e.y, e.hp, e.alive, e.aware, tuple(sorted(e.equipment.items())))
                      for e in self.entities),
                tuple(sorted(self.floor_items.items())), tuple(sorted(self.cooldowns.items())))


def new_game(seed: int) -> GameState:
    return GameState(seed)


# ====================================================================== rules
def chebyshev(a: Entity, b: Entity) -> int:
    return max(abs(a.x - b.x), abs(a.y - b.y))


def _attack(state: GameState, a: Entity, d: Entity, events: list, mult: float = 1.0) -> None:
    rng = state.rng
    if not a.is_player and rng.random() < MISS_CHANCE:
        events.append(("miss", a.eid, d.eid))
        return
    crit = rng.random() < (CRIT_CHANCE if a.is_player else MONSTER_CRIT_CHANCE)
    dmg = max(1, int((a.attack + rng.randint(0, 2)) * mult) - d.defense)
    if crit:
        dmg *= 2
    d.hp -= dmg
    events.append(("hit", a.eid, d.eid, dmg, crit))
    if a.is_player:
        state.log(f"You hit the {d.name} for {dmg}{' (CRIT!)' if crit else ''}.")
    else:
        state.log(f"The {a.name} hits you for {dmg}{' (CRIT!)' if crit else ''}.")
    if d.hp <= 0:
        d.hp = 0
        d.alive = False
        events.append(("death", d.eid))
        if d.is_player:
            state.log("You have fallen...")
        else:
            state.kills += 1
            state.log(f"The {d.name} is slain!")


def perform(state: GameState, action: Action) -> list | None:
    """Apply the player's action and let the world respond.

    Returns a list of events for the renderer, or ``None`` if the action was
    invalid (in which case the state is untouched and no turn passes).
    """
    p = state.player
    if not p.alive:
        return None
    events: list = []
    kind = action[0]

    if kind == "move":
        dx, dy = int(action[1]), int(action[2])
        if max(abs(dx), abs(dy)) != 1:
            return None
        tx, ty = p.x + dx, p.y + dy
        if not state.level.in_bounds(tx, ty):
            return None
        target = state.blocker_at(tx, ty)
        if target is not None:
            _attack(state, p, target, events)
        elif state.level.walkable[tx, ty]:
            events.append(("move", p.eid, p.x, p.y))
            p.x, p.y = tx, ty
            if (tx, ty) in state.floor_items:
                state.log(f"You see a {ITEMS[state.floor_items[(tx, ty)]].name} here. [G] to equip.")
        else:
            return None

    elif kind == "wait":
        events.append(("wait", p.eid))

    elif kind == "pickup":
        key = state.floor_items.get((p.x, p.y))
        if key is None:
            return None
        item = ITEMS[key]
        old = p.equipment.get(item.slot)
        p.equipment[item.slot] = key
        if old:
            state.floor_items[(p.x, p.y)] = old
        else:
            del state.floor_items[(p.x, p.y)]
        p.hp = min(p.hp, p.max_hp)
        events.append(("equip", p.eid, key))
        state.log(f"You equip the {item.name}.")

    elif kind == "ability":
        name = action[1]
        if name not in ABILITIES or state.cooldowns[name] > 0:
            return None
        state.cooldowns[name] = ABILITIES[name][1] + 1  # +1: ticks down this turn
        if name == "cleave":
            events.append(("cleave", p.eid))
            targets = [m for m in state.monsters() if chebyshev(m, p) == 1]
            for m in targets:
                _attack(state, p, m, events, mult=1.25)
            if not targets:
                state.log("You cleave the empty air.")
        elif name == "second_wind":
            heal = max(1, p.max_hp * 35 // 100)
            heal = min(heal, p.max_hp - p.hp)
            p.hp += heal
            events.append(("heal", p.eid, heal))
            state.log(f"Second wind! You recover {heal} HP.")
    else:
        return None

    _end_turn(state, events)
    return events


def _end_turn(state: GameState, events: list) -> None:
    for k in state.cooldowns:
        state.cooldowns[k] = max(0, state.cooldowns[k] - 1)
    state.update_fov()
    _monsters_act(state, events)
    state.turn += 1
    p = state.player
    if p.alive and state.turn % 10 == 0 and p.hp < p.max_hp:
        p.hp += 1


def _monsters_act(state: GameState, events: list) -> None:
    p = state.player
    lvl = state.level
    for m in state.monsters():
        if not p.alive:
            break
        if not m.aware:
            if state.visible[m.x, m.y] and chebyshev(m, p) <= AWARE_RANGE:
                m.aware = True
                events.append(("notice", m.eid))
            else:
                continue
        if chebyshev(m, p) <= 1:
            _attack(state, m, p, events)
            continue
        cost = lvl.walkable.astype(np.int8)
        for o in state.monsters():
            if o is not m:
                cost[o.x, o.y] = 0
        path = tcod.path.AStar(cost, diagonal=1.41).get_path(m.x, m.y, p.x, p.y)
        if path:
            nx, ny = path[0]
            if state.blocker_at(nx, ny) is None:
                events.append(("move", m.eid, m.x, m.y))
                m.x, m.y = nx, ny
