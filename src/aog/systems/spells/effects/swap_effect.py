"""
Classes or Structs:
    SwapEffect: Effect step that makes the caster and the target trade places.

Purpose:
    This module lets wind casters reposition instantly in the middle of a fight.
    Swapping with a distant enemy pulls it out of a pack and puts the caster somewhere safer.
    It moves both creatures at once, so neither tile is ever shared.

Description:
    SwapEffect implements the BaseSpellEffect Strategy with a teleport event for the caster.
    The target gets an EntityMovedEvent so the renderer slides it into its new tile.
    Sight is refreshed through SpellHarm whenever the player moves.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.entity_teleported_event import EntityTeleportedEvent
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext
from aog.systems.spells.spell_harm import SpellHarm


class SwapEffect(BaseSpellEffect):
    key = "swap"

    def __init__(self, harm: SpellHarm) -> None:
        self._harm = harm

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        caster = ctx.caster
        if not target.alive or target is caster:
            return
        mine, theirs = caster.position.point, target.position.point
        caster.position.move_to(*theirs)
        target.position.move_to(*mine)
        ctx.events.append(EntityTeleportedEvent(caster.eid, *mine))
        ctx.events.append(EntityMovedEvent(target.eid, *theirs))
        self._harm.moved(ctx.world, caster)
        self._harm.moved(ctx.world, target)
