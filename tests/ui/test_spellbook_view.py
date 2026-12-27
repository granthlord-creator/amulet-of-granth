"""
Classes or Structs:
    None

Purpose:
    This module checks that the spellbook screen and the mana bar draw without errors.
    A character who knows every spell must still fit every spell row on the panel.
    Hovering a row must report the spell under the mouse so clicks memorize the right one.

Description:
    Tests initialise pygame with the dummy video driver set by the shared conftest.
    The SpellbookView draws onto an off-screen surface built from a real world and rules.
    The HUD panel is drawn from a HudState snapshot to exercise the mana bar.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.font_book import FontBook
from aog.ui.hud_panel import HudPanel
from aog.ui.hud_state import HudState
from aog.ui.spellbook.spellbook_layout import PANEL
from aog.ui.spellbook.spellbook_view import SpellbookView
from aog.ui.theme import UiTheme


def test_spellbook_fits_every_spell_and_hit_tests(kit):
    pygame.init()
    theme = UiTheme.build(FontBook())
    world = kit.world(2, "blood_warlock")
    for key in kit.rules.spells.keys:
        world.player.spellbook.learn(key)
    screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    hud = HudState(world, kit.rules, 3, 3, False)
    view = SpellbookView(theme)
    view.draw(screen, hud, (0, 0))
    spell_rows = [row for row in view.rows if row.spell_key]
    assert len(spell_rows) == len(set(world.player.spellbook.known))
    assert all(PANEL.contains(row.rect) for row in view.rows)
    first = spell_rows[0]
    view.draw(screen, hud, first.rect.center)
    assert view.spell_at(first.rect.center) == first.spell_key
    HudPanel(theme).draw(screen, hud)
