"""
Classes or Structs:
    ItemDescriber: Builds the tooltip lines that describe an item.

Purpose:
    This module explains what an item does in plain words.
    Gear lists its damage, defence, stats and powers, and ranged gear shows its shots and stacks.
    Unknown scrolls and potions only tell you how to find out what they are.

Description:
    ItemDescriber reads item templates from the ContentRegistry and names from the ItemNamingSystem.
    It returns text and colour tuples for the Tooltip, asking RangedItemLines about ranged gear.
    It is pure logic with no drawing, so it could also be tested without a window.
"""

from __future__ import annotations

from aog.content.constants import RESIST_NAMES, STAT_NAMES, STATS
from aog.content.content_registry import ContentRegistry
from aog.content.gear_rank_catalog import GearRankCatalog
from aog.content.item_template import ItemTemplate
from aog.core.item_key import ItemKey
from aog.core.trinket_key import AWAKENED, LEGENDARY, MAGIC
from aog.ecs.world import World
from aog.systems.constants import ENCHANT_SPELL_POWER
from aog.systems.item_naming_system import ItemNamingSystem
from aog.systems.spells.spell_failure import SpellFailure
from aog.systems.traits.gear_defense import GearDefense
from aog.systems.traits.worn_modifiers import HONED_AT
from aog.ui.ranged_item_lines import RangedItemLines
from aog.ui.theme.constants import BODY as WHITE
from aog.ui.theme.constants import GAIN as STAT_GAIN
from aog.ui.theme.constants import LOSS as STAT_LOSS
from aog.ui.theme.constants import MANA_TEXT
from aog.ui.theme.constants import MUTED as GREY
from aog.ui.theme.constants import SAND as GOLD
from aog.ui.theme.constants import SOURCE_COLORS
from aog.ui.theme.constants import TIME as CYAN
from aog.ui.tooltip import Line

TRAIT_TEXT = STAT_GAIN
PURPLE = SOURCE_COLORS["magic"]
UNIQUE_COLOR = (255, 144, 56)
RANK_COLORS = {MAGIC: (112, 160, 255), AWAKENED: PURPLE, LEGENDARY: GOLD}
KIND_LABELS = {
    "weapon": "Weapon (either hand)",
    "offhand": "Off-hand (either hand)",
    "ring": "Ring",
}


class ItemDescriber:
    def __init__(self, content: ContentRegistry, naming: ItemNamingSystem) -> None:
        self._content = content
        self._naming = naming
        self._ranged = RangedItemLines(content)

    def lines(self, world: World, key: str) -> list[Line]:
        item = self._content.item(key)
        if item.consumable:
            return self._consumable(world, key, item)
        return self._gear(world, key, item)

    @staticmethod
    def summary(item: ItemTemplate) -> str:
        """Everything a plain item gives, on one line."""
        parts = [f"{item.attack} damage"] if item.attack else []
        if item.attack and item.attack_time != 100:
            parts.append("fast" if item.attack_time < 100 else "slow")
        if item.defense:
            parts.append(f"+{item.defense} Defense")
        if item.max_hp:
            parts.append(f"+{item.max_hp} Health")
        parts += [f"{item.stats[s]:+d} {STAT_NAMES[s]}" for s in STATS if item.stats.get(s)]
        return ", ".join(parts)

    def _consumable(self, world: World, key: str, item: ItemTemplate) -> list[Line]:
        verb = "drink" if item.kind == "potion" else "read"
        lines: list[Line] = [
            (self._naming.name(world, key) + self._ranged.title_suffix(key, item), WHITE)
        ]
        if self._naming.is_known(world, key):
            lines.append((item.desc, GREY))
            if item.teaches:
                need = SpellFailure.needed(self._content.spells[item.teaches])
                lines.append((f"Needs {need} Intelligence to cast safely", MANA_TEXT))
        else:
            lines += [
                (f"Unknown {item.kind}. {verb.title()} it to find out what it does,", GREY),
                ("or use a Scroll of Identify on it.", GREY),
            ]
        lines.append((f"Double-click to {verb} (takes a turn).", CYAN))
        return lines

    def _gear(self, world: World, key: str, item: ItemTemplate) -> list[Line]:
        parsed = ItemKey.parse(key)
        plus, element = parsed.plus, parsed.element or item.element
        rank = item.rank or (AWAKENED if parsed.element else "")
        fine = CYAN if plus or element else WHITE
        title_color = UNIQUE_COLOR if item.unique else RANK_COLORS.get(rank, fine)
        ranged = item.is_launcher or item.is_ammo
        kind = f"{rank.title()} {KIND_LABELS.get(item.kind, item.kind.title())}".strip()
        lines: list[Line] = [
            (self._naming.name(world, key) + self._ranged.title_suffix(key, item), title_color),
            (f"{rank.title()} {self._ranged.kind_label(item)}".strip() if ranged else kind, GREY),
        ]
        if ranged:
            lines += self._ranged.lines(key, item)
        elif item.attack:
            lines.append(
                (
                    f"Weapon damage {item.attack + plus}"
                    + (f" (+{plus} enchanted)" if plus else ""),
                    WHITE,
                )
            )
            speed = (
                "fast" if item.attack_time < 100 else "slow" if item.attack_time > 100 else "normal"
            )
            lines.append((f"Swing time {item.attack_time}% ({speed})", WHITE))
        if item.two_handed and not ranged:
            lines.append(("Two-handed: uses both hands", GOLD))
        if item.elemental:
            lines.append((f"+{item.elemental} elemental damage", PURPLE))
        if element:
            spec = self._content.elements[element]
            lines.append((f"{spec.name}: {spec.description}", spec.color))
        defense = GearDefense.of(item, plus)
        if defense:
            enchanted = f" (+{plus} enchanted)" if plus and item.kind != "weapon" else ""
            lines.append((f"+{defense} Defense{enchanted}", WHITE))
        if item.max_hp:
            lines.append((f"+{item.max_hp} Max HP", WHITE))
        honed = plus >= HONED_AT and bool(item.honed_text)
        if item.habit_text:
            lines.append((f"{item.honed_text if honed else item.habit_text}.", TRAIT_TEXT))
        if item.honed_text and not honed:
            lines.append((f"At +{HONED_AT}: {item.honed_text}.", GREY))
        lines += self._base_bonuses(item, plus)
        lines += self._powers(item)
        return lines

    @staticmethod
    def _base_bonuses(item: ItemTemplate, plus: int) -> list[Line]:
        magic = GearRankCatalog.is_magic(item)
        spell_power = item.spell_power + (ENCHANT_SPELL_POWER * plus if magic else 0)
        rows = (
            (item.block, f"Blocks {item.block}% of melee hits and arrows"),
            (spell_power, f"+{spell_power}% spell power"),
            (item.mana, f"+{item.mana} Mana"),
            (item.crit, f"+{item.crit}% crit chance"),
            (item.fists, f"+{item.fists} fist damage for Monks"),
        )
        lines: list[Line] = [(text, STAT_GAIN) for value, text in rows if value]
        if item.heavy:
            lines.append((f"Heavy: -{item.noise} Stealth", STAT_LOSS))
        if item.burden:
            lines.append((f"Spells fail {item.burden}% more, less with Strength", STAT_LOSS))
        return lines

    @staticmethod
    def _powers(item: ItemTemplate) -> list[Line]:
        lines: list[Line] = []
        for stat in STATS:
            value = item.stats.get(stat)
            if value:
                lines.append(
                    (
                        f"{'+' if value > 0 else ''}{value} {STAT_NAMES[stat]}",
                        STAT_GAIN if value > 0 else STAT_LOSS,
                    )
                )
        for element, value in item.resists.items():
            color = STAT_GAIN if value > 0 else STAT_LOSS
            lines.append((f"{value:+d}% {RESIST_NAMES[element]} resistance", color))
        if item.stealth:
            lines.append((f"{item.stealth:+d} Stealth", STAT_GAIN))
        if item.sand:
            lines.append((f"+{item.sand} Sands of Time", CYAN))
        if item.lifesteal:
            lines.append((f"Lifesteal: heal {item.lifesteal}% of damage you deal", STAT_LOSS))
        if item.thorns:
            lines.append((f"Thorns: {item.thorns} damage to anything that hits you", STAT_GAIN))
        if item.regen:
            pace = "much faster" if item.regen > 1 else "faster"
            lines.append((f"Regeneration: heal {pace}, up to half health", STAT_GAIN))
        if item.trait:
            lines.append((f"{item.trait}.", PURPLE))
        if item.price:
            lines.append((f"Difficult: {item.price[0].lower()}{item.price[1:]}.", STAT_LOSS))
        if item.desc and (item.is_launcher or item.is_ammo):
            lines.append((item.desc, GREY))
        if item.unique:
            lines.append(("Unique", UNIQUE_COLOR))
        elif item.rare:
            lines.append(("Rare", PURPLE))
        return lines
