"""
Classes or Structs:
    Cue: Frozen description of one lesson bubble.

Purpose:
    This module says what a bubble shows and which thing it points at.
    The lessons choose the words, and the bubble painter finds the place on the screen.
    Few words fit into it, because a new player should act and not read.

Description:
    Cue is a frozen slotted dataclass that points at a map tile or at a screen rectangle.
    The keys are names of bindings, so a changed key is shown correctly.
    A cue with in_bag set belongs to the open bag, and all others belong to the map.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from aog.core.types import Point


@dataclass(frozen=True, slots=True)
class Cue:
    text: str
    keys: tuple[str, ...] = ()
    tile: Point | None = None
    rect: pygame.Rect | None = None
    shifted: bool = False
    in_bag: bool = False
