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

from itertools import combinations

import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.font_book import FontBook
from aog.rendering.pixel_font.glyphs import GLYPHS
from aog.ui.constants import HUD_PLATES
from aog.ui.hotbar import Hotbar
from aog.ui.inventory.gear_comparison import GearComparison
from aog.ui.item_describer import ItemDescriber
from aog.ui.theme import UiTheme
from aog.ui.theme.icon_shapes import ICON_SHAPES
from aog.ui.tooltip import Tooltip


def test_plates_and_hotbar_never_overlap():
    areas = [*HUD_PLATES, *Hotbar(UiTheme.build(FontBook())).rects]
    window = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
    assert all(window.contains(area) for area in areas)
    assert not any(a.colliderect(b) for a, b in combinations(areas, 2))


def test_every_content_letter_has_a_glyph(kit):
    content = kit.content
    texts = [item.name + item.desc for item in content.items.values()]
    texts += [monster.name + monster.desc for monster in content.monsters.values()]
    texts += [template.name + template.blurb for template in content.classes.values()]
    texts += [spec.name + spec.description for spec in content.elements.values()]
    assert not set("".join(texts)) - set(GLYPHS) - {" "}


def test_icons_and_glyphs_are_rectangles():
    for shape in [*ICON_SHAPES.values(), *GLYPHS.values()]:
        assert len({len(row) for row in shape.split("|")}) == 1


def test_item_tooltips_fit_on_the_screen(kit):
    world = kit.world(1)
    theme = UiTheme.build(FontBook())
    tooltip, describer = Tooltip(theme), ItemDescriber(kit.content, kit.rules.naming)
    for key in kit.content.items:
        world.player.inventory.cells[0] = key
        lines = describer.lines(world, key) + GearComparison.lines(world, kit.rules, 0)
        width, height = tooltip.size(lines)
        assert width < SCREEN_WIDTH // 2 and height < SCREEN_HEIGHT - 20, key


def test_wrap_keeps_words_and_indent():
    text = UiTheme.build(FontBook()).text
    lines = text.wrap("  one two three four five six seven", 120)
    assert len(lines) > 1 and all(line.startswith("  ") for line in lines)
    assert " ".join(line.strip() for line in lines) == "one two three four five six seven"
    assert all(text.fonts.width(line, 22) <= 120 for line in lines)
