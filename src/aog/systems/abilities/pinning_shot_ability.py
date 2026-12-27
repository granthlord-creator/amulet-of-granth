"""
Classes or Structs:
    PinningShotAbility: Nails one enemy to the floor.

Purpose:
    This module gives the Ranger time to walk away from a dangerous enemy.
    The enemy keeps its attacks, so it is no help when it already stands next to the hero.
    Shooters and casters go on shooting, because their arms are free.

Description:
    PinningShotAbility is a normal shot with a trick.
    ShotTricks roots the enemy when the arrow hits.
    A boss tears itself free after a single full turn.
"""

from __future__ import annotations

from aog.systems.abilities.base_shot_ability import BaseShotAbility
from aog.systems.ranged.trick_shot import TrickShot


class PinningShotAbility(BaseShotAbility):
    key = "pinning_shot"
    display_name = "Pinning Shot"
    summary = "Nail an enemy in place."
    cooldown = 12
    description = (
        "Pinning Shot: a normal shot that nails the enemy in place for 3 turns, or a boss for 1. "
        "It can still attack what it reaches"
    )
    glyph = "PS"
    icon_color = (200, 170, 110)
    trick = TrickShot(key)
