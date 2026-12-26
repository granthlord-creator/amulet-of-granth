"""
Classes or Structs:
    PlayingTrack: One effect track that is running right now.

Purpose:
    The same track can run many times at once, for example on every victim of a nova.
    This record keeps what differs between those runs, which is place, time and turn.
    A negative clock means that the track still waits for its moment.

Description:
    PlayingTrack is a mutable slotted dataclass that shares its EffectTrack.
    Frame gives the picture to show, or None before the start and after the end.
    Angle turns the picture around its anchor, and reach cuts a beam at a wall.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color
from aog.effects.vfx.anchor import Anchor
from aog.effects.vfx.constants import ART_FPS
from aog.effects.vfx.effect_track import EffectTrack


@dataclass(slots=True)
class PlayingTrack:
    track: EffectTrack
    anchor: Anchor
    clock: float
    rate: float = 1.0
    angle: float = 0.0
    mirrored: bool = False
    reach: float = 0.0
    tint: Color | None = None
    owner: int = -1
    turn: int = 0
    bloodless: bool = False

    @property
    def frame(self) -> int | None:
        index = int(self.clock * ART_FPS) if self.clock >= 0 else -1
        return index if 0 <= index < self.track.frames else None

    @property
    def done(self) -> bool:
        return self.clock * ART_FPS >= self.track.frames
