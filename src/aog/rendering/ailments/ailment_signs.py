"""
Classes or Structs:
    AilmentSigns: Holds the small signs for effects that a body cannot show.

Purpose:
    This module draws a sign for fear, blindness, broken armour and their like.
    Each sign has its own shape, so nobody has to tell them apart by colour.
    Good news for the hero and danger use different colours.

Description:
    AilmentSigns keeps one picture for every sign name that Ailments can return.
    The drawings are rows of dots painted by PixelSign.
    A cache makes sure that each one is painted once.
"""

from __future__ import annotations

from functools import lru_cache

import pygame

from aog.core.types import Color
from aog.rendering.pixel_sign import PixelSign

GOLD: Color = (255, 214, 90)
VIOLET: Color = (200, 130, 255)
STEEL: Color = (190, 214, 235)
DANGER: Color = (255, 96, 80)

SIGNS: dict[str, tuple[Color, tuple[str, ...]]] = {
    "turned": (
        VIOLET,
        ("..#....", ".######", "..#...#", ".......", "#...#..", "######.", "....#.."),
    ),
    "doom": (
        DANGER,
        ("#######", ".#...#.", "..#.#..", "...#...", "..#.#..", ".#.#.#.", "#######"),
    ),
    "fear": (
        STEEL,
        ("...#...", "...#...", "..###..", ".#####.", ".#####.", ".#####.", "..###.."),
    ),
    "blind": (
        GOLD,
        ("#......", ".####..", "#.#..#.", "#..#..#", ".#..#.#", "..####.", "......#"),
    ),
    "disarmed": (
        STEEL,
        ("#.....#", ".#...##", "....##.", "..##...", ".##....", "##.#...", "#...#.."),
    ),
    "aim": (
        GOLD,
        ("..###..", ".#...#.", "#..#..#", "#.###.#", "#..#..#", ".#...#.", "..###.."),
    ),
    "anger": (
        DANGER,
        ("..#.#..", "..#.#..", "###.###", ".......", "###.###", "..#.#..", "..#.#.."),
    ),
    "chain": (
        GOLD,
        ("###....", "#.#....", "####...", "..###..", "...####", "....#.#", "....###"),
    ),
    "hex": (
        VIOLET,
        ("..###..", ".#####.", "#.###.#", "##.#.##", ".#####.", "..#.#..", "..###.."),
    ),
    "broken": (
        GOLD,
        ("###.###", "###..##", "##.####", "###..##", ".###.#.", "..#.#..", "...#..."),
    ),
    "weak": (
        STEEL,
        ("..###..", "..###..", "..###..", "#######", ".#####.", "..###..", "...#..."),
    ),
    "fast": (
        DANGER,
        ("...#...", "..###..", ".##.##.", "##.#.##", "..###..", ".##.##.", "##...##"),
    ),
    "guard": (
        DANGER,
        ("#######", "#..#..#", "#..#..#", "#######", "#..#..#", ".#.#.#.", "..###.."),
    ),
}


class AilmentSigns:
    names: tuple[str, ...] = tuple(SIGNS)

    @staticmethod
    @lru_cache(maxsize=None)
    def of(name: str) -> pygame.Surface:
        color, rows = SIGNS[name]
        return PixelSign.paint(rows, color)
