"""
Classes or Structs:
    DrivingShotAbility: Throws an enemy back with one heavy arrow.

Purpose:
    This module wins back the distance that the Ranger lives from.
    An enemy that crashes into something also loses its next turn.
    Trolls, Ogres and bosses are too heavy and only get slower.

Description:
    DrivingShotAbility is a normal shot with a trick.
    ShotTricks moves the enemy away from where the arrow was shot.
    The arrow must hurt the enemy, or it does not move it either.
"""

from __future__ import annotations

from aog.systems.abilities.base_shot_ability import BaseShotAbility
from aog.systems.ranged.trick_shot import TrickShot


class DrivingShotAbility(BaseShotAbility):
    key = "driving_shot"
    display_name = "Driving Shot"
    summary = "Throw an enemy back 3 tiles."
    cooldown = 10
    description = (
        "Driving Shot: a normal shot that throws the enemy back 3 tiles. If it hits a wall or "
        "another enemy, it loses a turn. Giants are only slowed"
    )
    glyph = "DS"
    icon_color = (210, 120, 80)
    trick = TrickShot(key)
