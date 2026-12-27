"""
Classes or Structs:
    TarFlaskAbility: Throws a flask of sticky tar.

Purpose:
    This module holds a group together until the next bomb is ready.
    The tar alone does no damage, but a bomb turns it into a fire.
    That gives the Alchemist something to do between two bombs.

Description:
    TarFlaskAbility covers the 3x3 tiles around the chosen one, up to the walls.
    FlaskRules lays the pool as a ground zone.
    StickyTar slows the enemies in it, and BombAbility sets it on fire.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ground_ability import BaseGroundAbility
from aog.systems.crafts.constants import FLASK_RANGE, TAR, TAR_COLOR
from aog.systems.crafts.flask_rules import FlaskRules
from aog.systems.stats_system import StatsSystem


class TarFlaskAbility(BaseGroundAbility):
    key = TAR
    magic = True
    display_name = "Tar Flask"
    summary = "Sticky tar that a bomb sets on fire."
    cooldown = 12
    description = (
        "Tar Flask: sticky tar on a 3x3 area up to 7 tiles away for 5 turns. Enemies need "
        "twice as long for each step in it, and your next bomb sets it on fire"
    )
    glyph = "TF"
    icon_color = TAR_COLOR
    max_range = FLASK_RANGE

    def __init__(self, stats: StatsSystem, flasks: FlaskRules) -> None:
        self._stats = stats
        self._flasks = flasks

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        self._flasks.spill_tar(world, player, tile, self.patch(world, player, tile), events)
        world.log("Black tar splashes over the floor.")
        return self._stats.attack_time(player)
