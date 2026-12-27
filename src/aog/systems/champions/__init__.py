"""
Classes or Structs:
    None

Purpose:
    This package holds the rules behind the powers and modifiers of Champions.
    Normal combat code asks these helpers instead of knowing each power by name.
    That keeps new powers from spreading through the whole project.

Description:
    ChampionRules answers small questions, and HitGuard softens blows against monsters.
    ChampionHits, ChampionTurns and ChampionEndings cover attacks, passing time and death.
    The two zone effects handle dangers that wait on the ground.
"""

from __future__ import annotations
