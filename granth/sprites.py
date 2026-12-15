"""Placeholder pixel-art sprites, generated in code at startup.

Each sprite is drawn on a 16x16 canvas and scaled 2x so it reads as chunky
pixel art. Gear is drawn as separate layers on top of the character body, so
whatever you equip shows up on your character. Swap these out for real art
later by loading PNGs with the same keys.
"""

from __future__ import annotations

import random

import pygame

from .data import BIOMES, ELEMENTS, ITEMS, POTION_LOOKS, SEAL_COLORS, split_key

TILE = 32
_S = 16  # logical canvas size

OUTLINE = (14, 10, 18)
SKIN = (222, 180, 140)


def _canvas() -> pygame.Surface:
    return pygame.Surface((_S, _S), pygame.SRCALPHA)


def _finish(surf: pygame.Surface, scale: int = 2) -> pygame.Surface:
    """Add a 1px dark outline and scale (2x = tile size)."""
    mask = pygame.mask.from_surface(surf)
    sil = mask.to_surface(setcolor=OUTLINE, unsetcolor=(0, 0, 0, 0))
    out = _canvas()
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        out.blit(sil, (dx, dy))
    out.blit(surf, (0, 0))
    return out if scale == 1 else pygame.transform.scale(out, (_S * scale, _S * scale))


def white_version(sprite: pygame.Surface) -> pygame.Surface:
    s = sprite.copy()
    s.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
    return s


# ------------------------------------------------------------------ humanoids
def _shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def _body(s, skin=SKIN, tunic=(90, 70, 50), legs=(60, 45, 35)):
    pygame.draw.rect(s, legs, (5, 12, 2, 3))
    pygame.draw.rect(s, legs, (9, 12, 2, 3))
    pygame.draw.rect(s, tunic, (5, 7, 6, 5))
    pygame.draw.rect(s, skin, (3, 8, 2, 3))   # left arm
    pygame.draw.rect(s, skin, (11, 8, 2, 3))  # right arm
    pygame.draw.rect(s, skin, (6, 2, 4, 5))   # head
    s.set_at((7, 4), OUTLINE)
    s.set_at((9, 4), OUTLINE)


def _cape_back(s, c):
    """Drawn before the body so it hangs behind."""
    pygame.draw.polygon(s, _shade(c, 0.8), [(4, 7), (12, 7), (13, 14), (3, 14)])


def _armor(s, style, c):
    if style == "cloth":
        pygame.draw.rect(s, c, (5, 7, 6, 5))
        pygame.draw.line(s, _shade(c, 0.75), (8, 7), (8, 11))
    elif style == "chain":
        pygame.draw.rect(s, c, (4, 7, 8, 5))
        for x in range(4, 12, 2):
            for y in range(7, 12, 2):
                s.set_at((x, y), _shade(c, 0.72))
    elif style == "robe":
        pygame.draw.polygon(s, c, [(5, 7), (11, 7), (12, 14), (4, 14)])
        pygame.draw.line(s, _shade(c, 1.4), (8, 7), (8, 13))
    elif style == "plate":
        pygame.draw.rect(s, c, (4, 7, 8, 5))
        pygame.draw.rect(s, _shade(c, 1.2), (5, 7, 2, 4))
        pygame.draw.rect(s, c, (3, 7, 2, 2))
        pygame.draw.rect(s, c, (11, 7, 2, 2))


def _helmet(s, style, c):
    if style == "hood":
        pygame.draw.rect(s, c, (5, 1, 6, 3))
        pygame.draw.rect(s, c, (5, 1, 1, 6))
        pygame.draw.rect(s, c, (10, 1, 1, 6))
    elif style in ("cap", "horned"):
        pygame.draw.rect(s, c, (5, 1, 6, 3))
        pygame.draw.line(s, _shade(c, 1.3), (6, 1), (9, 1))
    elif style == "greathelm":
        pygame.draw.rect(s, c, (5, 1, 6, 6))
        pygame.draw.line(s, OUTLINE, (6, 4), (9, 4))
        pygame.draw.line(s, _shade(c, 1.3), (6, 1), (9, 1))
    if style == "horned":
        for pts in (((5, 2), (3, 1), (3, 0)), ((10, 2), (12, 1), (12, 0))):
            pygame.draw.lines(s, (240, 230, 200), False, pts)
        pygame.draw.rect(s, (180, 140, 40), (5, 3, 6, 1))


def _boots(s, c):
    pygame.draw.rect(s, c, (4, 13, 3, 2))
    pygame.draw.rect(s, c, (9, 13, 3, 2))


def _gloves(s, c):
    pygame.draw.rect(s, c, (3, 10, 2, 2))
    pygame.draw.rect(s, c, (11, 10, 2, 2))


def _belt(s, c):
    pygame.draw.line(s, c, (5, 11), (10, 11))
    s.set_at((8, 11), (220, 190, 80))


def _amulet(s, c):
    s.set_at((7, 7), (200, 180, 120))
    s.set_at((9, 7), (200, 180, 120))
    s.set_at((8, 8), c)


def _weapon(s, style, c, left=False):
    """Weapons are drawn in the right hand; left=True mirrors into the off hand."""
    w = _canvas()
    if style == "sword":
        pygame.draw.line(w, c, (13, 2), (13, 9))
        pygame.draw.line(w, (110, 80, 50), (12, 9), (14, 9))
        w.set_at((13, 10), (90, 60, 40))
    elif style == "dagger":
        pygame.draw.line(w, c, (13, 6), (13, 9))
        pygame.draw.line(w, (110, 80, 50), (12, 10), (14, 10))
        w.set_at((13, 11), (90, 60, 40))
    elif style == "axe":
        pygame.draw.line(w, (120, 85, 50), (13, 3), (13, 12))
        pygame.draw.polygon(w, c, [(13, 2), (15, 1), (15, 6), (13, 5)])
    elif style == "mace":
        pygame.draw.line(w, (120, 85, 50), (13, 5), (13, 12))
        pygame.draw.rect(w, c, (12, 2, 3, 3))
        w.set_at((13, 1), _shade(c, 1.25))
    elif style == "greatsword":  # big blade held across the body
        pygame.draw.line(w, c, (14, 0), (6, 11), 2)
        pygame.draw.line(w, (110, 80, 50), (4, 9), (8, 13))
        pygame.draw.line(w, (90, 60, 40), (5, 12), (3, 14))
    elif style == "warhammer":
        pygame.draw.line(w, (120, 85, 50), (13, 1), (6, 13))
        pygame.draw.rect(w, c, (11, 0, 5, 3))
    elif style == "greataxe":
        pygame.draw.line(w, (120, 85, 50), (13, 1), (6, 13))
        pygame.draw.polygon(w, c, [(12, 0), (16, 0), (16, 6), (13, 4)])
        pygame.draw.polygon(w, _shade(c, 1.3), [(14, 1), (15, 1), (15, 4)])
    if left:
        w = pygame.transform.flip(w, True, False)
    s.blit(w, (0, 0))


def _offhand(s, style, c):
    if style == "buckler":
        pygame.draw.circle(s, c, (3, 10), 2)
        s.set_at((3, 10), (200, 200, 210))
    elif style == "kite":
        pygame.draw.polygon(s, c, [(1, 7), (5, 7), (5, 11), (3, 14), (1, 11)])
        pygame.draw.line(s, (220, 190, 60), (3, 8), (3, 12))
    elif style == "tower":
        pygame.draw.rect(s, c, (0, 6, 5, 9))
        pygame.draw.rect(s, _shade(c, 1.3), (1, 7, 3, 1))
    elif style == "tome":
        pygame.draw.rect(s, c, (1, 9, 4, 4))
        pygame.draw.line(s, (230, 220, 190), (2, 9), (2, 12))


def _wear(s, key, slot):
    it = ITEMS[key]
    if slot == "armor":
        _armor(s, it.style, it.color)
    elif slot == "helmet":
        _helmet(s, it.style, it.color)
    elif slot == "boots":
        _boots(s, it.color)
    elif slot == "gloves":
        _gloves(s, it.color)
    elif slot == "belt":
        _belt(s, it.color)
    elif slot == "amulet":
        _amulet(s, it.color)
    elif slot in ("hand1", "hand2"):
        if it.kind == "weapon":
            _weapon(s, it.style, it.color, left=(slot == "hand2"))
        else:
            _offhand(s, it.style, it.color)


def player_canvas(equipment: dict[str, str], tunic=(90, 70, 50)) -> pygame.Surface:
    """The unscaled 16x16 character with all visible gear layered on."""
    s = _canvas()
    if "cape" in equipment:
        _cape_back(s, ITEMS[equipment["cape"]].color)
    _body(s, tunic=tunic)
    for slot in ("armor", "boots", "belt", "gloves", "amulet", "helmet", "hand2", "hand1"):
        if slot in equipment:
            _wear(s, equipment[slot], slot)
    return s


def player_sprite(equipment: dict[str, str], tunic=(90, 70, 50)) -> pygame.Surface:
    return _finish(player_canvas(equipment, tunic))


def big_player(equipment: dict[str, str], tunic=(90, 70, 50), size: int = 160) -> pygame.Surface:
    return pygame.transform.scale(_finish(player_canvas(equipment, tunic), 1), (size, size))


# ---------------------------------------------------------------- item icons
def _icon_canvas(key: str) -> pygame.Surface:
    it = ITEMS[key]
    c = it.color
    s = _canvas()
    k = it.kind
    if k == "weapon" and it.two_handed:
        pygame.draw.line(s, (120, 85, 50), (1, 15), (8, 8), 2)
        if it.style == "greatsword":
            pygame.draw.line(s, c, (5, 10), (15, 0), 3)
            pygame.draw.line(s, (110, 80, 50), (2, 7), (8, 13), 2)
        elif it.style == "warhammer":
            pygame.draw.line(s, (120, 85, 50), (8, 8), (12, 4), 2)
            pygame.draw.polygon(s, c, [(9, 1), (15, 7), (12, 10), (6, 4)])
        else:
            pygame.draw.line(s, (120, 85, 50), (8, 8), (13, 3), 2)
            pygame.draw.polygon(s, c, [(9, 0), (15, 0), (15, 9), (11, 5)])
    elif k == "weapon":
        if it.style == "dagger":
            pygame.draw.line(s, c, (5, 10), (11, 4), 2)
            pygame.draw.line(s, (110, 80, 50), (3, 9), (6, 12), 2)
            pygame.draw.line(s, (90, 60, 40), (4, 11), (2, 13), 2)
        elif it.style == "axe":
            pygame.draw.line(s, (120, 85, 50), (3, 13), (11, 5), 2)
            pygame.draw.polygon(s, c, [(9, 3), (14, 2), (13, 8), (11, 6)])
        elif it.style == "mace":
            pygame.draw.line(s, (120, 85, 50), (3, 13), (10, 6), 2)
            pygame.draw.circle(s, c, (11, 5), 3)
        else:
            pygame.draw.line(s, c, (4, 11), (13, 2), 2)
            pygame.draw.line(s, (110, 80, 50), (2, 9), (6, 13), 2)
            pygame.draw.line(s, (90, 60, 40), (3, 12), (1, 14), 2)
    elif k == "offhand":
        if it.style == "tome":
            pygame.draw.rect(s, c, (3, 2, 10, 12))
            pygame.draw.rect(s, (230, 220, 190), (4, 3, 1, 10))
            pygame.draw.rect(s, (240, 200, 90), (7, 6, 4, 3))
        elif it.style == "buckler":
            pygame.draw.circle(s, c, (8, 8), 6)
            pygame.draw.circle(s, (200, 200, 210), (8, 8), 2)
        elif it.style == "tower":
            pygame.draw.rect(s, c, (3, 1, 10, 14))
            pygame.draw.rect(s, _shade(c, 1.3), (4, 2, 8, 2))
        else:
            pygame.draw.polygon(s, c, [(3, 2), (13, 2), (13, 8), (8, 14), (3, 8)])
            pygame.draw.line(s, (220, 190, 60), (8, 3), (8, 12))
    elif k == "armor":
        pygame.draw.polygon(s, c, [(2, 3), (6, 2), (10, 2), (14, 3), (14, 7), (12, 7), (12, 14), (4, 14), (4, 7), (2, 7)])
        pygame.draw.line(s, _shade(c, 0.7), (8, 3), (8, 13))
        if it.style == "plate":
            pygame.draw.rect(s, _shade(c, 1.2), (5, 4, 2, 6))
    elif k == "helmet":
        if it.style == "hood":
            pygame.draw.polygon(s, c, [(8, 2), (13, 7), (13, 14), (3, 14), (3, 7)])
            pygame.draw.rect(s, OUTLINE, (6, 8, 4, 5))
        else:
            pygame.draw.ellipse(s, c, (3, 3, 10, 10))
            pygame.draw.rect(s, c, (3, 8, 10, 5))
            pygame.draw.line(s, _shade(c, 1.3), (5, 4), (10, 4))
            if it.style == "greathelm":
                pygame.draw.line(s, OUTLINE, (5, 9), (10, 9))
            if it.style == "horned":
                pygame.draw.lines(s, (240, 230, 200), False, [(3, 7), (1, 4), (1, 1)], 2)
                pygame.draw.lines(s, (240, 230, 200), False, [(12, 7), (14, 4), (14, 1)], 2)
    elif k == "boots":
        pygame.draw.polygon(s, c, [(2, 4), (6, 4), (6, 11), (9, 12), (9, 14), (2, 14)])
        pygame.draw.polygon(s, _shade(c, 0.8), [(8, 2), (12, 2), (12, 9), (15, 10), (15, 12), (8, 12)])
    elif k == "gloves":
        pygame.draw.rect(s, c, (4, 6, 8, 8))
        for x in (4, 6, 8, 10):
            pygame.draw.rect(s, c, (x, 2, 2, 5))
        pygame.draw.rect(s, c, (12, 7, 2, 4))
        pygame.draw.line(s, _shade(c, 0.7), (4, 12), (11, 12))
    elif k == "ring":
        pygame.draw.circle(s, (220, 190, 90), (8, 10), 4, 2)
        pygame.draw.circle(s, c, (8, 5), 3)
        s.set_at((7, 4), (255, 255, 255))
    elif k == "amulet":
        pygame.draw.arc(s, (200, 180, 120), (2, 0, 12, 10), 3.4, 6.0, 1)
        if it.style == "hourglass":
            pygame.draw.polygon(s, c, [(5, 7), (11, 7), (8, 11)])
            pygame.draw.polygon(s, c, [(5, 15), (11, 15), (8, 11)])
            pygame.draw.line(s, (120, 90, 40), (4, 7), (12, 7))
            pygame.draw.line(s, (120, 90, 40), (4, 15), (12, 15))
        else:
            pygame.draw.circle(s, c, (8, 10), 3)
    elif k == "cape":
        pygame.draw.polygon(s, c, [(5, 2), (11, 2), (14, 14), (2, 14)])
        pygame.draw.line(s, _shade(c, 0.75), (8, 3), (8, 13))
        pygame.draw.rect(s, (220, 190, 80), (7, 2, 2, 2))
    elif k == "belt":
        pygame.draw.rect(s, c, (1, 6, 14, 4))
        pygame.draw.rect(s, (220, 190, 80), (6, 5, 4, 6), 1)
    return s


def item_icon(key: str, size: int = TILE) -> pygame.Surface:
    return pygame.transform.scale(_finish(_icon_canvas(key), 1), (size, size))


def _scroll_canvas(look: int) -> pygame.Surface:
    s = _canvas()
    paper = (225, 210, 170)
    pygame.draw.rect(s, paper, (3, 3, 10, 10))
    pygame.draw.rect(s, (195, 175, 130), (2, 2, 12, 2))
    pygame.draw.rect(s, (195, 175, 130), (2, 12, 12, 2))
    for y in (6, 8, 10):
        pygame.draw.line(s, (120, 100, 80), (5, y), (11 - (y % 3), y))
    seal = SEAL_COLORS[look % len(SEAL_COLORS)]
    pygame.draw.circle(s, seal, (11, 11), 2)
    return s


def _potion_canvas(look: int) -> pygame.Surface:
    s = _canvas()
    liquid = POTION_LOOKS[look][1]
    glass = (200, 220, 230)
    pygame.draw.rect(s, (140, 100, 60), (6, 1, 4, 2))
    pygame.draw.rect(s, glass, (6, 3, 4, 3))
    pygame.draw.circle(s, glass, (8, 10), 5)
    pygame.draw.circle(s, liquid, (8, 10), 4)
    pygame.draw.rect(s, glass, (5, 6, 6, 2))
    s.set_at((6, 8), (255, 255, 255))
    return s


_icon_cache: dict = {}


def icon_for(state, key: str, size: int = TILE) -> pygame.Surface:
    """Icon for an item as this run shows it: unidentified scrolls and potions
    by their looks, enchanted gear with a glow."""
    it = ITEMS[key]
    if it.consumable:
        kind, look = state.item_look(key)
        ck = (kind, look, size)
        if ck not in _icon_cache:
            canvas = _scroll_canvas(look) if kind == "scroll" else _potion_canvas(look)
            _icon_cache[ck] = pygame.transform.scale(_finish(canvas, 1), (size, size))
        return _icon_cache[ck]
    _, plus, elem = split_key(key)
    elem = elem or it.element
    ck = (it.key, plus > 0, elem, size)
    if ck not in _icon_cache:
        icon = item_icon(it.key, size)
        if elem or plus:
            glow = ELEMENTS[elem][1] if elem else (255, 240, 170)
            out = pygame.Surface((size, size), pygame.SRCALPHA)
            sil = pygame.mask.from_surface(icon).to_surface(setcolor=(*glow, 120), unsetcolor=(0, 0, 0, 0))
            d = max(1, size // 16)
            for dx, dy in ((-d, 0), (d, 0), (0, -d), (0, d)):
                out.blit(sil, (dx, dy))
            out.blit(icon, (0, 0))
            icon = out
        _icon_cache[ck] = icon
    return _icon_cache[ck]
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


def _dog(s):
    fur = (130, 95, 60)
    pygame.draw.ellipse(s, fur, (2, 8, 10, 4))
    pygame.draw.rect(s, fur, (10, 6, 4, 3))
    pygame.draw.rect(s, _shade(fur, 0.7), (13, 7, 2, 2))
    s.set_at((10, 5), fur)
    s.set_at((11, 7), (255, 220, 80))
    pygame.draw.line(s, fur, (2, 9), (0, 7))
    for x in (3, 5, 9, 11):
        pygame.draw.line(s, _shade(fur, 0.8), (x, 12), (x, 14))
    pygame.draw.line(s, (170, 30, 30), (5, 8), (10, 8))  # collar


def _deathadder(s):
    body = (70, 150, 60)
    pts = [(2, 13), (5, 11), (8, 13), (11, 11), (12, 8), (10, 5)]
    pygame.draw.lines(s, body, False, pts, 3)
    pygame.draw.ellipse(s, body, (8, 2, 6, 5))
    pygame.draw.lines(s, (200, 230, 90), False, [(3, 13), (5, 12), (8, 14)], 1)
    s.set_at((10, 3), (255, 40, 40))
    s.set_at((12, 3), (255, 40, 40))
    pygame.draw.line(s, (255, 90, 120), (11, 7), (11, 8))


def _hunter(s):
    # Big, broad-shouldered, red hooded cloak, serrated greatsword.
    cloak = (130, 30, 30)
    pygame.draw.polygon(s, _shade(cloak, 0.7), [(2, 5), (14, 5), (15, 15), (1, 15)])
    pygame.draw.rect(s, (70, 55, 45), (3, 6, 10, 7))
    pygame.draw.rect(s, (60, 45, 35), (4, 12, 3, 4))
    pygame.draw.rect(s, (60, 45, 35), (9, 12, 3, 4))
    pygame.draw.rect(s, cloak, (5, 0, 6, 6))
    pygame.draw.rect(s, OUTLINE, (6, 2, 4, 3))
    s.set_at((7, 3), (255, 200, 80))
    s.set_at((9, 3), (255, 200, 80))
    pygame.draw.line(s, (190, 195, 205), (15, 0), (8, 13), 2)
    for i in range(3):  # serrations
        s.set_at((14 - i * 2, 1 + i * 3), (240, 240, 250))
    pygame.draw.line(s, (110, 80, 50), (6, 11), (10, 15))


MONSTER_DRAW = {"dog": _dog, "deathadder": _deathadder, "hunter": _hunter,"rat": _rat, "goblin": _goblin, "skeleton": _skeleton,
                "cultist": _cultist, "wolf": _wolf, "frost_wraith": _frost_wraith}


def monster_sprite(key: str) -> pygame.Surface:
    s = _canvas()
    MONSTER_DRAW[key](s)
    return _finish(s)


# ---------------------------------------------------------------------- tiles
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


def stairs_up_tile(biome_idx: int, variant: int) -> pygame.Surface:
    s = floor_tile(biome_idx, variant).copy()
    for i in range(4):
        shade = 90 + i * 30
        pygame.draw.rect(s, (shade, shade - 10, shade - 20), (4 + i * 3, 22 - i * 6, 24 - i * 6, 5))
    pygame.draw.rect(s, (120, 200, 240), (4, 4, 24, 24), 2)
    return s


def decor_overlay(kind: int, variant: int) -> pygame.Surface | None:
    """Cosmetic floor details: 1 ash, 2 bones, 3 crack, 4 scorch mark."""
    rng = random.Random(kind * 10 + variant)
    s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    if kind == 1:
        for _ in range(6):
            x, y = rng.randrange(6, 24), rng.randrange(10, 26)
            pygame.draw.ellipse(s, (120, 115, 110, 150), (x, y, rng.randrange(4, 9), 3))
    elif kind == 2:
        c = (215, 210, 190)
        x, y = rng.randrange(6, 18), rng.randrange(8, 20)
        pygame.draw.line(s, c, (x, y), (x + 8, y + 4), 2)
        pygame.draw.circle(s, c, (x, y), 2)
        pygame.draw.circle(s, c, (x + 8, y + 4), 2)
        if variant % 2:
            pygame.draw.circle(s, c, (x + 12, y - 2), 3)
            s.set_at((x + 11, y - 2), (40, 30, 30))
    elif kind == 3:
        x, y = rng.randrange(4, 12), rng.randrange(4, 12)
        pts = [(x, y)]
        for _ in range(4):
            x, y = x + rng.randrange(2, 6), y + rng.randrange(1, 6)
            pts.append((min(x, 30), min(y, 30)))
        pygame.draw.lines(s, (25, 20, 22, 200), False, pts, 1)
    elif kind == 4:
        pygame.draw.ellipse(s, (20, 15, 15, 90), (4, 6, 24, 18))
        pygame.draw.ellipse(s, (20, 15, 15, 80), (9, 10, 14, 10))
    else:
        return None
    return s


def stairs_tile(biome_idx: int, variant: int) -> pygame.Surface:
    s = floor_tile(biome_idx, variant).copy()
    pygame.draw.rect(s, (10, 8, 12), (4, 4, 24, 24))
    for i in range(4):
        shade = 120 - i * 25
        pygame.draw.rect(s, (shade, shade - 10, shade - 20), (4 + i * 3, 4 + i * 6, 24 - i * 6, 5))
    pygame.draw.rect(s, (200, 160, 80), (4, 4, 24, 24), 2)
    return s


DEEP_WALL = (14, 12, 18)
