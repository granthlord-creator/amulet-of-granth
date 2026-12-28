"""
Classes or Structs:
    BaseClassEcho: Strategy for what the Echo of one class does from its release to its end.

Purpose:
    This module is the plain Echo, which repeats the erased turns and then fades.
    Every class builds on it and only changes the moments that make its Echo special.
    A hero without a class Echo of their own simply gets this one.

Description:
    EchoSystem calls release, begin, turn, follow, end and encore at fixed moments, as hooks.
    Strategies keep no state, because everything an Echo remembers belongs in EchoState.
    The hero's talents are read fresh each time, so a talent works from the next Echo on.
"""

from __future__ import annotations

from aog.systems.targeting.target_preview import TargetPreview
from aog.systems.traits.modifiers import Modifiers
from aog.core.base_event import BaseEvent
from aog.core.constants import TICK
from aog.core.types import Point
from aog.ecs.echo_state import EchoState
from aog.ecs.world import World
from aog.systems.echo.kinds.echo_toolkit import EchoToolkit


class BaseClassEcho:
    key: str = ""
    farewell: str = "Your Echo fades."

    def __init__(self, kit: EchoToolkit) -> None:
        self.kit = kit

    def mods(self, world: World) -> Modifiers:
        return self.kit.stats.modifiers.of(world.hero)

    @staticmethod
    def plural(count: int, noun: str = "turn") -> str:
        return f"{count} {noun}{'s' * (count != 1)}"

    def promise(self, world: World, turns: int) -> str:
        """One line about the Echo that waits after a rewind."""
        return f"Your Echo will relive {self.plural(turns)}"

    def greeting(self, world: World, echo: EchoState) -> str:
        """The line of the message log when the Echo steps out."""
        return f"Your Echo relives {self.plural(len(echo.turns))}."

    def question(self, world: World) -> str:
        """What the player must choose a tile for, or nothing when the Echo needs no orders."""
        return ""

    def look(self, world: World, tile: Point) -> TargetPreview:
        """What the chosen tile would mean, for an Echo with a question."""
        return TargetPreview(reason="Your Echo needs no orders")

    def best_tile(self, world: World) -> Point | None:
        """The tile an Echo with a question picks when nobody answers."""
        return None

    def release(self, world: World, echo: EchoState) -> None:
        """Hook for the moment the rewind ends, just before the player's next action."""

    def begin(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        """Hook for the Echo's first moment, right after the player's action."""

    def turn(self, world: World, echo: EchoState, events: list[BaseEvent]) -> int:
        """Let the Echo act once and return the time it takes."""
        return self.relive(world, echo, events)

    def relive(self, world: World, echo: EchoState, events: list[BaseEvent]) -> int:
        """Repeat the next recorded turn."""
        turn = echo.turns[echo.next_turn]
        echo.next_turn += 1
        self.kit.replayer.replay(world, echo, turn, events)
        return turn.cost

    @staticmethod
    def stand(echo: EchoState) -> int:
        """Let one of the Echo's own turns pass."""
        echo.left -= 1
        return TICK

    def finished(self, echo: EchoState) -> bool:
        return echo.replayed and echo.left <= 0

    def follow(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        """Hook that runs in every slice of time, after everybody may have moved."""

    def end(self, world: World, echo: EchoState, events: list[BaseEvent], fell: bool) -> None:
        """Hook for the Echo's last moment; it fell when an enemy or a bomb broke it."""

    def dismiss(self, world: World, echo: EchoState) -> None:
        """Hook that clears what the Echo left on the floor, also when a new one replaces it."""

    def encore(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        """Hook for something that happens a while after the end, when encore time was set."""
