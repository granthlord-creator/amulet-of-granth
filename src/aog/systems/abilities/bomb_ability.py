"""
Classes or Structs:
    BombAbility: Throws a flask that hits a small group.

Purpose:
    This module gives the Alchemist a way to hurt several enemies at once.
    The bomb works without any potion, and a poured potion changes what it does.
    It helps a fighter and a caster alike, because its effects outlast the blast.

Description:
    BombAbility aims at a tile and hits every enemy on the 3x3 tiles around it, up to the walls.
    BrewRules knows which potion is loaded and what it adds to the damage and afterwards.
    A BombExplodedEvent draws the blast and plays its sound.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.bomb_exploded_event import BombExplodedEvent
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.brew_rules import BrewRules
from aog.systems.crafts.constants import BOMB_POWER, BOMB_RANGE
from aog.systems.crafts.flask_rules import FlaskRules
from aog.systems.echo.constants import LIVING_FLASK
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.blast_area import BlastArea
from aog.world.line_of_fire import LineOfFire

BLAST_RADIUS = 1
FREE_THROW = "potion_haste"


class BombAbility(BaseTargetedAbility):
    key = "bomb"
    magic = True
    loud = True
    display_name = "Bomb"
    summary = "Hit a 3x3 group from afar."
    cooldown = 10
    description = "Explodes where it lands. You can mix in a potion from your bag."
    glyph = "BO"
    icon_color = (150, 230, 90)
    max_range = BOMB_RANGE

    def __init__(
        self,
        content: ContentRegistry,
        combat: CombatSystem,
        stats: StatsSystem,
        brews: BrewRules,
        flasks: FlaskRules,
    ) -> None:
        self._content = content
        self._combat = combat
        self._stats = stats
        self._brews = brews
        self._flasks = flasks

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        brew = self._brews.loaded(player)
        damage = forecast.magic(world, player, self._damage(player, brew))
        facts = [Fact("Damage", str(damage), HARM)]
        if brew:
            facts.append(Fact(self._content.item(brew).name, self._brews.describe(player, brew)))
        return (*facts, Fact("Area", FactText.square(BLAST_RADIUS)))

    def _damage(self, player: Entity, brew: str) -> int:
        power = self._stats.ability_damage(player, BOMB_POWER + self._brews.bonus(player))
        return self._brews.strengthen(brew, power)

    def charges(self, player: Entity) -> int | None:
        return player.craft.brew_bombs or None if player.craft is not None else None

    @staticmethod
    def _blast(world: World, tile: Point) -> tuple[Point, ...]:
        return BlastArea.square(world.game_map, tile, BLAST_RADIUS)

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        start = player.position.point
        if not world.game_map.in_bounds(*tile) or not world.is_visible(*tile):
            return TargetPreview(reason="You can't see there")
        if not world.game_map.walkable[tile]:
            return TargetPreview(reason="There is a wall")
        if max(abs(tile[0] - start[0]), abs(tile[1] - start[1])) > self.max_range:
            return TargetPreview(reason="Too far to throw")
        path = LineOfFire.trace(world.game_map, start, tile, self.max_range)
        area = self._blast(world, tile)
        return TargetPreview(LineOfFire.until(path, tile), area, True, color=self.icon_color)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        brew = self._brews.loaded(player)
        damage = self._damage(player, brew)
        self._brews.spend(player)
        color = self._content.item(brew).color if brew else self.icon_color
        events.append(BombExplodedEvent(*tile, BLAST_RADIUS, color))
        world.log("You hurl a bubbling flask!")
        area = self._blast(world, tile)
        caught = [m for m in world.monsters() if m.position.point in area]
        for monster in sorted(caught, key=lambda m: m.eid):
            if monster.alive:
                self._combat.spell_hit(world, player, monster, damage, events)
                self._brews.splash(monster, brew, self._brews.poison_power(player), events)
        self._flasks.ignite(world, player, area, events)
        self._break_flask(world, player, area, brew)
        if self._brews.leaves_cloud(player, brew):
            self._flasks.cloud(world, player, tile, area, brew, self._brews, events)
        return 0 if brew == FREE_THROW else self._stats.attack_time(player)

    @staticmethod
    def _break_flask(world: World, player: Entity, area: tuple[Point, ...], brew: str) -> None:
        """A bomb breaks the hero's own living flask, and its potion joins the mixture."""
        echo = world.echo
        if echo is None or echo.kind != LIVING_FLASK or not echo.active or player.is_echo:
            return
        if echo.body.position.point in area:
            echo.brew, echo.body.alive = brew, False
