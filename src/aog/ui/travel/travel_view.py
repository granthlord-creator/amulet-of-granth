"""
Classes or Structs:
    TravelView: The window with every floor the hero can travel to.

Purpose:
    This module shows all visited floors and the places the player knows there.
    Floors without a known way stay in the list, so nothing seems to be forgotten.
    When travel is not possible right now, the window says why.

Description:
    TravelView lays the floors out in columns and remembers the rectangle of every choice.
    TravelMode asks it what was clicked, and a PanelPointer lets the arrow keys choose.
    It runs on the main thread and never changes the world.
"""

from __future__ import annotations

import pygame

from aog.ui.keyboard import PanelPointer, RectWalker
from aog.ui.theme import UiTheme
from aog.ui.theme.close_button import CloseButton
from aog.ui.theme.constants import BODY, BRASS_LIGHT, FAINT, GAIN, GLASS_LIFT, LOSS, MUTED
from aog.ui.travel.known_floor import KnownFloor, KnownPlace

WINDOW = pygame.Rect(110, 50, 1060, 620)
MARGIN, GAP = 30, 24
TOP = WINDOW.y + 76
ROW, ROWS = 31, 15
COLUMN_W = (WINDOW.w - MARGIN * 2 - GAP) // 2
TITLE_X = 120
CHIP_W = 92
BACK = pygame.Rect(0, 0, 420, 32)
BACK.midbottom = (WINDOW.centerx, WINDOW.bottom - 16)
HINT = "Click a floor to go there. You stop if an enemy comes into view."
HERE = "You are here"
NO_WAY = "No known way"


class TravelView:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self._choices: list[tuple[pygame.Rect, KnownPlace]] = []
        self._shown: tuple[KnownFloor, ...] = ()
        self.pointer = PanelPointer()

    def _lay_out(self, floors: tuple[KnownFloor, ...], back: KnownPlace | None) -> None:
        """Lay out a new list and forget where the keyboard pointed."""
        self.pointer.release()
        self._shown, self._choices = floors, []
        for i, floor in enumerate(floors):
            row = self._row(i)
            # Places lie on top of their floor's row, so they have to be asked first.
            self._choices += zip(self._chips(row, floor), floor.places)
            self._choices.append((row, floor.arrival))
        if back is not None:
            self._choices.append((BACK, back))

    @staticmethod
    def _row(index: int) -> pygame.Rect:
        column, line = divmod(index, ROWS)
        left = WINDOW.x + MARGIN + column * (COLUMN_W + GAP)
        return pygame.Rect(left, TOP + line * ROW, COLUMN_W, ROW - 3)

    @staticmethod
    def _chips(row: pygame.Rect, floor: KnownFloor) -> list[pygame.Rect]:
        first = row.right - CHIP_W * len(floor.places)
        return [
            pygame.Rect(first + i * CHIP_W, row.y, CHIP_W - 2, row.h)
            for i in range(len(floor.places))
        ]

    def place_at(self, pos: tuple[int, int] | None) -> KnownPlace | None:
        if pos is None:
            return None
        return next((place for rect, place in self._choices if rect.collidepoint(pos)), None)

    def walk(self, direction: tuple[int, int]) -> None:
        """Move the keyboard's choice; the first press starts at the top."""
        rects = [self._free_part(rect, place) for rect, place in self._choices]
        if self.pointer.pos is None:
            rects.sort(key=lambda rect: (rect.x, rect.y))
        rect = RectWalker.step(rects, self.pointer.pos, direction)
        if rect is not None:
            self.pointer.point(rect)

    @staticmethod
    def _free_part(rect: pygame.Rect, place: KnownPlace) -> pygame.Rect:
        """The left end of a floor's row, which no place ever covers."""
        if place.spot is None:
            return pygame.Rect(rect.x, rect.y, TITLE_X, rect.h)
        return rect

    def draw(
        self,
        screen: pygame.Surface,
        floors: tuple[KnownFloor, ...],
        back: KnownPlace | None,
        refusal: str | None,
        mouse: tuple[int, int],
    ) -> None:
        if floors is not self._shown:
            self._lay_out(floors, back)
        theme, text = self._theme, self._theme.text
        theme.frames.dim(screen, (6, 5, 12, 190))
        theme.frames.window(screen, WINDOW)
        CloseButton.draw(screen, WINDOW)
        theme.headings.draw(screen, "Travel", WINDOW.centerx, WINDOW.y + 12, 34)
        chosen = self.place_at(self.pointer.at(mouse))
        hint = (chosen.about if chosen is not None else "") or HINT
        note, color = (hint, MUTED) if refusal is None else (f"{refusal}.", LOSS)
        text.draw(screen, note, (WINDOW.centerx, WINDOW.y + 50), color, center=True)
        for i, floor in enumerate(floors):
            self._floor(screen, self._row(i), floor, chosen, refusal is None)
        if back is not None:
            theme.frames.plate(screen, BACK)
            if chosen is back:
                screen.fill(GLASS_LIFT, BACK.inflate(-8, -8))
            usable = back.reachable and refusal is None
            color = BRASS_LIGHT if usable else FAINT
            text.draw(screen, back.label, (BACK.centerx, BACK.y + 9), color, center=True)

    def _floor(
        self,
        screen: pygame.Surface,
        row: pygame.Rect,
        floor: KnownFloor,
        chosen: KnownPlace | None,
        free: bool,
    ) -> None:
        text, arrival = self._theme.text, floor.arrival
        usable = free and arrival.reachable
        if chosen is arrival and not floor.current:
            screen.fill(GLASS_LIFT, row)
        name = GAIN if floor.current else BRASS_LIGHT if usable else FAINT
        text.draw(screen, arrival.label, (row.x + 8, row.y + 7), name)
        title = floor.title
        if floor.current:
            title = HERE
        elif not arrival.reachable:
            title = NO_WAY
        color = BODY if usable or floor.current else FAINT
        text.draw(screen, title, (row.x + TITLE_X, row.y + 7), color)
        for chip, place in zip(self._chips(row, floor), floor.places):
            if chosen is place:
                screen.fill(GLASS_LIFT, chip)
            sign = self._theme.powers.icon(place.icon, usable=free and place.reachable)
            screen.blit(sign, sign.get_rect(midleft=(chip.x + 2, chip.centery)))
            color = place.color if free and place.reachable else FAINT
            left = chip.x + sign.get_width() + 6
            text.draw(screen, place.label, (left, chip.y + 7), color)
