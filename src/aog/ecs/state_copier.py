"""
Classes or Structs:
    StateCopier: Copies plain game-state objects much faster than the standard deepcopy.

Purpose:
    This module makes the snapshot taken before every turn cheap.
    Python's general deepcopy was slow enough to make the game stutter while exploring.
    Fast copies also let the player peek ahead without a hitch.

Description:
    StateCopier walks lists, dicts, sets and simple objects, and remembers each class's fields.
    Tuples and numbers are shared because state never changes them in place, and so are objects
    with their own deepcopy hook, such as maps and the content registry.
    State must be a tree without shared references, which entities and effects keep by using ids.
"""

from __future__ import annotations

import random
from typing import Any

import numpy as np

SHARED: frozenset[type] = frozenset({int, str, bool, float, type(None), tuple, frozenset})


class StateCopier:
    _fields: dict[type, tuple[str, ...]] = {}

    @classmethod
    def copy(cls, value: Any) -> Any:
        kind = type(value)
        if kind in SHARED:
            return value
        if kind is list:
            return [item if type(item) in SHARED else cls.copy(item) for item in value]
        if kind is dict:
            return {
                key: item if type(item) in SHARED else cls.copy(item)
                for key, item in value.items()
            }
        if kind is set:
            return set(value)
        if kind is np.ndarray:
            return value.copy()
        if kind is random.Random:
            twin = random.Random(0)
            twin.setstate(value.getstate())
            return twin
        if hasattr(kind, "__deepcopy__"):
            return value
        return cls._copy_object(value, kind)

    @classmethod
    def _copy_object(cls, value: Any, kind: type) -> Any:
        twin = object.__new__(kind)
        names = cls._fields.get(kind)
        if names is None:
            names = tuple(getattr(kind, "__slots__", ()))
            cls._fields[kind] = names
        for name in names or vars(value):
            item = getattr(value, name)
            setattr(twin, name, item if type(item) in SHARED else cls.copy(item))
        return twin
