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
from aog.systems.constants import MONSTER_BLEED_DAMAGE
from aog.systems.item_stacks import ItemStacks
from aog.systems.ranged.ammo_effects import FREEZE_TURNS
from aog.ui.theme.constants import BODY as WHITE
from aog.ui.theme.constants import GAIN as STAT_GAIN
from aog.ui.theme.constants import LOSS as STAT_LOSS
from aog.ui.theme.constants import MUTED as GREY
from aog.ui.theme.constants import SAND as GOLD
from aog.ui.theme.constants import SOURCE_COLORS
from aog.ui.theme.constants import TIME as CYAN
from aog.ui.tooltip import Line

PURPLE = SOURCE_COLORS["magic"]

EFFECT_TEXT: dict[str, tuple[str, ...]] = {
    "bleed": (f"Bleed: {MONSTER_BLEED_DAMAGE} a turn for each stack, {{power}} per hit",),
    "burn": ("Burn: {power} a turn for {turns} turns",),
    "poison": ("Poison: {power} a turn for {turns} turns, stacks",),
    "frost": ("Slow: {turns} turns", f"Freeze: {{power}}% chance, {FREEZE_TURNS} turns"),
    "blast": ("Blast: {power} damage, 3x3",),
    "drain": ("Heal: {power}% of the damage",),
}
PIERCING = "Goes through every enemy in a line"


class RangedItemLines:
    def __init__(self, content: ContentRegistry) -> None:
        self.stacks = ItemStacks(content)

    def title_suffix(self, key: str, item: ItemTemplate) -> str:
        label = self.stacks.label(key)
        return f" ({label})" if label and self.stacks.is_stackable(key) else ""

    def kind_label(self, item: ItemTemplate) -> str:
        if item.is_ammo:
            return f"Ammunition for {LAUNCHER_NAMES.get(item.launcher, 'Bow').lower()}s"
        return f"Two-handed {LAUNCHER_NAMES.get(item.launcher, 'Bow').lower()}"

    def lines(self, key: str, item: ItemTemplate) -> list[Line]:
        return self._launcher(key, item) if item.is_launcher else self._ammo(key, item)

    @staticmethod
    def _launcher(key: str, item: ItemTemplate) -> list[Line]:
        plus = ItemKey.parse(key).plus
        lines: list[Line] = [
            (f"Damage: {item.ranged_attack + plus}", WHITE),
            RangedItemLines.pace("Draw time", item),
            (f"Range: {item.reach} tiles", WHITE),
        ]
        if item.shots > 1:
            ammo = AMMO_NAMES.get(item.launcher, "arrows")
            lines.append((f"Shoots {item.shots} {ammo} at once", GOLD))
        if item.pierce:
            lines.append((PIERCING, GOLD))
        if item.armor_pierce:
            lines.append((f"Ignores {item.armor_pierce}% of Defense", CYAN))
        lines.append((f"Melee damage: {item.attack}", GREY))
        return lines

    def _ammo(self, key: str, item: ItemTemplate) -> list[Line]:
        lines: list[Line] = []
        if item.ranged_attack:
            lines.append((f"Damage: +{item.ranged_attack}", WHITE))
        if item.ammo_effect in EFFECT_TEXT:
            for text in EFFECT_TEXT[item.ammo_effect]:
                filled = text.format(power=item.effect_power, turns=item.effect_turns or 3)
                lines.append((filled, PURPLE))
        if item.pierce:
            lines.append((PIERCING, GOLD))
        if item.armor_pierce:
            lines.append((f"Ignores {item.armor_pierce}% of Defense", CYAN))
        recover = f"{item.recover}% can be picked up again" if item.recover else "Lost when shot"
        lines.append((recover, GREY))
        return lines

    @staticmethod
    def pace(label: str, item: ItemTemplate) -> Line:
        """How long an attack takes; green is faster than usual and red is slower."""
        time = item.attack_time
        color = STAT_GAIN if time < 100 else STAT_LOSS if time > 100 else WHITE
        return f"{label}: {time}%", color
