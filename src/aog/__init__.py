"""
Classes or Structs:
    None

Purpose:
    This package holds the whole game, The Amulet of Granth.
    It gives every module a single absolute import root named aog.
    It keeps the repository root free of game code apart from the entry script.

Description:
    The package is split into small subpackages by role, such as core, systems and rendering.
    Each subpackage re-exports its public classes from its own init module.
    Nothing is imported here, so importing aog has no side effects.
"""

from __future__ import annotations
