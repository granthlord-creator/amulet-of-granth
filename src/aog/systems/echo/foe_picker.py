"""
Classes or Structs:
    FoePicker: Decides whether a monster goes for the player or for their Echo.

Purpose:
    This module makes the Echo a decoy that monsters may fall for.
    A monster goes for whoever is nearer among those it can see, or follows a Rogue's Echo.
    When both are equally near it picks at random, so an Echo never draws every blow.

Description:
    FoePicker compares the player's sight and the Echo's sight with the monster's tile.
    Ties are rolled on the world's seeded random stream, which keeps peek and replay exact.
    Without an active Echo it returns the player at once and rolls nothing.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.echo.lured_foes import LuredFoes


class FoePicker:
    @staticmethod
    def pick(world: World, monster: Entity) -> Entity:
        hero, echo = world.hero, world.echo
        if echo is None or not echo.active or echo.untouchable:
            return hero
        if LuredFoes.follows(world, echo, monster):
            return echo.body
        position = monster.position
        if not echo.sees(position.x, position.y):
            return hero
        if not world.is_visible(position.x, position.y):
            return echo.body
        to_hero = position.distance_to(hero.position)
        to_echo = position.distance_to(echo.body.position)
        if to_hero != to_echo:
            return hero if to_hero < to_echo else echo.body
        return echo.body if world.rng.random() < 0.5 else hero
