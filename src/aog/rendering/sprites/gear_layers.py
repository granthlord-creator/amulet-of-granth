"""
Classes or Structs:
    None (function that finds the drawing for a worn item).

Purpose:
    Items name a style, but cloth, leather and metal of one style look different.
    This lookup joins style and material family into the name of a layer on the gear sheet.
    Items without a visible drawing, such as rings, give an empty name.

Description:
    LAYERS maps a style and a family to a cell name, and STYLES covers the rest.
    The gear_layer function tries the exact pair first and then the style alone.
    Weapons and off-hand items use the same lookup.
"""

from __future__ import annotations

from aog.content.item_template import ItemTemplate

LAYERS: dict[tuple[str, str], str] = {
    ("hood", "cloth"): "cowl",
    ("hood", "leather"): "hood",
    ("gloves", "cloth"): "wraps",
    ("gloves", "leather"): "gloves",
    ("gloves", "metal"): "gauntlets",
    ("boots", "cloth"): "sandals",
    ("boots", "leather"): "boots",
    ("boots", "metal"): "greaves",
}
STYLES: dict[str, str] = {
    "cape": "cape",
    "robe": "robe",
    "cloth": "jerkin",
    "chain": "chainmail",
    "plate": "plate",
    "hood": "hood",
    "greathelm": "helm",
    "gloves": "gloves",
    "boots": "boots",
    "belt": "belt",
    "buckler": "buckler",
    "kite": "kite_shield",
    "tower": "tower_shield",
    "dagger": "dagger",
    "sword": "sword",
    "axe": "axe",
    "mace": "mace",
    "spear": "spear",
    "staff": "staff",
    "wand": "wand",
    "orb": "orb",
    "greatsword": "greatsword",
    "greataxe": "greataxe",
    "warhammer": "warhammer",
    "bow": "bow",
    "longbow": "longbow",
    "crossbow": "crossbow",
    "arbalest": "arbalest",
    "tome": "tome",
    "amulet": "amulet",
    "hourglass": "hourglass",
}


def gear_layer(item: ItemTemplate) -> str:
    return LAYERS.get((item.style, item.family), STYLES.get(item.style, ""))
