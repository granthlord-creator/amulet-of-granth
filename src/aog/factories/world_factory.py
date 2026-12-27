"""
Classes or Structs:
    WorldFactory: Builds a brand-new World for a seed, a race and a class.

Purpose:
    This module starts a fresh run.
    It creates the player, disguises consumables, applies race and class setup and enters floor one.
    Entering floor one generates every floor of the first biome.

Description:
    WorldFactory is a Factory that combines the PlayerFactory and the AppearanceShuffler.
    Health, setup and floor entry come through Protocols, so no system module is imported.
    The result depends only on the seed, race and class, so it can be built on a worker thread.
"""

from __future__ import annotations

from aog.components.progression_component import DEFAULT_RACE
from aog.content.content_registry import ContentRegistry
from aog.ecs.world import World
from aog.factories.appearance_shuffler import AppearanceShuffler
from aog.factories.character_setup_protocol import CharacterSetupProtocol
from aog.factories.floor_entry_protocol import FloorEntryProtocol
from aog.factories.max_hp_protocol import MaxHpProtocol
from aog.factories.player_factory import PlayerFactory


class WorldFactory:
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

    def create(self, seed: int, class_key: str = "warrior", race_key: str = DEFAULT_RACE) -> World:
        player = self._players.create(class_key, race_key)
        world = World(self._content, seed, player)
        world.identification.appearance = self._appearances.shuffle(seed)
        world.cooldowns = {key: 0 for key in self._ability_keys}
        self._setup.prepare(world)
        player.health.hp = self._health.max_hp(player)
        self._floors.enter(world, 1)
        return world
