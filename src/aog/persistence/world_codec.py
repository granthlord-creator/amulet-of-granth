"""
Classes or Structs:
    SavedCheckpoint: Frozen text form of a Checkpoint, ready for a save file.
    WorldCodec: Packs a Checkpoint into text and unpacks it again.

Purpose:
    This module lets a save file hold the world itself and not only the way to it.
    Unpacking a world takes a moment, while replaying a long run took up to half a minute.
    A packed world that no longer fits the game is refused, so it can never do harm.

Description:
    WorldCodec pickles the world, compresses it and leaves the shared ContentRegistry out.
    The unpickler accepts only plain data classes of the game, so a foreign file can't run code.
    The shape is a checksum over the fields of every class inside, which changes with the code.
"""

from __future__ import annotations

import base64
import io
import pickle
import zlib
from dataclasses import dataclass, fields, is_dataclass
from typing import Any

from aog.content.content_registry import ContentRegistry
from aog.ecs.world import World
from aog.timeline.checkpoint import Checkpoint

CONTENT_ID = "content"
PROTOCOL = 5
DATA_PACKAGES = ("aog.components.", "aog.content.", "aog.core.", "aog.ecs.", "aog.world.")
OUTSIDE = frozenset(
    {
        ("collections", "deque"),
        ("numpy", "dtype"),
        ("numpy", "ndarray"),
        ("numpy._core.multiarray", "_reconstruct"),
        ("numpy._core.multiarray", "scalar"),
        ("numpy._core.numeric", "_frombuffer"),
        ("numpy.core.multiarray", "_reconstruct"),
        ("numpy.core.multiarray", "scalar"),
        ("numpy.core.numeric", "_frombuffer"),
        ("random", "Random"),
    }
)


@dataclass(frozen=True, slots=True)
class SavedCheckpoint:
    position: int
    shape: int
    data: str


class _WorldPickler(pickle.Pickler):
    def __init__(self, file: io.BytesIO) -> None:
        super().__init__(file, PROTOCOL)
        self.kinds: set[type] = set()

    def persistent_id(self, obj: Any) -> str | None:
        self.kinds.add(type(obj))
        return CONTENT_ID if isinstance(obj, ContentRegistry) else None


class _WorldUnpickler(pickle.Unpickler):
    def __init__(self, file: io.BytesIO, content: ContentRegistry) -> None:
        super().__init__(file)
        self._content = content
        self.kinds: set[type] = set()

    def persistent_load(self, pid: Any) -> ContentRegistry:
        if pid != CONTENT_ID:
            raise pickle.UnpicklingError(f"unknown reference {pid!r}")
        return self._content

    def find_class(self, module: str, name: str) -> Any:
        ours = module.startswith(DATA_PACKAGES) and "." not in name
        if not ours and (module, name) not in OUTSIDE:
            raise pickle.UnpicklingError(f"{module}.{name} does not belong in a save")
        found = super().find_class(module, name)
        if ours and not (isinstance(found, type) and found.__module__ == module):
            raise pickle.UnpicklingError(f"{module}.{name} is not a data class")
        if ours:
            self.kinds.add(found)
        return found


class WorldCodec:
    @classmethod
    def encode(cls, checkpoint: Checkpoint) -> SavedCheckpoint:
        file = io.BytesIO()
        pickler = _WorldPickler(file)
        pickler.dump((checkpoint.world, checkpoint.recording))
        packed = base64.b64encode(zlib.compress(file.getvalue())).decode("ascii")
        shape = cls._shape(pickler.kinds, checkpoint.world)
        return SavedCheckpoint(checkpoint.position, shape, packed)

    @classmethod
    def decode(cls, saved: SavedCheckpoint, content: ContentRegistry) -> Checkpoint:
        """The checkpoint again; raises an error when it does not fit this version."""
        file = io.BytesIO(zlib.decompress(base64.b64decode(saved.data)))
        unpickler = _WorldUnpickler(file, content)
        world, recording = unpickler.load()
        if not isinstance(world, World):
            raise pickle.UnpicklingError("a save must hold a world")
        fresh = World(content, world.seed, world.hero)
        if cls._shape(unpickler.kinds, fresh) != saved.shape:
            raise pickle.UnpicklingError("the game has changed since this save")
        return Checkpoint(saved.position, world, recording)

    @staticmethod
    def _shape(kinds: set[type], world: World) -> int:
        """A checksum over the names of all fields, the same on every machine."""
        parts = [
            f"{kind.__qualname__}:{','.join(field.name for field in fields(kind))}"
            for kind in kinds
            if is_dataclass(kind) and kind is not ContentRegistry
        ]
        return zlib.crc32(";".join([*sorted(parts), *sorted(vars(world))]).encode())
