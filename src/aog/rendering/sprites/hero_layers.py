"""
Classes or Structs:
    HeroLayers: The pictures that a moving hero is put together from.

Purpose:
    A hero who swings a sword needs the sword apart from the body.
    This value carries the pieces from the painter to the puppet.
    It says nothing about how they move.

Description:
    HeroLayers is a frozen dataclass of pictures at art size without an outline.
    The figure is the body with everything worn on it.
    A hand that holds nothing has an empty picture.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame


@dataclass(frozen=True, slots=True, eq=False)
class HeroLayers:
    figure: pygame.Surface
    cape: pygame.Surface
    main_hand: pygame.Surface
    off_hand: pygame.Surface
