"""
Classes or Structs:
    None

Purpose:
    This package holds the behaviours that make monsters differ from each other.
    Shooters keep away, cowards run for help and callers wake the floor.
    A new behaviour is one more file here plus its key in monsters json.

Description:
    Each behaviour is a Strategy built on BaseBehaviour and is stateless itself.
    Its memory lives in the monster's BrainComponent, so rewind and peek stay exact.
    MonsterBrain asks the behaviours in order and falls back to ChaseAi, which is the rusher.
"""

from __future__ import annotations
