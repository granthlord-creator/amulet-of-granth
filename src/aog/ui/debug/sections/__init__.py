"""
Classes or Structs:
    None

Purpose:
    This package splits the debug panel into small sections, one per kind of tool.
    Spawning, spells, the hotbar, the armory, cheats and the character each have their own file.
    The DebugPanel draws them one after another every frame.

Description:
    Every section is a stateless class with a draw method taking the ImguiContext and the host.
    Sections read the world and rules through DebugHostProtocol and act only through commands.
    The module re-exports every section class.
"""

from __future__ import annotations

from aog.ui.debug.sections.armory_section import ArmorySection
from aog.ui.debug.sections.character_section import CharacterSection
from aog.ui.debug.sections.cheats_section import CheatsSection
from aog.ui.debug.sections.hotbar_section import HotbarSection
from aog.ui.debug.sections.spawn_section import SpawnSection
from aog.ui.debug.sections.spells_section import SpellsSection

__all__ = [
    "ArmorySection",
    "CharacterSection",
    "CheatsSection",
    "HotbarSection",
    "SpawnSection",
    "SpellsSection",
]
