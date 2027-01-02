"""
Classes or Structs:
    GameSession: One run in progress, with its timeline and its on-screen presentation state.

Purpose:
    This module is the single gateway through which the interface changes the game.
    Every command and rewind goes through it, so visuals, exploration and effects stay in step.
    It notices floor changes and resets what belongs to the old floor.

Description:
    GameSession steps the Timeline and publishes the returned events on the EventBus for feedback
    Observers.
    Rewinds publish a TimeRewoundEvent naming the enemies brought back to life.
    It satisfies WorldSourceProtocol and lives on the main thread only.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from aog.commands.base_command import BaseCommand
from aog.commands.move_command import MoveCommand
from aog.core.event_bus import EventBus
from aog.core.types import Color
from aog.ecs.world import World
from aog.effects.banner import Banner
from aog.effects.effects_layer import EffectsLayer
from aog.effects.impact_tracker import ImpactTracker
from aog.effects.item_notice import ItemNotice
from aog.effects.rewind_nudge import RewindNudge
from aog.effects.vfx import EffectBook, EffectStage
from aog.events.action_refused_event import ActionRefusedEvent
from aog.events.time_rewound_event import TimeRewoundEvent
from aog.rendering.camera import Camera
from aog.rendering.constants import GREY
from aog.rendering.lighting import FixturePlacer, LightFixture, LightMood
from aog.rendering.projectile_tracker import ProjectileTracker
from aog.rendering.visual_tracker import VisualTracker
from aog.systems.faith.constants import DAWN
from aog.systems.game_rules import GameRules
from aog.settings.game_settings import GameSettings
from aog.timeline.timeline import Timeline
from aog.world.exploration_memory import ExplorationMemory

FLOOR_BANNER_TIME = 2.5


class GameSession:
    def __init__(
        self,
        timeline: Timeline,
        bus: EventBus,
        effects: EffectsLayer,
        impact: ImpactTracker,
        settings: GameSettings | None = None,
        exploration: ExplorationMemory | None = None,
    ) -> None:
        self.settings = settings or GameSettings()
        self.arrival_listeners: list[Callable[[], None]] = []
        self.timeline = timeline
        self.bus = bus
        self.effects = effects
        self.impact = impact
        self.banner = Banner()
        self.notice = ItemNotice()
        self.nudge = RewindNudge()
        self.visuals = VisualTracker()
        self.visuals.lively = self.settings.moving_figures
        self.shots = ProjectileTracker()
        self.stage = EffectStage(EffectBook.shared(), self.visuals)
        self.camera = Camera()
        self.exploration = exploration or ExplorationMemory()
        self.floor_listeners: list[Callable[[], None]] = []
        self.mood: LightMood
        self.fixtures: tuple[LightFixture, ...] = ()
        self._map_id: int | None = None
        self.check_floor()

    @property
    def world(self) -> World:
        return self.timeline.world

    @property
    def rules(self) -> GameRules:
        return self.timeline.rules

    @property
    def nudges_rewind(self) -> bool:
        """Whether to point at the rewind after a heavy hit; never when it can't be used."""
        wanted = self.settings.rewind_nudge and self.nudge.active and self.world.player.alive
        return wanted and self.timeline.can_rewind()

    @property
    def explored(self) -> np.ndarray:
        world = self.world
        return self.exploration.explored(world.floor, world.visible.shape)

    def check_floor(self) -> bool:
        """Reset per-floor presentation when the current floor object changed."""
        world = self.world
        if id(world.game_map.ground) == self._map_id:
            return False
        self._map_id = id(world.game_map.ground)
        self._furnish()
        self.effects.clear()
        self.stage.clear()
        self.visuals.clear()
        self.sync(snap=True)
        player = world.player.position
        self.camera.snap_to_tile(player.x, player.y)
        for listener in self.floor_listeners:
            listener()
        return True

    def _furnish(self) -> None:
        """Work out the light of the floor; it follows from the map, so it is never saved."""
        world, content = self.world, self.rules.content
        self.mood = LightMood.for_floor(content, world.floor)
        crystals = frozenset(i for i, b in enumerate(content.biomes) if b.obstacle == "crystal")
        windows = frozenset(i for i, b in enumerate(content.biomes) if b.wall_style == "chapel")
        self.fixtures = FixturePlacer.place(
            world.game_map, self.mood.torches, crystals, windows
        )

    def sync(self, snap: bool = False) -> None:
        self.visuals.sync(self.world, snap)
        seen = self.world.visible
        if DAWN in self.world.hero.status.buffs:
            seen = np.ones_like(seen)
        self.exploration.reveal(self.world.floor, seen)

    def in_step(self, delay: float, action: Callable[[], None]) -> None:
        """Do something when the figures have come that far, or at once while they stand still."""
        self.stage.later(delay if self.visuals.lively else 0.0, action)

    def act(self, command: BaseCommand) -> bool:
        if not self.world.player.alive:
            return False
        before = (self.world.floor, self.world.player.position.point)
        self.nudge.watch(self.world)
        events = self.timeline.step(command)
        if events is None:
            return False
        if command.takes_time:
            self.nudge.judge(self.world, self.rules.stats.max_hp(self.world.player))
        if self.check_floor():
            place = self.world.content.place_name(self.world.floor)
            name = self.world.floor_state.name
            self.banner.show(
                place if place == name else f"{place}: {name}", FLOOR_BANNER_TIME
            )
            self.impact.rewind_fx = 0.0
        self.sync()
        self.stage.turn = len(self.timeline.history)
        self.bus.publish_all(events)
        here = (self.world.floor, self.world.player.position.point)
        if isinstance(command, MoveCommand) and here != before:
            for listener in self.arrival_listeners:
                listener()
        return True

    def rewind(self) -> bool:
        if not self.timeline.can_rewind():
            if not self.world.player.alive:
                self.refuse("Death is final", GREY)
            elif self.timeline.boss_sand_spent:
                self.refuse("Only one Time Sand per boss fight", GREY)
            elif self.timeline.sand <= 0:
                self.refuse("No Time Sand left!", GREY)
            else:
                self.refuse("Nothing to take back", GREY)
            return False
        before = {e.eid for e in self.world.entities if e.alive}
        self.timeline.rewind(1)
        self.notice.hide()
        self.nudge.clear()
        floor_changed = self.check_floor()
        revived = tuple(e.eid for e in self.world.entities if e.alive and e.eid not in before)
        self.sync()
        self.stage.turn = len(self.timeline.history)
        turns = self.timeline.echo_turns
        promise = self.rules.echoes.kind_of(self.world).promise(self.world, turns)
        self.bus.publish(
            TimeRewoundEvent(floor_changed, self.world.floor, revived, turns, promise)
        )
        return True

    def return_to(self, world: World) -> None:
        """Go back to a kept copy of the world, and show it as if the hero just arrived."""
        self.timeline.return_to(world)
        self.notice.hide()
        self._map_id = None
        self.check_floor()

    def flash(self, text: str, color: Color) -> None:
        player = self.world.player.position
        cx, cy = Camera.tile_center(player.x, player.y)
        self.effects.text(cx, cy - 20, text, color, 22, 1.0)

    def refuse(self, text: str, color: Color) -> None:
        """Tell the player, in words and by ear, that an action is not possible."""
        self.flash(text, color)
        self.bus.publish(ActionRefusedEvent(text))

    def update(self, dt: float) -> None:
        rate = self.settings.animation.rate
        self.visuals.lively = self.settings.moving_figures
        self.visuals.update(self.world, dt, rate)
        self.shots.update(self.world, dt)
        self.effects.update(dt)
        self.stage.update(dt)
        player = self.visuals.get(self.world.player.eid)
        if player is not None:
            self.camera.follow_tile(player.px, player.py, dt * rate)
