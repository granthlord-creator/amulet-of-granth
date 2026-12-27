"""
Classes or Structs:
    LayoutRegistry: Lookup from layout name to its generator Strategy.

Purpose:
    This module connects the layout names used in biome data to generator objects.
    The level generator asks for a layout by name and gets the right Strategy.
    Registering a new layout here is all it takes to use it in data.

Description:
    LayoutRegistry holds one instance of each BaseLayoutGenerator subclass.
    The get method returns the generator for a name and fails loudly on unknown names.
    The names property lists every registered layout, which tests use to cover them all.
"""

from __future__ import annotations

from aog.world.generators.arena_layout_generator import ArenaLayoutGenerator
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.generators.catacombs_layout_generator import CatacombsLayoutGenerator
from aog.world.generators.cathedral_layout_generator import CathedralLayoutGenerator
from aog.world.generators.caves_layout_generator import CavesLayoutGenerator
from aog.world.generators.city_layout_generator import CityLayoutGenerator
from aog.world.generators.cross_layout_generator import CrossLayoutGenerator
from aog.world.generators.hall_layout_generator import HallLayoutGenerator
from aog.world.generators.mosaic_layout_generator import MosaicLayoutGenerator
from aog.world.generators.queens_hall_layout_generator import QueensHallLayoutGenerator
from aog.world.generators.roguey_layout_generator import RogueyLayoutGenerator
from aog.world.generators.rooms_layout_generator import RoomsLayoutGenerator
from aog.world.generators.throne_hall_layout_generator import ThroneHallLayoutGenerator
from aog.world.generators.tunnels_layout_generator import TunnelsLayoutGenerator


class LayoutRegistry:
    def __init__(self) -> None:
        generators: list[BaseLayoutGenerator] = [
            RoomsLayoutGenerator(),
            MosaicLayoutGenerator(),
            RogueyLayoutGenerator(),
            CavesLayoutGenerator(),
            TunnelsLayoutGenerator(),
            HallLayoutGenerator(),
            CrossLayoutGenerator(),
            CityLayoutGenerator(),
            ArenaLayoutGenerator(),
            ThroneHallLayoutGenerator(),
            CatacombsLayoutGenerator(),
            CathedralLayoutGenerator(),
            QueensHallLayoutGenerator(),
        ]
        self._by_name = {g.name: g for g in generators}

    def get(self, name: str) -> BaseLayoutGenerator:
        return self._by_name[name]

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(self._by_name)
