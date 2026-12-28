"""
Classes or Structs:
    None

Purpose:
    This module tests that interface texts fit and panels keep to their own places.
    Overlapping panels made status effects and messages unreadable in the past.
    Every letter used by the game must also exist in the pixel font.

Description:
    Rectangles of the plates and the hotbar are checked against each other.
    All names and descriptions of the content are searched for missing letters.
    Every item tooltip is measured to make sure it fits on the screen.
"""

from __future__ import annotations

from itertools import combinations, product

import pygame

from aog.app.game_assets import GameAssets
from aog.components.spellbook_component import MAX_MEMORIZED
from aog.content.character_choice import CharacterChoice
from aog.input.key_binding import HOTBAR_KEYS
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.font_book import FontBook
from aog.rendering.pixel_font.glyphs import GLYPHS
from aog.states.character_select_state import PREVIEW
from aog.systems.constants import BUFFS
from aog.ui.character_preview_panel import (
    COLUMNS_TOP,
    PADDING,
    POWER_ROWS,
    POWER_X,
    TABLE_TOP,
    TEXT_LINE,
    TIGHT_POWER_ROW,
    TIGHT_POWERS_TOP,
    CharacterPreviewPanel,
)
from aog.ui.constants import BOOK_TOOLS, HUD_PLATES, TIME_TOOLS, TOOL_LOOKS
from aog.ui.hotbar_hints import HotbarHints
from aog.ui.hotbar_layout import HotbarLayout
from aog.ui.hotbar_powers import HotbarPowers
from aog.ui.hud_state import HudState
from aog.ui.inventory.gear_comparison import GearComparison
from aog.ui.inventory.inventory_stats_panel import COLUMNS, RIGHT, X
from aog.ui.item_describer import ItemDescriber
from aog.ui.power_looks import CLASS_TINTS, SCHOOL_TINTS, PowerLooks
from aog.ui.status_chips import BUFF_ICONS, DOTS, StatusChips
from aog.ui.theme import UiTheme
from aog.ui.theme.icon_shapes import ICON_SHAPES
from aog.ui.tooltip import Tooltip
from aog.ui.trait_lines import TraitLines


def test_plates_and_hotbar_never_overlap():
    window, tools = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT), len(TIME_TOOLS + BOOK_TOOLS)
    sizes = product(range(HOTBAR_KEYS + 1), range(MAX_MEMORIZED + 1), (False, True))
    for abilities, spells, spells_first in sizes:
        powers = HotbarPowers(
            tuple(f"ability{i}" for i in range(abilities)),
            tuple(f"spell{i}" for i in range(spells)),
            spells_first,
        )
        slots = HotbarLayout.slots(powers)
        assert len(slots) == abilities + spells + tools
        labels = [(slot.key, slot.shifted) for slot in slots]
        assert len(labels) == len(set(labels))
        areas = [*HUD_PLATES, *(slot.rect for slot in slots)]
        assert all(window.contains(area) for area in areas)
        assert not any(a.colliderect(b) for a, b in combinations(areas, 2))


def test_every_power_has_its_own_look_and_hint(kit):
    assert {icon for icon, _ in TOOL_LOOKS.values()} <= set(ICON_SHAPES)
    assert set(kit.content.classes) == set(CLASS_TINTS)
    for key, spell in kit.content.spells.items():
        assert set(spell.schools) <= set(SCHOOL_TINTS), key
        assert len(PowerLooks.tints(kit.rules, key)) == len(spell.schools), key
    for race in kit.content.races:
        world = kit.world(1, "paladin", race)
        hud = HudState(world, kit.rules, 3, 3, False)
        for key in (*kit.rules.abilities.for_player(world.player), "stone_ward", "rewind"):
            lines = HotbarHints.lines(hud, key)
            assert len(lines) >= 3 and all(text for text, _ in lines), key


def test_character_screen_text_fits_for_every_pairing(kit):
    text = UiTheme.build(FontBook()).text
    width = (PREVIEW.w - PADDING * 3) // 2 - 16
    for template in (*kit.content.races.values(), *kit.content.classes.values()):
        sentences = [template.blurb, "points"]
        sentences += [line for line, _ in TraitLines.pros_and_cons(template)]
        rows = sum(len(text.wrap(sentence, width)) for sentence in sentences)
        assert COLUMNS_TOP + 32 + rows * TEXT_LINE <= TABLE_TOP - 14, template.key
    for key in kit.rules.abilities.keys:
        ability = kit.rules.abilities.get(key)
        shown = f"{ability.display_name}: {ability.summary}"
        used = POWER_X + text.fonts.width(shown, 22)
        assert used <= PREVIEW.w - 16, key


def test_the_warrior_shows_both_shield_bash_and_cleave(kit):
    theme = UiTheme.build(FontBook())
    panel = CharacterPreviewPanel(theme, GameAssets.build(kit.content))
    shown = {}
    for race, klass in product(kit.content.races.values(), kit.content.classes.values()):
        choice = CharacterChoice(klass.key, race.key)
        shown[klass.key] = panel.powers(choice)
        assert all(
            POWER_X + theme.text.fonts.width(text, 22) <= PREVIEW.w - 16
            for _, _, text in shown[klass.key]
        )
    assert [(n, key) for n, key, _ in shown["warrior"]] == [
        (1, "shield_bash"),
        (1, "cleave"),
        (2, "brace"),
        (3, "switch"),
    ]
    assert TIGHT_POWERS_TOP + len(shown["warrior"]) * TIGHT_POWER_ROW <= COLUMNS_TOP
    assert all(len(rows) <= POWER_ROWS for key, rows in shown.items() if key != "warrior")


def test_every_status_is_named_for_the_player(kit):
    effects = [effect for spell in kit.content.spells.values() for effect in spell.effects]
    kinds = {effect.text("kind") for effect in effects if effect.type == "dot"} | {"poison_dot"}
    assert len(kinds) > 1 and kinds <= set(DOTS)
    assert set(BUFFS) <= set(BUFF_ICONS) and set(BUFF_ICONS.values()) <= set(ICON_SHAPES)
    world = kit.world(1)
    world.player.status.dots["burn"] = [2, 3]
    chip = StatusChips.chips(HudState(world, kit.rules, 3, 3, False))[0]
    assert chip.label == "Burn: -2 HP a turn" and chip.turns == 3


def test_source_columns_never_touch():
    fonts, left = FontBook(), X + FontBook().width("Intelligence", 22)
    for label, right in [*((label, right) for _, label, right in COLUMNS), ("Total", RIGHT)]:
        assert right - fonts.width(label, 22) >= left + 6, label
        left = right


def test_every_content_letter_has_a_glyph(kit):
    content = kit.content
    texts = [item.name + item.desc for item in content.items.values()]
    texts += [monster.name + monster.desc for monster in content.monsters.values()]
    texts += [template.name + template.blurb for template in content.classes.values()]
    texts += [spell.name + spell.desc for spell in content.spells.values()]
    texts += [perk.name + perk.desc for perk in content.perks.values()]
    texts += [text for race in content.races.values() for text in (*race.pros, *race.cons)]
    texts += [text for row in content.classes.values() for text in (*row.pros, *row.cons)]
    texts += [spec.name + spec.description for spec in content.elements.values()]
    assert not set("".join(texts)) - set(GLYPHS) - {" "}


def test_icons_and_glyphs_are_rectangles():
    for shape in [*ICON_SHAPES.values(), *GLYPHS.values()]:
        assert len({len(row) for row in shape.split("|")}) == 1


def test_item_tooltips_fit_on_the_screen(kit):
    world = kit.world(1)
    theme = UiTheme.build(FontBook())
    tooltip, describer = Tooltip(theme), ItemDescriber(kit.content, kit.rules.naming)
    for theme.reading.large in (False, True):
        for key in kit.content.items:
            world.player.inventory.cells[0] = key
            lines = describer.lines(world, key) + GearComparison.lines(world, kit.rules, 0)
            width, height = tooltip.size(lines)
            assert width < SCREEN_WIDTH // 2 and height <= SCREEN_HEIGHT - 12, key


def test_wrap_keeps_words_and_indent():
    text = UiTheme.build(FontBook()).text
    lines = text.wrap("  one two three four five six seven", 120)
    assert len(lines) > 1 and all(line.startswith("  ") for line in lines)
    assert " ".join(line.strip() for line in lines) == "one two three four five six seven"
    assert all(text.fonts.width(line, 22) <= 120 for line in lines)
