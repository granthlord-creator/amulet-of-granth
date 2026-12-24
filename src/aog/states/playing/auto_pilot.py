"""
Classes or Structs:
    AutoPilot: Walks the player along a clicked path or explores the floor automatically.

Purpose:
    This module saves the player from pressing a key for every step.
    Auto-explore runs nearly instantly, while click-to-move walks one visible step at a time.
    Both stop the moment a new enemy comes into view, so the player never walks into a fight.

Description:
    AutoPilot keeps the path, a step timer and the exploring flag, and is reset on every new floor.
    It asks AutoExploreStrategy for steps and sends them through the GameSession as normal
    MoveCommands.
    Because every step is an ordinary command, autopilot moves can be rewound like any other.
"""

from __future__ import annotations

from time import perf_counter

from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.ai.constants import STOP_BLOCKED, STOP_DONE, STOP_ENEMY, STOP_HINT, STOP_ITEM
from aog.commands.move_command import MoveCommand
from aog.core.types import Point
from aog.rendering.constants import GOLD, GREY, RED
from aog.settings.animation_speed import AnimationSpeed
from aog.states.playing.game_session import GameSession
from aog.systems.projectiles.threat_forecast import ThreatForecast

EXPLORE_STEP_TIME = 0.02
EXPLORE_STEPS_PER_FRAME = 3
EXPLORE_MAX_DEBT = -0.05
INSTANT_BUDGET = 0.012
WALK_STEP_TIME = 0.075
DANGER_RANGE = 2
STOP_MESSAGES = {
    STOP_ENEMY: ("Enemy spotted!", RED),
    STOP_DONE: ("Explored. Head for the stairs.", GREY),
    STOP_BLOCKED: ("The way is blocked", GREY),
    STOP_HINT: ("Something is hiding nearby!", GOLD),
}


class AutoPilot:
    def __init__(self, session: GameSession, strategy: AutoExploreStrategy) -> None:
        self._session = session
        self._strategy = strategy
        self.path: list[Point] = []
        self.exploring = False
        self._timer = 0.0
        self._in_view: set[int] = set()
        self._known_hints: set[tuple[int, int]] = set()

    def reset(self) -> None:
        self.path.clear()
        self.exploring = False

    def walk(self, path: list[Point]) -> None:
        self.path = path
        self._timer = 0.0
        self._in_view = self._visible_eids()

    def _visible_eids(self) -> set[int]:
        return {m.eid for m in self._strategy.visible_monsters(self._session.world)}

    def _new_hint(self) -> bool:
        """Warn once about each hidden monster whose hint comes into view."""
        hints = self._strategy.visible_hints(self._session.world) - self._known_hints
        if not hints:
            return False
        self._known_hints |= hints
        self._session.flash(*STOP_MESSAGES[STOP_HINT])
        return True

    def toggle_explore(self) -> None:
        if self.exploring:
            self.exploring = False
            return
        world = self._session.world
        if self._strategy.visible_monsters(world):
            self._session.refuse("Not with enemies in sight", GREY)
            return
        self._session.exploration.seen_items(world.floor).add(world.player.position.point)
        self.exploring = True
        self.path.clear()
        self._timer = 0.0

    def update(self, dt: float) -> None:
        speed = self._session.settings.animation
        if speed is AnimationSpeed.INSTANT:
            self._rush()
            return
        if self.exploring:
            self._timer -= dt
            steps = 0
            while self.exploring and self._timer <= 0 and steps < EXPLORE_STEPS_PER_FRAME:
                self._explore_step()
                self._timer += speed.pause(EXPLORE_STEP_TIME)
                steps += 1
            self._timer = max(self._timer, EXPLORE_MAX_DEBT)
        if self.path:
            self._timer -= dt
            if self._timer <= 0:
                self._walk_step()
                self._timer = speed.pause(WALK_STEP_TIME)

    def _rush(self) -> None:
        """As many steps as fit in one frame, so even long trips never freeze the picture."""
        end = perf_counter() + INSTANT_BUDGET
        while (self.exploring or self.path) and perf_counter() < end:
            if self.exploring:
                self._explore_step()
            else:
                self._walk_step()

    def _explore_step(self) -> None:
        session = self._session
        world = session.world
        seen = session.exploration.seen_items(world.floor)
        decision = self._strategy.decide(world, session.explored, seen)
        if decision.is_stop:
            self.exploring = False
            message = STOP_MESSAGES.get(decision.stop_reason)
            if decision.stop_reason == STOP_ITEM:
                here = world.player.position.point
                seen.add(here)
                message = (
                    f"Found: {session.rules.naming.name(world, world.floor_items[here])}",
                    GOLD,
                )
            if message:
                session.flash(*message)
            return
        hp, floor = world.player.health.hp, world.floor
        moved = session.act(MoveCommand(*decision.direction))
        world = session.world
        incoming = bool(ThreatForecast.hostile(world))
        hurt = world.player.health.hp < hp
        if self._new_hint() or not moved or incoming or hurt or world.floor != floor:
            self.exploring = False

    def _walk_step(self) -> None:
        session = self._session
        player = session.world.player
        nx, ny = self.path[0]
        if session.world.blocker_at(nx, ny) is not None and len(self.path) > 1:
            self.path.clear()
            return
        self.path.pop(0)
        hp = player.health.hp
        if not session.act(MoveCommand(nx - player.position.x, ny - player.position.y)):
            self.path.clear()
        player = session.world.player
        near = any(
            m.awareness.aware and m.position.distance_to(player.position) <= DANGER_RANGE
            for m in session.world.monsters()
        )
        incoming = bool(ThreatForecast.hostile(session.world))
        in_view = self._visible_eids()
        if self.path and in_view - self._in_view:
            session.flash(*STOP_MESSAGES[STOP_ENEMY])
            self.path.clear()
        self._in_view = in_view
        if self._new_hint() or near or incoming or player.health.hp < hp:
            self.path.clear()
