"""
Classes or Structs:
    EntityVisual: Smoothed on-screen state of one entity.

Purpose:
    This module separates where an entity is drawn from where it really is.
    Entities glide between tiles, lunge when attacking and flash white when hit.
    None of this touches the simulation, so rewind and replay stay exact.

Description:
    EntityVisual is a mutable slotted dataclass owned by the main thread.
    Tile coordinates are floats that ease towards the real position.
    The offset fields hold the lunge or knockback in pixels and decay every frame, while the
    Performance remembers which motion the figure shows.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.core.types import Color
from aog.rendering.hero_pose import POSE_TIME, HeroPose
from aog.rendering.puppets import Motion, Performance

FLASH_TIME = 0.16
SHOCK_TIME = 0.7
BONE_FLASH: Color = (255, 244, 224)
MOTIONS = {HeroPose.CAST: Motion.CAST, HeroPose.THROW: Motion.THROW}


@dataclass(slots=True)
class EntityVisual:
    px: float
    py: float
    ox: float = 0.0
    oy: float = 0.0
    flash: float = 0.0
    hue: Color = BONE_FLASH
    pose: HeroPose = HeroPose.STAND
    pose_left: float = 0.0
    shock: float = 0.0
    act: Performance = field(default_factory=Performance)

    def push(self, dx: float, dy: float, amount: float) -> None:
        self.ox += dx * amount
        self.oy += dy * amount

    def flinch(self, hue: Color = BONE_FLASH) -> None:
        """Light up for a moment in the colour of whatever struck this creature."""
        self.flash, self.hue = FLASH_TIME, hue
        self.act.start(Motion.HURT)

    def jolt(self) -> None:
        """Lightning crawls over the body for a moment."""
        self.shock = SHOCK_TIME

    def strike_pose(self, pose: HeroPose, toward: float = 0.0) -> None:
        self.pose, self.pose_left = pose, POSE_TIME
        if pose in MOTIONS:
            self.act.start(MOTIONS[pose], toward)

    def rest(self, dt: float) -> None:
        self.flash = max(0.0, self.flash - dt)
        self.shock = max(0.0, self.shock - dt)
        self.pose_left = max(0.0, self.pose_left - dt)
        if not self.pose_left:
            self.pose = HeroPose.STAND
