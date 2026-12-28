"""
Classes or Structs:
    None

Purpose:
    This package gives the Echo of every class its own trick.
    Each class has one file, so changing one Echo never touches another.
    New classes only add a file here and a line in the registry.

Description:
    BaseClassEcho is the Strategy that EchoSystem calls, and ClassEchoRegistry picks one.
    The class files hold only rules, and everything they remember lives in EchoState.
    Import the modules directly, because the combat system uses the parent package too.
"""

from __future__ import annotations
