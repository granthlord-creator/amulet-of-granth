"""
Classes or Structs:
    CharacterSetupProtocol: Interface for whatever finishes a new character in a new world.

Purpose:
    This module lets WorldFactory run race and class start-up rules without importing systems.
    The systems package already depends on factories, so the reverse import would be a cycle.
    A Protocol in this lower layer breaks that cycle.

Description:
    CharacterSetupProtocol is a typing Protocol with a single prepare method.
    CharacterSetup in the traits package satisfies it structurally.
    WorldFactory receives an implementation through its constructor.
"""

from __future__ import annotations

from typing import Protocol

from aog.ecs.world import World


class CharacterSetupProtocol(Protocol):
    def prepare(self, world: World) -> None:
        """Apply one-time race and class traits to the new world's player."""
        ...
