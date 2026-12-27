"""
Classes or Structs:
    None

Purpose:
    This package holds everything the playing screen needs beyond drawing the world.
    It owns the game session, the player's controls, the autopilot and the input modes.
    Splitting them keeps each piece small and testable.

Description:
    GameSession wraps the Timeline and publishes each turn's events on the EventBus.
    PlayerController turns intentions into commands, and AutoPilot repeats them for exploring and
    walking.
    Input modes follow the State pattern for the field, the inventory and blink targeting.
"""

from __future__ import annotations
