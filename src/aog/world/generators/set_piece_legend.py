"""
Classes or Structs:
    SetPieceLegend: Turns the letters of hand-made rooms into tiles, objects and decor.

Purpose:
    This module gives vaults, scenes and furnishings one common alphabet.
    A writer who knows the letters can draw any of them as plain text.
    A new object needs one line here and is then ready for every room.

Description:
    SetPieceLegend is a stateless Service around three lookup tables.
    Letters that it does not know, such as loot and monsters, simply become open floor.
    It only changes the map that it is given, so it is safe on worker threads.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.world.decor_type import DecorType
from aog.world.game_map import GameMap
from aog.world.prop_type import PropType
from aog.world.tile_type import TileType

CELL_TILES = {"#": TileType.WALL, "P": TileType.OBSTACLE}
CELL_DECOR = {
    "b": DecorType.BONES,
    "a": DecorType.ASH,
    "m": DecorType.MOSS,
    "o": DecorType.CANDLES,
    "r": DecorType.ROSES,
    "v": DecorType.CLOTH,
    "E": DecorType.SCORCH,
    "x": DecorType.BLOOD,
    "s": DecorType.BEDROLL,
    "w": DecorType.COBWEB,
    "p": DecorType.SLIME,
}
CELL_PROPS = {
    "C": PropType.COFFIN,
    "G": PropType.COFFIN,
    "X": PropType.CHAINED_COFFIN,
    "h": PropType.PEW,
    "H": PropType.PEW_MOURNER,
    "T": PropType.FEAST_TABLE,
    "c": PropType.CHAIR,
    "g": PropType.GRAVESTONE,
    "O": PropType.OPEN_GRAVE,
    "S": PropType.STATUE,
    "U": PropType.UNFINISHED_STATUE,
    "k": PropType.HOUND_TOMB,
    "A": PropType.ALTAR,
    "i": PropType.CANDELABRUM,
    "L": PropType.LANTERN,
    "Y": PropType.THRONE,
    "K": PropType.CRATE,
    "R": PropType.BARREL,
    "t": PropType.TABLE,
    "B": PropType.BED,
    "F": PropType.CAMPFIRE,
    "J": PropType.CAGE_BARS,
    "W": PropType.WEAPON_RACK,
    "D": PropType.BOOKSHELF,
    "Q": PropType.CAULDRON,
    "u": PropType.URN,
    "e": PropType.OFFERING_BOWL,
    "l": PropType.LINEN_SHELF,
    "q": PropType.SHOVEL,
    "z": PropType.EMBALMING_TABLE,
    "y": PropType.BROOM_AND_BUCKET,
    "V": PropType.STALL,
    "Z": PropType.TENT,
    "j": PropType.EGG_SAC,
    "n": PropType.SKULL_HEAP,
}


class SetPieceLegend:
    @staticmethod
    def put(game_map: GameMap, point: Point, cell: str) -> None:
        """Build one tile from its letter."""
        game_map.tiles[point] = CELL_TILES.get(cell, TileType.FLOOR)
        if cell in CELL_PROPS:
            game_map.put_prop(point, CELL_PROPS[cell])
        elif cell in CELL_DECOR:
            game_map.decor[point] = CELL_DECOR[cell]
