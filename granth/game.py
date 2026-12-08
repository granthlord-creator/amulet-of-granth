"""Core turn-based game logic. No rendering here.

The whole simulation is deterministic: all randomness comes from
``GameState.rng`` (seeded), and the only way to change the world is
``perform(state, action)``. That is what makes rewinding and peeking into the
future possible (see ``timeline.py``).

Actions are small tuples so they can be saved as JSON. Most take a turn:
    ("move", dx, dy)            move or bump-attack
    ("wait",)
    ("pickup",)                 put the item underneath you in your bag
    ("descend",)                take the stairs down
    ("ability", name)           "cleave" | "second_wind"
    ("equip", inv_idx, slot)    wear an item from the bag (old item goes to the bag)
    ("unequip", slot, inv_idx)  take an item off into the bag (inv_idx -1 = first free)
    ("drop_slot", slot)         drop a worn item on the floor
Some are free (no turn passes, monsters don't move):
    ("inv_move", a, b)          rearrange the bag (swap two bag cells)
    ("slot_swap", a, b)         swap two worn items (both hands, both rings)
    ("drop_inv", idx)           drop an item from the bag on the floor
"""

from __future__ import annotations

import copy
import random
from dataclasses import dataclass, field

import numpy as np
import tcod

from .data import (BIOME_INDEX, CLASSES, FIXED_LOOT, FLOORS, INVENTORY_SIZE, ITEMS, LAST_FLOOR,
                   MONSTERS, SLOTS, STATS)
from .mapgen import STAIRS, Level, generate_level

Action = tuple

ABILITIES = {
    # name: (display name, cooldown in turns)
    "cleave": ("Cleave", 5),
    "second_wind": ("Second Wind", 20),
}
FREE_ACTIONS = {"inv_move", "slot_swap", "drop_inv"}

BASE_HP = 20
HP_PER_VIT = 4
BASE_CRIT = 5           # percent
MONSTER_CRIT = 5        # percent
BASE_SAND = 3
AWARE_RANGE = 7
LOOT_PER_FLOOR = 4
MONSTER_DROP_CHANCE = 0.12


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
    # Player only
    cls: str = ""
    stats: dict[str, int] = field(default_factory=dict)
    equipment: dict[str, str] = field(default_factory=dict)  # slot -> item key
    inventory: list[str | None] = field(default_factory=list)

    @property
    def is_player(self) -> bool:
        return self.kind == "player"

    @property
    def max_hp(self) -> int:
        return derived(self)["max_hp"] if self.is_player else self.base_max_hp

    @property
    def defense(self) -> int:
        return derived(self)["defense"] if self.is_player else self.base_defense


def derived(p: Entity) -> dict:
    """All of the player's numbers, from class stats plus gear."""
    st = dict(p.stats)
    gear_def = gear_hp = gear_elem = gear_sand = 0
    weapons = []
    for key in p.equipment.values():
        it = ITEMS[key]
        for s, v in it.stats.items():
            st[s] = st.get(s, 0) + v
        gear_def += it.defense
        gear_hp += it.max_hp
        gear_elem += it.elemental
        gear_sand += it.sand
        if it.kind == "weapon":
            weapons.append(it.attack)
    weapons.sort(reverse=True)
    # Best weapon counts fully, a second weapon adds half its damage.
    weapon_dmg = (weapons[0] + sum(w // 2 for w in weapons[1:])) if weapons else 1
    strength, vit, dex, intel = (max(0, st.get(s, 0)) for s in STATS)
    phys = weapon_dmg + strength // 2
    return {
        "str": strength, "vit": vit, "dex": dex, "int": intel,
        "max_hp": BASE_HP + HP_PER_VIT * vit + gear_hp,
        "weapon": weapon_dmg,
        "phys_min": phys, "phys_max": phys + 2,
        "elemental": intel // 2 + gear_elem,
        "defense": gear_def,
        "crit": min(50, BASE_CRIT + dex),
        "dodge": min(40, dex * 3 // 2),
        "max_sand": BASE_SAND + gear_sand,
    }


class GameState:
    """Everything that changes during play. ``level`` is never mutated."""

    def __init__(self, seed: int, cls: str = "warrior"):
        self.seed = seed
        self.rng = random.Random(seed)
        self.turn = 0
        self.kills = 0
        self.floor = 0
        self.won = False
        self.cooldowns: dict[str, int] = {k: 0 for k in ABILITIES}
        self.messages: list[str] = []
        c = CLASSES[cls]
        player = Entity(0, "player", "You", 0, 0, 1, 0, 0, 0, cls=cls, stats=dict(c.stats),
                        equipment=dict(c.gear), inventory=[None] * INVENTORY_SIZE)
        player.hp = player.max_hp
        self.entities: list[Entity] = [player]
        self.floor_items: dict[tuple[int, int], str] = {}
        self.level: Level
        self.visible: np.ndarray
        self._enter_floor(1)

    # ------------------------------------------------------------ floors
    def _enter_floor(self, n: int) -> None:
        self.floor = n
        spec = FLOORS[n - 1]
        self.level = generate_level(self.rng, BIOME_INDEX[spec.biome], stairs=n < LAST_FLOOR)
        lvl, rng = self.level, self.rng
        p = self.player
        p.x, p.y = lvl.room_center(0)
        self.entities = [p]
        self.floor_items = {}
        rooms = list(range(1, len(lvl.rooms)))
        keys, weights = zip(*spec.monsters)
        for i in rooms:
            rx, ry, rw, rh = lvl.rooms[i]
            for _ in range(rng.randint(1, 3)):
                for _attempt in range(20):
                    x, y = rng.randint(rx, rx + rw - 1), rng.randint(ry, ry + rh - 1)
                    if lvl.walkable[x, y] and self.blocker_at(x, y) is None and (x, y) != lvl.stairs:
                        self.spawn_monster(rng.choices(keys, weights)[0], x, y)
                        break
        for key, fl in FIXED_LOOT.items():
            if fl == n:
                far = max(rooms, key=lambda i: abs(lvl.room_center(i)[0] - p.x) + abs(lvl.room_center(i)[1] - p.y))
                self._drop_in_room(far, key)
        for i in rng.sample(rooms, min(LOOT_PER_FLOOR, len(rooms))):
            self._drop_in_room(i, self.random_loot())
        self.log(f"You enter the Ashen Halls, floor {n}.")
        self.update_fov()

    def random_loot(self) -> str:
        pool = [it for it in ITEMS.values() if not it.unique and it.min_floor <= self.floor]
        weights = [it.weight * (1 + it.min_floor) for it in pool]
        return self.rng.choices(pool, weights)[0].key

    def _drop_in_room(self, room: int, key: str) -> None:
        rx, ry, rw, rh = self.level.rooms[room]
        for _ in range(30):
            x, y = self.rng.randint(rx, rx + rw - 1), self.rng.randint(ry, ry + rh - 1)
            if self.level.walkable[x, y] and (x, y) not in self.floor_items and (x, y) != self.level.stairs:
                self.floor_items[(x, y)] = key
                return

    def drop_near(self, x: int, y: int, key: str) -> bool:
        """Put an item on the nearest free floor tile around (x, y)."""
        for r in range(0, 3):
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    tx, ty = x + dx, y + dy
                    if (self.level.in_bounds(tx, ty) and self.level.walkable[tx, ty]
                            and (tx, ty) not in self.floor_items and (tx, ty) != self.level.stairs):
                        self.floor_items[(tx, ty)] = key
                        return True
        return False

    def spawn_monster(self, key: str, x: int, y: int) -> Entity:
        t = MONSTERS[key]
        f = self.floor - 1
        hp = round(t.hp * (1 + 0.1 * f))
        e = Entity(len(self.entities), key, t.name, x, y, hp, hp, t.attack + f // 3, t.defense + f // 4)
        self.entities.append(e)
        return e

    # ---------------------------------------------------------------- queries
    @property
    def player(self) -> Entity:
        return self.entities[0]

    @property
    def max_sand(self) -> int:
        return derived(self.player)["max_sand"]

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
        return (self.turn, self.floor, self.rng.getstate(),
                tuple((e.x, e.y, e.hp, e.alive, e.aware, tuple(sorted(e.equipment.items())),
                       tuple(e.inventory)) for e in self.entities),
                tuple(sorted(self.floor_items.items())), tuple(sorted(self.cooldowns.items())))


def new_game(seed: int, cls: str = "warrior") -> GameState:
    return GameState(seed, cls)


# ====================================================================== rules
def chebyshev(a: Entity, b: Entity) -> int:
    return max(abs(a.x - b.x), abs(a.y - b.y))


def _kill(state: GameState, d: Entity, events: list) -> None:
    d.hp = 0
    d.alive = False
    events.append(("death", d.eid))
    if d.is_player:
        state.log("You have fallen...")
        return
    state.kills += 1
    state.log(f"The {d.name} is slain!")
    if state.rng.random() < MONSTER_DROP_CHANCE:
        key = state.random_loot()
        if state.drop_near(d.x, d.y, key):
            events.append(("loot", d.x, d.y))


def _player_attack(state: GameState, p: Entity, d: Entity, events: list, mult: float = 1.0) -> None:
    rng, st = state.rng, derived(p)
    crit = rng.random() * 100 < st["crit"]
    phys = max(1, int((st["phys_min"] + rng.randint(0, 2)) * mult) - d.defense)
    elem = st["elemental"]
    if crit:
        phys, elem = phys * 2, elem * 2
    d.hp -= phys + elem
    events.append(("hit", p.eid, d.eid, phys + elem, crit, elem))
    extra = f" (+{elem} elemental)" if elem else ""
    state.log(f"You hit the {d.name} for {phys + elem}{extra}{' CRIT!' if crit else ''}.")
    if d.hp <= 0:
        _kill(state, d, events)


def _monster_attack(state: GameState, m: Entity, p: Entity, events: list) -> None:
    rng, st = state.rng, derived(p)
    if rng.random() * 100 < st["dodge"]:
        events.append(("miss", m.eid, p.eid))
        state.log(f"You dodge the {m.name}.")
        return
    crit = rng.random() * 100 < MONSTER_CRIT
    dmg = max(1, m.base_attack + rng.randint(0, 2) - st["defense"])
    if crit:
        dmg *= 2
    p.hp -= dmg
    events.append(("hit", m.eid, p.eid, dmg, crit, 0))
    state.log(f"The {m.name} hits you for {dmg}{' (CRIT!)' if crit else ''}.")
    if p.hp <= 0:
        _kill(state, p, events)


def first_free(inv: list) -> int:
    for i, v in enumerate(inv):
        if v is None:
            return i
    return -1


def _clamp_hp(p: Entity) -> None:
    p.hp = min(p.hp, p.max_hp)


def perform(state: GameState, action: Action) -> list | None:
    """Apply the player's action and let the world respond.

    Returns a list of events for the renderer, or ``None`` if the action was
    invalid (in which case the state is untouched and no turn passes).
    """
    p = state.player
    if not p.alive or state.won:
        return None
    events: list = []
    kind = action[0]
    inv = p.inventory

    # ------------------------------------------------ free actions
    if kind == "inv_move":
        a, b = int(action[1]), int(action[2])
        if not (0 <= a < len(inv) and 0 <= b < len(inv)) or a == b or inv[a] is None:
            return None
        inv[a], inv[b] = inv[b], inv[a]
        return [("inv",)]
    if kind == "slot_swap":
        a, b = action[1], action[2]
        if a not in SLOTS or b not in SLOTS or a == b:
            return None
        ia, ib = p.equipment.get(a), p.equipment.get(b)
        if ia is None or b not in ITEMS[ia].slots or (ib and a not in ITEMS[ib].slots):
            return None
        p.equipment.pop(a, None)
        p.equipment.pop(b, None)
        p.equipment[b] = ia
        if ib:
            p.equipment[a] = ib
        return [("inv",)]
    if kind == "drop_inv":
        i = int(action[1])
        if not (0 <= i < len(inv)) or inv[i] is None:
            return None
        if not state.drop_near(p.x, p.y, inv[i]):
            return None
        state.log(f"You drop the {ITEMS[inv[i]].name}.")
        inv[i] = None
        return [("inv",)]

    # ------------------------------------------------ turn actions
    if kind == "move":
        dx, dy = int(action[1]), int(action[2])
        if max(abs(dx), abs(dy)) != 1:
            return None
        tx, ty = p.x + dx, p.y + dy
        if not state.level.in_bounds(tx, ty):
            return None
        target = state.blocker_at(tx, ty)
        if target is not None:
            _player_attack(state, p, target, events)
        elif state.level.walkable[tx, ty]:
            events.append(("move", p.eid, p.x, p.y))
            p.x, p.y = tx, ty
            if (tx, ty) in state.floor_items:
                state.log(f"You see a {ITEMS[state.floor_items[(tx, ty)]].name} here. [G] to pick up.")
            elif state.level.tiles[tx, ty] == STAIRS:
                state.log("Stairs lead down. [Enter] or click them to descend.")
        else:
            return None

    elif kind == "wait":
        events.append(("wait", p.eid))

    elif kind == "pickup":
        key = state.floor_items.get((p.x, p.y))
        i = first_free(inv)
        if key is None or i < 0:
            return None
        inv[i] = key
        del state.floor_items[(p.x, p.y)]
        events.append(("pickup", p.eid, key))
        state.log(f"You pick up the {ITEMS[key].name}.")

    elif kind == "descend":
        if state.level.tiles[p.x, p.y] != STAIRS:
            return None
        state.turn += 1
        state._enter_floor(state.floor + 1)
        return [("descend", state.floor)]

    elif kind == "equip":
        i, slot = int(action[1]), action[2]
        if not (0 <= i < len(inv)) or inv[i] is None or slot not in ITEMS[inv[i]].slots:
            return None
        key = inv[i]
        inv[i] = p.equipment.get(slot)
        p.equipment[slot] = key
        _clamp_hp(p)
        events.append(("equip", p.eid, key))
        state.log(f"You equip the {ITEMS[key].name}.")

    elif kind == "unequip":
        slot, i = action[1], int(action[2])
        if slot not in p.equipment:
            return None
        if i < 0:
            i = first_free(inv)
        if not (0 <= i < len(inv)) or inv[i] is not None:
            return None
        inv[i] = p.equipment.pop(slot)
        _clamp_hp(p)
        events.append(("unequip", p.eid, inv[i]))
        state.log(f"You take off the {ITEMS[inv[i]].name}.")

    elif kind == "drop_slot":
        slot = action[1]
        if slot not in p.equipment or not state.drop_near(p.x, p.y, p.equipment[slot]):
            return None
        key = p.equipment.pop(slot)
        _clamp_hp(p)
        events.append(("unequip", p.eid, key))
        state.log(f"You drop the {ITEMS[key].name}.")

    elif kind == "ability":
        name = action[1]
        if name not in ABILITIES or state.cooldowns[name] > 0:
            return None
        state.cooldowns[name] = ABILITIES[name][1] + 1  # +1: ticks down this turn
        if name == "cleave":
            events.append(("cleave", p.eid))
            targets = [m for m in state.monsters() if chebyshev(m, p) == 1]
            for m in targets:
                _player_attack(state, p, m, events, mult=1.25)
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
    if p.alive and state.floor == LAST_FLOOR and not state.monsters() and not state.won:
        state.won = True
        events.append(("won",))
        state.log("The Ashen Halls fall silent. You have conquered all 10 floors!")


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
            _monster_attack(state, m, p, events)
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
