"""
Classes or Structs:
    LightBridgeEffect: Burns every enemy that stands in the beam between Paladin and Echo.

Purpose:
    This module makes the Bridge of Light hurt like Holy Ground.
    The beam burns undead and cultists twice as much, as all holy light does.
    It has its own key, so it never replaces the Holy Ground a Paladin laid by hand.

Description:
    LightBridgeEffect is a zone Strategy that inherits the burn of HolyGroundEffect.
    The double strength is already part of the zone's power.
    The Echo keeps the zone alive, so no turn ever ages it like a Sanctuary.
"""

from __future__ import annotations

from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.systems.crafts.holy_ground_effect import HolyGroundEffect
from aog.systems.echo.constants import LIGHT_BRIDGE


class LightBridgeEffect(HolyGroundEffect):
    key = LIGHT_BRIDGE

    def on_turn(self, world: World, zone: GroundZone) -> None:
        """The beam ends with the Echo and never by itself."""
