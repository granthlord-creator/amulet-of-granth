"""
Classes or Structs:
    None (package exports of the coffins).

Purpose:
    This package holds the rules of the coffins that stand in the Crypts.
    Some hold treasure, some hold nothing, and some hold a sleeping ghoul.
    Other code imports its public parts from here.

Description:
    CoffinSystem opens a closed coffin when somebody walks into it.
    The world keeps the closed coffins and what lies in them.
    Ghouls are ordinary monsters that sleep on a coffin's tile.
"""

from aog.systems.coffins.coffin_system import CoffinSystem

__all__ = ["CoffinSystem"]
