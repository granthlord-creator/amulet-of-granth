"""
Classes or Structs:
    BaseBody: How one kind of body stands, walks, attacks, suffers and falls.

Purpose:
    Wolves, goblins and slimes all move in their own way.
    Each kind of body is one class, and all figures with such a body share it.
    A new monster therefore only needs to say which body it has.

Description:
    BaseBody is an abstract Strategy whose methods return a PuppetPose for a moment in time.
    The show method picks the right one and goes back to walking or standing when a motion is
    over.
    Bodies hold no state, so one object serves every figure.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from aog.rendering.puppets.bodies.curve import at
from aog.rendering.puppets.constants import (
    CAST_TIME,
    FALL_TIME,
    BOW_LEAD,
    FRAMES_PER_SECOND,
    HURT_TIME,
    LEAD,
    LOOSE_TIME,
    PULL_TIME,
    SHOOT_TIME,
    STRIKE_TIME,
    THROW_TIME,
)
from aog.rendering.puppets.motion import Motion
from aog.rendering.puppets.performance import Performance
from aog.rendering.puppets.puppet_pose import PuppetPose


class BaseBody(ABC):
    lead = LEAD
    strike_time = STRIKE_TIME
    steps_per_tile = 1.6
    fall_turn = -90.0

    def show(self, act: Performance, clock: float) -> PuppetPose:
        """The pose of this moment; the clock drives breathing and the like."""
        age = int(act.age * FRAMES_PER_SECOND) / FRAMES_PER_SECOND
        if act.motion is Motion.FALL:
            return self.fall(min(1.0, age / FALL_TIME))
        if act.motion is Motion.STRIKE and age < self.strike_time:
            return self.strike(age)
        if act.motion is Motion.CAST and age < CAST_TIME:
            return self.cast(age)
        if act.motion is Motion.THROW and age < THROW_TIME:
            return self.throw(age)
        if act.motion is Motion.SHOOT and age < SHOOT_TIME:
            return self.shoot(age)
        if act.motion is Motion.AIM:
            return self.aim(min(age, PULL_TIME))
        if act.motion is Motion.BOW and age < BOW_LEAD:
            return self.aim(min(age, PULL_TIME))
        flown = age - BOW_LEAD if act.motion is Motion.BOW else age
        if act.motion in (Motion.BOW, Motion.LOOSE) and flown < LOOSE_TIME:
            return self.loose(max(0.0, flown))
        if act.motion is Motion.HURT and age < HURT_TIME:
            return self.hurt(age)
        if act.walking:
            return self.walk(int(act.stride * self.steps_per_tile) % 4)
        return self.stand(clock)

    @abstractmethod
    def stand(self, clock: float) -> PuppetPose:
        """Breathing, and whatever else this body does while it waits."""

    @abstractmethod
    def walk(self, step: int) -> PuppetPose:
        """One of the four steps of its gait."""

    @abstractmethod
    def strike(self, age: float) -> PuppetPose:
        """A melee attack to the right that lands after the lead."""

    def cast(self, age: float) -> PuppetPose:
        return self.strike(age)

    def throw(self, age: float) -> PuppetPose:
        return self.strike(age)

    def shoot(self, age: float) -> PuppetPose:
        return self.strike(age)

    def aim(self, age: float) -> PuppetPose:
        """Pull the string and hold it."""
        return self.stand(0.0)

    def loose(self, age: float) -> PuppetPose:
        """Let go of the string."""
        return self.shoot(age)

    def hurt(self, age: float) -> PuppetPose:
        (push,) = at(((0.0, (-3.0,)), (0.1, (-2.0,)), (HURT_TIME, (0.0,))), age)
        return PuppetPose.build({}, shift=(push, 0), stretch=(1, 0.95 if push < -1 else 1))

    def fall(self, share: float) -> PuppetPose:
        """Topple over, away from whoever struck."""
        return PuppetPose.build({}, turn=self.fall_turn * share * share)
