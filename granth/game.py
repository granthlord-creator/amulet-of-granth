"""Core turn-based game logic. No rendering here.

The whole simulation is deterministic: all randomness comes from seeded RNGs
inside ``GameState``, and the only way to change the world is
``perform(state, action)``. That is what makes rewinding and peeking into the
future possible (see ``timeline.py``).

**Time and speed.** Every action costs time. A move takes ``1000 / speed``
time units (speed 10 = 100 units, one "turn"); an attack takes that times the
weapon's attack time (a dagger is 75%, a greatsword 150%). After you act, the
world advances by that much time: each monster banks the time as energy and
acts whenever it has saved up enough for its own move or attack. So a fast
rogue can step in, stab and step out while a slow Hunter is still winding up,
and a Deathadder gets the jump on a normal-speed warrior. Poison, bleeding,
cooldowns and regeneration tick every 100 time units.

**Floors persist.** Each biome is generated in one go the first time you
enter it (all its floors, each from its own seed), and every floor keeps its
monsters and items while you're away. Walking back up the stairs puts you
back on the same floor, exactly as you left it.

Actions are small tuples so they can be saved as JSON. Most take time:
    ("move", dx, dy)            move or bump-attack
    ("wait",)
    ("pickup",)                 put the item underneath you in your bag
    ("stairs",)                 take the stairs you're standing on (up or down)
    ("ability", name)           "cleave" | "second_wind"
    ("equip", inv_idx, slot)    wear an item from the bag (old item goes to the bag)
    ("unequip", slot, inv_idx)  take an item off into the bag (inv_idx -1 = first free)
    ("drop_slot", slot)         drop a worn item on the floor
Some are free (no time passes):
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

from .data import (BIOME_INDEX, BIOMES, CLASSES, FIXED_LOOT, FLOORS, GROUPS, INVENTORY_SIZE, ITEMS, LAST_FLOOR,
                   MONSTERS, NORMAL_SPEED, SLOTS, STATS)
from .mapgen import STAIRS, STAIRS_UP, Level, generate_level

Action = tuple

ABILITIES = {
    # name: (display name, cooldown in turns)
    "cleave": ("Cleave", 5),
    "second_wind": ("Second Wind", 20),
}
FREE_ACTIONS = {"inv_move", "slot_swap", "drop_inv"}

TICK = 100              # time units per "turn"
BASE_HP = 10
HP_PER_VIT = 2
BASE_CRIT = 5           # percent
MONSTER_CRIT = 5        # percent
BASE_SAND = 3
AWARE_RANGE = 7
REGEN_EVERY = 20        # turns per 1 HP
LOOT_PER_FLOOR = 2
MONSTER_DROP_CHANCE = 0.05
POISON_TURNS = 5
BLEED_TURNS = 6
BLEED_PCT = 4           # % of max HP per stack per turn
BLEED_MAX_STACKS = 4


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
    energy: int = 0
    # Status effects
    poison: int = 0       # damage per turn
    poison_t: int = 0     # turns left
    bleed: int = 0        # stacks
    bleed_t: int = 0
    # Player only
    cls: str = ""
    stats: dict[str, int] = field(default_factory=dict)
    equipment: dict[str, str] = field(default_factory=dict)  # slot -> item key
    inventory: list[str | None] = field(default_factory=list)

    @property
    def is_player(self) -> bool:
        return self.kind == "player"

    @property
    def template(self):
        return MONSTERS[self.kind]

    @property
    def max_hp(self) -> int:
        return derived(self)["max_hp"] if self.is_player else self.base_max_hp

    @property
    def defense(self) -> int:
        return derived(self)["defense"] if self.is_player else self.base_defense

    @property
    def speed(self) -> int:
        return derived(self)["spd"] if self.is_player else self.template.speed

    @property
    def move_time(self) -> int:
        return 1000 // max(1, self.speed)

    @property
    def attack_time(self) -> int:
        pct = derived(self)["attack_time"] if self.is_player else self.template.attack_time
        return self.move_time * pct // 100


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
            weapons.append(it)
    weapons.sort(key=lambda w: w.attack, reverse=True)
    # Best weapon counts fully, a second weapon adds half its damage.
    weapon_dmg = (weapons[0].attack + sum(w.attack // 2 for w in weapons[1:])) if weapons else 1
    attack_time = max((w.attack_time for w in weapons), default=100)  # the slowest weapon sets the pace
    strength, vit, dex, intel = (max(0, st.get(s, 0)) for s in ("str", "vit", "dex", "int"))
    spd = max(3, st.get("spd", NORMAL_SPEED))
    phys = weapon_dmg + strength // 2
    return {
        "str": strength, "vit": vit, "dex": dex, "int": intel, "spd": spd,
        "max_hp": BASE_HP + HP_PER_VIT * vit + gear_hp,
        "weapon": weapon_dmg,
        "attack_time": attack_time,
        "phys_min": phys, "phys_max": phys + 2,
        "elemental": intel // 2 + gear_elem,
        "defense": gear_def,
        "crit": min(50, BASE_CRIT + dex),
        "dodge": min(40, dex * 3 // 2),
        "max_sand": BASE_SAND + gear_sand,
    }


@dataclass
class FloorData:
    level: Level
    monsters: list[Entity]
    items: dict[tuple[int, int], str]
    name: str


class GameState:
    """Everything that changes during play. Levels are never mutated."""

    def __init__(self, seed: int, cls: str = "warrior"):
        self.seed = seed
        self.rng = random.Random(seed)  # combat and drops
        self.time = 0
        self.tick_acc = 0
        self.ticks = 0
        self.kills = 0
        self.floor = 0
        self.won = False
        self.visited: set[int] = set()
        self.cooldowns: dict[str, int] = {k: 0 for k in ABILITIES}
        self.messages: list[str] = []
        c = CLASSES[cls]
        player = Entity(0, "player", "You", 0, 0, 1, 0, 0, 0, cls=cls, stats=dict(c.stats),
                        equipment=dict(c.gear), inventory=[None] * INVENTORY_SIZE)
        player.hp = player.max_hp
        self.entities: list[Entity] = [player]
        self.floor_items: dict[tuple[int, int], str] = {}
        self.floors: dict[int, FloorData] = {}
        self.level: Level
        self.visible: np.ndarray
        self._go_to_floor(1, arrive_by="down")

    @property
    def turn(self) -> int:
        return self.time // TICK

    # ------------------------------------------------------------ floors
    def _generate_biome(self, biome_key: str) -> None:
        """Generate every floor of a biome at once, each from its own seed."""
        for n, spec in enumerate(FLOORS, start=1):
            if spec.biome != biome_key or n in self.floors:
                continue
            rng = random.Random(f"{self.seed}:floor:{n}")
            lvl = generate_level(rng, BIOME_INDEX[spec.biome], n, up=n > 1, down=n < LAST_FLOOR)
            biome = BIOMES[BIOME_INDEX[spec.biome]]
            fd = FloorData(lvl, [], {}, biome.layout_names.get(lvl.layout, biome.name))
            self._populate(fd, n, spec, rng)
            self.floors[n] = fd

    def _populate(self, fd: FloorData, n: int, spec, rng: random.Random) -> None:
        lvl = fd.level
        dist = lvl.distances_from(*lvl.start)
        far = [(int(x), int(y)) for x, y in zip(*np.nonzero(lvl.walkable & (dist >= 20) & (dist < 10**8)))]
        far = [p for p in far if p != lvl.stairs and p != lvl.stairs_up]
        rng.shuffle(far)
        taken: set[tuple[int, int]] = set()

        def free_near(x, y):
            for r in range(0, 4):
                for dx in range(-r, r + 1):
                    for dy in range(-r, r + 1):
                        p = (x + dx, y + dy)
                        if lvl.in_bounds(*p) and lvl.walkable[p] and p not in taken and dist[p] >= 12 \
                                and p != lvl.stairs and p != lvl.stairs_up:
                            return p
            return None

        def spawn(key, x, y):
            for member in GROUPS.get(key, (key,)):
                p = free_near(x, y)
                if p:
                    taken.add(p)
                    fd.monsters.append(self._make_monster(member, n, p, len(fd.monsters) + 1))

        count = max(8, min(22, np.count_nonzero(lvl.walkable) // 55))
        keys, weights = zip(*spec.monsters)
        for p in far[:count]:
            spawn(rng.choices(keys, weights)[0], *p)
        for p in lvl.monster_spots:
            spawn(rng.choices(keys, weights)[0], *p)
        for key, chance in spec.rare:
            if rng.random() < chance and far:
                spawn(key, *far[rng.randrange(len(far))])
        # Loot: a little lying around, vault treasure, fixed uniques.
        spots = [p for p in far[count:] if p not in taken]
        for key, fl in FIXED_LOOT.items():
            if fl == n and spots:
                fd.items[spots.pop()] = key
        for p in lvl.loot_spots:
            if rng.random() < 0.6:
                fd.items[p] = self.random_loot(n, rng)
        for _ in range(LOOT_PER_FLOOR):
            if spots:
                fd.items[spots.pop()] = self.random_loot(n, rng)

    def _make_monster(self, key: str, floor: int, pos, eid: int) -> Entity:
        t = MONSTERS[key]
        f = floor - 1
        hp = round(t.hp * (1 + 0.1 * f))
        return Entity(eid, key, t.name, pos[0], pos[1], hp, hp, t.attack + f // 3, t.defense + f // 4)

    def _go_to_floor(self, n: int, arrive_by: str) -> bool:
        """Leave the current floor (keeping it as it is) and enter floor n."""
        if self.floor:
            fd = self.floors[self.floor]
            fd.monsters = self.entities[1:]
            fd.items = self.floor_items
        if n not in self.floors:
            self._generate_biome(FLOORS[n - 1].biome)
        fd = self.floors[n]
        self.floor = n
        self.level = fd.level
        p = self.player
        p.x, p.y = fd.level.stairs if arrive_by == "up" else fd.level.start
        self.entities = [p] + fd.monsters
        for m in fd.monsters:
            m.energy = 0
        self.floor_items = fd.items
        first = n not in self.visited
        self.visited.add(n)
        self.log(f"Floor {n}: {fd.name}." if first else f"You return to floor {n}.")
        self.update_fov()
        return first

    def random_loot(self, floor: int, rng: random.Random | None = None) -> str:
        rng = rng or self.rng
        pool = [it for it in ITEMS.values() if not it.unique and it.min_floor <= floor]
        weights = [it.weight * (1 + it.min_floor) for it in pool]
        return rng.choices(pool, weights)[0].key

    def drop_near(self, x: int, y: int, key: str) -> bool:
        """Put an item on the nearest free floor tile around (x, y)."""
        lvl = self.level
        for r in range(0, 3):
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    tx, ty = x + dx, y + dy
                    if (lvl.in_bounds(tx, ty) and lvl.walkable[tx, ty] and (tx, ty) not in self.floor_items
                            and lvl.tiles[tx, ty] not in (STAIRS, STAIRS_UP)):
                        self.floor_items[(tx, ty)] = key
                        return True
        return False

    # ---------------------------------------------------------------- queries
    @property
    def player(self) -> Entity:
        return self.entities[0]

    @property
    def max_sand(self) -> int:
        return derived(self.player)["max_sand"]

    @property
    def floor_name(self) -> str:
        return self.floors[self.floor].name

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
        """Deep copy that shares the (immutable) levels."""
        memo = {id(fd.level): fd.level for fd in self.floors.values()}
        return copy.deepcopy(self, memo=memo)

    def fingerprint(self) -> tuple:
        """Compact summary used to check two states are identical."""
        floors = tuple((n, tuple((m.x, m.y, m.hp, m.alive) for m in fd.monsters), tuple(sorted(fd.items.items())))
                       for n, fd in sorted(self.floors.items()) if n != self.floor)
        return (self.time, self.floor, self.rng.getstate(),
                tuple((e.x, e.y, e.hp, e.alive, e.aware, e.energy, e.poison, e.poison_t, e.bleed, e.bleed_t,
                       tuple(sorted(e.equipment.items())), tuple(e.inventory)) for e in self.entities),
                tuple(sorted(self.floor_items.items())), tuple(sorted(self.cooldowns.items())), floors)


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
        key = state.random_loot(state.floor)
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
    d.aware = True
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
    t = m.template
    crit = rng.random() * 100 < MONSTER_CRIT
    dmg = max(1, m.base_attack + rng.randint(0, 2) - st["defense"])
    if crit:
        dmg *= 2
    p.hp -= dmg
    events.append(("hit", m.eid, p.eid, dmg, crit, 0))
    state.log(f"The {m.name} hits you for {dmg}{' (CRIT!)' if crit else ''}.")
    if t.poison:
        p.poison += t.poison
        p.poison_t = POISON_TURNS
        events.append(("status", p.eid, "poison", p.poison))
        state.log(f"You are poisoned! ({p.poison} per turn)")
    if t.bleed:
        p.bleed = min(BLEED_MAX_STACKS, p.bleed + t.bleed)
        p.bleed_t = BLEED_TURNS
        events.append(("status", p.eid, "bleed", p.bleed))
        state.log(f"You are bleeding! ({bleed_damage(p)} per turn)")
    if p.hp <= 0:
        _kill(state, p, events)


def bleed_damage(e: Entity) -> int:
    return max(1, e.max_hp * BLEED_PCT * e.bleed // 100) if e.bleed else 0


def first_free(inv: list) -> int:
    for i, v in enumerate(inv):
        if v is None:
            return i
    return -1


def _clamp_hp(p: Entity) -> None:
    p.hp = min(p.hp, p.max_hp)


def _equip(state: GameState, p: Entity, inv_i: int, slot: str) -> bool:
    """Equip bag cell inv_i into slot, handling two-handed weapons. Returns False if impossible."""
    inv = p.inventory
    key = inv[inv_i]
    it = ITEMS[key]
    displaced = []  # items that must go to the bag besides the one in `slot`
    if it.two_handed and "hand2" in p.equipment:
        displaced.append("hand2")
    if slot == "hand2" and "hand1" in p.equipment and ITEMS[p.equipment["hand1"]].two_handed:
        displaced.append("hand1")
    free = [i for i, v in enumerate(inv) if v is None]
    if len(displaced) > len(free):
        return False
    inv[inv_i] = p.equipment.get(slot)
    p.equipment[slot] = key
    for s in displaced:
        inv[free.pop(0)] = p.equipment.pop(s)
    return True


def perform(state: GameState, action: Action) -> list | None:
    """Apply the player's action and let the world respond.

    Returns a list of events for the renderer, or ``None`` if the action was
    invalid (in which case the state is untouched and no time passes).
    """
    p = state.player
    if not p.alive or state.won:
        return None
    events: list = []
    kind = action[0]
    inv = p.inventory
    cost = p.move_time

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

    # ------------------------------------------------ timed actions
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
            cost = p.attack_time
        elif state.level.walkable[tx, ty]:
            events.append(("move", p.eid, p.x, p.y))
            p.x, p.y = tx, ty
            tile = state.level.tiles[tx, ty]
            if (tx, ty) in state.floor_items:
                state.log(f"You see a {ITEMS[state.floor_items[(tx, ty)]].name} here. [G] to pick up.")
            elif tile == STAIRS:
                state.log("Stairs lead down. [Enter] or click them to descend.")
            elif tile == STAIRS_UP:
                state.log("Stairs lead up. [Enter] or click them to climb.")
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

    elif kind in ("stairs", "descend"):
        tile = state.level.tiles[p.x, p.y]
        if tile == STAIRS:
            target, arrive = state.floor + 1, "down"
        elif tile == STAIRS_UP:
            target, arrive = state.floor - 1, "up"
        else:
            return None
        state.time += cost
        first = state._go_to_floor(target, arrive)
        return [("floor", state.floor, first)]

    elif kind == "equip":
        i, slot = int(action[1]), action[2]
        if not (0 <= i < len(inv)) or inv[i] is None or slot not in ITEMS[inv[i]].slots:
            return None
        key = inv[i]
        if not _equip(state, p, i, slot):
            return None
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
        state.cooldowns[name] = ABILITIES[name][1]
        if name == "cleave":
            events.append(("cleave", p.eid))
            targets = [m for m in state.monsters() if chebyshev(m, p) == 1]
            for m in targets:
                _player_attack(state, p, m, events, mult=1.25)
            if not targets:
                state.log("You cleave the empty air.")
            cost = p.attack_time
        elif name == "second_wind":
            heal = max(1, p.max_hp * 35 // 100)
            heal = min(heal, p.max_hp - p.hp)
            p.hp += heal
            events.append(("heal", p.eid, heal))
            state.log(f"Second wind! You recover {heal} HP.")
    else:
        return None

    _advance(state, cost, events)
    return events


def _advance(state: GameState, cost: int, events: list) -> None:
    """Let `cost` time units pass: status effects tick, monsters spend energy."""
    p = state.player
    state.time += cost
    state.update_fov()
    state.tick_acc += cost
    while state.tick_acc >= TICK and p.alive:
        state.tick_acc -= TICK
        _tick(state, events)
    for m in state.monsters():
        if not p.alive:
            break
        m.energy += cost
        if not m.aware:
            if state.visible[m.x, m.y] and chebyshev(m, p) <= AWARE_RANGE:
                m.aware = True
                events.append(("notice", m.eid))
            else:
                m.energy = min(m.energy, m.move_time)
                continue
        while p.alive and m.alive:
            need = m.attack_time if chebyshev(m, p) <= 1 else m.move_time
            if m.energy < need:
                break
            m.energy -= need
            _monster_act(state, m, events)
    if p.alive and state.floor == LAST_FLOOR and not state.monsters() and not state.won:
        state.won = True
        events.append(("won",))
        state.log("The Ashen Halls fall silent. You have conquered all 10 floors!")


def _tick(state: GameState, events: list) -> None:
    """One turn's worth of slow effects on the player."""
    p = state.player
    state.ticks += 1
    for k in state.cooldowns:
        state.cooldowns[k] = max(0, state.cooldowns[k] - 1)
    if p.poison_t > 0:
        dmg = p.poison
        p.hp -= dmg
        p.poison_t -= 1
        events.append(("dot", p.eid, dmg, "poison"))
        if p.poison_t == 0:
            p.poison = 0
            state.log("The poison wears off.")
    if p.bleed_t > 0 and p.hp > 0:
        dmg = bleed_damage(p)
        p.hp -= dmg
        p.bleed_t -= 1
        events.append(("dot", p.eid, dmg, "bleed"))
        if p.bleed_t == 0:
            p.bleed = 0
            state.log("Your wounds close.")
    if p.hp <= 0:
        state.log("You succumb to your wounds.")
        _kill(state, p, events)
        return
    if state.ticks % REGEN_EVERY == 0 and p.hp < p.max_hp and not p.poison_t and not p.bleed_t:
        p.hp += 1


def _monster_act(state: GameState, m: Entity, events: list) -> None:
    p = state.player
    if chebyshev(m, p) <= 1:
        _monster_attack(state, m, p, events)
        return
    cost = state.level.walkable.astype(np.int8)
    for o in state.monsters():
        if o is not m:
            cost[o.x, o.y] = 0
    path = tcod.path.AStar(cost, diagonal=1.41).get_path(m.x, m.y, p.x, p.y)
    if path:
        nx, ny = path[0]
        if state.blocker_at(nx, ny) is None:
            events.append(("move", m.eid, m.x, m.y))
            m.x, m.y = nx, ny
