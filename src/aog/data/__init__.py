"""
Classes or Structs:
    None

Purpose:
    This package holds the JSON files that describe all of the game's content.
    Classes, monsters, items, biomes, vaults and floors are data, not code.
    New content can be added here without touching any game rules.

Description:
    The package contains only JSON files next to this init module.
    ContentLoader in aog.factories reads them once at startup on a worker thread.
    The init module exists so the folder is a real package that build tools can bundle.
"""

from __future__ import annotations
