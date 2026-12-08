"""Placeholder pixel-art sprites, generated in code at startup.

Each sprite is drawn on a 16x16 canvas and scaled 2x so it reads as chunky
pixel art. Gear is drawn as separate layers on top of the character body, so
whatever you equip shows up on your character. Swap these out for real art
later by loading PNGs with the same keys.
"""

from __future__ import annotations

import random

import pygame

from .data import BIOMES, ITEMS

TILE = 32
_S = 16  # logical canvas size

OUTLINE = (14, 10, 18)
SKIN = (222, 180, 140)


def _canvas() -> pygame.Surface:
    return pygame.Surface((_S, _S), pygame.SRCALPHA)


def _finish(surf: pygame.Surface) -> pygame.Surface:
    """Add a 1px dark outline and scale to tile size."""
    mask = pygame.mask.from_surface(surf)
    sil = mask.to_surface(setcolor=OUTLINE, unsetcolor=(0, 0, 0, 0))
    out = _canvas()
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        out.blit(sil, (dx, dy))
    out.blit(surf, (0, 0))
    return pygame.transform.scale(out, (TILE, TILE))


def white_version(sprite: pygame.Surface) -> pygame.Surface:
    s = sprite.copy()
    s.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
    return s


# ------------------------------------------------------------------ humanoids
def _body(s, skin=SKIN, tunic=(90, 70, 50), legs=(60, 45, 35)):
    pygame.draw.rect(s, legs, (5, 12, 2, 3))
    pygame.draw.rect(s, legs, (9, 12, 2, 3))
    pygame.draw.rect(s, tunic, (5, 7, 6, 5))
    pygame.draw.rect(s, skin, (3, 8, 2, 3))   # left arm
    pygame.draw.rect(s, skin, (11, 8, 2, 3))  # right arm
    pygame.draw.rect(s, skin, (6, 2, 4, 5))   # head
    s.set_at((7, 4), OUTLINE)
    s.set_at((9, 4), OUTLINE)


def _layer_armor(s, key):
    if key == "jerkin":
        pygame.draw.rect(s, (130, 95, 60), (5, 7, 6, 5))
        pygame.draw.line(s, (100, 70, 45), (8, 7), (8, 11))
    elif key == "chainmail":
        pygame.draw.rect(s, (150, 155, 165), (4, 7, 8, 5))
        for x in range(4, 12, 2):
            for y in range(7, 12, 2):
                s.set_at((x, y), (110, 115, 125))
    elif key == "plate":
        pygame.draw.rect(s, (200, 205, 215), (4, 7, 8, 5))
        pygame.draw.rect(s, (240, 240, 250), (5, 7, 2, 4))
        pygame.draw.rect(s, (200, 205, 215), (3, 7, 2, 2))
        pygame.draw.rect(s, (200, 205, 215), (11, 7, 2, 2))


def _layer_helmet(s, key):
    if key in ("iron_cap", "horned_helm"):
        pygame.draw.rect(s, (140, 145, 155), (5, 1, 6, 3))
        pygame.draw.line(s, (190, 195, 205), (6, 1), (9, 1))
    if key == "horned_helm":
        for pts in (((5, 2), (3, 1), (3, 0)), ((10, 2), (12, 1), (12, 0))):
            pygame.draw.lines(s, (240, 230, 200), False, pts)
        pygame.draw.rect(s, (180, 140, 40), (5, 3, 6, 1))


def _layer_weapon(s, key):
    if key == "rusty_sword":
        pygame.draw.line(s, (170, 120, 90), (13, 2), (13, 9))
        pygame.draw.line(s, (110, 80, 50), (12, 9), (14, 9))
        s.set_at((13, 10), (90, 60, 40))
    elif key == "war_axe":
        pygame.draw.line(s, (120, 85, 50), (13, 3), (13, 12))
        pygame.draw.polygon(s, (190, 195, 205), [(13, 2), (15, 1), (15, 6), (13, 5)])
    elif key == "flanged_mace":
        pygame.draw.line(s, (120, 85, 50), (13, 5), (13, 12))
        pygame.draw.rect(s, (170, 170, 180), (12, 2, 3, 3))
        s.set_at((13, 1), (210, 210, 220))


def _layer_shield(s, key):
    if key == "buckler":
        pygame.draw.circle(s, (130, 90, 50), (3, 10), 2)
        s.set_at((3, 10), (200, 200, 210))
    elif key == "kite_shield":
        pygame.draw.polygon(s, (60, 80, 150), [(1, 7), (5, 7), (5, 11), (3, 14), (1, 11)])
        pygame.draw.line(s, (220, 190, 60), (3, 8), (3, 12))


def player_sprite(equipment: dict[str, str]) -> pygame.Surface:
    s = _canvas()
    _body(s)
    if "armor" in equipment:
        _layer_armor(s, equipment["armor"])
    if "helmet" in equipment:
        _layer_helmet(s, equipment["helmet"])
    if "shield" in equipment:
        _layer_shield(s, equipment["shield"])
    if "weapon" in equipment:
        _layer_weapon(s, equipment["weapon"])
    return _finish(s)


def item_icon(key: str) -> pygame.Surface:
    """A small floor icon: the item layer drawn on an empty canvas."""
    s = _canvas()
    slot = ITEMS[key].slot
    {"armor": _layer_armor, "helmet": _layer_helmet,
     "weapon": _layer_weapon, "shield": _layer_shield}[slot](s, key)
    s = _finish(s)
    rect = s.get_bounding_rect()
    icon = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    icon.blit(s, (TILE // 2 - rect.centerx, TILE // 2 - rect.centery))
    return icon


# ------------------------------------------------------------------- monsters
def _rat(s):
    pygame.draw.ellipse(s, (120, 100, 90), (3, 8, 10, 6))
    pygame.draw.circle(s, (120, 100, 90), (12, 10), 2)
    pygame.draw.line(s, (200, 140, 140), (3, 11), (0, 13))
    s.set_at((13, 9), (255, 60, 60))
    s.set_at((11, 7), (200, 140, 140))


def _goblin(s):
    _body(s, skin=(90, 160, 60), tunic=(110, 80, 40), legs=(70, 50, 30))
    s.set_at((7, 4), (255, 40, 40))
    s.set_at((9, 4), (255, 40, 40))
    s.set_at((5, 3), (90, 160, 60))
    s.set_at((10, 3), (90, 160, 60))
    pygame.draw.line(s, (200, 200, 210), (13, 6), (13, 10))


def _skeleton(s):
    bone = (225, 220, 200)
    pygame.draw.rect(s, bone, (6, 2, 4, 4))
    s.set_at((7, 3), OUTLINE)
    s.set_at((9, 3), OUTLINE)
    pygame.draw.line(s, bone, (8, 6), (8, 11))
    for y in (7, 9):
        pygame.draw.line(s, bone, (6, y), (10, y))
    pygame.draw.line(s, bone, (5, 7), (4, 11))
    pygame.draw.line(s, bone, (11, 7), (12, 11))
    pygame.draw.line(s, bone, (7, 11), (6, 15))
    pygame.draw.line(s, bone, (9, 11), (10, 15))
    pygame.draw.line(s, (150, 150, 160), (13, 4), (13, 12))


def _cultist(s):
    robe = (90, 40, 110)
    pygame.draw.polygon(s, robe, [(8, 2), (13, 15), (3, 15)])
    pygame.draw.rect(s, (40, 15, 50), (6, 4, 4, 3))
    s.set_at((7, 5), (255, 140, 40))
    s.set_at((9, 5), (255, 140, 40))
    pygame.draw.line(s, (200, 60, 40), (8, 9), (8, 13))


def _wolf(s):
    fur = (170, 180, 195)
    pygame.draw.ellipse(s, fur, (2, 7, 10, 5))
    pygame.draw.rect(s, fur, (10, 5, 4, 4))
    s.set_at((11, 4), fur)
    s.set_at((13, 4), fur)
    s.set_at((12, 6), (80, 200, 255))
    pygame.draw.line(s, fur, (2, 8), (0, 6))
    for x in (3, 5, 9, 11):
        pygame.draw.line(s, fur, (x, 12), (x, 14))


def _frost_wraith(s):
    body = (150, 220, 255, 200)
    pygame.draw.ellipse(s, body, (3, 1, 10, 10))
    pygame.draw.polygon(s, body, [(3, 7), (13, 7), (12, 15), (9, 12), (7, 15), (4, 12)])
    pygame.draw.rect(s, (20, 40, 80), (5, 4, 2, 2))
    pygame.draw.rect(s, (20, 40, 80), (9, 4, 2, 2))


MONSTER_DRAW = {"rat": _rat, "goblin": _goblin, "skeleton": _skeleton,
                "cultist": _cultist, "wolf": _wolf, "frost_wraith": _frost_wraith}


def monster_sprite(key: str) -> pygame.Surface:
    s = _canvas()
    MONSTER_DRAW[key](s)
    return _finish(s)


# ---------------------------------------------------------------------- tiles
def _shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def floor_tile(biome_idx: int, variant: int) -> pygame.Surface:
    b = BIOMES[biome_idx]
    rng = random.Random(biome_idx * 100 + variant)
    s = pygame.Surface((TILE, TILE))
    s.fill(b.floor)
    for _ in range(10):
        x, y = rng.randrange(0, TILE, 2), rng.randrange(0, TILE, 2)
        s.fill(_shade(b.floor, rng.choice((0.8, 0.88, 1.12))), (x, y, 2, 2))
    if variant == 0:
        x, y = rng.randrange(4, TILE - 8, 2), rng.randrange(4, TILE - 8, 2)
        s.fill(_shade(b.floor, 0.75), (x, y, 4, 2))
    return s


def wall_tile(biome_idx: int, variant: int) -> pygame.Surface:
    b = BIOMES[biome_idx]
    s = pygame.Surface((TILE, TILE))
    s.fill(_shade(b.wall, 0.7))
    s.fill(b.wall, (0, 0, TILE, TILE - 8))
    dark = _shade(b.wall, 0.55)
    for row, y in enumerate(range(0, TILE - 8, 8)):
        pygame.draw.line(s, dark, (0, y), (TILE, y), 2)
        off = (row + variant) % 2 * 8
        for x in range(off, TILE, 16):
            pygame.draw.line(s, dark, (x, y), (x, y + 8), 2)
    pygame.draw.line(s, _shade(b.wall, 1.25), (0, 0), (TILE, 0), 2)
    return s


def obstacle_tile(biome_idx: int, variant: int) -> pygame.Surface:
    b = BIOMES[biome_idx]
    s = floor_tile(biome_idx, variant).copy()
    o = _canvas()
    if b.obstacle == "tree":
        pygame.draw.rect(o, (90, 60, 35), (7, 10, 3, 6))
        pygame.draw.circle(o, (40, 100, 40), (8, 7), 6)
        pygame.draw.circle(o, (70, 140, 60), (6, 5), 3)
    elif b.obstacle == "pillar":
        pygame.draw.rect(o, (120, 105, 100), (4, 2, 8, 13))
        pygame.draw.rect(o, (160, 145, 140), (3, 1, 10, 2))
        pygame.draw.rect(o, (160, 145, 140), (3, 14, 10, 2))
        pygame.draw.line(o, (95, 80, 75), (7, 3), (7, 13))
    elif b.obstacle == "crystal":
        pygame.draw.polygon(o, (120, 200, 240), [(8, 0), (12, 6), (10, 15), (5, 15), (3, 6)])
        pygame.draw.polygon(o, (200, 240, 255), [(8, 1), (9, 7), (7, 13), (5, 7)])
    s.blit(_finish(o), (0, 0))
    return s


DEEP_WALL = (14, 12, 18)
