"""
Classes or Structs:
    KnownPlace: Frozen dataclass with one place a trip can lead to.
    KnownFloor: Frozen dataclass with one visited floor and what the player knows there.

Purpose:
    This module describes what the travel window offers.
    The window only needs names and places, not whole floors.
    The same values also tell the trip where to go.

Description:
    FloorAtlas builds these values from the world and the exploration memory.
    A place without a spot means the stairs where the trip arrives.
    Both are frozen, so the open window can keep them safely.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color, Point


@dataclass(frozen=True, slots=True)
class KnownPlace:
    floor: int
    spot: Point | None
    label: str
    reachable: bool = True
    icon: str = ""
    color: Color = (255, 255, 255)
    about: str = ""


@dataclass(frozen=True, slots=True)
class KnownFloor:
    arrival: KnownPlace
    title: str
    current: bool = False
    places: tuple[KnownPlace, ...] = ()
