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
from aog.content.spell_template import SpellTemplate
from aog.systems.spells.constants import SCHOOL_NAMES
from aog.ui.hud_state import HudState
from aog.ui.keywords import ExplainedTooltip
from aog.ui.power_looks import PowerLooks
from aog.ui.spellbook.spellbook_layout import PANEL, SpellbookLayout, SpellbookRow
from aog.ui.theme import UiTheme
from aog.ui.theme.close_button import CloseButton
from aog.ui.theme.constants import BODY, BRASS_LIGHT, FAINT, GLASS_LIFT, LOSS, MANA_TEXT, MUTED

DETAIL_Y = PANEL.bottom - 96
WRAP = PANEL.w - 60
HINT = "Click a spell to put it on the hotbar or take it off."
EMPTY = "You know no spells yet. Read spell tomes to learn them."


class SpellbookView:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self._words = ExplainedTooltip(theme)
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
        self._theme.frames.divider(screen, PANEL.x + 20, DETAIL_Y - 12, PANEL.w - 40)
        if hovered is not None:
            self._details(screen, hud, spells[hovered])
            place = next(row.rect for row in self.rows if row.spell_key == hovered)
            self._words.explain(screen, place, [(spells[hovered].desc, BODY)])
        elif self.rows:
            text.draw(screen, HINT, (PANEL.centerx, DETAIL_Y + 28), MUTED, center=True)

    def _row(
        self, screen: pygame.Surface, hud: HudState, row: SpellbookRow, hover: bool, ready: bool
    ) -> None:
        x, y, text = row.rect.x, row.rect.y, self._theme.text
        if row.header:
            text.draw(screen, row.header, (x + 2, y + 5), BRASS_LIGHT)
            return
        template = hud.rules.content.spells[row.spell_key]
        if hover:
            screen.fill(GLASS_LIFT, row.rect)
        look = PowerLooks.of(hud.rules, row.spell_key)
        icon_color = look.color if ready else FAINT
        self._theme.icons.draw(screen, look.icons[0], icon_color, (x, y))
        text.draw(screen, template.name, (x + 26, y + 5), BRASS_LIGHT if ready else BODY)
        costs, player = hud.rules.spells.costs, hud.world.player
        if template.hp_cost:
            price, color = f"-{costs.blood_cost(player, template)}", LOSS
        else:
            price, color = str(costs.mana_cost(player, template) or ""), MANA_TEXT
        text.draw(screen, price, (row.rect.right - 4, y + 5), color, right=True)

    def _details(self, screen: pygame.Surface, hud: HudState, template: SpellTemplate) -> None:
        text, x = self._theme.text, PANEL.x + 30
        schools = " and ".join(SCHOOL_NAMES[s] for s in template.schools)
        kind = "missile" if template.is_projectile else "instant"
        pierce = ", pierces" if template.pierce else ""
        width = text.draw(screen, template.name, (x, DETAIL_Y), template.color)
        about = f"{schools}, {kind}, {template.shape.replace('_', ' ')}{pierce}"
        text.draw(screen, about, (x + width + 20, DETAIL_Y), MUTED)
        cost = hud.rules.spells.cost_label(hud.world.player, template.key)
        facts = [f"Costs {cost}", f"Every {max(1, template.cooldown)} turns"]
        if not template.is_self_cast:
            facts.append(f"Range {template.range}")
        color = LOSS if template.hp_cost else MANA_TEXT
        used = text.draw(screen, "   ".join(facts), (x, DETAIL_Y + 22), color)
        failure, player = hud.rules.spells.failure, hud.world.player
        color = LOSS if failure.chance(player, template) else MUTED
        text.draw(screen, failure.label(player, template), (x + used + 20, DETAIL_Y + 22), color)
        for i, line in enumerate(text.wrap(template.desc, WRAP)[:2]):
            text.draw(screen, line, (x, DETAIL_Y + 44 + i * 22), BODY)
