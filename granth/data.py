"""Static game data: classes, biomes, floors, monsters and items.

Everything here is plain data so new content can be added without touching
game logic. Colours are RGB tuples used by the placeholder sprite generator.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# ---------------------------------------------------------------- classes
STATS = ("str", "vit", "dex", "int", "spd")
STAT_NAMES = {"str": "Strength", "vit": "Vitality", "dex": "Dexterity", "int": "Intelligence", "spd": "Speed"}
NORMAL_SPEED = 10  # speed 10 = one move per 100 time units; 20 = twice as fast


@dataclass(frozen=True)
class PlayerClass:
    key: str
    name: str
    blurb: str
    stats: dict[str, int]
    gear: dict[str, str]  # equipment slot -> item key
    tunic: tuple[int, int, int]


CLASSES: dict[str, PlayerClass] = {c.key: c for c in [
    PlayerClass("warrior", "Warrior", "Heavy hitter. Lots of health, wins by trading blows.",
                {"str": 10, "vit": 10, "dex": 4, "int": 1, "spd": 10},
                {"hand1": "rusty_sword", "hand2": "buckler", "armor": "jerkin"},
                (120, 50, 40)),
    PlayerClass("rogue", "Rogue", "Fragile but slippery. Dodges, crits and dual daggers.",
                {"str": 5, "vit": 6, "dex": 12, "int": 3, "spd": 12},
                {"hand1": "dagger", "hand2": "dagger", "armor": "worn_leathers", "helmet": "leather_hood"},
                (50, 70, 50)),
]}

# ---------------------------------------------------------------- biomes


@dataclass(frozen=True)
class Vault:
    """A small hand-made set-piece stamped into open floor.

    # wall   . floor   P pillar (blocks sight)   $ loot   M extra monster
    b bones   a ash (both cosmetic)
    """
    rows: tuple[str, ...]
    min_floor: int = 1


VAULTS: dict[str, Vault] = {
    "ash_shrine": Vault((
        ".......",
        ".P.a.P.",
        "..aaa..",
        ".aa$aa.",
        "..aaa..",
        ".P.a.P.",
        ".......",
    )),
    "crypt": Vault((
        "#######",
        "#b.$.b#",
        "#.....#",
        "#b.M.b#",
        "###.###",
    ), min_floor=2),
    "barracks": Vault((
        "#########",
        "#M.....M#",
        "#.......#",
        "#...$...#",
        "####.####",
    ), min_floor=3),
    "colonnade": Vault((
        ".........",
        ".P.P.P.P.",
        ".........",
        ".P.P.P.P.",
        ".........",
    )),
    "altar_of_cinders": Vault((
        "..a.a..",
        ".a###a.",
        "a.#$#.a",
        ".a...a.",
        "..aMa..",
    ), min_floor=4),
    "bone_pit": Vault((
        "bb.bb",
        "b.M.b",
        ".M$M.",
        "b.M.b",
        "bb.bb",
    ), min_floor=6),
}


@dataclass(frozen=True)
class Biome:
    key: str
    name: str
    theme: str
    floor: tuple[int, int, int]
    wall: tuple[int, int, int]
    obstacle: str            # sprite style of the big sight-blocking obstacle
    obstacle_density: float  # chance per eligible tile
    # (layout builder, weight, first floor, last floor); see mapgen.BUILDERS
    layouts: tuple[tuple[str, int, int, int], ...] = (("rooms", 1, 1, 99),)
    layout_names: dict[str, str] = field(default_factory=dict)  # flavour name per layout
    vaults: tuple[str, ...] = ()
    decor: tuple[int, ...] = (1,)
    decor_density: float = 0.03


BIOMES: list[Biome] = [
    Biome("ashen", "Ashen Halls", "A burned-out fortress, choked with ash and old bones.",
          (62, 54, 52), (96, 72, 66), "pillar", 0.03,
          layouts=(
              ("rooms", 30, 1, 10),
              ("roguey", 20, 1, 10),
              ("tunnels", 10, 2, 10),
              ("caves", 10, 3, 10),
              ("city", 10, 3, 10),
              ("hall", 8, 4, 10),
              ("cross", 6, 4, 10),
              ("maze", 10, 5, 10),
          ),
          layout_names={
              "rooms": "Scorched Chambers", "roguey": "Old Garrison", "tunnels": "Collapsed Tunnels",
              "caves": "Smoke Caverns", "city": "Ruined Ward", "hall": "Great Hall of Cinders",
              "cross": "Crossroads of Ash", "maze": "The Ash Labyrinth",
          },
          vaults=("ash_shrine", "crypt", "barracks", "colonnade", "altar_of_cinders", "bone_pit"),
          decor=(1, 1, 2, 3, 4), decor_density=0.05),
    # Not used yet; kept for later biomes.
    Biome("barrows", "Mossy Barrows", "", (58, 66, 44), (74, 86, 60), "tree", 0.06),
    Biome("frost", "Frost Hollow", "", (52, 66, 84), (96, 120, 146), "crystal", 0.06),
]
BIOME_INDEX = {b.key: i for i, b in enumerate(BIOMES)}


@dataclass(frozen=True)
class FloorSpec:
    biome: str
    monsters: tuple[tuple[str, int], ...]  # (monster or group key, weight)
    # Dangerous rare spawns: (monster or group key, chance per floor)
    rare: tuple[tuple[str, float], ...] = ()


# Groups spawn together: group key -> members
GROUPS = {
    "hunter_pack": ("hunter", "dog", "dog"),
    "dog_pack": ("dog", "dog", "dog"),
}

# Ashen Halls: 10 floors. Rats and goblins first, then ash cultists take over.
FLOORS: list[FloorSpec] = [
    FloorSpec("ashen", (("rat", 6), ("goblin", 3))),                                               # 1
    FloorSpec("ashen", (("rat", 5), ("goblin", 5))),                                               # 2
    FloorSpec("ashen", (("rat", 3), ("goblin", 6)), (("deathadder", 0.25),)),                       # 3
    FloorSpec("ashen", (("rat", 2), ("goblin", 6), ("cultist", 1)), (("deathadder", 0.3), ("dog_pack", 0.2))),  # 4
    FloorSpec("ashen", (("goblin", 5), ("cultist", 3)), (("deathadder", 0.35), ("hunter_pack", 0.25))),         # 5
    FloorSpec("ashen", (("goblin", 4), ("cultist", 5)), (("deathadder", 0.4), ("hunter_pack", 0.3), ("dog_pack", 0.25))),
    FloorSpec("ashen", (("goblin", 2), ("cultist", 6), ("skeleton", 1)), (("deathadder", 0.45), ("hunter_pack", 0.35))),
    FloorSpec("ashen", (("goblin", 1), ("cultist", 6), ("skeleton", 2)), (("deathadder", 0.5), ("hunter_pack", 0.4), ("dog_pack", 0.3))),
    FloorSpec("ashen", (("cultist", 6), ("skeleton", 3)), (("deathadder", 0.6), ("hunter_pack", 0.45))),
    FloorSpec("ashen", (("cultist", 6), ("skeleton", 4)), (("deathadder", 0.7), ("hunter_pack", 0.6), ("dog_pack", 0.4))),
]
LAST_FLOOR = len(FLOORS)

# ---------------------------------------------------------------- monsters


@dataclass(frozen=True)
class MonsterTemplate:
    key: str
    name: str
    hp: int
    attack: int
    defense: int
    blood: tuple[int, int, int]
    speed: int = NORMAL_SPEED   # higher acts more often
    attack_time: int = 100      # % of a move; 150 = slow, heavy swings
    poison: int = 0             # poison damage per turn added on each hit (stacks)
    bleed: int = 0              # bleed stacks added on each hit
    desc: str = ""


MONSTERS: dict[str, MonsterTemplate] = {m.key: m for m in [
    MonsterTemplate("rat", "Giant Rat", 5, 3, 0, (170, 30, 30), speed=11),
    MonsterTemplate("goblin", "Goblin", 9, 4, 1, (60, 160, 40)),
    MonsterTemplate("cultist", "Ash Cultist", 12, 6, 1, (150, 20, 60), speed=9),
    MonsterTemplate("skeleton", "Skeleton", 15, 7, 3, (230, 225, 200), speed=8),
    MonsterTemplate("dog", "Hunting Dog", 6, 4, 0, (170, 30, 30), speed=16,
                    desc="Fast. Deadly in packs."),
    MonsterTemplate("deathadder", "Deathadder", 14, 3, 1, (90, 200, 70), speed=13, poison=3,
                    desc="Fast. Its bite poisons, and poison stacks with every bite."),
    MonsterTemplate("hunter", "The Hunter", 38, 12, 3, (170, 30, 30), speed=7, attack_time=150, bleed=1,
                    desc="Slow, heavy serrated blade. Makes you bleed a share of your max HP each turn."),
    MonsterTemplate("wolf", "Rime Wolf", 10, 5, 1, (170, 30, 30), speed=14),
    MonsterTemplate("frost_wraith", "Frost Wraith", 15, 6, 2, (140, 220, 255)),
]}

# ------------------------------------------------------------------- items
# Equipment slots, in character-sheet order. hand1/hand2 take a weapon or an
# off-hand; ring1/ring2 take a ring.
SLOTS = ("helmet", "amulet", "cape", "armor", "gloves", "belt", "boots",
         "ring1", "ring2", "hand1", "hand2")
SLOT_NAMES = {"helmet": "Helmet", "amulet": "Amulet", "cape": "Cape", "armor": "Armor",
              "gloves": "Gloves", "belt": "Belt", "boots": "Boots", "ring1": "Ring",
              "ring2": "Ring", "hand1": "Main hand", "hand2": "Off hand"}
# item kind -> slots it may go in
KIND_SLOTS = {"weapon": ("hand1", "hand2"), "offhand": ("hand2", "hand1"), "ring": ("ring1", "ring2")}

INVENTORY_SIZE = 30


@dataclass(frozen=True)
class ItemTemplate:
    key: str
    name: str
    kind: str          # weapon offhand armor helmet boots gloves ring amulet cape belt
    style: str         # sprite style
    color: tuple[int, int, int]
    attack: int = 0    # weapon damage
    defense: int = 0
    max_hp: int = 0
    elemental: int = 0  # bonus elemental damage on every hit
    sand: int = 0       # bonus max Sands of Time
    attack_time: int = 100  # weapons: % of a move per swing (75 = quick, 160 = slow)
    two_handed: bool = False
    stats: dict[str, int] = field(default_factory=dict)
    min_floor: int = 1
    weight: int = 10    # loot weight
    unique: bool = False  # fixed, hand-placed: never random loot

    @property
    def slots(self) -> tuple[str, ...]:
        if self.two_handed:
            return ("hand1",)
        return KIND_SLOTS.get(self.kind, (self.kind,))


def _i(*args, **kw) -> ItemTemplate:
    return ItemTemplate(*args, **kw)


ITEMS: dict[str, ItemTemplate] = {i.key: i for i in [
    # Weapons (attack_time: lower is faster)
    _i("rusty_sword", "Rusty Sword", "weapon", "sword", (170, 120, 90), attack=3),
    _i("dagger", "Dagger", "weapon", "dagger", (200, 200, 210), attack=2, attack_time=75, stats={"dex": 1}),
    _i("flanged_mace", "Flanged Mace", "weapon", "mace", (170, 170, 180), attack=4, defense=1, attack_time=110,
       min_floor=2),
    _i("war_axe", "War Axe", "weapon", "axe", (190, 195, 205), attack=5, attack_time=110, min_floor=3),
    _i("ember_blade", "Ember Blade", "weapon", "sword", (255, 120, 40), attack=4, elemental=3, min_floor=5),
    _i("assassin_kris", "Assassin's Kris", "weapon", "dagger", (150, 90, 200), attack=3, attack_time=70,
       stats={"dex": 3}, min_floor=6),
    # Two-handed: slow, heavy hitters
    _i("greatsword", "Greatsword", "weapon", "greatsword", (200, 205, 215), attack=8, attack_time=150,
       two_handed=True, min_floor=3, weight=6),
    _i("warhammer", "Warhammer", "weapon", "warhammer", (150, 150, 160), attack=10, attack_time=170,
       two_handed=True, min_floor=5, weight=5),
    _i("ashbringer", "Ashbringer", "weapon", "greataxe", (240, 90, 60), attack=12, elemental=3, attack_time=160,
       two_handed=True, stats={"str": 2}, min_floor=8, weight=3),
    # Off-hands
    _i("buckler", "Buckler", "offhand", "buckler", (130, 90, 50), defense=1),
    _i("kite_shield", "Kite Shield", "offhand", "kite", (60, 80, 150), defense=2, min_floor=3),
    _i("ash_tome", "Ashen Tome", "offhand", "tome", (120, 40, 40), elemental=2, stats={"int": 3}, min_floor=4),
    _i("tower_shield", "Tower Shield", "offhand", "tower", (110, 110, 120), defense=4, stats={"vit": 2, "spd": -1},
       min_floor=7),
    # Armor
    _i("jerkin", "Padded Jerkin", "armor", "cloth", (130, 95, 60), defense=1),
    _i("worn_leathers", "Worn Leathers", "armor", "cloth", (95, 70, 45), defense=1, stats={"dex": 1}),
    _i("chainmail", "Chainmail", "armor", "chain", (150, 155, 165), defense=3, max_hp=4, min_floor=2),
    _i("cultist_robe", "Cultist Robe", "armor", "robe", (90, 40, 110), defense=1, stats={"int": 3}, min_floor=4),
    _i("plate", "Knight's Plate", "armor", "plate", (200, 205, 215), defense=5, stats={"spd": -1}, min_floor=6),
    # Helmets
    _i("leather_hood", "Leather Hood", "helmet", "hood", (80, 60, 40), stats={"dex": 1}),
    _i("iron_cap", "Iron Cap", "helmet", "cap", (140, 145, 155), defense=1),
    _i("great_helm", "Great Helm", "helmet", "greathelm", (170, 175, 185), defense=2, stats={"vit": 1}, min_floor=5),
    _i("horned_helm", "Warden's Horned Helm", "helmet", "horned", (140, 145, 155), defense=2, max_hp=6,
       stats={"vit": 2}, min_floor=5, unique=True),
    # Boots
    _i("leather_boots", "Leather Boots", "boots", "boots", (100, 70, 45), defense=1),
    _i("swift_boots", "Swift Boots", "boots", "boots", (60, 110, 70), stats={"spd": 1, "dex": 1}, min_floor=3),
    _i("iron_greaves", "Iron Greaves", "boots", "boots", (150, 155, 165), defense=2, min_floor=4),
    _i("boots_of_haste", "Boots of Haste", "boots", "boots", (230, 200, 90), stats={"spd": 3}, min_floor=7, weight=3),
    # Gloves
    _i("cloth_wraps", "Cloth Wraps", "gloves", "gloves", (200, 190, 160), stats={"str": 1}),
    _i("gauntlets", "Gauntlets", "gloves", "gloves", (150, 155, 165), defense=1, stats={"str": 1}, min_floor=3),
    _i("cinder_gloves", "Cinder Gloves", "gloves", "gloves", (230, 100, 40), elemental=2, min_floor=5),
    # Rings
    _i("copper_ring", "Copper Ring", "ring", "ring", (200, 120, 60), stats={"str": 1}),
    _i("ring_of_vigor", "Ring of Vigor", "ring", "ring", (200, 60, 60), stats={"vit": 2}, min_floor=2),
    _i("ring_of_embers", "Ring of Embers", "ring", "ring", (255, 140, 40), elemental=1, stats={"int": 2}, min_floor=4),
    _i("ring_of_shadows", "Ring of Shadows", "ring", "ring", (90, 80, 120), stats={"dex": 3}, min_floor=5),
    _i("ring_borrowed_time", "Ring of Borrowed Time", "ring", "ring", (120, 210, 255), sand=1, min_floor=7, weight=3),
    # Amulets
    _i("bone_charm", "Bone Charm", "amulet", "amulet", (225, 220, 200), stats={"vit": 1}),
    _i("focus_amulet", "Amulet of Focus", "amulet", "amulet", (80, 160, 255), stats={"int": 2, "dex": 1}, min_floor=3),
    _i("chrono_hourglass", "Chronomancer's Hourglass", "amulet", "hourglass", (240, 200, 90), sand=2,
       stats={"int": 2}, min_floor=8, unique=True),
    # Capes
    _i("tattered_cloak", "Tattered Cloak", "cape", "cape", (90, 80, 70), defense=1),
    _i("travelers_cape", "Traveler's Cape", "cape", "cape", (60, 90, 60), stats={"dex": 1}, min_floor=2),
    _i("ashen_mantle", "Ashen Mantle", "cape", "cape", (70, 60, 60), defense=2, stats={"int": 2}, min_floor=5),
    # Belts
    _i("rope_belt", "Rope Belt", "belt", "belt", (170, 150, 100), stats={"vit": 1}),
    _i("studded_belt", "Studded Belt", "belt", "belt", (90, 60, 40), defense=1, stats={"str": 1}, min_floor=3),
    _i("girdle_of_might", "Girdle of Might", "belt", "belt", (160, 40, 40), stats={"str": 3, "vit": 1}, min_floor=6),
]}

# Fixed uniques: item key -> floor it always appears on
FIXED_LOOT = {"horned_helm": 5, "chrono_hourglass": 8}
