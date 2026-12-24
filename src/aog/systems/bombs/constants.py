"""
Classes or Structs:
    None (constants of the bombs package).

Purpose:
    This module keeps the numbers of thrown bombs in one place.
    The behaviour that throws bombs and the effect that resolves them share it.
    Balancing a bomb therefore never needs a change in the rules.

Description:
    BOMB_ZONE is the key of the ground zone and BOMB_COLOR its warning colour.
    BOMB_RADIUS 1 covers three by three tiles, and BOMB_TURNS leaves two steps to escape.
    BOMB_PCT turns the thrower's attack into the damage of the explosion.
"""
from __future__ import annotations

BOMB_ZONE = "goblin_bomb"
BOMB_COLOR = (255, 130, 40)
BOMB_RADIUS = 1
BOMB_TURNS = 3
BOMB_PCT = 300
