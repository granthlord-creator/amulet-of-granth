"""
Classes or Structs:
    SpellbookView: Draws the spellbook panel and tells which spell row is under the mouse.

Purpose:
    This module shows every spell the player knows, grouped by school.
    Memorized spells are marked, and the hovered spell shows its full details at the bottom.
    Details include schools, delivery, cost in mana or blood, cooldown, range and effect.

Description:
    SpellbookView reads the world and rules each frame and lays rows out with SpellbookLayout.
    The last drawn rows are kept so the play mode can hit-test clicks against them.
    It runs on the main thread and never changes the world itself.
"""

from __future__ import annotations

import pygame

from aog.components.spellbook_component import MAX_MEMORIZED
from aog.rendering.constants import SCREEN_WIDTH
from aog.systems.spells.constants import SCHOOL_NAMES
from aog.ui.hotbar_hints import HotbarHints
from aog.ui.hud_state import HudState
from aog.ui.keywords import ExplainedTooltip
from aog.ui.spellbook.spellbook_layout import PANEL, SpellbookLayout, SpellbookRow
from aog.ui.theme import UiTheme
from aog.ui.theme.close_button import CloseButton
from aog.ui.theme.constants import BODY, BRASS_LIGHT, GLASS_LIFT, LOSS, MANA_TEXT, MUTED

HINT_Y = PANEL.bottom - 48
TOOLTIP_GAP = 6
NAME_X = 34
HINT = "Click a spell to put it on the hotbar or take it off."
EMPTY = "You know no spells yet. Read spell tomes to learn them."


class SpellbookView:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self._tooltip = ExplainedTooltip(theme)
        self._layout = SpellbookLayout()
        self.rows: list[SpellbookRow] = []

    def spell_at(self, pos: tuple[int, int]) -> str | None:
        for row in self.rows:
            if row.spell_key and row.rect.collidepoint(pos):
                return row.spell_key
        return None

    def draw(self, screen: pygame.Surface, hud: HudState, mouse: tuple[int, int]) -> None:
        book, spells = hud.world.player.spellbook, hud.rules.content.spells
        if book is None:
            return
        text = self._theme.text
        self._theme.frames.dim(screen, (6, 5, 12, 170))
        self._theme.frames.window(screen, PANEL)
        CloseButton.draw(screen, PANEL)
        self._theme.headings.draw(screen, "Spellbook", PANEL.centerx, PANEL.y + 14, 34)
        count = f"On the hotbar: {len(book.memorized)} of {MAX_MEMORIZED}"
        full = len(book.memorized) >= MAX_MEMORIZED
        text.draw(screen, count, (PANEL.x + 24, PANEL.y + 24), LOSS if full else BODY)
        used = self._theme.keys.width("spellbook")
        self._theme.keys.draw(screen, "spellbook", (PANEL.right - 82 - used, PANEL.y + 19))
        text.draw(screen, "Close", (PANEL.right - 74, PANEL.y + 24), BODY)
        self.rows = self._layout.rows(book.known, spells)
        if not self.rows:
            text.draw(screen, EMPTY, (PANEL.centerx, PANEL.centery), MUTED, center=True)
        hovered = self.spell_at(mouse)
        for row in self.rows:
            self._row(screen, hud, row, row.spell_key == hovered, row.spell_key in book.memorized)
        self._theme.frames.divider(screen, PANEL.x + 20, HINT_Y - 24, PANEL.w - 40)
        if self.rows:
            text.draw(screen, HINT, (PANEL.centerx, HINT_Y), MUTED, center=True)
        for row in self.rows:
            if hovered is not None and row.spell_key == hovered:
                self._explain(screen, hud, row)

    def _row(
        self, screen: pygame.Surface, hud: HudState, row: SpellbookRow, hover: bool, ready: bool
    ) -> None:
        x, y, text = row.rect.x, row.rect.y, self._theme.text
        if row.header:
            text.draw(screen, row.header, (x + 2, y + 7), BRASS_LIGHT)
            return
        template = hud.rules.content.spells[row.spell_key]
        if hover:
            screen.fill(GLASS_LIFT, row.rect)
        screen.blit(self._theme.powers.icon(row.spell_key, usable=ready), (x, y))
        text.draw(screen, template.name, (x + NAME_X, y + 7), BRASS_LIGHT if ready else BODY)
        costs, player = hud.rules.spells.costs, hud.world.player
        if template.hp_cost:
            price, color = f"-{costs.blood_cost(player, template)}", LOSS
        else:
            price, color = str(costs.mana_cost(player, template) or ""), MANA_TEXT
        text.draw(screen, price, (row.rect.right - 4, y + 7), color, right=True)

    def _explain(self, screen: pygame.Surface, hud: HudState, row: SpellbookRow) -> None:
        """The hotbar's tooltip beside the spell, on the side that has room for it."""
        template = hud.rules.content.spells[row.spell_key]
        lines = HotbarHints.lines(hud, row.spell_key)
        if template.is_duo:
            schools = " and ".join(SCHOOL_NAMES[school] for school in template.schools)
            lines.insert(1, (schools, MUTED))
        width = self._tooltip.size(lines)[0]
        left = row.rect.right + TOOLTIP_GAP
        if left + width > SCREEN_WIDTH - TOOLTIP_GAP:
            left = row.rect.x - TOOLTIP_GAP - width
        self._tooltip.draw(screen, lines, (left, row.rect.y))
