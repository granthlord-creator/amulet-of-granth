"""
Classes or Structs:
    None

Purpose:
    This package holds the entity container and the world that owns all game state.
    Everything a turn can change lives in one World object, which makes snapshots trivial.
    Systems receive the world and change it, while commands decide when.

Description:
    The module re-exports Entity, World, FloorState and the small world resources.
    Entities are bags of components and the World holds entities, floors and shared resources.
    BaseSystem is the common parent of the rule systems in aog.systems.
"""

from __future__ import annotations

from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.ecs.floor_state import FloorState
from aog.ecs.fog_field import FogField
from aog.ecs.identification_book import IdentificationBook
from aog.ecs.message_log import MessageLog
from aog.ecs.world import World

__all__ = [
    "BaseSystem",
    "Entity",
    "FloorState",
    "FogField",
    "IdentificationBook",
    "MessageLog",
    "World",
]
