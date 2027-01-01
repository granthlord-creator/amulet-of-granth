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

from aog.ecs.echo_state import ECHO_EID
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.effects.vfx.constants import ART_FPS, GROUND, OVER, ZONE
from aog.effects.vfx.effect_track import EffectTrack
from aog.rendering.camera import Camera
from aog.rendering.constants import TILE
from aog.rendering.vfx.frame_book import FrameBook
from aog.rendering.vfx.wall_clipper import WallClipper
from aog.rendering.visual_tracker import VisualTracker
from aog.systems.crafts.constants import FAITH, HOLY_GROUNDS, WIDE_ART
from aog.systems.crafts.holy_ground_rules import FOLLOWS
from aog.systems.echo.constants import PILGRIMAGE

if TYPE_CHECKING:
    from aog.effects.vfx.effect_stage import EffectStage

NEAR = TILE
FAITH_WALL, WIDE_SHIELD = "faith_wall", "faith_wall_wide"


class ZoneArtRenderer:
    def __init__(self, frames: FrameBook, walls: WallClipper) -> None:
        self._frames = frames
        self._walls = walls
        self._spans: dict[int, int] = {}

    @staticmethod
    def key(zone: GroundZone) -> str:
        return str(zone.data.get("spell", zone.effect_key))

    @staticmethod
    def shield_key(world: World, zone: GroundZone) -> str:
        """The wall of light around a Holy Ground whose owner holds a Shield of Faith."""
        owner = world.actor(zone.owner_eid) if zone.effect_key in HOLY_GROUNDS else None
        if owner is None or FAITH not in owner.status.buffs:
            return ""
        return WIDE_SHIELD if zone.data.get("spell") == WIDE_ART else FAITH_WALL

    @staticmethod
    def tracks(stage: EffectStage, key: str, layer: str) -> tuple[EffectTrack, ...]:
        sheet = stage.book.get(key)
        return tuple(t for t in sheet.of(ZONE) if t.layer == layer) if sheet is not None else ()

    def has_art(self, stage: EffectStage, zone: GroundZone) -> bool:
        key = self.key(zone)
        return bool(self.tracks(stage, key, GROUND) or self.tracks(stage, key, OVER))

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        stage: EffectStage,
        visuals: VisualTracker,
        offset: tuple[int, int],
        clock: float,
        layer: str,
    ) -> None:
        alive = {zone.zid for zone in world.zones}
        self._spans = {zid: span for zid, span in self._spans.items() if zid in alive}
        for zone in world.zones:
            self._spans[zone.zid] = max(zone.turns_left, self._spans.get(zone.zid, 1))
            center = self._center(zone, visuals)
            key = self.key(zone)
            tracks = () if stage.showing(key, center, NEAR) else self.tracks(stage, key, layer)
            tracks += self.tracks(stage, self.shield_key(world, zone), layer)
            for track in tracks:
                image, corner = self._frames.frame(track, self._index(zone, track, clock))
                at = (center[0] + corner[0], center[1] + corner[1])
                self._blit(screen, world, zone, image, at, offset, layer)

    @classmethod
    def _center(cls, zone: GroundZone, visuals: VisualTracker) -> tuple[float, float]:
        """A ground that moves with its owner glides along with the owner's picture."""
        walks = zone.effect_key == PILGRIMAGE
        carrier = ECHO_EID if walks else zone.owner_eid
        owner = visuals.get(carrier) if walks or zone.data.get(FOLLOWS) else None
        if owner is None:
            return Camera.tile_center(*cls._middle(zone))
        return (owner.px + 0.5) * TILE, (owner.py + 0.5) * TILE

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

    def _blit(
        self,
        screen: pygame.Surface,
        world: World,
        zone: GroundZone,
        image: pygame.Surface,
        at: tuple[float, float],
        offset: tuple[int, int],
        layer: str,
    ) -> None:
        tiles = frozenset(t for t in zone.tiles if world.game_map.in_bounds(*t))
        seen = frozenset(t for t in tiles if world.visible[t])
        if seen:
            self._walls.blit(
                screen, world.game_map, image, at, seen, layer, offset, hidden=tiles - seen
            )
