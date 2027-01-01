"""
Classes or Structs:
    PilgrimGroundEffect: Burns every enemy on the Holy Ground around a Paladin's Echo.

Purpose:
    This module makes the walking Holy Ground hurt exactly like a blessed one.
    Where both lie on top of each other, enemies burn twice.
    It has its own key, so laying a new Holy Ground never removes it.

Description:
    PilgrimGroundEffect is a zone Strategy that inherits the burn of HolyGroundEffect.
    The Echo decides how long the ground lasts, so no turn ages it like a Sanctuary.
    Pilgrimage also uses it for the burst of light at the journey's end.
"""

from __future__ import annotations

from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.systems.crafts.holy_ground_effect import HolyGroundEffect
from aog.systems.echo.constants import PILGRIMAGE


class PilgrimGroundEffect(HolyGroundEffect):
    key = PILGRIMAGE

    def on_turn(self, world: World, zone: GroundZone) -> None:
        """The ground ends with the Echo and never by itself."""
