"""
Classes or Structs:
    PuppetPart: One piece of a figure that moves on its own.

Purpose:
    A figure is cut into a few pieces, such as a head, a leg or a weapon.
    Each piece remembers the point that it turns around.
    That is all a puppet needs to move it.

Description:
    PuppetPart is a frozen dataclass and its picture is as large as the whole board.
    The pivot is a place on that board, in art pixels.
    The reach is how far its pixels go from the pivot, and a bare part, such as the thin legs of a
    spider, gets no outline.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame


@dataclass(frozen=True, slots=True, eq=False)
class PuppetPart:
    name: str
    picture: pygame.Surface
    pivot: tuple[float, float]
    reach: float
    bare: bool = False
