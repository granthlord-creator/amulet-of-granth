"""
Classes or Structs:
    SpellExecutor: Runs a spell's effect steps on victims, on the ground and on the caster.

Purpose:
    This module is the one place where a spell's list of steps is turned into results.
    Instant spells, projectile hits and zone ticks all resolve their steps through it.
    Keeping the loop here means effect Strategies stay tiny and independent.

Description:
    SpellExecutor looks up each step in the SpellEffectRegistry and applies it in order.
    It builds SpellContext values with the caster's scale and acts as their nested runner.
    Victims are struck once per resolution, and dead victims only still pay out drains and heals.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.content.spell_template import SpellTemplate
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.element_proc_triggered_event import ElementProcTriggeredEvent
from aog.events.spell_struck_event import SpellStruckEvent
from aog.systems.crafts.shield_of_faith import ShieldOfFaith
from aog.systems.elements.absorb_rules import AbsorbRules
from aog.systems.elements.constants import ELEMENTS
from aog.systems.elements.element_marks import ElementMarks
from aog.systems.elements.element_reactions import ElementReactions
from aog.systems.spells.constants import SCHOOL_ELEMENTS
from aog.systems.spells.effects.spell_effect_registry import SpellEffectRegistry
from aog.systems.spells.spell_context import SpellContext
from aog.systems.webs.constants import FIRE_SCHOOL
from aog.systems.webs.web_rules import WebRules

AFTER_DEATH_STEPS = frozenset({"drain", "heal_caster"})


class SpellExecutor:
    def __init__(
        self, effects: SpellEffectRegistry, reactions: ElementReactions, absorb: AbsorbRules
    ) -> None:
        self.effects = effects
        self._reactions = reactions
        self._absorb = absorb

    def context(
        self,
        world: World,
        caster: Entity,
        template: SpellTemplate,
        scale: int,
        center: Point,
        events: list[BaseEvent],
        area: tuple[Point, ...] = (),
        origin: Point | None = None,
    ) -> SpellContext:
        return SpellContext(
            world=world,
            caster=caster,
            template=template,
            scale=scale,
            events=events,
            origin=origin if origin is not None else caster.position.point,
            center=center,
            area=area,
            nested=self.run_steps,
            touch=self.touch,
        )

    def strike(self, ctx: SpellContext, victim: Entity) -> None:
        """Resolve the spell's victim steps on one creature, with its school's sparks."""
        if victim.eid not in ctx.hits:
            ctx.hits.append(victim.eid)
        name = ctx.template.name
        if ShieldOfFaith.holds_back(
            ctx.world, ctx.origin, ctx.caster, victim, name, ctx.events
        ) or self._absorb.swallow(ctx.world, ctx.caster, victim, name, ctx.events):
            return
        if FIRE_SCHOOL in ctx.template.schools:
            WebRules.burn(ctx.world, (victim.position.point,))
        ctx.events.append(SpellStruckEvent(ctx.caster.eid, ctx.template.key, victim.eid))
        schools = ctx.template.schools
        element = next((SCHOOL_ELEMENTS[s] for s in schools if s in SCHOOL_ELEMENTS), "")
        if element:
            ctx.events.append(ElementProcTriggeredEvent(victim.eid, element))
        self.touch(ctx, victim)
        self.run_steps(ctx, victim, ctx.template.effects)

    def touch(self, ctx: SpellContext, victim: Entity) -> None:
        """Let the elements of an Elementalist's spell mark the victim or react."""
        for school in ctx.template.schools:
            if school in ELEMENTS:
                self._reactions.touch(ctx.world, ctx.caster, victim, school, ctx.events)

    @staticmethod
    def leave_marks(ctx: SpellContext, element: str) -> None:
        """Leave a mark on everyone the spell has hit, after all reactions are over."""
        for monster in ctx.world.monsters():
            if monster.eid in ctx.hits:
                ElementMarks.put(monster, element)

    def run_steps(
        self, ctx: SpellContext, target: Entity, steps: tuple[SpellEffectSpec, ...]
    ) -> None:
        ctx.last_dealt = 0
        for step in steps:
            if not target.alive and step.type not in AFTER_DEATH_STEPS:
                continue
            self.effects.get(step.type).apply(ctx, target, step)

    def on_ground(self, ctx: SpellContext) -> None:
        if FIRE_SCHOOL in ctx.template.schools:
            WebRules.burn(ctx.world, ctx.area)
        for step in ctx.template.ground:
            self.effects.get(step.type).apply(ctx, ctx.caster, step)

    def on_self(self, ctx: SpellContext) -> None:
        for step in ctx.template.self_effects:
            if ctx.caster.alive:
                self.effects.get(step.type).apply(ctx, ctx.caster, step)
