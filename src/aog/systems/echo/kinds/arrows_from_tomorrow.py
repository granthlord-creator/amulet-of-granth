"""
Classes or Structs:
    ArrowsFromTomorrow: The Ranger's Echo, whose arrows find their target wherever it went.

Purpose:
    This module makes a Ranger's rewind worth more than the shots it repeats.
    The Echo already knows who will be hit, so its arrows follow and strike at full strength.
    They always count as long shots, and the last one is a sure crit.

Description:
    ArrowsFromTomorrow is a class Echo Strategy that aims each recorded shot again.
    A buff on the Echo's body tells RangedSystem to follow and RangedHitResolver to hit harder.
    A shot whose target is dead goes to the nearest enemy in sight instead.
"""

from __future__ import annotations

from dataclasses import replace

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.echo_scope import EchoScope
from aog.ecs.echo_state import EchoState
from aog.ecs.echo_turn import NOBODY, EchoMove, EchoTurn
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_shot_ability import BaseShotAbility
from aog.systems.echo.constants import FULL_POWER, STEADY, SURE, TOMORROW
from aog.systems.echo.echo_rules import ECHO_POWER_PCT
from aog.systems.echo.kinds.base_class_echo import BaseClassEcho


class ArrowsFromTomorrow(BaseClassEcho):
    key = "ranger"

    def promise(self, world: World, turns: int) -> str:
        return f"Your Echo will shoot again for {self.plural(turns)}"

    def turn(self, world: World, echo: EchoState, events: list[BaseEvent]) -> int:
        number = echo.next_turn
        turn = echo.turns[number]
        if not self._shoots(turn):
            echo.body.echo_pct = ECHO_POWER_PCT
            return self.relive(world, echo, events)
        echo.next_turn += 1
        echo.body.echo_pct = FULL_POWER
        last = not any(self._shoots(later) for later in echo.turns[number + 1 :])
        for _ in range(2 if self.mods(world).has(mk.SECOND_VOLLEY) else 1):
            aimed = self._aim(world, echo, turn)
            buffs = {TOMORROW: SURE if last else STEADY}
            self.kit.replayer.replay(world, echo, aimed, events, buffs)
        return turn.cost

    def _shoots(self, turn: EchoTurn) -> bool:
        if turn.move is EchoMove.SHOT:
            return True
        ability = self.kit.abilities.get(turn.key) if turn.move is EchoMove.ABILITY else None
        return isinstance(ability, BaseShotAbility)

    def _aim(self, world: World, echo: EchoState, turn: EchoTurn) -> EchoTurn:
        """The same shot, but at the tile where its target stands now."""
        if turn.target == NOBODY and turn.move is EchoMove.ABILITY:
            return turn
        target = next((m for m in world.monsters() if m.eid == turn.target), None)
        target = target or self._next(world, echo)
        if target is None:
            return turn
        aimed = replace(turn, tile=target.position.point)
        if turn.move is EchoMove.ABILITY and not self._reaches(world, echo, aimed):
            return replace(aimed, move=EchoMove.SHOT)
        return aimed

    def _next(self, world: World, echo: EchoState) -> Entity | None:
        with EchoScope(world, echo):
            return self.kit.steps.nearest(world)

    def _reaches(self, world: World, echo: EchoState, turn: EchoTurn) -> bool:
        """Whether the ability itself can still aim there; if not, a plain shot follows."""
        body = self.kit.replayer.body(turn)
        with EchoScope(world, echo) as state:
            old, world.stand_in = state.body, body
            self.kit.fov.update(world)
            valid = self.kit.abilities.preview(world, body, turn.key, turn.tile).valid
            world.stand_in = old
        return valid
