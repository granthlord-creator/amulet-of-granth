"""
Classes or Structs:
    ArenaWorldFactory: Builds a World that starts in the debug arena instead of the dungeon.

Purpose:
    This module starts a debug arena run with a real player of any race and class.
    The arena replaces floor one, so no dungeon is generated and no random monsters appear.
    The world carries DebugFlags, which is what unlocks the debug commands for it.

Description:
    ArenaWorldFactory is a Factory that mirrors WorldFactory but stores an arena FloorState first.
    Floor entry then finds floor one already present and only places the player on its start tile.
    The result depends only on the seed, race and class, so it can be built on a worker thread.
"""

from __future__ import annotations

import random

from aog.content.content_registry import ContentRegistry
from aog.ecs.debug_flags import DebugFlags
from aog.ecs.floor_state import FloorState
from aog.ecs.world import World
from aog.factories.appearance_shuffler import AppearanceShuffler
from aog.factories.character_setup_protocol import CharacterSetupProtocol
from aog.factories.floor_entry_protocol import FloorEntryProtocol
from aog.factories.max_hp_protocol import MaxHpProtocol
from aog.factories.player_factory import PlayerFactory
from aog.world.generators.arena_map_builder import ArenaMapBuilder

ARENA_FLOOR = 1
ARENA_NAME = "Debug Arena"


class ArenaWorldFactory:
    def __init__(
        self,
        content: ContentRegistry,
        health: MaxHpProtocol,
        floors: FloorEntryProtocol,
        ability_keys: tuple[str, ...],
        setup: CharacterSetupProtocol,
    ) -> None:
        self._content = content
        self._health = health
        self._floors = floors
        self._ability_keys = ability_keys
        self._setup = setup
        self._players = PlayerFactory(content)
        self._appearances = AppearanceShuffler(content)
        self._maps = ArenaMapBuilder()

    def create(self, seed: int, class_key: str, race_key: str) -> World:
        player = self._players.create(class_key, race_key)
        world = World(self._content, seed, player)
        world.debug = DebugFlags()
        world.identification.appearance = self._appearances.shuffle(seed)
        world.cooldowns = {key: 0 for key in self._ability_keys}
        self._setup.prepare(world)
        player.health.hp = self._health.max_hp(player)
        game_map = self._maps.build(random.Random(seed))
        world.floors[ARENA_FLOOR] = FloorState(game_map, ARENA_NAME)
        self._floors.enter(world, ARENA_FLOOR)
        return world
