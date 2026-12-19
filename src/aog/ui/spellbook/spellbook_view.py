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
from aog.ecs.world import World
from aog.rendering.constants import CYAN, GOLD, GREY, SCREEN_HEIGHT, SCREEN_WIDTH, WHITE
from aog.rendering.text_renderer import TextRenderer
from aog.systems.game_rules import GameRules
from aog.systems.spells.constants import SCHOOL_NAMES
from aog.ui.constants import PANEL_BORDER, PANEL_FILL, SLOT_HOVER
from aog.ui.spellbook.spellbook_layout import PANEL, SpellbookLayout, SpellbookRow

DETAIL_Y = PANEL.bottom - 92
WRAP_PX = PANEL.w - 60


class SpellbookView:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text
        self._layout = SpellbookLayout()
        self.rows: list[SpellbookRow] = []

    def spell_at(self, pos: tuple[int, int]) -> str | None:
        for row in self.rows:
            if row.spell_key and row.rect.collidepoint(pos):
                return row.spell_key
        return None

    def draw(
        self, screen: pygame.Surface, world: World, rules: GameRules, mouse: tuple[int, int]
    ) -> None:
        book = world.player.spellbook
        if book is None:
            return
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 170))
        screen.blit(shade, (0, 0))
        pygame.draw.rect(screen, (0, 0, 0), PANEL.inflate(6, 6))
        pygame.draw.rect(screen, PANEL_FILL, PANEL)
        pygame.draw.rect(screen, PANEL_BORDER, PANEL, 2)
        title = f"SPELLBOOK   hotbar {len(book.memorized)}/{MAX_MEMORIZED}"
        self._text.draw(screen, title, (PANEL.x + 20, PANEL.y + 12), GOLD, 30)
        hint = "Click a spell to memorize or forget it.  M or Esc closes."
        hint_x = PANEL.right - 20 - self._text.fonts.width(hint, 20)
        self._text.draw(screen, hint, (hint_x, PANEL.y + 18), GREY, 20)
        spells = rules.content.spells
        self.rows = self._layout.rows(book.known, spells)
        if not self.rows:
            empty = "You know no spells. Read spell tomes to learn them."
            self._text.draw(screen, empty, (PANEL.centerx, PANEL.centery), GREY, 24, True)
        hovered = self.spell_at(mouse)
        for row in self.rows:
            memorized = row.spell_key in book.memorized
            self._row(screen, world, rules, row, row.spell_key == hovered, memorized)
        if hovered is not None:
            self._details(screen, world, rules, spells[hovered])

    def _row(
        self,
        screen: pygame.Surface,
        world: World,
        rules: GameRules,
        row: SpellbookRow,
        hover: bool,
        memorized: bool,
    ) -> None:
        x, y = row.rect.x, row.rect.y
        if row.header:
            self._text.draw(screen, row.header.upper(), (x, y + 2), CYAN, 20)
            return
        template = rules.content.spells[row.spell_key]
        if hover:
            pygame.draw.rect(screen, SLOT_HOVER, row.rect)
        pygame.draw.circle(screen, template.color, (x + 8, y + 11), 6, 0 if memorized else 2)
        self._text.draw(screen, template.name, (x + 20, y + 2), GOLD if memorized else WHITE, 20)
        cost = rules.spells.cost_label(world.player, row.spell_key)
        cost_x = row.rect.right - self._text.fonts.width(cost, 18)
        self._text.draw(screen, cost, (cost_x, y + 3), GREY, 18)

    def _details(
        self, screen: pygame.Surface, world: World, rules: GameRules, template: SpellTemplate
    ) -> None:
        schools = " + ".join(SCHOOL_NAMES[s] for s in template.schools)
        kind = "Projectile" if template.is_projectile else "Instant"
        if template.pierce:
            kind += ", pierces"
        cost = rules.spells.cost_label(world.player, template.key)
        head = f"{template.name}  -  {schools}  -  {kind}, {template.shape.replace('_', ' ')}"
        info = f"Cost {cost}   Cooldown {template.cooldown}   Range {template.range}"
        rule_y = DETAIL_Y - 8
        pygame.draw.line(screen, PANEL_BORDER, (PANEL.x + 16, rule_y), (PANEL.right - 16, rule_y))
        self._text.draw(screen, head, (PANEL.x + 20, DETAIL_Y), template.color, 22)
        self._text.draw(screen, info, (PANEL.x + 20, DETAIL_Y + 24), GREY, 20)
        for i, line in enumerate(self._wrap(template.desc)[:2]):
            self._text.draw(screen, line, (PANEL.x + 20, DETAIL_Y + 48 + i * 20), WHITE, 20)

    def _wrap(self, text: str) -> list[str]:
        lines, line = [], ""
        for word in text.split():
            candidate = f"{line} {word}".strip()
            if line and self._text.fonts.width(candidate, 20) > WRAP_PX:
                lines.append(line)
                line = word
            else:
                line = candidate
        return lines + ([line] if line else [])
