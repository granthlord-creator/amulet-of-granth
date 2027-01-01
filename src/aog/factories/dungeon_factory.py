"""
Classes or Structs:
    DungeonFactory: Generates every floor of a biome in one go.

Purpose:
    This module creates the persistent floors of a biome the first time the player enters it.
    Each floor is built from its own seed, so the order of generation never matters.
    Generated floors keep their monsters and items for the rest of the run.

Description:
    DungeonFactory plans themes and scenes, stages them and fills the rest of each floor.
    Each floor's random stream is derived from the game seed and the floor number.
    The work is pure, so it runs inside the new-game job on a worker thread.
"""

from __future__ import annotations

from aog.concurrency.seeded_rng import derive_rng
from aog.content.content_registry import ContentRegistry
from aog.content.floor_spec import WeightedKey
from aog.content.scene_template import LAIR, SceneTemplate
from aog.content.theme_template import ThemeTemplate
from aog.ecs.floor_state import FloorState
from aog.factories.altar_placer import AltarPlacer
from aog.factories.altar_planner import AltarPlanner
from aog.factories.champion_promoter import ChampionPromoter
from aog.factories.encounter_planner import EncounterPlanner
from aog.factories.floor_populator import FloorPopulator
from aog.factories.gold_placer import GoldPlacer
from aog.factories.monster_factory import MonsterFactory
from aog.factories.pastime_assigner import PastimeAssigner
from aog.factories.scene_director import SceneDirector
from aog.factories.portal_placer import PortalPlacer
from aog.factories.scene_planner import ScenePlanner
from aog.factories.temple_builder import TempleBuilder
from aog.factories.theme_area_stager import ThemeAreaStager
from aog.factories.theme_planner import FloorTheme, ThemePlanner
from aog.factories.treasure_planner import TreasurePlanner
from aog.world.game_map import GameMap
from aog.world.generators.level_generator import LevelGenerator
from aog.world.generators.theme_area_placer import ThemeAreaPlacer


class DungeonFactory:
    def __init__(
        self,
        content: ContentRegistry,
        levels: LevelGenerator,
        populator: FloorPopulator,
        pastimes: PastimeAssigner,
        director: SceneDirector,
        areas: ThemeAreaStager,
    ) -> None:
        self._content = content
        self._levels = levels
        self._populator = populator
        self._pastimes = pastimes
        self._director = director
        self._areas = areas
        self._scenes = ScenePlanner(content)
        self._themes = ThemePlanner(content)
        self._area_placer = ThemeAreaPlacer()
        self._monsters = MonsterFactory(content)
        self._encounters = EncounterPlanner(content)
        self._champions = ChampionPromoter(content)
        self._treasures = TreasurePlanner(content)
        self._altars = AltarPlanner(content)
        self._portals = PortalPlacer(content)
        self._temple = TempleBuilder(content)
        self._gold = GoldPlacer(content.shops.gold)

    def build_temple(self, origin: int) -> FloorState:
        """The hall of the gods, which hangs on the floor with its portal."""
        return self._temple.build(origin)

    def build_biome(self, seed: int, biome_key: str, existing: set[int]) -> dict[int, FloorState]:
        content = self._content
        built: dict[int, FloorState] = {}
        first = next(n for n, spec in enumerate(content.floors, 1) if spec.biome == biome_key)
        scenes, themes = self._scenes.plan(seed, first), self._themes.plan(seed, first)
        for number, spec in enumerate(content.floors, start=1):
            if spec.biome != biome_key or number in existing:
                continue
            rng = derive_rng(seed, f"floor:{number}")
            theme = themes.get(number, FloorTheme())
            look = theme.full.key if theme.full else content.look_of(number)
            biome_index = content.biome_index(look)
            game_map = self._levels.generate(
                rng,
                biome_index,
                number,
                up=number > 1,
                down=number < content.last_floor,
                layout=spec.layout or None,
                scenes=self._fitting(scenes.get(number, ()), theme.full),
            )
            biome = content.biomes[biome_index]
            style = game_map.theme or game_map.layout
            if theme.area:
                self._add_area(seed, number, theme.area, game_map)
            floor_state = FloorState(
                game_map,
                biome.name if theme.full else biome.layout_names.get(style, biome.name),
                coffins=dict.fromkeys(game_map.coffins, ""),
            )
            built[number] = floor_state
            if spec.boss:
                throne = game_map.monster_spots[0]
                floor_state.monsters.append(self._monsters.create(spec.boss, throne, 1))
                continue
            staged = self._director.stage(floor_state, number, derive_rng(seed, f"cast:{number}"))
            if theme.area and game_map.area_ground:
                area_rng = derive_rng(seed, f"area_cast:{number}")
                kinds = self._themes.area_group(theme.area, number, area_rng)
                self._areas.stage(floor_state, number, kinds, staged, area_rng)
            ordinary, specials = self._inhabitants(seed, number, theme.full)
            if game_map.area_ground:
                specials = specials[:-1]  # The group in the area takes the place of one.
            groups = self._populator.populate(
                floor_state,
                number,
                spec.size,
                ordinary,
                specials,
                rng,
                self._treasures.on_floor(seed, number),
                staged,
            )
            heirs = groups if staged.leader is None else [[staged.leader]]
            self._champions.promote(heirs, number, derive_rng(seed, f"champions:{number}"))
            self._pastimes.assign(floor_state, groups, derive_rng(seed, f"pastimes:{number}"))
            gods = self._altars.on_floor(seed, number)
            AltarPlacer.place(floor_state, gods, derive_rng(seed, f"altars:{number}"))
            self._gold.place(floor_state, number, derive_rng(seed, f"gold:{number}"))
            self._portals.place(floor_state, seed, number)
        return built

    def _inhabitants(
        self, seed: int, number: int, theme: ThemeTemplate | None
    ) -> tuple[tuple[WeightedKey, ...], list[str]]:
        """Who lives on the floor: its ordinary kinds and its special groups."""
        rng = derive_rng(seed, f"specials:{number}")
        if theme is not None:
            return self._themes.monsters(theme, number), self._themes.packs(theme, number, rng)
        ordinary = self._encounters.ordinary(seed, number)
        return ordinary, self._encounters.specials(number, rng)

    def _fitting(
        self, scenes: tuple[SceneTemplate, ...], theme: ThemeTemplate | None
    ) -> tuple[SceneTemplate, ...]:
        """A themed floor only keeps the rooms whose cast belongs to the theme."""
        if theme is None:
            return scenes
        kinds = self._themes.kinds(theme)
        lair = next(k for k, m in self._content.monsters.items() if m.lair)
        return tuple(
            scene
            for scene in scenes
            if all(role.kind in kinds for role in scene.cast.values())
            and (lair in kinds or not any(LAIR in row for row in scene.rows))
        )

    def _add_area(
        self, seed: int, number: int, theme: ThemeTemplate, game_map: GameMap
    ) -> None:
        index = self._content.biome_index(theme.key)
        furnishing = self._content.furnishing_of(self._content.biomes[index])
        rng = derive_rng(seed, f"area:{number}")
        self._area_placer.place(game_map, rng, index, furnishing, number)
