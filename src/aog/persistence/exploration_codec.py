"""
Classes or Structs:
    ExplorationCodec: Turns the explored map into JSON-friendly rows and back.

Purpose:
    This module lets the player's map survive saving.
    The map is knowledge of the player and not part of the world, so replaying can't rebuild it.
    Without it, a loaded run would forget every room outside the hero's sight.

Description:
    ExplorationCodec packs each floor into bits, compresses them and writes them as text.
    A row holds the floor number, width, height, the text and the item spots already visited.
    Rows are plain tuples, so they can be handed to a worker thread.
"""

from __future__ import annotations

import base64
import zlib
from collections.abc import Sequence
from typing import Any

import numpy as np

from aog.world.exploration_memory import ExplorationMemory

ExploredRow = tuple[int, int, int, str, tuple[tuple[int, int], ...]]


class ExplorationCodec:
    @staticmethod
    def encode(memory: ExplorationMemory) -> tuple[ExploredRow, ...]:
        rows = []
        for floor in memory.floors:
            tiles = memory.tiles(floor)
            bits = zlib.compress(np.packbits(tiles).tobytes())
            spots = tuple(sorted((int(x), int(y)) for x, y in memory.seen_items(floor)))
            text = base64.b64encode(bits).decode("ascii")
            rows.append((floor, tiles.shape[0], tiles.shape[1], text, spots))
        return tuple(rows)

    @staticmethod
    def decode(rows: Sequence[Sequence[Any]]) -> ExplorationMemory:
        memory = ExplorationMemory()
        for floor, width, height, text, spots in rows:
            packed = np.frombuffer(zlib.decompress(base64.b64decode(text)), dtype=np.uint8)
            tiles = np.unpackbits(packed, count=width * height).astype(bool)
            memory.reveal(floor, tiles.reshape(width, height))
            memory.seen_items(floor).update((x, y) for x, y in spots)
        return memory
