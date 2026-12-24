"""
Classes or Structs:
    SpellbookRow: Frozen placed row of the spellbook, either a school header or a spell.
    SpellbookLayout: Places the known spells, grouped by school, into columns on the panel.

Purpose:
    This module decides where every line of the spellbook screen goes.
    Spells are grouped under their school, and duo spells get a group of their own.
    Drawing and mouse hit-testing both use the same rows, so clicks always match the picture.

Description:
    SpellbookLayout is a stateless helper that turns a list of known spell keys into rows.
    Rows fill a column from top to bottom and then continue in the next column.
    Keys are visited in school order and then in spells json order, which keeps the list stable.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from aog.content.spell_template import SpellTemplate
from aog.systems.spells.constants import SCHOOL_NAMES, SCHOOL_ORDER

PANEL = pygame.Rect(90, 40, 1100, 600)
COLUMNS = 4
ROW_H = 22
TOP = 92
ROWS_PER_COLUMN = 20
DUO_GROUP = "Duo"


@dataclass(frozen=True, slots=True)
class SpellbookRow:
    rect: pygame.Rect
    spell_key: str = ""
    header: str = ""


class SpellbookLayout:
    @staticmethod
    def groups(known: list[str], spells: dict[str, SpellTemplate]) -> list[tuple[str, list[str]]]:
        found = [k for k in spells if k in known]
        groups = [
            (SCHOOL_NAMES[school], [k for k in found if spells[k].schools == (school,)])
            for school in SCHOOL_ORDER
        ]
        groups.append((DUO_GROUP, [k for k in found if spells[k].is_duo]))
        return [(name, keys) for name, keys in groups if keys]

    def rows(self, known: list[str], spells: dict[str, SpellTemplate]) -> list[SpellbookRow]:
        width = (PANEL.w - 40) // COLUMNS
        out: list[SpellbookRow] = []
        index = 0
        for name, keys in self.groups(known, spells):
            entries = [("", name)] + [(k, "") for k in keys]
            if index % ROWS_PER_COLUMN == ROWS_PER_COLUMN - 1:
                index += 1
            for key, header in entries:
                column, row = divmod(index, ROWS_PER_COLUMN)
                left = PANEL.x + 20 + column * width
                rect = pygame.Rect(left, TOP + row * ROW_H, width - 8, ROW_H)
                out.append(SpellbookRow(rect, key, header))
                index += 1
        return out
