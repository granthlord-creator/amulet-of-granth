"""
Classes or Structs:
    None

Purpose:
    This package holds the window where the player picks a floor to travel to.
    Shops and portals will be listed here too once they exist.
    It keeps the drawing apart from the rules of a trip.

Description:
    KnownPlace and KnownFloor are the frozen values that the window shows.
    TravelView draws them and tells which one is under the mouse.
    Neither of them reads or changes the world.
"""

from __future__ import annotations

from aog.ui.travel.known_floor import KnownFloor, KnownPlace
from aog.ui.travel.travel_view import TravelView

__all__ = ["KnownFloor", "KnownPlace", "TravelView"]
