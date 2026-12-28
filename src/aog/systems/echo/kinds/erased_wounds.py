"""
Classes or Structs:
    ErasedWounds: The Berserker's Echo, which leaves the rage of wounds that never happened.

Purpose:
    This module lets a Berserker heal by rewinding without losing their Fury.
    The health comes back, but for some turns Fury still counts the wounds that were erased.
    That makes a rewind the start of an attack instead of only a way out.

Description:
    ErasedWounds is a class Echo Strategy that stores the felt health in the CraftComponent.
    A buff counts the turns down, and FuryRules only listens while it lasts.
    The Echo itself repeats the erased turns, at full strength with Shared Rage.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.echo_state import EchoState
from aog.ecs.world import World
from aog.events.echo_deed_event import EchoDeedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.crafts.push_rules import PushRules
from aog.systems.crafts.stun_rules import StunRules
from aog.systems.echo.constants import (
    ERASED_TURNS,
    ERASED_WOUNDS,
    FULL_POWER,
    LONG_ERASED_TURNS,
    ROAR_TILES,
    ROAR_TURNS,
)
from aog.systems.echo.kinds.base_class_echo import BaseClassEcho


class ErasedWounds(BaseClassEcho):
    key = "berserker"

    def release(self, world: World, echo: EchoState) -> None:
        hero, mods = world.hero, self.mods(world)
        if mods.has(mk.SHARED_RAGE):
            echo.body.echo_pct = FULL_POWER
        assert hero.craft is not None
        felt = echo.turns[-1].health
        if mods.has(mk.EVERY_SCAR):
            felt = hero.health.hp - sum(turn.pain for turn in echo.turns)
        if felt >= hero.health.hp:
            return
        hero.craft.erased_health = max(0, felt)
        turns = LONG_ERASED_TURNS if mods.has(mk.STILL_BLEEDING) else ERASED_TURNS
        hero.status.buffs[ERASED_WOUNDS] = turns

    def begin(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        hero = world.hero
        events.append(EchoDeedEvent(self.key, hero.position.point))
        if ERASED_WOUNDS in hero.status.buffs:
            turns = hero.status.buffs[ERASED_WOUNDS]
            events.append(StatusAppliedEvent(hero.eid, ERASED_WOUNDS, turns))
            world.log("The wounds are gone, but you still feel them.")
        if self.mods(world).has(mk.ROAR_THROUGH_TIME):
            self._roar(world, events)

    def _roar(self, world: World, events: list[BaseEvent]) -> None:
        hero = world.hero
        near = [m for m in world.monsters() if m.position.distance_to(hero.position) == 1]
        if not near:
            return
        world.log("Your roar echoes through time!")
        for foe in sorted(near, key=lambda m: m.eid):
            PushRules.away(world, foe, hero.position.point, ROAR_TILES, events)
            StunRules.stun(self.kit.stats, foe, ROAR_TURNS, events)
