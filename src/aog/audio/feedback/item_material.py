"""
Classes or Structs:
    ItemMaterial: What an item is made of, as far as the ear is concerned.
    ItemSoundSelector: Strategy that picks the take, drop and equip cues of an item.

Purpose:
    This module makes every item sound like itself when it is handled.
    Swords sing, maces thud, potions bubble and clink, and mail jingles.
    New items get a sensible sound from their kind and style with no extra work.

Description:
    ItemSoundSelector is a Strategy that sorts an ItemTemplate into one ItemMaterial.
    The cue tables then give each material a sound for taking, dropping and equipping.
    Every potion shares one material, so sounds never give away what an unknown potion is.
"""

from __future__ import annotations

from enum import Enum

from aog.audio.sound_cue import SoundCue
from aog.content.item_template import ItemTemplate


class ItemMaterial(Enum):
    BLADE = "blade"
    BLUNT = "blunt"
    AXE = "axe"
    BOW = "bow"
    AMMO = "ammo"
    POTION = "potion"
    PAPER = "paper"
    BOOK = "book"
    METAL = "metal"
    CLOTH = "cloth"
    TRINKET = "trinket"


KIND_MATERIALS = {
    "potion": ItemMaterial.POTION,
    "scroll": ItemMaterial.PAPER,
    "tome": ItemMaterial.BOOK,
    "ammo": ItemMaterial.AMMO,
    "ring": ItemMaterial.TRINKET,
    "amulet": ItemMaterial.TRINKET,
}
WEAPON_STYLES = {
    "mace": ItemMaterial.BLUNT,
    "warhammer": ItemMaterial.BLUNT,
    "axe": ItemMaterial.AXE,
    "greataxe": ItemMaterial.AXE,
}
METAL_STYLES = frozenset({"chain", "plate", "cap", "greathelm", "horned"})
METAL_KEYS = frozenset({"iron_greaves", "sabatons", "gauntlets", "leech_gauntlets"})
WOODEN_KEYS = frozenset({"wooden_shield"})

TAKE_CUES = {m: SoundCue(f"take_{m.value}") for m in ItemMaterial}
DROP_CUES = {m: SoundCue(f"drop_{m.value}") for m in ItemMaterial}
EQUIP_CUES = TAKE_CUES | {
    ItemMaterial.BLADE: SoundCue.EQUIP_WEAPON,
    ItemMaterial.AXE: SoundCue.EQUIP_WEAPON,
    ItemMaterial.METAL: SoundCue.EQUIP_ARMOR,
}


class ItemSoundSelector:
    @staticmethod
    def material(item: ItemTemplate) -> ItemMaterial:
        if item.kind in KIND_MATERIALS:
            return KIND_MATERIALS[item.kind]
        if item.kind == "weapon":
            if item.is_launcher:
                return ItemMaterial.BOW
            return WEAPON_STYLES.get(item.style, ItemMaterial.BLADE)
        if item.kind == "offhand":
            if item.style == "tome":
                return ItemMaterial.BOOK
            return ItemMaterial.BLUNT if item.key in WOODEN_KEYS else ItemMaterial.METAL
        metal = item.style in METAL_STYLES or item.key in METAL_KEYS
        return ItemMaterial.METAL if metal else ItemMaterial.CLOTH

    def take(self, item: ItemTemplate) -> SoundCue:
        return TAKE_CUES[self.material(item)]

    def drop(self, item: ItemTemplate) -> SoundCue:
        return DROP_CUES[self.material(item)]

    def equip(self, item: ItemTemplate) -> SoundCue:
        return EQUIP_CUES[self.material(item)]
