"""
Classes or Structs:
    LivingFlask: The Alchemist's Echo, a walking bottle that was mixed from the erased turns.

Purpose:
    This module lets an Alchemist brew with time itself.
    What the hero did in each erased turn is an ingredient, so the recipe is played, not chosen.
    The flask walks to the enemies and bursts between them, but never hurts the hero.

Description:
    LivingFlask is a class Echo Strategy that keeps the ingredients in the recipe of EchoState.
    The end hook bursts it, whether time ran out, an enemy broke it or the hero's bomb hit it.
    FlaskBurst does the damage, and the encore hook repeats it for a Pure Batch.
"""

from __future__ import annotations

from collections import Counter

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.constants import TICK
from aog.ecs.echo_scope import EchoScope
from aog.ecs.echo_state import EchoState
from aog.ecs.echo_turn import EchoMove, EchoTurn
from aog.ecs.world import World
from aog.systems.crafts.brew_rules import BOMB_KEY
from aog.systems.echo.constants import (
    ACID_MIX,
    BATCH,
    FIRE_MIX,
    FLASK_TURNS,
    LIVING_FLASK,
    STONE_MIX,
    TAR_MIX,
)
from aog.systems.echo.kinds.base_class_echo import BaseClassEcho
from aog.systems.echo.kinds.echo_toolkit import EchoToolkit
from aog.systems.echo.kinds.flask_burst import FlaskBurst


class LivingFlask(BaseClassEcho):
    key = LIVING_FLASK
    farewell = "Your flask bursts!"

    def __init__(self, kit: EchoToolkit) -> None:
        super().__init__(kit)
        self._burst = FlaskBurst(kit)

    @staticmethod
    def ingredient(turn: EchoTurn) -> str:
        """What the hero did in this turn, as something to put into a flask."""
        if turn.move in (EchoMove.STRIKE, EchoMove.SHOT):
            return ACID_MIX
        if turn.move is EchoMove.STEP:
            return TAR_MIX
        bomb = turn.move is EchoMove.ABILITY and turn.key == BOMB_KEY
        return FIRE_MIX if bomb or turn.move is EchoMove.SPELL else STONE_MIX

    def promise(self, world: World, turns: int) -> str:
        return f"Your flask holds {self.plural(turns, 'ingredient')}"

    def greeting(self, world: World, echo: EchoState) -> str:
        return f"A living flask wobbles off, filled with {self.contents(echo)}."

    @staticmethod
    def contents(echo: EchoState) -> str:
        counts = Counter(echo.recipe)
        parts = [f"{n} {name}" if n > 1 else name for name, n in counts.items()]
        return " and ".join([", ".join(parts[:-1]), parts[-1]]) if len(parts) > 1 else parts[0]

    def release(self, world: World, echo: EchoState) -> None:
        echo.recipe = [self.ingredient(turn) for turn in echo.turns]
        if self.mods(world).has(mk.DOUBLE_DOSE):
            echo.recipe.append(echo.recipe[-1])
        echo.left = max(FLASK_TURNS, len(echo.turns))

    def finished(self, echo: EchoState) -> bool:
        return echo.left <= 0

    def turn(self, world: World, echo: EchoState, events: list[BaseEvent]) -> int:
        start = echo.body.position.point
        with EchoScope(world, echo):
            foe = self.kit.steps.nearest(world)
            if foe is not None and foe.position.distance_to(echo.body.position) > 1:
                self.kit.steps.approach(world, foe.position.point, 1, events)
        if echo.body.position.point != start and self.mods(world).has(mk.DRIPPING_FLASK):
            self._burst.drip(world, echo.recipe[0], start, events)
        return self.stand(echo)

    def end(self, world: World, echo: EchoState, events: list[BaseEvent], fell: bool) -> None:
        if fell:
            world.log(self.farewell, heard=True)
        mods = self.mods(world)
        self._burst.go_off(world, echo, events, mods.has(mk.GRAND_RECIPE))
        if mods.has(mk.PURE_BATCH) and max(Counter(echo.recipe).values()) >= BATCH:
            echo.encore = TICK

    def encore(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        world.log("The spilled mixture bursts once more!", heard=True)
        self._burst.go_off(world, echo, events, False)
