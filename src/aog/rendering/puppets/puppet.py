"""
Classes or Structs:
    Puppet: A figure made of parts that can be drawn in any pose.

Purpose:
    One drawing per figure is enough for all of its movements.
    The parts are shifted and turned, and the outline is drawn around the result.
    A figure at rest therefore looks exactly as it was drawn.

Description:
    Puppet is a Composite of PuppetPart objects, drawn from back to front.
    The draw method paints a pose at art size, mirrors it for figures that face left and
    enlarges it.
    It keeps no pictures itself, because the PuppetBook caches them for everybody.
"""

from __future__ import annotations

import math
from collections.abc import Iterable

import pygame

from aog.rendering.constants import OUTLINE, TILE
from aog.rendering.puppets.bow_string import BowString
from aog.rendering.puppets.constants import (
    ARM_LEFT,
    ARM_RIGHT,
    BOARD,
    BODY,
    FOOT_X,
    FOOT_Y,
    HAND,
    ORDER,
    SWEEP_COLOR,
    TILE_LEFT,
    TILE_TOP,
)
from aog.rendering.puppets.fist_painter import FistPainter
from aog.rendering.puppets.puppet_part import PuppetPart
from aog.rendering.puppets.puppet_pose import PuppetPose
from aog.rendering.puppets.sprite_look import SpriteLook
from aog.rendering.sprites.pixel_canvas import white_version

SCALE = 2
SWEEP_STEPS, SWEEP_WIDTH, SWEEP_ALPHA = 10, 5, 215
LYING = 2
SIDES = ((-1, 0), (1, 0), (0, -1), (0, 1))


class Puppet:
    def __init__(self, parts: Iterable[PuppetPart]) -> None:
        self._parts = tuple(sorted(parts, key=lambda part: ORDER.index(part.name)))
        self._hand = next((part for part in self._parts if part.name == HAND), None)
        self._string = BowString.of(self._hand)
        self._fists = FistPainter(self._parts)

    def ink(self, drawn: pygame.Surface) -> None:
        """Keep the dark pixels of the drawing that a fresh outline would not bring back."""
        board = self._assemble(PuppetPose())
        gaps = pygame.mask.from_surface(drawn)
        gaps.erase(pygame.mask.from_surface(board), (0, 0))
        for part in self._parts:
            if part.name != BODY:
                # Darkness beside a moving part would stay behind when the part moves away.
                shape = pygame.mask.from_surface(part.picture)
                for dx, dy in ((0, 0), *SIDES):
                    gaps.erase(shape, (dx, dy))
        body = next(part for part in self._parts if part.name == BODY)
        gaps.to_surface(body.picture, setcolor=OUTLINE, unsetcolor=None)

    def draw(self, pose: PuppetPose, facing: int) -> SpriteLook:
        board = self._assemble(pose)
        if pose.turn or pose.stretch != (100, 100) or pose.shift != (0, 0):
            board = self._whole(board, pose)
        box = board.get_bounding_rect()
        if not box.w:
            box = pygame.Rect(TILE_LEFT, TILE_TOP, 1, 1)
        art = board.subsurface(box)
        left, top = (box.x - TILE_LEFT) * SCALE, (box.y - TILE_TOP) * SCALE
        if (facing < 0) is not pose.mirrored:
            art = pygame.transform.flip(art, True, False)
            left = TILE - left - box.w * SCALE
        image = pygame.transform.scale_by(art, SCALE)
        return SpriteLook(image, white_version(image), left, top)

    def _assemble(self, pose: PuppetPose) -> pygame.Surface:
        moves = {name: (dx, dy, turn) for name, dx, dy, turn in pose.moves}
        trunk = moves.get(BODY, (0, 0, 0))
        parts: Iterable[PuppetPart] = self._parts
        if pose.hand_behind and self._hand is not None:
            parts = (self._hand, *(part for part in self._parts if part is not self._hand))
        board = pygame.Surface((BOARD, BOARD), pygame.SRCALPHA)
        solid = pygame.Mask((BOARD, BOARD))
        string = self._string if pose.string is not None else None
        for part in parts:
            if part.name in pose.hidden or (pose.fists and part.name in (ARM_LEFT, ARM_RIGHT)):
                continue
            if string is not None and part.name == HAND:
                part = string.bow
            dx, dy, turn = moves.get(part.name, (0, 0, 0))
            picture, (x, y) = self._turned(part.picture, part.pivot, turn)
            place = (x + dx, y + dy)
            shape = pygame.mask.from_surface(picture)
            # A part that has left its place gets its own edge, or it would melt into the body.
            if turn or abs(dx - trunk[0]) + abs(dy - trunk[1]) > 1:
                self._edge(board, shape, place, pygame.mask.from_surface(board))
            board.blit(picture, place)
            if not part.bare:
                solid.draw(shape, place)
        self._edge(board, solid, (0, 0), None)
        if string is not None:
            string.draw(board, moves.get(HAND, (0, 0, 0)), pose.string, self._fists.skin)
        if pose.fists is not None:
            self._fists.draw(board, trunk, pose.fists)
        if pose.sweep is not None and self._hand is not None:
            self._sweep(board, self._hand, moves.get(HAND, (0, 0, 0)), pose.sweep)
        return board

    @staticmethod
    def _turned(
        picture: pygame.Surface, pivot: tuple[float, float], turn: int
    ) -> tuple[pygame.Surface, tuple[int, int]]:
        """The picture turned clockwise around its pivot, and where its corner goes."""
        if not turn:
            return picture, (0, 0)
        out = pygame.transform.rotate(picture, -turn)
        arm = pygame.Vector2(BOARD / 2 - pivot[0], BOARD / 2 - pivot[1]).rotate(turn)
        x = pivot[0] + arm.x - out.get_width() / 2
        y = pivot[1] + arm.y - out.get_height() / 2
        return out, (round(x), round(y))

    @staticmethod
    def _edge(
        board: pygame.Surface,
        shape: pygame.Mask,
        place: tuple[int, int],
        within: pygame.Mask | None,
    ) -> None:
        """Draw the dark edge of a shape, either around it or only across what lies below."""
        edge = pygame.Mask(board.get_size())
        for dx, dy in SIDES:
            edge.draw(shape, (place[0] + dx, place[1] + dy))
        if within is None:
            edge.erase(pygame.mask.from_surface(board), (0, 0))
        else:
            edge = edge.overlap_mask(within, (0, 0))
        edge.to_surface(board, setcolor=OUTLINE, unsetcolor=None)

    @classmethod
    def _whole(cls, board: pygame.Surface, pose: PuppetPose) -> pygame.Surface:
        """Turn, squash and shift the finished figure around its feet."""
        picture, (x, y) = cls._turned(board, (FOOT_X, FOOT_Y - 4), pose.turn)
        wide, tall = pose.stretch
        if pose.stretch != (100, 100):
            size = (picture.get_width() * wide // 100, picture.get_height() * tall // 100)
            picture = pygame.transform.scale(picture, size)
            x = FOOT_X - round((FOOT_X - x) * wide / 100)
            y = FOOT_Y - round((FOOT_Y - y) * tall / 100)
        if pose.turn:
            # Whoever lies down stays on the ground and in the middle of the tile.
            box, share = picture.get_bounding_rect(), min(1.0, abs(pose.turn) / 90)
            x += round((FOOT_X - LYING - box.centerx - x) * share)
            y = FOOT_Y - box.bottom
        out = pygame.Surface((BOARD, BOARD), pygame.SRCALPHA)
        out.blit(picture, (x + pose.shift[0], y + pose.shift[1]))
        return out

    @staticmethod
    def _sweep(
        board: pygame.Surface,
        hand: PuppetPart,
        move: tuple[int, int, int],
        sweep: tuple[int, int],
    ) -> None:
        """The bright trail of a weapon, thin where the swing began."""
        x, y = hand.pivot[0] + move[0], hand.pivot[1] + move[1]
        outer, inner = [], []
        for i in range(SWEEP_STEPS + 1):
            share = i / SWEEP_STEPS
            angle = math.radians(sweep[0] + (sweep[1] - sweep[0]) * share - 90)
            near = hand.reach - SWEEP_WIDTH * share
            outer.append((x + math.cos(angle) * hand.reach, y + math.sin(angle) * hand.reach))
            inner.append((x + math.cos(angle) * near, y + math.sin(angle) * near))
        trail = pygame.Surface(board.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(trail, (*SWEEP_COLOR, SWEEP_ALPHA), [*outer, *reversed(inner)])
        board.blit(trail, (0, 0))
