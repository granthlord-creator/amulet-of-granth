"""
Classes or Structs:
    LinkPainter: Draws streams of blood and bolts of lightning between two points.

Purpose:
    Links join creatures at any distance, so they are drawn live instead of from a sheet.
    They use the same fat pixels and dark rims as the drawn effects.
    That way nobody can tell which part of a spell was drawn by hand.

Description:
    LinkPainter works on a small art-pixel canvas and enlarges it once.
    A stream is a bent row of round drops that swells and thins as it flows.
    A bolt is a jagged line that jumps to a new shape many times a second.
"""

from __future__ import annotations

import math
import random
from typing import TYPE_CHECKING

import pygame

from aog.effects.vfx.constants import ART_FPS, ART_SCALE
from aog.effects.vfx.effect_link import BOLT, CHAIN

if TYPE_CHECKING:
    from aog.effects.vfx.playing_link import PlayingLink

MARGIN = 14
STEP = 1.4
BOLT_STEP = 7.0
CHAIN_STEP = 5
BOLT_CHANGES = 18
INK = (14, 10, 18)
Points = list[tuple[float, float]]


class LinkPainter:
    @classmethod
    def draw(
        cls, screen: pygame.Surface, playing: PlayingLink, offset: tuple[int, int]
    ) -> None:
        if playing.age < 0:
            return
        ends = [(a.x / ART_SCALE, a.y / ART_SCALE) for a in (playing.source, playing.goal)]
        left = int(min(x for x, _ in ends)) - MARGIN - int(abs(playing.link.bend))
        top = int(min(y for _, y in ends)) - MARGIN - int(abs(playing.link.bend))
        width = int(abs(ends[0][0] - ends[1][0])) + 2 * MARGIN + 2 * int(abs(playing.link.bend))
        height = int(abs(ends[0][1] - ends[1][1])) + 2 * MARGIN + 2 * int(abs(playing.link.bend))
        art = pygame.Surface((width, height), pygame.SRCALPHA)
        start, goal = ((x - left, y - top) for x, y in ends)
        if playing.link.kind == BOLT:
            cls._bolt(art, playing, start, goal)
        elif playing.link.kind == CHAIN:
            cls._chain(art, playing, start, goal)
        else:
            cls._stream(art, playing, start, goal)
        big = pygame.transform.scale(art, (width * ART_SCALE, height * ART_SCALE))
        screen.blit(big, (left * ART_SCALE + offset[0], top * ART_SCALE + offset[1]))

    @staticmethod
    def _bolt(
        art: pygame.Surface,
        playing: PlayingLink,
        start: tuple[float, float],
        goal: tuple[float, float],
    ) -> None:
        link = playing.link
        rng = random.Random(link.seed * 101 + int(playing.age * BOLT_CHANGES))
        dx, dy = goal[0] - start[0], goal[1] - start[1]
        length = math.hypot(dx, dy) or 1.0
        points: Points = [start]
        for i in range(1, max(2, int(length / BOLT_STEP))):
            share, sway = i / max(2, int(length / BOLT_STEP)), rng.uniform(-4.5, 4.5)
            points.append(
                (
                    start[0] + dx * share - dy / length * sway,
                    start[1] + dy * share + dx / length * sway,
                )
            )
        points.append(goal)
        width = max(1, round(link.width))
        light, warm, cool = link.palette[:3]
        for color, thick in ((cool, width + 3), (warm, width + 1), (light, max(1, width - 1))):
            pygame.draw.lines(art, color, False, points, thick)

    @staticmethod
    def _chain(
        art: pygame.Surface,
        playing: PlayingLink,
        start: tuple[float, float],
        goal: tuple[float, float],
    ) -> None:
        """Round links and side-on links in turn, outlined so they read on every floor."""
        light, warm, dark = playing.link.palette[:3]
        dx, dy = goal[0] - start[0], goal[1] - start[1]
        length = math.hypot(dx, dy) or 1.0
        ux, uy = dx / length, dy / length
        for pass_color in (dark, None):
            for i in range(int(length / CHAIN_STEP) + 1):
                x = goal[0] - ux * i * CHAIN_STEP
                y = goal[1] - uy * i * CHAIN_STEP
                if i % 2:
                    ends = (x - ux * 2, y - uy * 2), (x + ux * 2, y + uy * 2)
                    pygame.draw.line(art, pass_color or light, *ends, 3 if pass_color else 1)
                else:
                    radius = 4 if pass_color else 3
                    spot = (round(x), round(y))
                    rim = 0 if pass_color else 1
                    pygame.draw.circle(art, pass_color or warm, spot, radius, rim)

    @staticmethod
    def _stream(
        art: pygame.Surface,
        playing: PlayingLink,
        start: tuple[float, float],
        goal: tuple[float, float],
    ) -> None:
        link, index = playing.link, int(playing.age * ART_FPS)
        if index >= len(link.head):
            return
        head, tail = link.head[index], link.tail[index]
        dx, dy = goal[0] - start[0], goal[1] - start[1]
        length = math.hypot(dx, dy) or 1.0
        drops: list[tuple[float, float, float]] = []
        for i in range(int((head - tail) * length / STEP) + 1):
            share = min(head, tail + i * STEP / length)
            sway = math.sin(share * math.pi) * link.bend
            sway += math.sin(share * 9 + playing.age * 11 + link.seed) * 1.2
            swell = 0.75 + 0.45 * math.sin(share * 14 - playing.age * 15 + link.seed)
            thick = link.width * max(0.35, swell) * (0.6 + 0.4 * math.sin(share * math.pi))
            x = start[0] + dx * share - dy / length * sway
            drops.append((x, start[1] + dy * share + dx / length * sway, thick))
        shine, body, shade = link.palette[:3]
        for grow, color in ((1.6, INK), (0.7, shade), (0.0, body)):
            for x, y, thick in drops:
                pygame.draw.circle(art, color, (round(x), round(y)), max(1.0, thick + grow))
        for x, y, thick in drops[::3]:
            if thick > 1.1:
                art.set_at((round(x), round(y - thick / 2)), shine)
