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
    The WallClipper cuts every picture at walls, and the LinkPainter paints streams and bolts.
"""

from __future__ import annotations

import math
from dataclasses import replace
from typing import TYPE_CHECKING

import pygame

from aog.core.types import Point
from aog.ecs.world import World
from aog.effects.divine_art import DIVINE_FROM_THE_SKY
from aog.effects.vfx.constants import ART_FPS, ART_SCALE, GROUND, OVER
from aog.rendering.constants import TILE
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.rendering.vfx.frame_book import FrameBook
from aog.rendering.vfx.frame_look import FrameLook
from aog.rendering.vfx.link_painter import LinkPainter
from aog.rendering.vfx.wall_clipper import WallClipper
from aog.world.blast_area import BlastArea

if TYPE_CHECKING:
    from aog.effects.vfx.anchor import Anchor
    from aog.effects.vfx.effect_stage import EffectStage
    from aog.effects.vfx.playing_track import PlayingTrack

STAIN_ALPHA = 215
SPIN_STEPS = 8
# Light and lightning come from above, so a wall behind them does not cut them.
FROM_THE_SKY = frozenset({"holy_ground", "call_lightning"}) | DIVINE_FROM_THE_SKY


class StageRenderer:
    def __init__(self, frames: FrameBook, walls: WallClipper, atlas: SpriteAtlas) -> None:
        self._frames = frames
        self._walls = walls
        self._atlas = atlas

    def draw_ground(
        self, screen: pygame.Surface, stage: EffectStage, world: World, offset: tuple[int, int]
    ) -> None:
        for stain in stage.stains:
            look = FrameLook(mirrored=stain.mirrored, tint=stain.tint)
            image, (ox, oy) = self._frames.frame(stain.track, stain.track.frames - 1, look)
            corner = (stain.x + ox, stain.y + oy)
            spot = (int(stain.x // TILE), int(stain.y // TILE))
            self._walls.blit(
                screen,
                world.game_map,
                image,
                corner,
                (spot,),
                GROUND,
                offset,
                alpha=STAIN_ALPHA,
            )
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
                self._walls.blit(
                    screen,
                    world.game_map,
                    image,
                    (spot.x + ox, spot.y + oy),
                    self._sources(world, spot.tile),
                    layer,
                    offset,
                    falling=layer == OVER and playing.track.key in FROM_THE_SKY,
                )

    def _flights(
        self, screen: pygame.Surface, stage: EffectStage, offset: tuple[int, int]
    ) -> None:
        for flight in stage.flights.values():
            if flight.age < 0:
                continue
            x, y = flight.position
            if flight.item:
                image = self._spun(flight.item, flight.age)
                place = image.get_rect(center=(round(x + offset[0]), round(y + offset[1])))
                screen.blit(image, place)
                continue
            for track in flight.tracks:
                mirrored, angle = self.facing(flight.angle)
                look = FrameLook.turned(angle, mirrored)
                index = int(flight.age * ART_FPS) % track.frames
                image, (ox, oy) = self._frames.frame(track, index, look)
                screen.blit(image, (x + ox + offset[0], y + oy + offset[1]))

    def _spun(self, item: str, age: float) -> pygame.Surface:
        """A thrown weapon turns over and over in the air."""
        turn = int(age * ART_FPS) % SPIN_STEPS
        return pygame.transform.rotate(self._atlas.gear_icon(item), -turn * 360 / SPIN_STEPS)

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
        look = FrameLook.turned(playing.angle, playing.mirrored, reach)
        return replace(look, bloodless=playing.bloodless)

    @staticmethod
    def _sources(world: World, tile: Point) -> tuple[Point, ...]:
        """Where an effect spreads from; one aimed at a wall stays on the side in view."""
        if BlastArea.is_open(world.game_map, tile):
            return (tile,)
        near = [t for t in BlastArea.around(tile) if world.game_map.in_bounds(*t)]
        return tuple(t for t in near if world.visible[t]) or (tile,)

    @staticmethod
    def _seen(world: World, spot: Anchor) -> bool:
        x, y = spot.tile
        if spot.eid == world.player.eid:
            return True
        return world.game_map.in_bounds(x, y) and bool(world.visible[x, y])
