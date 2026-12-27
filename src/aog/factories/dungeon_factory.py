"""
Classes or Structs:
    DungeonFactory: Generates every floor of a biome in one go.

Purpose:
    This module creates the persistent floors of a biome the first time the player enters it.
    Each floor is built from its own seed, so the order of generation never matters.
    Generated floors keep their monsters and items for the rest of the run.

Description:
    DungeonFactory plans and stages the scenes, then fills the rest of each generated floor.
    Each floor's random stream is derived from the game seed and the floor number.
    The work is pure, so it runs inside the new-game job on a worker thread.
"""

from __future__ import annotations

from aog.concurrency.seeded_rng import derive_rng
from aog.content.content_registry import ContentRegistry
from aog.ecs.floor_state import FloorState
from aog.factories.champion_promoter import ChampionPromoter
from aog.factories.encounter_planner import EncounterPlanner
from aog.factories.floor_populator import FloorPopulator
from aog.factories.monster_factory import MonsterFactory
from aog.factories.pastime_assigner import PastimeAssigner
from aog.factories.scene_director import SceneDirector
from aog.factories.scene_planner import ScenePlanner
from aog.factories.treasure_planner import TreasurePlanner
from aog.world.generators.level_generator import LevelGenerator


class DungeonFactory:
    def __init__(
        self,
        content: ContentRegistry,
        levels: LevelGenerator,
        populator: FloorPopulator,
        pastimes: PastimeAssigner,
        director: SceneDirector,
    ) -> None:
        self._content = content
        self._levels = levels
        self._populator = populator
        self._pastimes = pastimes
        self._director = director
        self._scenes = ScenePlanner(content)
        self._monsters = MonsterFactory(content)
        self._encounters = EncounterPlanner(content)
        self._champions = ChampionPromoter(content)
        self._treasures = TreasurePlanner(content)

    def build_biome(self, seed: int, biome_key: str, existing: set[int]) -> dict[int, FloorState]:
        content = self._content
        built: dict[int, FloorState] = {}
        first = next(n for n, spec in enumerate(content.floors, 1) if spec.biome == biome_key)
        scenes = self._scenes.plan(seed, first)
        for number, spec in enumerate(content.floors, start=1):
            if spec.biome != biome_key or number in existing:
                continue
            rng = derive_rng(seed, f"floor:{number}")
            biome_index = content.biome_index(spec.biome)
            game_map = self._levels.generate(
                rng,
                biome_index,
                number,
                up=number > 1,
                down=number < content.last_floor,
                layout=spec.layout or None,
                scenes=scenes.get(number, ()),
            )
            biome = content.biomes[biome_index]
            style = game_map.theme or game_map.layout
            floor_state = FloorState(
                game_map,
                biome.layout_names.get(style, biome.name),
                coffins=dict.fromkeys(game_map.coffins, ""),
            )
            built[number] = floor_state
            if spec.boss:
                throne = game_map.monster_spots[0]
                floor_state.monsters.append(self._monsters.create(spec.boss, throne, 1))
                continue
            staged = self._director.stage(floor_state, number, derive_rng(seed, f"cast:{number}"))
            groups = self._populator.populate(
                floor_state,
                number,
                spec.size,
                self._encounters.ordinary(seed, number),
                self._encounters.specials(number, derive_rng(seed, f"specials:{number}")),
                rng,
                self._treasures.on_floor(seed, number),
                staged,
            )
            heirs = groups if staged.leader is None else [[staged.leader]]
            self._champions.promote(heirs, number, derive_rng(seed, f"champions:{number}"))
            self._pastimes.assign(floor_state, groups, derive_rng(seed, f"pastimes:{number}"))
        return built
