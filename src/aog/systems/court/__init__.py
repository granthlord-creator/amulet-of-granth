"""
Classes or Structs:
    None (package marker of the Queen's court).

Purpose:
    This package holds the rules of the fight against Queen Ossaria.
    Her coffins, her barrier, her army and her attacks each have a file.
    Other bosses keep their rules in the bosses package.

Description:
    CourtRules answers questions, CourtSystem runs the stages and CourtMuster raises the dead.
    The zone effects land her attacks, and QueenAttacks starts them.
    Everything lives in the World, so nothing here keeps state of its own.
"""

from __future__ import annotations
