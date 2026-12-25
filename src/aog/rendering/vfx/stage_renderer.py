"""
Classes or Structs:
    StageRenderer: Draws stains, tracks, flights and links of the EffectStage.

Purpose:
    Effects lie partly on the floor and partly in the air.
    This renderer paints the floor part before the creatures and the air part after the light.
    Magic in unseen places stays hidden, while the hero's own effects always show.

Description:
    StageRenderer reads the EffectStage and asks the FrameBook for pictures.
    Draw_ground and draw_over are called by the WorldRenderer at the right moments.
    Streams and bolts are painted live by the LinkPainter.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pygame

from aog.ecs.world import World
from aog.effects.vfx.constants import ART_FPS, ART_SCALE, GROUND, OVER
from aog.rendering.constants import TILE
from aog.rendering.vfx.frame_book import FrameBook
from aog.rendering.vfx.frame_look import FrameLook
from aog.rendering.vfx.link_painter import LinkPainter

if TYPE_CHECKING:
    from aog.effects.vfx.anchor import Anchor
    from aog.effects.vfx.effect_stage import EffectStage
    from aog.effects.vfx.playing_track import PlayingTrack

STAIN_ALPHA = 215


class StageRenderer:
    def __init__(self, frames: FrameBook) -> None:
        self._frames = frames

    def draw_ground(
        self, screen: pygame.Surface, stage: EffectStage, world: World, offset: tuple[int, int]
    ) -> None:
        for stain in stage.stains:
            look = FrameLook(mirrored=stain.mirrored, tint=stain.tint)
            image, (ox, oy) = self._frames.frame(stain.track, stain.track.frames - 1, look)
            image.set_alpha(STAIN_ALPHA)
            screen.blit(image, (stain.x + ox + offset[0], stain.y + oy + offset[1]))
            image.set_alpha(255)
        self._tracks(screen, stage, world, offset, GROUND)

    def draw_over(
        self, screen: pygame.Surface, stage: EffectStage, world: World, offset: tuple[int, int]
    ) -> None:
        for link in stage.links:
            if self._seen(world, link.source) or self._seen(world, link.goal):
                LinkPainter.draw(screen, link, offset)
        self._tracks(screen, stage, world, offset, OVER)
        self._flights(screen, stage, offset)

    def _tracks(
        self,
        screen: pygame.Surface,
        stage: EffectStage,
        world: World,
        offset: tuple[int, int],
        layer: str,
    ) -> None:
        for playing in stage.tracks:
            index = playing.frame
            if playing.track.layer != layer or index is None:
                continue
            if self._seen(world, playing.anchor):
                image, (ox, oy) = self._frames.frame(playing.track, index, self._look(playing))
                spot = playing.anchor
                screen.blit(image, (spot.x + ox + offset[0], spot.y + oy + offset[1]))

    def _flights(
        self, screen: pygame.Surface, stage: EffectStage, offset: tuple[int, int]
    ) -> None:
        for flight in stage.flights.values():
            x, y = flight.position
            for track in flight.tracks:
                mirrored, angle = self.facing(flight.angle)
                look = FrameLook.turned(angle, mirrored)
                index = int(flight.age * ART_FPS) % track.frames
                image, (ox, oy) = self._frames.frame(track, index, look)
                screen.blit(image, (x + ox + offset[0], y + oy + offset[1]))

    @staticmethod
    def facing(angle: float) -> tuple[bool, float]:
        """Mirror pictures that fly left, so flames and drips never hang upside down."""
        half = math.pi
        if abs(angle) <= half / 2 + 0.01:
            return False, angle
        return True, angle - half if angle > 0 else angle + half

    @staticmethod
    def _look(playing: PlayingTrack) -> FrameLook:
        if playing.tint is not None:
            return FrameLook(mirrored=playing.mirrored, tint=playing.tint)
        reach = round(playing.reach / ART_SCALE) + TILE // 4 if playing.reach else 0
        return FrameLook.turned(playing.angle, playing.mirrored, reach)

    @staticmethod
    def _seen(world: World, spot: Anchor) -> bool:
        x, y = spot.tile
        if spot.eid == world.player.eid:
            return True
        return world.game_map.in_bounds(x, y) and bool(world.visible[x, y])
