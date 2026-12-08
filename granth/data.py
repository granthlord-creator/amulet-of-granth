"""Static game data: biomes, monsters and items.

Everything here is plain data so new content can be added without touching
game logic. Colours are RGB tuples used by the placeholder sprite generator.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Biome:
    key: str
    name: str
    floor: tuple[int, int, int]
    wall: tuple[int, int, int]
    obstacle: str            # sprite style of the big sight-blocking obstacle
    obstacle_density: float  # chance per eligible room tile
    monsters: tuple[tuple[str, int], ...]  # (monster key, weight)


BIOMES: list[Biome] = [
    Biome("barrows", "Mossy Barrows", (58, 66, 44), (74, 86, 60), "tree", 0.06,
          (("rat", 5), ("goblin", 4))),
    Biome("ashen", "Ashen Halls", (62, 54, 52), (96, 72, 66), "pillar", 0.05,
          (("skeleton", 4), ("cultist", 3), ("rat", 1))),
    Biome("frost", "Frost Hollow", (52, 66, 84), (96, 120, 146), "crystal", 0.06,
          (("wolf", 4), ("frost_wraith", 2))),
]


@dataclass(frozen=True)
class MonsterTemplate:
    key: str
    name: str
    hp: int
    attack: int
    defense: int
    blood: tuple[int, int, int]


MONSTERS: dict[str, MonsterTemplate] = {m.key: m for m in [
    MonsterTemplate("rat", "Giant Rat", 5, 2, 0, (170, 30, 30)),
    MonsterTemplate("goblin", "Goblin", 9, 4, 1, (60, 160, 40)),
    MonsterTemplate("skeleton", "Skeleton", 12, 5, 2, (230, 225, 200)),
    MonsterTemplate("cultist", "Ash Cultist", 10, 6, 0, (150, 20, 60)),
    MonsterTemplate("wolf", "Rime Wolf", 10, 5, 1, (170, 30, 30)),
    MonsterTemplate("frost_wraith", "Frost Wraith", 15, 6, 2, (140, 220, 255)),
]}


@dataclass(frozen=True)
class ItemTemplate:
    key: str
    name: str
    slot: str        # weapon | armor | helmet | shield
    attack: int = 0
    defense: int = 0
    max_hp: int = 0
    unique: bool = False  # fixed (hand-placed) item rather than random loot


ITEMS: dict[str, ItemTemplate] = {i.key: i for i in [
    # Starting gear
    ItemTemplate("rusty_sword", "Rusty Sword", "weapon", attack=3),
    ItemTemplate("jerkin", "Padded Jerkin", "armor", defense=1),
    # Random loot pool
    ItemTemplate("war_axe", "War Axe", "weapon", attack=5),
    ItemTemplate("flanged_mace", "Flanged Mace", "weapon", attack=4, defense=1),
    ItemTemplate("chainmail", "Chainmail", "armor", defense=2, max_hp=5),
    ItemTemplate("plate", "Knight's Plate", "armor", defense=3),
    ItemTemplate("iron_cap", "Iron Cap", "helmet", defense=1),
    ItemTemplate("buckler", "Buckler", "shield", defense=1),
    ItemTemplate("kite_shield", "Kite Shield", "shield", defense=2),
    # Fixed (always generated) uniques
    ItemTemplate("horned_helm", "Warden's Horned Helm", "helmet", defense=2, max_hp=10, unique=True),
]}

RANDOM_LOOT = [k for k, v in ITEMS.items() if not v.unique and k not in ("rusty_sword", "jerkin")]
FIXED_LOOT = [k for k, v in ITEMS.items() if v.unique]
