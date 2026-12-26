"""
Classes or Structs:
    DisplaceEffect: Effect step that pushes a target away from a point or pulls it toward one.

Purpose:
    This module gives the wind school its displacement, and lets boulders knock enemies back.
    Pushing creates distance from a crowd, and pulling drags enemies into a killing zone.
    Creatures stop at walls and other creatures, so terrain shapes every gust.

Description:
    DisplaceEffect implements the BaseSpellEffect Strategy, configured as push or pull at birth.
    The from parameter picks the caster's starting tile or the aimed centre as the reference point.
    Movement happens one tile at a time and ends with a single EntityMovedEvent for the animation.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.spell_effect_spec import SpellEffectSpec
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext
from aog.systems.spells.spell_harm import SpellHarm
from aog.systems.traits.guard_rules import GuardRules


def _sign(value: int) -> int:
    return (value > 0) - (value < 0)


class DisplaceEffect(BaseSpellEffect):
    def __init__(self, harm: SpellHarm, toward: bool) -> None:
        self._harm = harm
        self._toward = toward
        self.key = "pull" if toward else "push"

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        if not target.alive or target is ctx.caster:
            return
        if target.is_player and self._stands_firm(target):
            return
        anchor = ctx.center if spec.text("from", "caster") == "center" else ctx.origin
        start = target.position.point
        for _ in range(spec.num("distance", 1)):
            x, y = target.position.point
            dx, dy = _sign(anchor[0] - x), _sign(anchor[1] - y)
            if not self._toward:
                dx, dy = -dx, -dy
            step = (x + dx, y + dy)
            if (dx, dy) == (0, 0) or (self._toward and step == anchor and anchor == ctx.origin):
                break
            if not self._is_free(ctx.world, step):
                break
            target.position.move_to(*step)
        if target.position.point != start:
            ctx.events.append(EntityMovedEvent(target.eid, *start))
            self._harm.moved(ctx.world, target)

    def _stands_firm(self, target: Entity) -> bool:
        mods = self._harm.stats.modifiers.of(target)
        return GuardRules.steady(target) or mods.has(mk.SURE_FOOTED)

    @staticmethod
    def _is_free(world: World, point: Point) -> bool:
        x, y = point
        game_map = world.game_map
        return (
            game_map.in_bounds(x, y)
            and bool(game_map.walkable[x, y])
            and world.blocker_at(x, y) is None
        )
