"""
Classes or Structs:
    Fusion: The Elementalist's Echo, which ends by casting the spell of both elements at once.

Purpose:
    This module lets an Elementalist cast fusion spells they may never have learned.
    The Echo repeats the erased turns and casts the fusion on its last one.
    If it dies early, it casts on the spot, so nothing but the stairs can take the spell away.

Description:
    Fusion is a class Echo Strategy, and FUSIONS names the spell of each pair of elements.
    SpellRegistry releases the spell for free, with the Echo as its caster.
    Shields and speed go to the hero, because the caster is about to disappear.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.constants import TICK
from aog.ecs.echo_scope import EchoScope
from aog.ecs.echo_state import EchoState
from aog.ecs.world import World
from aog.events.echo_deed_event import EchoDeedEvent
from aog.systems.echo.constants import FULL_POWER, FUSIONS
from aog.systems.echo.kinds.base_class_echo import BaseClassEcho
from aog.systems.elements.element_choice import ElementChoice


class Fusion(BaseClassEcho):
    key = "elementalist"

    def spell(self, world: World) -> str:
        """The fusion of the first two elements the hero picked, or nothing before that."""
        return FUSIONS.get(frozenset(ElementChoice.known(world.hero)[:2]), "")

    def promise(self, world: World, turns: int) -> str:
        template = self.kit.spells.template(self.spell(world))
        if template is None:
            return super().promise(world, turns)
        return f"Your Echo will cast {template.name}"

    def turn(self, world: World, echo: EchoState, events: list[BaseEvent]) -> int:
        cost = self.relive(world, echo, events)
        if echo.replayed or self.mods(world).has(mk.QUICK_FUSION):
            # This action's own time comes on top of the turn in between.
            self._fuse(world, echo, events, TICK + cost)
        return cost

    def end(self, world: World, echo: EchoState, events: list[BaseEvent], fell: bool) -> None:
        self._fuse(world, echo, events)

    def _fuse(
        self, world: World, echo: EchoState, events: list[BaseEvent], again: int = TICK
    ) -> None:
        if echo.spent:
            return
        echo.spent = True
        self._cast(world, echo, events)
        if self.mods(world).has(mk.TWICE_FUSED):
            echo.encore = again

    def encore(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        self._cast(world, echo, events)

    def _cast(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        key, mods = self.spell(world), self.mods(world)
        if not key:
            return
        events.append(EchoDeedEvent(self.key, echo.body.position.point))
        # The Echo halves whatever it deals, so a doubled spell lands at full strength.
        strength = 2 * FULL_POWER if mods.has(mk.TRUE_FUSION) else FULL_POWER
        mark = ElementChoice.known(world.hero)[0] if mods.has(mk.PRIMER) else ""
        with EchoScope(world, echo):
            self.kit.fov.update(world)
            self.kit.spells.release(
                world, echo.body, key, world.hero, events, strength, mark
            )
