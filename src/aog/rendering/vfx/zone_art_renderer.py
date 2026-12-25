"""
Classes or Structs:
    ZoneArtRenderer: Draws burning, frozen and holy ground for as long as it lasts.

Purpose:
    Ground magic stays for several turns, longer than its opening animation.
    This renderer loops the lasting part of the effect until the zone runs out.
    Poison clouds thin a little with every turn, so their end can be seen coming.

Description:
    ZoneArtRenderer finds the drawing through the zone's spell or its own key.
    A zone cut off by walls is drawn tile by tile, so nothing spills over the stone.
    While the opening still plays on the EffectStage, the loop waits.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.effects.vfx.constants import ART_FPS, GROUND, OVER, ZONE
from aog.effects.vfx.effect_track import EffectTrack
from aog.rendering.camera import Camera
from aog.rendering.constants import TILE
from aog.rendering.vfx.frame_book import FrameBook

if TYPE_CHECKING:
    from aog.effects.vfx.effect_stage import EffectStage

NEAR = TILE


class ZoneArtRenderer:
    def __init__(self, frames: FrameBook) -> None:
        self._frames = frames
        self._spans: dict[int, int] = {}

    @staticmethod
    def key(zone: GroundZone) -> str:
        return str(zone.data.get("spell", zone.effect_key))

    def tracks(self, stage: EffectStage, zone: GroundZone, layer: str) -> tuple[EffectTrack, ...]:
        sheet = stage.book.get(self.key(zone))
        return tuple(t for t in sheet.of(ZONE) if t.layer == layer) if sheet is not None else ()

    def has_art(self, stage: EffectStage, zone: GroundZone) -> bool:
        return bool(self.tracks(stage, zone, GROUND) or self.tracks(stage, zone, OVER))

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        stage: EffectStage,
        offset: tuple[int, int],
        clock: float,
        layer: str,
    ) -> None:
        alive = {zone.zid for zone in world.zones}
        self._spans = {zid: span for zid, span in self._spans.items() if zid in alive}
        for zone in world.zones:
            self._spans[zone.zid] = max(zone.turns_left, self._spans.get(zone.zid, 1))
            center = Camera.tile_center(*self._middle(zone))
            if stage.showing(self.key(zone), center, NEAR):
                continue
            for track in self.tracks(stage, zone, layer):
                image, corner = self._frames.frame(track, self._index(zone, track, clock))
                at = (center[0] + corner[0], center[1] + corner[1])
                self._blit(screen, world, zone, image, at, offset, layer)

    @staticmethod
    def _middle(zone: GroundZone) -> tuple[int, int]:
        if "x" in zone.data and "y" in zone.data:
            return int(zone.data["x"]), int(zone.data["y"])
        xs, ys = [x for x, _ in zone.tiles], [y for _, y in zone.tiles]
        return (min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2

    def _index(self, zone: GroundZone, track: EffectTrack, clock: float) -> int:
        tick = int(clock * ART_FPS)
        if not track.fade:
            return tick % track.frames
        # Each turn owns a slice of the fading cloud, played to and fro so that it drifts.
        span = self._spans[zone.zid]
        width = max(2, track.frames // span)
        first = min(track.frames - width, (span - zone.turns_left) * width)
        step = tick // 2 % (2 * width - 2)
        return first + (step if step < width else 2 * width - 2 - step)

    @staticmethod
    def _blit(
        screen: pygame.Surface,
        world: World,
        zone: GroundZone,
        image: pygame.Surface,
        at: tuple[float, float],
        offset: tuple[int, int],
        layer: str,
    ) -> None:
        seen = {t for t in zone.tiles if world.game_map.in_bounds(*t) and world.visible[t]}
        side = max(x for x, _ in zone.tiles) - min(x for x, _ in zone.tiles) + 1
        if len(seen) == side * side:
            screen.blit(image, (at[0] + offset[0], at[1] + offset[1]))
            return
        if layer == OVER:
            # Flames and hands rise above their own tile.
            seen |= {(x, y - 1) for x, y in seen}
        for x, y in seen:
            area = pygame.Rect(x * TILE - at[0], y * TILE - at[1], TILE, TILE)
            screen.blit(image, (x * TILE + offset[0], y * TILE + offset[1]), area)
