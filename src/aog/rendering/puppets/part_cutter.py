"""
Classes or Structs:
    PartCutter: Cuts a finished sprite into the parts of a puppet.

Purpose:
    The monsters are drawn as whole pictures, and nobody wants to draw them again in pieces.
    This module takes the dark outline off and cuts the rest along simple boxes.
    The puppet draws a fresh outline around whatever pose the pieces are in.

Description:
    PartCutter is a stateless helper that works on numpy copies of the picture.
    Only outline pixels that are connected to the outside are removed, so eyes and mouths stay.
    The boxes are cut in the given order, and the body is what remains.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from typing import Any

import numpy as np
import pygame

from aog.rendering.puppets.constants import BOARD, BODY, FOOT_X, FOOT_Y
from aog.rendering.puppets.puppet_part import PuppetPart

DARK = 45
Box = tuple[int, int, int, int]
Cut = tuple[str, tuple[Box, ...], tuple[float, float] | None, bool]


class PartCutter:
    @classmethod
    def cut(
        cls, sprite: pygame.Surface, foot: tuple[int, int], cuts: Iterable[Cut]
    ) -> tuple[PuppetPart, ...]:
        """Parts of a sprite whose feet stand on the lower edge of the foot pixel."""
        rest, parts = sprite.copy(), []
        for name, boxes, pivot, bare in cuts:
            piece = pygame.Surface(rest.get_size(), pygame.SRCALPHA)
            for x0, y0, x1, y1 in boxes:
                area = pygame.Rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1)
                piece.blit(rest, area, area)
                rest.fill((0, 0, 0, 0), area)
            parts.append(cls.place(name, piece, foot, pivot, bare))
        return (*parts, cls.place(BODY, rest, foot, None))

    @staticmethod
    def place(
        name: str,
        picture: pygame.Surface,
        foot: tuple[int, int],
        pivot: tuple[float, float] | None,
        bare: bool = False,
    ) -> PuppetPart:
        board = pygame.Surface((BOARD, BOARD), pygame.SRCALPHA)
        left, top = FOOT_X - foot[0], FOOT_Y - 1 - foot[1]
        board.blit(picture, (left, top))
        if pivot is None:
            return PuppetPart(name, board, (FOOT_X, FOOT_Y), 0.0, bare)
        x, y = pivot[0] + 0.5 + left, pivot[1] + 0.5 + top
        box = board.get_bounding_rect()
        corners = (box.topleft, box.topright, box.bottomleft, box.bottomright)
        reach = max(math.hypot(cx - x, cy - y) for cx, cy in corners)
        return PuppetPart(name, board, (x, y), reach, bare)

    @classmethod
    def without_outline(cls, sprite: pygame.Surface) -> pygame.Surface:
        out = sprite.copy()
        solid = pygame.surfarray.array_alpha(sprite) > 0
        dark = (pygame.surfarray.array3d(sprite).sum(axis=2) < DARK) & solid
        outside = np.pad(~solid, 1, constant_values=True)
        edge, size = np.pad(dark, 1), 0
        while size != outside.sum():
            size = outside.sum()
            outside |= cls._grown(outside) & edge
        alpha = pygame.surfarray.pixels_alpha(out)
        alpha[outside[1:-1, 1:-1]] = 0
        del alpha
        return out

    @staticmethod
    def _grown(area: np.ndarray) -> np.ndarray:
        grown = area.copy()
        grown[1:] |= area[:-1]
        grown[:-1] |= area[1:]
        grown[:, 1:] |= area[:, :-1]
        grown[:, :-1] |= area[:, 1:]
        return grown


def read_cuts(parts: Mapping[str, Mapping[str, Any]]) -> tuple[Cut, ...]:
    """The cuts of one figure as its data file describes them."""
    return tuple(
        (
            name,
            tuple((b[0], b[1], b[2], b[3]) for b in part["boxes"]),
            (part["pivot"][0], part["pivot"][1]) if "pivot" in part else None,
            bool(part.get("bare", False)),
        )
        for name, part in parts.items()
    )
