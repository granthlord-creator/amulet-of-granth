"""
Classes or Structs:
    SpellContext: Mutable record of one spell resolution, shared by all of its effect steps.

Purpose:
    This module carries everything an effect step needs while a spell resolves.
    Steps such as drain read what earlier steps did, so they need a shared scratchpad.
    Projectile hits and zone ticks build a fresh context so each resolution stays independent.

Description:
    SpellContext is a mutable slotted dataclass holding the world, caster, template and scale.
    Hits lists the creatures already struck so chains never jump back to them.
    The nested callable lets chain steps run their rider steps through the SpellExecutor.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.content.spell_template import SpellTemplate
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World

Toucher = Callable[["SpellContext", Entity], None]
NestedRunner = Callable[["SpellContext", Entity, tuple[SpellEffectSpec, ...]], None]


@dataclass(slots=True)
class SpellContext:
    world: World
    caster: Entity
    template: SpellTemplate
    scale: int
    events: list[BaseEvent]
    origin: Point
    center: Point
    area: tuple[Point, ...] = ()
    hits: list[int] = field(default_factory=list)
    dealt: int = 0
    last_dealt: int = 0
    nested: NestedRunner | None = None
    touch: Toucher | None = None

    def scaled(self, power: int) -> int:
        """A base power multiplied by the caster's spell scale, at least 1 when positive."""
        return max(1, power * self.scale // 100) if power > 0 else 0
