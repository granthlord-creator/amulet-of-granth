"""
Classes or Structs:
    HoverInspector: Describes the monster, item or stairs under the mouse.

Purpose:
    This module lets the player learn about the world by pointing at it.
    Monsters show their health, attack, defence, speed and any special danger.
    Items show their description and how they compare with worn gear, and stairs explain themselves.

Description:
    HoverInspector converts the mouse position to a tile with the Camera.
    It outlines the hovered tile and draws a Tooltip or a short label.
    It is skipped over the hotbar and while the inventory is open.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.core.types import Point
from aog.ecs.world import World
from aog.rendering.camera import Camera
from aog.rendering.constants import TILE
from aog.systems.faith.constants import REDCAP_HEAL_PCT
from aog.systems.game_rules import GameRules
from aog.ui.facts.tome_lines import TomeLines
from aog.ui.inventory.gear_comparison import GearComparison
from aog.ui.inventory.jealousy_lines import JealousyLines
from aog.ui.item_describer import ItemDescriber
from aog.ui.monster_lines import MonsterLines
from aog.ui.portal_names import PortalNames
from aog.ui.theme.constants import BODY as WHITE
from aog.ui.theme.constants import BRASS_LIGHT
from aog.ui.theme.constants import MUTED as GREY
from aog.ui.tooltip import Tooltip
from aog.world.prop_type import PropType
from aog.world.tile_type import TileType

STAIR_LABELS = {
    TileType.STAIRS_DOWN: "Stairs down",
    TileType.STAIRS_UP: "Stairs up",
}

REDCAP_HINT = f"A redcap: step on it to heal {REDCAP_HEAL_PCT}%"
BODY_HINT = ("A bell could wake it. Walk into it to break it.", GREY)


class HoverInspector:
    def __init__(self, tooltip: Tooltip, describer: ItemDescriber) -> None:
        self._tooltip = tooltip
        self._describer = describer

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        rules: GameRules,
        explored: np.ndarray,
        camera: Camera,
        offset: tuple[int, int],
        mouse: tuple[int, int],
    ) -> None:
        tx, ty = camera.screen_to_tile(*mouse)
        if not world.game_map.in_bounds(tx, ty) or not explored[tx, ty]:
            return
        ox, oy = offset
        pygame.draw.rect(
            screen, BRASS_LIGHT, pygame.Rect(tx * TILE + ox, ty * TILE + oy, TILE, TILE), 2
        )
        anchor = (mouse[0] + 16, mouse[1] + 12)
        monster = world.blocker_at(tx, ty)
        body = world.remains_at((tx, ty)) if world.visible[tx, ty] else None
        if monster is not None and not monster.is_player and world.spotted(monster):
            self._tooltip.draw(screen, MonsterLines.of(world, rules, monster), anchor)
        elif (tx, ty) in world.floor_items:
            key = world.floor_items[(tx, ty)]
            lines = TomeLines.add(world, rules, key, self._describer.lines(world, key))
            lines += JealousyLines.of(world, rules, key)
            lines += GearComparison.floor_lines(world, rules, key)
            self._tooltip.draw(screen, lines, anchor)
        elif body is not None:
            self._tooltip.draw(screen, [(f"Body of a {body.name}", WHITE), BODY_HINT], anchor)
        else:
            lurker = monster is not None and world.lurking(monster)
            god = rules.content.gods.get(world.altars.get((tx, ty), ""))
            label = f"Altar of {god.name}, {god.title}" if god is not None else None
            label = label or PortalNames.label(world, (tx, ty))
            label = label or self._statue_label(world, (tx, ty))
            label = label or self._trade_label(world, (tx, ty))
            label = label or STAIR_LABELS.get(world.game_map.tile_at(tx, ty))
            label = label or self._prop_label(world, (tx, ty), lurker)
            if label:
                self._tooltip.draw(screen, [(label, WHITE)], anchor)

    @staticmethod
    def _statue_label(world: World, tile: Point) -> str | None:
        """The statues of the temple stand right behind their altars."""
        god = world.content.gods.get(world.altars.get((tile[0], tile[1] + 1), ""))
        return f"{god.name}, {god.title}" if god is not None and world.in_temple else None

    @staticmethod
    def _trade_label(world: World, tile: Point) -> str | None:
        """A merchant, a mushroom, or gold that lies in the open."""
        shop = world.shops.get(tile)
        if shop is not None:
            return f"{world.content.shops.kinds[shop.kind].name}: walk into the merchant to trade"
        if tile in world.redcaps():
            return REDCAP_HINT
        amount = world.gold_piles.get(tile, 0)
        return f"{amount} gold" if amount and world.game_map.walkable[tile] else None

    @staticmethod
    def _prop_label(world: World, tile: Point, ajar: bool) -> str | None:
        game_map = world.game_map
        if game_map.walkable[tile] or game_map.prop[tile] != PropType.COFFIN:
            return None
        if ajar:
            return "A coffin with a crooked lid"
        return "A closed coffin" if tile in world.coffins else "An open coffin"
