"""
Classes or Structs:
    GameKit: Test helper bundling content, rules and shortcuts for building and driving runs.

Purpose:
    This module gives every test the same cheap access to loaded content and game rules.
    Content is loaded once per test session because parsing JSON for every test would be slow.
    Shortcuts such as play, perform, give, place and open_field keep the tests short.

Description:
    Pytest fixtures expose a session-wide GameKit built from ContentLoader and GameRules.
    Actions are written as save records and turned into commands with CommandFactory.
    The SDL video driver is set to dummy so tests that touch pygame run without a window.
"""

from __future__ import annotations

import os
import random
from dataclasses import dataclass

import pytest

from aog.commands.command_factory import CommandFactory
from aog.content.character_choice import CharacterChoice
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.factories.content_loader import ContentLoader
from aog.persistence.timeline_serializer import TimelineSerializer
from aog.systems.game_rules import GameRules
from aog.timeline.timeline import Timeline

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

DIRECTIONS = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)]


@dataclass(slots=True)
class GameKit:
    content: ContentRegistry
    rules: GameRules
    serializer: TimelineSerializer

    def timeline(self, seed: int, class_key: str = "warrior", race_key: str = "human") -> Timeline:
        return self.serializer.new_timeline(seed, CharacterChoice(class_key, race_key))

    def world(self, seed: int, class_key: str = "warrior", race_key: str = "human") -> World:
        return self.timeline(seed, class_key, race_key).world

    def spawn(self, world: World, kind: str, distance: int = 1) -> Entity:
        """Place a monster on a free walkable tile at the given distance from the player."""
        px, py = world.player.position.point
        game_map = world.game_map
        for dx in range(-distance, distance + 1):
            for dy in range(-distance, distance + 1):
                x, y = px + dx, py + dy
                if max(abs(dx), abs(dy)) != distance or not game_map.in_bounds(x, y):
                    continue
                seen = distance == 1 or bool(world.visible[x, y])
                if seen and game_map.walkable[x, y] and world.blocker_at(x, y) is None:
                    eid = max(e.eid for e in world.entities) + 1
                    monster = self.rules.monsters.create(kind, world.floor, (x, y), eid)
                    world.entities.append(monster)
                    return monster
        raise AssertionError("no free tile for the monster")

    def perform(self, world: World, *record: str | int) -> list[BaseEvent] | None:
        command = CommandFactory.from_record(list(record))
        return None if command is None else command.execute(world, self.rules)

    @staticmethod
    def step(timeline: Timeline, *record: str | int) -> list[BaseEvent] | None:
        command = CommandFactory.from_record(list(record))
        return None if command is None else timeline.step(command)

    def play(self, timeline: Timeline, turns: int, seed: int = 0) -> None:
        r = random.Random(seed)
        for _ in range(turns):
            if not timeline.world.player.alive:
                break
            if r.random() < 0.85:
                self.step(timeline, "move", *r.choice(DIRECTIONS))
            else:
                self.step(timeline, "wait")

    def give(self, timeline: Timeline, key: str) -> None:
        """Put an item under the player and pick it up as a real, replayable action."""
        world = timeline.world
        world.floor_items[world.player.position.point] = key
        assert self.step(timeline, "pickup") is not None

    @staticmethod
    def put(world: World, key: str) -> int:
        cells = world.player.inventory.cells
        index = cells.index(None)
        cells[index] = key
        return index

    def place(self, world: World, kind: str, point: tuple[int, int]) -> Entity:
        """Put a monster of the given kind on an exact tile."""
        eid = max(e.eid for e in world.entities) + 1
        monster = self.rules.monsters.create(kind, world.floor, point, eid)
        world.entities.append(monster)
        return monster

    def open_field(self, world: World) -> World:
        """Clear monsters and make the current map open floor, for line-of-fire tests."""
        self.clear_monsters(world)
        world.entities = [world.player]
        world.game_map.walkable[:] = True
        world.game_map.transparent[:] = True
        w, h = world.visible.shape
        world.player.position.move_to(w // 2, h // 2)
        self.rules.fov.update(world)
        return world

    @staticmethod
    def clear_monsters(world: World) -> None:
        for monster in world.monsters():
            monster.alive = False


@pytest.fixture(scope="session")
def kit() -> GameKit:
    content = ContentLoader().load()
    rules = GameRules.build(content)
    return GameKit(content, rules, TimelineSerializer(rules))
