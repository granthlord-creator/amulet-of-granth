"""
Classes or Structs:
    SpriteAtlas: Cache of every finished sprite, icon and tile surface.

Purpose:
    This module makes sure each picture is painted only once.
    Monsters, the player's current outfit, item icons and tiles are reused every frame.
    Renderers ask the atlas instead of talking to painters directly.

Description:
    SpriteAtlas implements the Flyweight pattern with dictionaries keyed by what makes a surface
    unique.
    Enchanted gear glows, the Hunter is scaled up, and ammo counts never split the outfit cache.
    It lives on the main thread only, because pygame surfaces must not be shared with workers.
"""

from __future__ import annotations

import pygame

from aog.content.content_registry import ContentRegistry
from aog.core.item_key import ItemKey
from aog.core.types import Color
from aog.rendering.constants import SKIN, TILE
from aog.rendering.hero_pose import HeroPose
from aog.rendering.puppets.performance import Performance
from aog.rendering.puppets.puppet_book import PuppetBook
from aog.rendering.puppets.sprite_look import SpriteLook
from aog.rendering.sprites.art_sheet import ArtSheet
from aog.rendering.sprites.consumable_icon_painter import ConsumableIconPainter
from aog.rendering.sprites.decor_painter import DecorPainter
from aog.rendering.sprites.gear_icon_painter import GearIconPainter
from aog.rendering.sprites.hero_painter import HeroPainter
from aog.rendering.sprites.pixel_canvas import finish, white_version
from aog.rendering.sprites.prop_painter import PropPainter
from aog.rendering.sprites.tile_painter import TilePainter

UNSEEN_SLOTS = ("ammo",)
PLUS_GLOW: Color = (255, 240, 170)


class SpriteAtlas:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content
        self.heroes = HeroPainter(content)
        self.tiles = TilePainter(content)
        self.decor = DecorPainter()
        self.props = PropPainter()
        self.consumables = ConsumableIconPainter(content)
        self._gear = GearIconPainter(content)
        self._monsters = ArtSheet("monsters")
        self._puppets = PuppetBook(self.heroes, self._monsters)
        self._monster_cache: dict[str, tuple[pygame.Surface, pygame.Surface]] = {}
        self._player_cache: dict[tuple, tuple[pygame.Surface, pygame.Surface]] = {}
        self._figure_cache: dict[tuple, pygame.Surface] = {}
        self._icon_cache: dict[tuple, pygame.Surface] = {}

    def monster(self, key: str) -> tuple[pygame.Surface, pygame.Surface]:
        """The monster's sprite and its white hit-flash version."""
        if key not in self._monster_cache:
            sprite = pygame.transform.scale_by(self._monsters.cell(key), 2)
            self._monster_cache[key] = (sprite, white_version(sprite))
        return self._monster_cache[key]

    def player(
        self,
        equipment: dict[str, str],
        tunic: Color,
        skin: Color = SKIN,
        pose: HeroPose = HeroPose.STAND,
    ) -> tuple[pygame.Surface, pygame.Surface]:
        equipment = self._visible(equipment)
        key = (tuple(sorted(equipment.items())), tunic, skin, pose)
        if key not in self._player_cache:
            sprite = self.heroes.sprite(equipment, tunic, skin, pose)
            self._player_cache[key] = (sprite, white_version(sprite))
        return self._player_cache[key]

    def moving_monster(self, kind: str, act: Performance, clock: float) -> SpriteLook:
        """The monster as it moves; one without moving parts keeps its picture."""
        look = self._puppets.monster(kind, act, clock)
        return SpriteLook.still(self.monster(kind)) if look is None else look

    def moving_hero(
        self,
        equipment: dict[str, str],
        tunic: Color,
        skin: Color,
        act: Performance,
        clock: float,
    ) -> SpriteLook:
        return self._puppets.hero(self._visible(equipment), tunic, skin, act, clock)

    def figure(
        self, equipment: dict[str, str], tunic: Color, size: int, skin: Color = SKIN
    ) -> pygame.Surface:
        equipment = self._visible(equipment)
        key = (tuple(sorted(equipment.items())), tunic, size, skin)
        if key not in self._figure_cache:
            self._figure_cache[key] = self.heroes.figure(equipment, tunic, size, skin)
        return self._figure_cache[key]

    def consumable_icon(self, kind: str, look: int, size: int = TILE) -> pygame.Surface:
        key = (kind, look, size)
        if key not in self._icon_cache:
            painted = finish(self.consumables.paint(kind, look), 1)
            self._icon_cache[key] = pygame.transform.scale(painted, (size, size))
        return self._icon_cache[key]

    def gear_icon(self, item_key: str, size: int = TILE) -> pygame.Surface:
        parsed = ItemKey.parse(item_key)
        element = parsed.element or self._content.item(parsed.base).element
        key = (parsed.base, parsed.plus > 0, element, size)
        if key not in self._icon_cache:
            icon = pygame.transform.scale(finish(self._gear.paint(parsed.base), 1), (size, size))
            if element or parsed.plus:
                glow = self._content.elements[element].color if element else PLUS_GLOW
                icon = self._with_glow(icon, glow, size)
            self._icon_cache[key] = icon
        return self._icon_cache[key]

    @staticmethod
    def _visible(equipment: dict[str, str]) -> dict[str, str]:
        """Worn gear that shows on the body; the ammo slot's changing count is left out."""
        return {slot: key for slot, key in equipment.items() if slot not in UNSEEN_SLOTS}

    @staticmethod
    def _with_glow(icon: pygame.Surface, glow: Color, size: int) -> pygame.Surface:
        out = pygame.Surface((size, size), pygame.SRCALPHA)
        silhouette = pygame.mask.from_surface(icon).to_surface(
            setcolor=(*glow, 120), unsetcolor=(0, 0, 0, 0)
        )
        step = max(1, size // 16)
        for dx, dy in ((-step, 0), (step, 0), (0, -step), (0, step)):
            out.blit(silhouette, (dx, dy))
        out.blit(icon, (0, 0))
        return out
