"""
Classes or Structs:
    WorldFactory: Builds a brand-new World for a seed and a class.

Purpose:
    This module starts a fresh run.
    It creates the player, disguises the consumables, sets up cooldowns and enters floor one.
    Entering floor one generates every floor of the first biome.

Description:
    WorldFactory is a Factory that combines the PlayerFactory and the AppearanceShuffler.
    Health and floor entry come through MaxHpProtocol and FloorEntryProtocol, so no system is
    imported.
    The result depends only on the seed and class, so it can be built on a worker thread.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.ecs.world import World
from aog.factories.appearance_shuffler import AppearanceShuffler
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
    ) -> None:
        self._content = content
        self._health = health
        self._floors = floors
        self._ability_keys = ability_keys
        self._players = PlayerFactory(content)
        self._appearances = AppearanceShuffler(content)

    def create(self, seed: int, class_key: str = "warrior") -> World:
        player = self._players.create(class_key)
        world = World(self._content, seed, player)
        world.identification.appearance = self._appearances.shuffle(seed)
        world.cooldowns = {key: 0 for key in self._ability_keys}
        player.health.hp = self._health.max_hp(player)
        self._floors.enter(world, 1)
        return world
