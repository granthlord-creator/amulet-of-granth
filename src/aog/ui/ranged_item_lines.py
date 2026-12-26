"""
Classes or Structs:
    RangedItemLines: Builds the tooltip lines for bows, crossbows, arrows and bolts.

Purpose:
    This module explains ranged gear in plain words on the inventory screen.
    A launcher shows its shot damage, draw time, range and volley size, and ammo shows its effect.
    Stack counts appear here so the player always knows how many shots are left.

Description:
    RangedItemLines is a small helper used by ItemDescriber, kept apart to keep both files short.
    It reads ItemTemplate ranged fields and counts stacks with ItemStacks from the ranged package.
    It returns text and colour tuples and never draws anything itself.
"""

from __future__ import annotations

from aog.content.constants import AMMO_NAMES, LAUNCHER_NAMES
from aog.content.content_registry import ContentRegistry
from aog.content.item_template import ItemTemplate
from aog.core.item_key import ItemKey
from aog.systems.item_stacks import ItemStacks
from aog.ui.theme.constants import BODY as WHITE
from aog.ui.theme.constants import MUTED as GREY
from aog.ui.theme.constants import SAND as GOLD
from aog.ui.theme.constants import SOURCE_COLORS
from aog.ui.theme.constants import TIME as CYAN
from aog.ui.tooltip import Line

PURPLE = SOURCE_COLORS["magic"]

DEX_TEXT = {"bow": "Dexterity / 3", "crossbow": "Dexterity / 5"}
EFFECT_TEXT = {
    "bleed": "Bleed: wounds keep bleeding ({power} stack)",
    "burn": "Burn: sets the target on fire, {power} damage for {turns} turns",
    "poison": "Poison: {power} damage a turn for {turns} turns, stacks",
    "frost": "Frost: slows for {turns} turns, {power}% chance to freeze",
    "blast": "Blast: explodes for {power} damage around where it lands",
    "drain": "Drain: heals you for {power}% of the damage dealt",
}


class RangedItemLines:
    def __init__(self, content: ContentRegistry) -> None:
        self.stacks = ItemStacks(content)

    def title_suffix(self, key: str, item: ItemTemplate) -> str:
        label = self.stacks.label(key)
        return f" ({label})" if label and self.stacks.is_stackable(key) else ""

    def kind_label(self, item: ItemTemplate) -> str:
        if item.is_ammo:
            return f"Ammunition for {LAUNCHER_NAMES.get(item.launcher, 'Bow').lower()}s (ammo slot)"
        return f"{LAUNCHER_NAMES.get(item.launcher, 'Bow')} (two-handed, needs ammunition)"

    def lines(self, key: str, item: ItemTemplate) -> list[Line]:
        return self._launcher(key, item) if item.is_launcher else self._ammo(key, item)

    @staticmethod
    def _launcher(key: str, item: ItemTemplate) -> list[Line]:
        plus = ItemKey.parse(key).plus
        lines: list[Line] = [
            (
                f"Shot damage {item.ranged_attack + plus} + ammo + {DEX_TEXT[item.launcher]}"
                + (f" (+{plus} enchanted)" if plus else ""),
                WHITE,
            ),
            (f"Draw time {item.attack_time}% ({RangedItemLines._pace(item)})", WHITE),
            (f"Range {item.reach} tiles, missile speed {item.velocity}", WHITE),
        ]
        if item.shots > 1:
            ammo = AMMO_NAMES.get(item.launcher, "arrows")
            lines.append((f"Volley: looses {item.shots} {ammo} per shot", GOLD))
        if item.pierce:
            lines.append(("Piercing: missiles fly through every foe in a line", GOLD))
        if item.armor_pierce:
            lines.append((f"Ignores {item.armor_pierce}% of armour", CYAN))
        lines.append((f"Melee bash {item.attack} when a foe is adjacent", GREY))
        return lines

    def _ammo(self, key: str, item: ItemTemplate) -> list[Line]:
        lines: list[Line] = [(f"{self.stacks.count(key)} left in this stack", WHITE)]
        if item.ranged_attack:
            lines.append((f"+{item.ranged_attack} shot damage", WHITE))
        if item.ammo_effect in EFFECT_TEXT:
            text = EFFECT_TEXT[item.ammo_effect].format(
                power=item.effect_power, turns=item.effect_turns or 3
            )
            lines.append((text, PURPLE))
        if item.pierce:
            lines.append(("Piercing: flies through every foe in a line", GOLD))
        if item.armor_pierce:
            lines.append((f"Ignores {item.armor_pierce}% of armour", CYAN))
        recover = (
            f"{item.recover}% chance to recover after a shot" if item.recover else "Lost when shot"
        )
        lines.append((recover, GREY))
        return lines

    @staticmethod
    def _pace(item: ItemTemplate) -> str:
        if item.attack_time < 100:
            return "fast"
        return "slow" if item.attack_time > 100 else "normal"
