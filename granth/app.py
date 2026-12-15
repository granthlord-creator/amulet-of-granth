"""pygame-ce front end: rendering, input, and all the "oomph" (hit-stop,
screen shake, flashes, particles, damage numbers, rewind effects).

Game rules live in ``game.py``; this module only reads the state and sends
actions through the ``Timeline``.
"""

from __future__ import annotations

import math
import random
import time

import numpy as np
import pygame
import tcod

from . import sprites, timeline as tlmod
from .data import BIOMES, CLASSES, ITEMS, LAST_FLOOR, MONSTERS, STAT_NAMES, STATS
from . import auto
from .data import ELEMENTS
from .game import ABILITIES, BUFFS, derived, first_free
from .inventory_ui import InventoryScreen, draw_tooltip, item_lines
from .mapgen import FLOOR, OBSTACLE, STAIRS, STAIRS_UP, WALL
from .sprites import TILE
from .timeline import Timeline

SCREEN_W, SCREEN_H = 1280, 720
FPS = 60

MOVE_KEYS = {
    pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1), pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0),
    pygame.K_w: (0, -1), pygame.K_s: (0, 1), pygame.K_a: (-1, 0), pygame.K_d: (1, 0),
    pygame.K_q: (-1, -1), pygame.K_e: (1, -1), pygame.K_z: (-1, 1), pygame.K_c: (1, 1),
    pygame.K_KP8: (0, -1), pygame.K_KP2: (0, 1), pygame.K_KP4: (-1, 0), pygame.K_KP6: (1, 0),
    pygame.K_KP7: (-1, -1), pygame.K_KP9: (1, -1), pygame.K_KP1: (-1, 1), pygame.K_KP3: (1, 1),
    pygame.K_k: (0, -1), pygame.K_j: (0, 1), pygame.K_h: (-1, 0), pygame.K_l: (1, 0),
    pygame.K_y: (-1, -1), pygame.K_u: (1, -1), pygame.K_b: (-1, 1), pygame.K_n: (1, 1),
}
WAIT_KEYS = {pygame.K_PERIOD, pygame.K_KP5}

GOLD = (240, 200, 90)
WHITE = (240, 236, 228)
GREY = (150, 145, 140)
RED = (220, 60, 50)
GREEN = (90, 210, 110)
CYAN = (120, 210, 255)
PURPLE = (200, 120, 255)

HOTBAR = [  # (id, key label)
    ("cleave", "1"),
    ("second_wind", "2"),
    ("rewind", "R"),
    ("peek", "Tab"),
    ("bag", "I"),
]


class Visual:
    """Smoothed on-screen representation of an entity."""

    def __init__(self, x: int, y: int):
        self.px, self.py = float(x), float(y)
        self.ox, self.oy = 0.0, 0.0  # pixel offset (lunge / knockback)
        self.flash = 0.0


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "color", "size", "grav")

    def __init__(self, x, y, vx, vy, life, color, size, grav=500.0):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life = self.max_life = life
        self.color, self.size, self.grav = color, size, grav


class FloatText:
    def __init__(self, x, y, text, color, size, life=0.8):
        self.x, self.y, self.text, self.color, self.size = x, y, text, color, size
        self.life = self.max_life = life


class Game:
    def __init__(self, screen: pygame.Surface, tl: Timeline):
        self.screen = screen
        self.fonts = {s: pygame.font.Font(None, s) for s in (18, 22, 26, 34, 48, 72)}
        self.rng = random.Random()  # cosmetic only, never touches the simulation
        self.vignette = self._make_vignette()
        self.monster_sprites = {k: sprites.monster_sprite(k) for k in MONSTERS}
        # Big monsters are drawn larger than a tile
        for k, scale in (("hunter", 1.4),):
            self.monster_sprites[k] = pygame.transform.scale_by(self.monster_sprites[k], scale)
        self.monster_white = {k: sprites.white_version(s) for k, s in self.monster_sprites.items()}
        self.player_cache: dict[tuple, tuple[pygame.Surface, pygame.Surface]] = {}
        self.inventory = InventoryScreen(self)
        self.inv_open = False
        self.load_timeline(tl)

    # ------------------------------------------------------------- setup
    def load_timeline(self, tl: Timeline) -> None:
        self.tl = tl
        self.explored_by_level: dict[int, np.ndarray] = {}
        self.level_id = None
        self.visuals: dict[int, Visual] = {}
        self.particles: list[Particle] = []
        self.texts: list[FloatText] = []
        self.rings: list[list[float]] = []  # [x, y, life]
        self.decals: dict[int, tuple[float, float, tuple]] = {}
        self.shake = 0.0
        self.hitstop = 0.0
        self.hurt = 0.0
        self.rewind_fx = 0.0
        self.auto_path: list[tuple[int, int]] = []
        self.auto_timer = 0.0
        self.exploring = False
        self.explore_seen: dict[int, set] = {}  # floor -> item spots auto-explore already stopped on
        self.blink_for: int | None = None       # bag index of a Scroll of Blink waiting for a target
        self.rewind_held = False
        self.rewind_timer = 0.0
        self.peek_held = False
        self.peek_toggle = False
        self.show_help = False
        self.fog_key = None
        self.fog_surf = None
        self.banner = ""
        self.banner_time = 0.0
        self.time = 0.0
        self._check_level()

    def _check_level(self) -> bool:
        """Rebuild the map when the current level changed (stairs, or rewinding back up them)."""
        lvl = self.state.level
        if id(lvl) == self.level_id:
            return False
        self.level_id = id(lvl)
        self.map_surf = self._render_map()
        self.explored = self.explored_by_level.setdefault(
            self.state.floor, np.zeros((lvl.width, lvl.height), dtype=bool))
        self.decals.clear()
        self.particles.clear()
        self.texts.clear()
        self.auto_path.clear()
        self.exploring = False
        self.fog_key = None
        self.visuals.clear()
        self._sync_visuals(snap=True)
        p = self.state.player
        self.cam_x, self.cam_y = p.x * TILE + TILE / 2, p.y * TILE + TILE / 2
        return True

    @property
    def state(self):
        return self.tl.state

    def _render_map(self) -> pygame.Surface:
        lvl = self.state.level
        surf = pygame.Surface((lvl.width * TILE, lvl.height * TILE))
        surf.fill(sprites.DEEP_WALL)
        cache: dict[tuple, pygame.Surface] = {}
        for x in range(lvl.width):
            for y in range(lvl.height):
                t, b, v = int(lvl.tiles[x, y]), int(lvl.biome[x, y]), int(lvl.variant[x, y])
                if t == WALL:
                    near = lvl.tiles[max(0, x - 1):x + 2, max(0, y - 1):y + 2]
                    if not np.any(near != WALL):
                        continue
                    key, fn = ("w", b, v % 2), sprites.wall_tile
                elif t == OBSTACLE:
                    key, fn = ("o", b, v), sprites.obstacle_tile
                elif t == STAIRS:
                    key, fn = ("s", b, v), sprites.stairs_tile
                elif t == STAIRS_UP:
                    key, fn = ("u", b, v), sprites.stairs_up_tile
                else:
                    key, fn = ("f", b, v), sprites.floor_tile
                if key not in cache:
                    cache[key] = fn(key[1], key[2])
                surf.blit(cache[key], (x * TILE, y * TILE))
                d = int(lvl.decor[x, y])
                if d and t == FLOOR:
                    dk = ("d", d, v)
                    if dk not in cache:
                        cache[dk] = sprites.decor_overlay(d, v)
                    if cache[dk] is not None:
                        surf.blit(cache[dk], (x * TILE, y * TILE))
        return surf

    def _make_vignette(self) -> pygame.Surface:
        w, h = 64, 36
        small = pygame.Surface((w, h), pygame.SRCALPHA)
        for x in range(w):
            for y in range(h):
                d = math.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
                a = int(max(0.0, min(1.0, (d - 0.75) / 0.6)) ** 1.5 * 170)
                small.set_at((x, y), (200, 0, 0, a))
        return pygame.transform.smoothscale(small, (SCREEN_W, SCREEN_H))

    def _player_sprites(self):
        p = self.state.player
        key = (tuple(sorted(p.equipment.items())), p.cls)
        if key not in self.player_cache:
            s = sprites.player_sprite(dict(key[0]), CLASSES[p.cls].tunic)
            self.player_cache[key] = (s, sprites.white_version(s))
        return self.player_cache[key]

    # ----------------------------------------------------------- actions
    def act(self, action) -> bool:
        if not self.state.player.alive:
            return False
        events = self.tl.step(action)
        if events is None:
            return False
        if self._check_level():
            self.banner, self.banner_time = f"Floor {self.state.floor}: {self.state.floor_name}", 2.5
            self.rewind_fx = 0.0
        self._sync_visuals()
        self._process_events(events)
        return True

    def flash_message(self, text, color=GREY) -> None:
        self._float_over_player(text, color)

    def rewind(self) -> None:
        if not self.tl.can_rewind():
            if self.tl.sand <= 0:
                self._float_over_player("No sand left!", GREY)
            return
        before = {e.eid for e in self.state.entities if e.alive}
        self.tl.rewind(1)
        self.auto_path.clear()
        if self._check_level():
            self.banner, self.banner_time = f"Back to floor {self.state.floor}", 1.5
        self.rewind_fx = 0.35
        self.shake = max(self.shake, 0.15)
        for e in self.state.entities:
            if e.alive and e.eid not in before:  # brought back from the dead
                self.decals.pop(e.eid, None)
                cx, cy = self._center(e.x, e.y)
                for _ in range(14):
                    a = self.rng.uniform(0, math.tau)
                    self.particles.append(Particle(cx + math.cos(a) * 24, cy + math.sin(a) * 24,
                                                   -math.cos(a) * 90, -math.sin(a) * 90, 0.3, CYAN, 3, 0))
        self._sync_visuals()

    def _sync_visuals(self, snap: bool = False) -> None:
        alive = set()
        for e in self.state.entities:
            if not e.alive:
                continue
            alive.add(e.eid)
            if snap or e.eid not in self.visuals:
                self.visuals[e.eid] = Visual(e.x, e.y)
        for eid in list(self.visuals):
            if eid not in alive:
                del self.visuals[eid]
        self.explored |= self.state.visible

    # ------------------------------------------------------------ effects
    def _center(self, x, y) -> tuple[float, float]:
        return x * TILE + TILE / 2, y * TILE + TILE / 2

    def _burst(self, x, y, color, n, speed, dirx=0.0, diry=0.0, size=3, life=0.5):
        for _ in range(n):
            a = self.rng.uniform(0, math.tau)
            s = self.rng.uniform(0.3, 1.0) * speed
            self.particles.append(Particle(x, y, math.cos(a) * s + dirx * speed * 0.8,
                                           math.sin(a) * s + diry * speed * 0.8 - 60,
                                           self.rng.uniform(0.6, 1.0) * life, color,
                                           self.rng.choice((size - 1, size, size + 1))))

    def _float_over_player(self, text, color):
        p = self.state.player
        cx, cy = self._center(p.x, p.y)
        self.texts.append(FloatText(cx, cy - 20, text, color, 22, 1.0))

    def _process_events(self, events) -> None:
        ents = self.state.entities
        for ev in events:
            kind = ev[0]
            if kind == "hit":
                _, a, d, dmg, crit, elem = ev
                A, D = ents[a], ents[d]
                dx, dy = D.x - A.x, D.y - A.y
                n = math.hypot(dx, dy) or 1
                dx, dy = dx / n, dy / n
                if a in self.visuals:
                    self.visuals[a].ox += dx * 12
                    self.visuals[a].oy += dy * 12
                if d in self.visuals:
                    self.visuals[d].ox += dx * (10 if crit else 6)
                    self.visuals[d].oy += dy * (10 if crit else 6)
                    self.visuals[d].flash = 0.14
                cx, cy = self._center(D.x, D.y)
                blood = (200, 30, 30) if D.is_player else MONSTERS[D.kind].blood
                self._burst(cx, cy, blood, 22 if crit else 11, 260 if crit else 180, dx, dy)
                self._burst(cx, cy, (255, 240, 200), 4, 300, dx, dy, size=2, life=0.15)
                color = RED if D.is_player else (GOLD if crit else WHITE)
                self.texts.append(FloatText(cx + self.rng.uniform(-6, 6), cy - 14,
                                            f"{dmg}!" if crit else str(dmg), color, 48 if crit else 34))
                if elem:
                    self._burst(cx, cy, PURPLE, 8, 140, dx, dy, size=2, life=0.4)
                    self.texts.append(FloatText(cx + 18, cy - 30, f"+{elem}", PURPLE, 22, 0.7))
                if A.is_player:
                    self.hitstop = max(self.hitstop, 0.11 if crit else 0.06)
                    self.shake = min(1.0, self.shake + (0.55 if crit else 0.28))
                else:
                    self.shake = min(1.0, self.shake + 0.35)
                    self.hurt = 0.35
            elif kind == "miss":
                _, a, d = ev
                D = ents[d]
                cx, cy = self._center(D.x, D.y)
                self.texts.append(FloatText(cx, cy - 14, "dodge!" if D.is_player else "miss", CYAN if D.is_player else GREY, 26))
            elif kind == "death":
                D = ents[ev[1]]
                cx, cy = self._center(D.x, D.y)
                blood = (200, 30, 30) if D.is_player else MONSTERS[D.kind].blood
                self._burst(cx, cy, blood, 34, 260, size=4, life=0.8)
                self._burst(cx, cy, (255, 200, 120), 12, 140, size=2, life=0.5)
                self.rings.append([cx, cy, 0.25])
                self.decals[D.eid] = (cx, cy, blood)
                self.shake = min(1.0, self.shake + 0.35)
                self.hitstop = max(self.hitstop, 0.09)
            elif kind == "cleave":
                p = ents[ev[1]]
                cx, cy = self._center(p.x, p.y)
                self.rings.append([cx, cy, 0.3])
                for i in range(24):
                    a = i / 24 * math.tau
                    self.particles.append(Particle(cx + math.cos(a) * 20, cy + math.sin(a) * 20,
                                                   math.cos(a) * 220, math.sin(a) * 220, 0.22,
                                                   (255, 230, 170), 3, 0))
                self.shake = min(1.0, self.shake + 0.2)
            elif kind == "heal":
                p = ents[ev[1]]
                cx, cy = self._center(p.x, p.y)
                for _ in range(20):
                    self.particles.append(Particle(cx + self.rng.uniform(-14, 14), cy + self.rng.uniform(-6, 14),
                                                   0, self.rng.uniform(-90, -40), 0.7, GREEN, 3, 0))
                self.texts.append(FloatText(cx, cy - 18, f"+{ev[2]}", GREEN, 34))
            elif kind == "notice":
                m = ents[ev[1]]
                cx, cy = self._center(m.x, m.y)
                self.texts.append(FloatText(cx, cy - 24, "!", GOLD, 34, 0.6))
            elif kind in ("equip", "pickup"):
                p = ents[ev[1]]
                cx, cy = self._center(p.x, p.y)
                self._burst(cx, cy, GOLD, 16, 120, size=2, life=0.5)
                self.texts.append(FloatText(cx, cy - 22, self.state.item_name(ev[2]), GOLD, 22, 1.2))
            elif kind == "dot":
                _, eid, dmg, what = ev
                e = ents[eid]
                cx, cy = self._center(e.x, e.y)
                col = {"poison": (120, 230, 80), "thorns": (170, 220, 110)}.get(what, (230, 40, 40))
                self._burst(cx, cy, col, 8, 90, size=2, life=0.5)
                self.texts.append(FloatText(cx + self.rng.uniform(-8, 8), cy - 10, str(dmg), col, 26, 0.8))
                if e.is_player:
                    self.hurt = max(self.hurt, 0.2)
            elif kind == "status":
                _, eid, what, amount = ev
                e = ents[eid]
                cx, cy = self._center(e.x, e.y)
                labels = {"poison": ("POISONED", (120, 230, 80)), "bleed": ("BLEEDING", (230, 40, 40)),
                          "haste": ("HASTE!", CYAN), "sloth": ("SLOWED", GREY), "might": ("MIGHT!", GOLD),
                          "stoneskin": ("STONESKIN!", (190, 190, 200))}
                label, col = labels.get(what, (what.upper(), WHITE))
                self.texts.append(FloatText(cx, cy - 36, label, col, 22, 1.0))
            elif kind == "levelup":
                p = ents[ev[1]]
                cx, cy = self._center(p.x, p.y)
                self.rings.append([cx, cy, 0.3])
                self._burst(cx, cy, GOLD, 40, 220, size=3, life=0.9)
                self.banner, self.banner_time = f"LEVEL {ev[2]}!  +1 {STAT_NAMES[ev[3]]}", 2.5
            elif kind == "use":
                p = ents[ev[1]]
                cx, cy = self._center(p.x, p.y)
                it = ITEMS[ev[2]]
                col = (230, 210, 160) if it.kind == "scroll" else sprites.POTION_LOOKS[self.state.appearance[it.key]][1]
                self._burst(cx, cy, col, 18, 140, size=2, life=0.6)
                self.texts.append(FloatText(cx, cy - 40, it.name, GOLD, 22, 1.6))
            elif kind == "enchant":
                p = ents[ev[1]]
                cx, cy = self._center(p.x, p.y)
                col = ELEMENTS[ev[2]][1] if ev[2] in ELEMENTS else (255, 240, 170)
                self.rings.append([cx, cy, 0.3])
                self._burst(cx, cy, col, 36, 200, size=3, life=0.8)
            elif kind == "noise":
                p = ents[ev[1]]
                cx, cy = self._center(p.x, p.y)
                for i in range(3):
                    self.rings.append([cx, cy, 0.3 - i * 0.06])
                self.shake = min(1.0, self.shake + 0.5)
                self.texts.append(FloatText(cx, cy - 30, "SHRIEK!", RED, 34, 1.0))
            elif kind == "fog":
                p = ents[ev[1]]
                cx, cy = self._center(p.x, p.y)
                self._burst(cx, cy, (170, 170, 180), 40, 120, size=5, life=0.9)
            elif kind == "teleport":
                _, eid, ox_, oy_ = ev
                cx, cy = self._center(ox_, oy_)
                self._burst(cx, cy, PURPLE, 30, 200, size=3, life=0.6)
                p = ents[eid]
                if eid in self.visuals:
                    self.visuals[eid].px, self.visuals[eid].py = float(p.x), float(p.y)
                cx, cy = self._center(p.x, p.y)
                self._burst(cx, cy, PURPLE, 30, 200, size=3, life=0.6)
                self.rings.append([cx, cy, 0.3])
            elif kind == "identify":
                p = ents[ev[1]]
                cx, cy = self._center(p.x, p.y)
                self.texts.append(FloatText(cx, cy - 22, ITEMS[ev[2]].name, CYAN, 22, 1.8))
            elif kind == "proc":
                e = ents[ev[1]]
                cx, cy = self._center(e.x, e.y)
                self._burst(cx, cy, ELEMENTS[ev[2]][1], 14, 180, size=2, life=0.5)
            elif kind == "loot":
                cx, cy = self._center(ev[1], ev[2])
                self._burst(cx, cy, GOLD, 18, 160, size=2, life=0.6)
            elif kind == "won":
                self.banner, self.banner_time = "THE ASHEN HALLS ARE CONQUERED", 6.0
        if not self.state.player.alive:
            self.auto_path.clear()

    # ------------------------------------------------------------- input
    def screen_to_tile(self, mx, my) -> tuple[int, int]:
        wx = mx - SCREEN_W / 2 + self.cam_x
        wy = my - SCREEN_H / 2 + self.cam_y
        return int(wx // TILE), int(wy // TILE)

    def hotbar_rects(self) -> list[pygame.Rect]:
        size, gap = 60, 8
        total = len(HOTBAR) * size + (len(HOTBAR) - 1) * gap
        x0 = SCREEN_W // 2 - total // 2
        return [pygame.Rect(x0 + i * (size + gap), SCREEN_H - size - 14, size, size) for i in range(len(HOTBAR))]

    def use_slot(self, slot_id: str) -> None:
        if slot_id in ABILITIES:
            if not self.act(("ability", slot_id)) and self.state.cooldowns.get(slot_id, 0) > 0:
                self._float_over_player("Not ready", GREY)
        elif slot_id == "rewind":
            self.rewind()
        elif slot_id == "peek":
            self.peek_toggle = not self.peek_toggle
        elif slot_id == "bag":
            self.inv_open = not self.inv_open

    def pickup(self) -> None:
        p = self.state.player
        if (p.x, p.y) not in self.state.floor_items:
            self._float_over_player("Nothing here", GREY)
        elif first_free(p.inventory) < 0:
            self._float_over_player("Bag is full!", RED)
        else:
            self.act(("pickup",))

    def descend(self) -> None:
        p = self.state.player
        if self.state.level.tiles[p.x, p.y] in (STAIRS, STAIRS_UP):
            self.act(("stairs",))
        else:
            self._float_over_player("No stairs here", GREY)

    def start_blink(self, i: int) -> None:
        self.inv_open = False
        self.blink_for = i

    def _blink_click(self, mx, my) -> None:
        tx, ty = self.screen_to_tile(mx, my)
        i, self.blink_for = self.blink_for, None
        if not self.act(("use", i, tx, ty)):
            self.blink_for = i
            self._float_over_player("Can't blink there", GREY)
        else:
            self.banner_time = 0

    def cancel_blink(self) -> None:
        i, self.blink_for = self.blink_for, None
        self.banner_time = 0
        if not self.state.is_known(self.state.player.inventory[i]):
            self.act(("use", i))  # you read it, so it's used up

    def toggle_explore(self) -> None:
        if self.exploring:
            self.exploring = False
            return
        if auto.visible_monsters(self.state):
            self._float_over_player("Not with enemies in sight", GREY)
            return
        # Let it walk off the item you're standing on
        p = self.state.player
        self.explore_seen.setdefault(self.state.floor, set()).add((p.x, p.y))
        self.exploring = True
        self.auto_path.clear()
        self.auto_timer = 0.0

    def _explore_step(self) -> None:
        s = self.state
        seen = self.explore_seen.setdefault(s.floor, set())
        step = auto.explore_step(s, self.explored, seen)
        if step[0] == "stop":
            self.exploring = False
            p = s.player
            msg = {"enemy": ("Enemy spotted!", RED),
                   "done": ("Explored. Head for the stairs.", GREY),
                   "blocked": ("The way is blocked", GREY)}.get(step[1])
            if step[1] == "item":
                seen.add((p.x, p.y))
                msg = (f"Found: {s.item_name(s.floor_items[(p.x, p.y)])}", GOLD)
            if msg:
                self._float_over_player(*msg)
            return
        hp, floor = s.player.hp, s.floor
        if not self.act(step) or self.state.player.hp < hp or self.state.floor != floor:
            self.exploring = False

    def auto_attack(self) -> None:
        step = auto.attack_step(self.state)
        if step is None:
            self._float_over_player("No enemies in sight", GREY)
        else:
            self.act(step)

    def click(self, mx, my) -> None:
        if self.blink_for is not None:
            self._blink_click(mx, my)
            return
        for rect, (slot_id, _) in zip(self.hotbar_rects(), HOTBAR):
            if rect.collidepoint(mx, my):
                self.use_slot(slot_id)
                return
        if not self.state.player.alive:
            return
        tx, ty = self.screen_to_tile(mx, my)
        lvl, p = self.state.level, self.state.player
        if not lvl.in_bounds(tx, ty):
            return
        if (tx, ty) == (p.x, p.y):
            if (tx, ty) in self.state.floor_items:
                self.pickup()
            elif lvl.tiles[tx, ty] in (STAIRS, STAIRS_UP):
                self.descend()
            else:
                self.act(("wait",))
            return
        target = self.state.blocker_at(tx, ty)
        if target is not None and max(abs(tx - p.x), abs(ty - p.y)) == 1:
            self.act(("move", tx - p.x, ty - p.y))
            return
        self.auto_path = self.path_to(tx, ty)
        self.auto_timer = 0.0

    def path_to(self, tx, ty) -> list[tuple[int, int]]:
        lvl, p = self.state.level, self.state.player
        if not (self.explored[tx, ty] and lvl.walkable[tx, ty]):
            return []
        cost = (lvl.walkable & self.explored).astype(np.int8)
        for m in self.state.monsters():
            if (m.x, m.y) != (tx, ty):
                cost[m.x, m.y] = 0
        return tcod.path.AStar(cost, diagonal=1.41).get_path(p.x, p.y, tx, ty)

    def handle_event(self, ev) -> str | None:
        if ev.type == pygame.QUIT:
            return "quit"
        if self.inv_open:
            if not self.inventory.handle_event(ev):
                self.inv_open = False
            return None
        if self.blink_for is not None:
            if (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE) or \
                    (ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 3):
                self.cancel_blink()
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self._blink_click(*ev.pos)
            return None
        if ev.type == pygame.KEYDOWN:
            self.auto_path.clear()
            k = ev.key
            if self.exploring:  # any key stops auto-explore
                self.exploring = False
                if k == pygame.K_o:
                    return None
            if k == pygame.K_ESCAPE:
                if self.show_help:
                    self.show_help = False
                    return None
                return "quit"
            if k in (pygame.K_F1, pygame.K_SLASH):
                self.show_help = not self.show_help
                return None
            if k == pygame.K_s and ev.mod & pygame.KMOD_CTRL:
                tlmod.save(self.tl)
                self.banner, self.banner_time = "Game saved", 1.2
                return None
            if (not self.state.player.alive or self.state.won) and k in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return "died"
            if k in (pygame.K_i, pygame.K_c):
                self.inv_open = True
                return None
            if k in (pygame.K_RETURN, pygame.K_KP_ENTER) or (k == pygame.K_PERIOD and ev.mod & pygame.KMOD_SHIFT):
                self.descend()
                return None
            if k == pygame.K_r:
                self.rewind()
                self.rewind_held, self.rewind_timer = True, 0.35
            elif k in (pygame.K_TAB, pygame.K_f):
                self.peek_held = True
            elif k == pygame.K_1:
                self.use_slot("cleave")
            elif k == pygame.K_2:
                self.use_slot("second_wind")
            elif k == pygame.K_g:
                self.pickup()
            elif k == pygame.K_o:
                self.toggle_explore()
            elif k == pygame.K_SPACE:
                self.auto_attack()
            elif k in WAIT_KEYS:
                self.act(("wait",))
            elif k in MOVE_KEYS:
                self.act(("move", *MOVE_KEYS[k]))
        elif ev.type == pygame.KEYUP:
            if ev.key == pygame.K_r:
                self.rewind_held = False
            elif ev.key in (pygame.K_TAB, pygame.K_f):
                self.peek_held = False
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self.exploring = False
            self.click(*ev.pos)
        return None

    # ------------------------------------------------------------ update
    def update(self, dt: float) -> None:
        self.time += dt
        self.shake = max(0.0, self.shake - dt * 2.2)
        self.hurt = max(0.0, self.hurt - dt)
        self.rewind_fx = max(0.0, self.rewind_fx - dt)
        self.banner_time = max(0.0, self.banner_time - dt)

        if self.rewind_held:
            self.rewind_timer -= dt
            if self.rewind_timer <= 0:
                self.rewind()
                self.rewind_timer = 0.09

        if self.hitstop > 0:  # freeze-frame on impact
            self.hitstop -= dt
            return

        # Auto-explore: near-instant, a step every few milliseconds.
        if self.exploring:
            self.auto_timer -= dt
            steps = 0
            while self.exploring and self.auto_timer <= 0 and steps < 3:
                self._explore_step()
                self.auto_timer += 0.02
                steps += 1
            self.auto_timer = max(self.auto_timer, -0.05)

        # Click-to-move: take one step at a time, stop when danger is near.
        if self.auto_path:
            self.auto_timer -= dt
            if self.auto_timer <= 0:
                p = self.state.player
                nx, ny = self.auto_path[0]
                blocker = self.state.blocker_at(nx, ny)
                if blocker is not None and len(self.auto_path) > 1:
                    self.auto_path.clear()
                else:
                    self.auto_path.pop(0)
                    hp = p.hp
                    if not self.act(("move", nx - p.x, ny - p.y)):
                        self.auto_path.clear()
                    p = self.state.player
                    near = any(m.aware and max(abs(m.x - p.x), abs(m.y - p.y)) <= 2 for m in self.state.monsters())
                    if near or p.hp < hp:
                        self.auto_path.clear()
                self.auto_timer = 0.075

        k = min(1.0, dt * 20)
        for eid, v in self.visuals.items():
            e = self.state.entities[eid]
            v.px += (e.x - v.px) * k
            v.py += (e.y - v.py) * k
            v.ox *= max(0.0, 1 - dt * 14)
            v.oy *= max(0.0, 1 - dt * 14)
            v.flash = max(0.0, v.flash - dt)

        for pt in self.particles:
            pt.life -= dt
            pt.vy += pt.grav * dt
            pt.vx *= 1 - dt * 3
            pt.x += pt.vx * dt
            pt.y += pt.vy * dt
        self.particles = [pt for pt in self.particles if pt.life > 0]
        for t in self.texts:
            t.life -= dt
            t.y -= dt * 40
        self.texts = [t for t in self.texts if t.life > 0]
        for r in self.rings:
            r[2] -= dt
        self.rings = [r for r in self.rings if r[2] > 0]

        p = self.visuals.get(0)
        if p is not None:
            tx, ty = p.px * TILE + TILE / 2, p.py * TILE + TILE / 2
            self.cam_x += (tx - self.cam_x) * min(1.0, dt * 8)
            self.cam_y += (ty - self.cam_y) * min(1.0, dt * 8)

    # -------------------------------------------------------------- draw
    def _fog(self) -> pygame.Surface:
        key = (len(self.tl.actions), id(self.state))
        if key != self.fog_key:
            lvl = self.state.level
            fog = pygame.Surface((lvl.width, lvl.height), pygame.SRCALPHA)
            alpha = np.where(self.state.visible, 0, np.where(self.explored, 165, 255)).astype(np.uint8)
            fog.fill((6, 4, 10, 0))
            pygame.surfarray.pixels_alpha(fog)[:] = alpha
            self.fog_surf = pygame.transform.scale(fog, (lvl.width * TILE, lvl.height * TILE))
            self.fog_key = key
        return self.fog_surf

    def draw(self) -> None:
        scr = self.screen
        scr.fill((6, 4, 10))  # same as the fog, so the map edge blends in
        trauma = self.shake * self.shake
        sx = self.rng.uniform(-1, 1) * 14 * trauma
        sy = self.rng.uniform(-1, 1) * 14 * trauma
        ox = round(SCREEN_W / 2 - self.cam_x + sx)
        oy = round(SCREEN_H / 2 - self.cam_y + sy)
        state, vis = self.state, self.state.visible

        scr.blit(self.map_surf, (ox, oy))

        for eid, (x, y, color) in self.decals.items():
            pygame.draw.ellipse(scr, tuple(c // 2 for c in color), (x + ox - 11, y + oy + 2, 22, 10))

        for (x, y), key in state.floor_items.items():
            if self.explored[x, y]:
                bob = math.sin(self.time * 3 + x) * 2
                scr.blit(sprites.icon_for(state, key), (x * TILE + ox, y * TILE + oy + bob))

        # Entities, back to front
        order = sorted(self.visuals.items(), key=lambda kv: kv[1].py)
        for eid, v in order:
            e = state.entities[eid]
            if not e.is_player and not vis[e.x, e.y]:
                continue
            if e.is_player:
                spr, white = self._player_sprites()
            else:
                spr, white = self.monster_sprites[e.kind], self.monster_white[e.kind]
            bob = math.sin(self.time * 4 + eid) * 1.2
            px = v.px * TILE + ox + v.ox
            py = v.py * TILE + oy + v.oy + bob
            pygame.draw.ellipse(scr, (0, 0, 0), (px + 6, py + TILE - 7, TILE - 12, 6))
            img = white if v.flash > 0 else spr
            scr.blit(img, (px - (img.get_width() - TILE) // 2, py - (img.get_height() - TILE)))
            if not e.is_player and e.hp < e.max_hp:
                pygame.draw.rect(scr, (40, 0, 0), (px + 4, py - 4, TILE - 8, 4))
                pygame.draw.rect(scr, RED, (px + 4, py - 4, (TILE - 8) * e.hp / e.max_hp, 4))

        # Fog clouds from a Scroll of Fog
        for (x, y), turns in state.fog.items():
            for i in range(3):
                r = 14 + i * 3 + math.sin(self.time * 2 + x * 3 + y + i) * 2
                cx = x * TILE + ox + TILE // 2 + math.sin(self.time + i * 2 + y) * 5
                cy = y * TILE + oy + TILE // 2 + math.cos(self.time * 0.8 + i + x) * 5
                cloud = pygame.Surface((int(r * 2), int(r * 2)), pygame.SRCALPHA)
                pygame.draw.circle(cloud, (170, 170, 180, min(120, 30 + turns * 8)), (int(r), int(r)), int(r))
                scr.blit(cloud, (cx - r, cy - r))

        if self.blink_for is not None:
            mx, my = pygame.mouse.get_pos()
            tx, ty = self.screen_to_tile(mx, my)
            lvl = state.level
            ok = (lvl.in_bounds(tx, ty) and vis[tx, ty] and lvl.walkable[tx, ty]
                  and state.blocker_at(tx, ty) is None)
            pygame.draw.rect(scr, CYAN if ok else RED, (tx * TILE + ox, ty * TILE + oy, TILE, TILE), 3)

        if self.peek_held or self.peek_toggle:
            self._draw_peek(ox, oy)

        if self.auto_path:
            for x, y in self.auto_path:
                pygame.draw.circle(scr, GOLD, (x * TILE + ox + TILE // 2, y * TILE + oy + TILE // 2), 3)

        scr.blit(self._fog(), (ox, oy))

        for r in self.rings:
            t = 1 - r[2] / 0.3
            pygame.draw.circle(scr, (255, 235, 190), (r[0] + ox, r[1] + oy), int(10 + t * 46), max(1, int(6 * (1 - t))))
        for pt in self.particles:
            a = pt.life / pt.max_life
            c = tuple(int(ch * (0.5 + 0.5 * a)) for ch in pt.color)
            s = max(1, int(pt.size * (0.4 + 0.6 * a)))
            scr.fill(c, (pt.x + ox - s / 2, pt.y + oy - s / 2, s, s))
        for t in self.texts:
            a = t.life / t.max_life
            pop = 1.0 + max(0.0, (a - 0.8)) * 2.5  # pops in big, then settles
            font = self.fonts[t.size]
            img = font.render(t.text, True, t.color)
            if pop > 1.01:
                img = pygame.transform.smoothscale_by(img, pop)
            img.set_alpha(int(255 * min(1.0, a * 2)))
            shadow = font.render(t.text, True, (0, 0, 0))
            shadow.set_alpha(img.get_alpha())
            pos = (t.x + ox - img.get_width() / 2, t.y + oy - img.get_height() / 2)
            scr.blit(shadow, (pos[0] + 2, pos[1] + 2))
            scr.blit(img, pos)

        if not self.inv_open:
            self._draw_hover(ox, oy)

        if self.hurt > 0:
            self.vignette.set_alpha(int(255 * min(1.0, self.hurt * 2.2)))
            scr.blit(self.vignette, (0, 0))
        if self.rewind_fx > 0:
            self._draw_rewind_fx()

        self._draw_hud()
        if self.peek_held or self.peek_toggle:
            self._draw_peek_banner()
        if self.inv_open:
            self.inventory.draw(scr)
        if not state.player.alive:
            self._draw_death()
        elif state.won:
            self._draw_victory()
        if self.show_help:
            self._draw_help()

    def _text(self, text, pos, color=WHITE, size=22, center=False, shadow=True):
        font = self.fonts[size]
        img = font.render(text, True, color)
        x, y = pos
        if center:
            x -= img.get_width() // 2
        if shadow:
            self.screen.blit(font.render(text, True, (0, 0, 0)), (x + 2, y + 2))
        self.screen.blit(img, (x, y))
        return img.get_width()

    def _draw_peek(self, ox, oy) -> None:
        frames = self.tl.peek()
        scr = self.screen
        for eid, v in self.visuals.items():
            e = self.state.entities[eid]
            if e.is_player or not self.state.visible[e.x, e.y]:
                continue
            prev = (e.x * TILE + ox + TILE // 2, e.y * TILE + oy + TILE // 2)
            for i, f in enumerate(frames):
                pos = f["positions"].get(eid)
                if pos is None:
                    break
                cur = (pos[0] * TILE + ox + TILE // 2, pos[1] * TILE + oy + TILE // 2)
                if cur != prev:
                    pygame.draw.line(scr, CYAN, prev, cur, 2)
                    ghost = self.monster_white[e.kind].copy()
                    ghost.fill((120, 200, 255, 0), special_flags=pygame.BLEND_RGBA_MIN)
                    ghost.set_alpha(150 - i * 40)
                    scr.blit(ghost, (cur[0] - TILE // 2, cur[1] - TILE // 2))
                    self._text(f"+{i + 1}", (cur[0] + 8, cur[1] - 18), CYAN, 18)
                prev = cur

    def _draw_peek_banner(self) -> None:
        frames = self.tl.peek()
        p = self.state.player
        n = len(frames)
        if not frames:
            msg, col = "PEEK: no Sands left, the future is hidden", GREY
        elif not frames[-1]["player_alive"]:
            msg, col = f"PEEK: if you wait {n} turn{'s' * (n > 1)}, YOU DIE", RED
        else:
            msg, col = f"PEEK: if you wait {n} turn{'s' * (n > 1)}, HP {p.hp} -> {frames[-1]['player_hp']}", CYAN
        self._text(msg, (SCREEN_W // 2, 70), col, 26, center=True)

    def _draw_hover(self, ox, oy) -> None:
        mx, my = pygame.mouse.get_pos()
        tx, ty = self.screen_to_tile(mx, my)
        lvl = self.state.level
        if not lvl.in_bounds(tx, ty) or not self.explored[tx, ty]:
            return
        if any(r.collidepoint(mx, my) for r in self.hotbar_rects()):
            return
        rect = pygame.Rect(tx * TILE + ox, ty * TILE + oy, TILE, TILE)
        pygame.draw.rect(self.screen, (255, 255, 255), rect, 1)
        label = None
        m = self.state.blocker_at(tx, ty)
        if m is not None and not m.is_player and self.state.visible[tx, ty]:
            t = MONSTERS[m.kind]
            t = m.template
            lines = [(m.name, RED if t.desc else WHITE),
                     (f"HP {m.hp}/{m.max_hp}   ATK {m.base_attack}   DEF {m.base_defense}   Speed {t.speed}", WHITE)]
            if t.desc:
                lines.append((t.desc, GREY))
            draw_tooltip(self.screen, self.fonts, lines, (mx + 16, my + 12))
        elif (tx, ty) in self.state.floor_items:
            draw_tooltip(self.screen, self.fonts, item_lines(self.state.floor_items[(tx, ty)], self.state),
                         (mx + 16, my + 12))
        elif lvl.tiles[tx, ty] == STAIRS:
            label = "Stairs down (stand on them and press Enter)"
        elif lvl.tiles[tx, ty] == STAIRS_UP:
            label = "Stairs up (stand on them and press Enter)"
        if label:
            self._text(label, (mx + 16, my + 12), WHITE, 22)

    def _draw_rewind_fx(self) -> None:
        a = self.rewind_fx / 0.35
        tint = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        tint.fill((60, 110, 200, int(70 * a)))
        for y in range(0, SCREEN_H, 4):
            off = self.rng.randint(-6, 6)
            pygame.draw.line(tint, (180, 220, 255, int(40 * a)), (off, y), (SCREEN_W + off, y))
        self.screen.blit(tint, (0, 0))
        cx, cy = SCREEN_W // 2, 110
        for dx in (-70, -46):
            pygame.draw.polygon(self.screen, CYAN, [(cx + dx, cy), (cx + dx + 22, cy - 14), (cx + dx + 22, cy + 14)])
        self._text("REWIND", (cx - 16, cy - 16), CYAN, 34)

    def _bar(self, x, y, w, h, frac, color, back, label):
        pygame.draw.rect(self.screen, (0, 0, 0), (x - 2, y - 2, w + 4, h + 4))
        pygame.draw.rect(self.screen, back, (x, y, w, h))
        pygame.draw.rect(self.screen, color, (x, y, int(w * max(0.0, frac)), h))
        pygame.draw.rect(self.screen, tuple(min(255, c + 50) for c in color), (x, y, int(w * max(0.0, frac)), 3))
        self._text(label, (x + 8, y + 3), WHITE, 22)

    def _draw_hud(self) -> None:
        s = self.state
        p = s.player
        d = derived(p)
        self._text("THE AMULET OF GRANTH", (16, 12), GOLD, 26)
        self._text(f"Ashen Halls {s.floor}/{LAST_FLOOR}: {s.floor_name}   Turn {s.turn}   Kills {s.kills}   Seed {s.seed}",
                   (16, 36), GREY, 22)
        # Status effects under the HP bar
        sx = 16
        if p.poison_t:
            sx += self._text(f"Poisoned {p.poison}/turn ({p.poison_t})", (sx, SCREEN_H - 92), (120, 230, 80), 22) + 16
        if p.bleed_t:
            from .game import bleed_damage
            sx += self._text(f"Bleeding {bleed_damage(p)}/turn ({p.bleed_t})", (sx, SCREEN_H - 92), (230, 60, 60), 22) + 16
        for b, t in sorted(p.buffs.items()):
            col = RED if b == "sloth" else CYAN
            sx += self._text(f"{BUFFS[b][0]} ({t})", (sx, SCREEN_H - 92), col, 22) + 16
        if self.exploring:
            self._text("Exploring... (any key stops)", (SCREEN_W // 2, 110), GOLD, 26, center=True)
        if self.blink_for is not None:
            self._text("BLINK: click a spot you can see (Esc to cancel)", (SCREEN_W // 2, 110), CYAN, 26, center=True)

        self._bar(16, SCREEN_H - 66, 280, 22, p.hp / p.max_hp, (190, 40, 40), (60, 15, 15), f"HP {p.hp}/{p.max_hp}")
        # Sands of Time: one hourglass pip per Sand
        self._text("Sands of Time", (16, SCREEN_H - 34), CYAN, 22)
        for i in range(self.tl.max_sand):
            x, y = 140 + i * 24, SCREEN_H - 36
            full = i < self.tl.sand
            col = GOLD if full else (70, 60, 40)
            pygame.draw.polygon(self.screen, (0, 0, 0), [(x - 1, y - 1), (x + 17, y - 1), (x + 8, y + 10), (x + 17, y + 21), (x - 1, y + 21), (x + 8, y + 10)])
            pygame.draw.polygon(self.screen, col, [(x, y), (x + 16, y), (x + 8, y + 10)])
            pygame.draw.polygon(self.screen, col, [(x, y + 20), (x + 16, y + 20), (x + 8, y + 10)])

        # Hotbar
        mx, my = pygame.mouse.get_pos()
        for rect, (slot_id, key) in zip(self.hotbar_rects(), HOTBAR):
            hover = rect.collidepoint(mx, my)
            pygame.draw.rect(self.screen, (0, 0, 0), rect.inflate(4, 4))
            pygame.draw.rect(self.screen, (60, 52, 70) if hover else (38, 32, 46), rect)
            self._draw_slot_icon(slot_id, rect)
            cd = s.cooldowns.get(slot_id, 0)
            active = (slot_id == "peek" and (self.peek_held or self.peek_toggle))
            if slot_id in ABILITIES and cd > 0:
                frac = cd / ABILITIES[slot_id][1]
                shade = pygame.Surface((rect.w, int(rect.h * frac)), pygame.SRCALPHA)
                shade.fill((0, 0, 0, 170))
                self.screen.blit(shade, (rect.x, rect.bottom - shade.get_height()))
                self._text(str(cd), (rect.centerx, rect.centery - 12), WHITE, 34, center=True)
            if slot_id == "rewind" and not self.tl.can_rewind():
                shade = pygame.Surface(rect.size, pygame.SRCALPHA)
                shade.fill((0, 0, 0, 150))
                self.screen.blit(shade, rect.topleft)
            pygame.draw.rect(self.screen, CYAN if active else (110, 95, 120), rect, 2)
            self._text(key, (rect.x + 4, rect.y + 2), GOLD, 18)
            if hover:
                names = {"rewind": "Rewind 1 turn for 1 Sand (hold to keep rewinding)",
                         "peek": "Peek: see 1 turn ahead per Sand you hold", "bag": "Character & bag",
                         "cleave": "Cleave: hit every adjacent enemy", "second_wind": "Second Wind: heal 35%"}
                self._text(names[slot_id], (rect.centerx, rect.y - 28), WHITE, 22, center=True)

        # Character summary (full sheet behind I)
        y = 14
        from .data import MAX_LEVEL, XP_TABLE
        xp = f"{p.xp}/{XP_TABLE[p.xl + 1]} XP" if p.xl < MAX_LEVEL else "MAX"
        lines = [(f"Level {p.xl} {CLASSES[p.cls].name}", GOLD), (xp, GREY)] + [
            (f"{STAT_NAMES[k][:3].upper()} {d[k]}", WHITE) for k in STATS if k != "spd"] + [
            (f"DMG {d['phys_min']}-{d['phys_max']}" + (f" +{d['elemental']}" if d["elemental"] else ""), WHITE),
            (f"DEF {d['defense']}   CRIT {d['crit']}%   DODGE {d['dodge']}%", WHITE),
            (f"SPEED {d['spd']}   SWING {d['attack_time']}%", WHITE),
            ("I: character & bag", GREY)]
        for text, col in lines:
            w = self.fonts[22].size(text)[0]
            self._text(text, (SCREEN_W - 16 - w, y), col, 22)
            y += 22

        # Message log
        msgs = s.messages[-6:]
        for i, m in enumerate(msgs):
            age = len(msgs) - i
            col = WHITE if age == 1 else GREY
            w = self.fonts[22].size(m)[0]
            self._text(m, (SCREEN_W - 16 - w, SCREEN_H - 30 - (age - 1) * 22), col, 22)

        if self.banner_time > 0:
            self._text(self.banner, (SCREEN_W // 2, 150), GOLD, 34, center=True)
        if not s.monsters() and not s.won:
            msg = "Floor cleared! Find the stairs down." if s.level.stairs else ""
            if msg:
                self._text(msg, (SCREEN_W // 2, 190), GOLD, 26, center=True)
        self._text("F1: help", (16, 60), GREY, 18)

    def _draw_slot_icon(self, slot_id, rect) -> None:
        c = rect.center
        scr = self.screen
        if slot_id == "cleave":
            pygame.draw.arc(scr, (255, 230, 170), rect.inflate(-18, -18), 0.3, 2.9, 5)
            pygame.draw.line(scr, (200, 200, 210), (c[0] - 10, c[1] + 14), (c[0] + 12, c[1] - 10), 4)
        elif slot_id == "second_wind":
            pygame.draw.rect(scr, GREEN, (c[0] - 5, c[1] - 16, 10, 32))
            pygame.draw.rect(scr, GREEN, (c[0] - 16, c[1] - 5, 32, 10))
        elif slot_id == "rewind":
            for dx in (-18, -2):
                pygame.draw.polygon(scr, CYAN, [(c[0] + dx, c[1]), (c[0] + dx + 16, c[1] - 12), (c[0] + dx + 16, c[1] + 12)])
            self._text(str(self.tl.sand), (rect.right - 20, rect.bottom - 18), GOLD, 18)
        elif slot_id == "peek":
            pygame.draw.ellipse(scr, WHITE, (c[0] - 18, c[1] - 10, 36, 20), 3)
            pygame.draw.circle(scr, CYAN, c, 6)
        elif slot_id == "bag":
            pygame.draw.rect(scr, (140, 100, 60), (c[0] - 15, c[1] - 8, 30, 22), border_radius=4)
            pygame.draw.rect(scr, (110, 75, 45), (c[0] - 15, c[1] - 8, 30, 8))
            pygame.draw.arc(scr, (170, 130, 80), (c[0] - 9, c[1] - 18, 18, 18), 0, 3.14, 3)

    def _draw_death(self) -> None:
        shade = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        shade.fill((20, 0, 0, 160))
        self.screen.blit(shade, (0, 0))
        self._text("YOU HAVE FALLEN", (SCREEN_W // 2, SCREEN_H // 2 - 80), RED, 72, center=True)
        if self.tl.can_rewind():
            self._text(f"Hold R to rewind time ({self.tl.sand} sand left)", (SCREEN_W // 2, SCREEN_H // 2), CYAN, 34, center=True)
            self._text("or press Enter to accept your fate", (SCREEN_W // 2, SCREEN_H // 2 + 40), GREY, 26, center=True)
        else:
            self._text("The sands are spent. Death is final.", (SCREEN_W // 2, SCREEN_H // 2), GREY, 34, center=True)
            self._text("Press Enter to begin a new run", (SCREEN_W // 2, SCREEN_H // 2 + 40), WHITE, 26, center=True)

    def _draw_victory(self) -> None:
        shade = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        shade.fill((20, 14, 0, 150))
        self.screen.blit(shade, (0, 0))
        s = self.state
        self._text("VICTORY", (SCREEN_W // 2, SCREEN_H // 2 - 90), GOLD, 72, center=True)
        self._text("You conquered all 10 floors of the Ashen Halls.", (SCREEN_W // 2, SCREEN_H // 2), WHITE, 34, center=True)
        self._text(f"{s.kills} kills in {s.turn} turns", (SCREEN_W // 2, SCREEN_H // 2 + 40), GREY, 26, center=True)
        self._text("Press Enter to begin a new run", (SCREEN_W // 2, SCREEN_H // 2 + 80), WHITE, 26, center=True)

    def _draw_help(self) -> None:
        shade = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 210))
        self.screen.blit(shade, (0, 0))
        lines = [
            ("HOW TO PLAY", GOLD, 48),
            ("", WHITE, 22),
            ("Move: arrow keys, WASD (+ Q E Z C for diagonals), numpad, or click where you want to go", WHITE, 26),
            ("Attack: walk into a monster, or click it", WHITE, 26),
            ("Auto-attack nearest enemy: Space      Auto-explore: O      Wait a turn: . or numpad 5", WHITE, 26),
            ("Pick up: G (or click yourself)   Bag: I (double-click scrolls and potions to use them)", WHITE, 26),
            ("Stairs: stand on them and press Enter (or click them). Floors stay as you left them.", WHITE, 26),
            ("Speed: faster characters act more often. Daggers swing fast, two-handers slow.", WHITE, 26),
            ("Abilities: 1 Cleave (hits all neighbours)    2 Second Wind (heal)", WHITE, 26),
            ("Rewind: R, 1 Sand per turn. You have 3 Sands; they refill the first time you reach a floor.", CYAN, 26),
            ("Peek: hold Tab to see 1 turn ahead per Sand you hold.", CYAN, 26),
            ("Save: Ctrl+S.  Esc saves and quits. Dying deletes your save: death is permanent.", WHITE, 26),
            ("", WHITE, 22),
            ("Press F1 or Esc to close", GREY, 22),
        ]
        y = 140
        for text, col, size in lines:
            self._text(text, (SCREEN_W // 2, y), col, size, center=True)
            y += size + 10


# ============================================================ title screen
def title_screen(screen, clock) -> str:
    """Returns "continue", "new" or "quit"."""
    has_save = tlmod.has_save()
    options = (["Continue"] if has_save else []) + ["New Game", "Quit"]
    sel = 0
    big, mid = pygame.font.Font(None, 96), pygame.font.Font(None, 40)
    t = 0.0
    while True:
        t += clock.tick(FPS) / 1000
        rects = []
        screen.fill((12, 9, 16))
        for i in range(60):  # drifting sand
            x = (i * 97 + t * (20 + i % 7 * 6)) % SCREEN_W
            y = (i * 53 + t * (30 + i % 5 * 9)) % SCREEN_H
            screen.fill((120, 95, 50), (x, y, 2, 2))
        title = big.render("The Amulet of Granth", True, GOLD)
        screen.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 190 + math.sin(t * 1.5) * 4))
        sub = mid.render("Rewind fate. Peek at doom. Die for real.", True, GREY)
        screen.blit(sub, (SCREEN_W // 2 - sub.get_width() // 2, 280))
        for i, opt in enumerate(options):
            col = WHITE if i == sel else GREY
            img = mid.render(("> " if i == sel else "  ") + opt, True, col)
            r = screen.blit(img, (SCREEN_W // 2 - 90, 380 + i * 50))
            rects.append(r)
        pygame.display.flip()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return "quit"
            if ev.type == pygame.MOUSEMOTION:
                for i, r in enumerate(rects):
                    if r.collidepoint(ev.pos):
                        sel = i
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for i, r in enumerate(rects):
                    if r.collidepoint(ev.pos):
                        return options[i].split()[0].lower()
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_UP, pygame.K_w):
                    sel = (sel - 1) % len(options)
                elif ev.key in (pygame.K_DOWN, pygame.K_s):
                    sel = (sel + 1) % len(options)
                elif ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                    return options[sel].split()[0].lower()
                elif ev.key == pygame.K_ESCAPE:
                    return "quit"


def class_select(screen, clock) -> str | None:
    """Pick Warrior or Rogue. Returns the class key, or None to go back."""
    keys = list(CLASSES)
    sel = 0
    big, mid, small = pygame.font.Font(None, 64), pygame.font.Font(None, 40), pygame.font.Font(None, 24)
    figs = {k: sprites.big_player(c.gear, c.tunic, 192) for k, c in CLASSES.items()}
    from .game import Entity
    while True:
        clock.tick(FPS)
        screen.fill((12, 9, 16))
        t = big.render("Choose your class", True, GOLD)
        screen.blit(t, (SCREEN_W // 2 - t.get_width() // 2, 50))
        cards = []
        for i, k in enumerate(keys):
            c = CLASSES[k]
            r = pygame.Rect(SCREEN_W // 2 - 530 + i * 540, 130, 520, 500)
            cards.append(r)
            pygame.draw.rect(screen, (0, 0, 0), r.inflate(6, 6))
            pygame.draw.rect(screen, (44, 36, 54) if i == sel else (28, 22, 34), r)
            pygame.draw.rect(screen, GOLD if i == sel else (90, 78, 100), r, 3)
            name = mid.render(c.name, True, GOLD if i == sel else WHITE)
            screen.blit(name, (r.centerx - name.get_width() // 2, r.y + 18))
            screen.blit(figs[k], (r.centerx - 96, r.y + 60))
            blurb = small.render(c.blurb, True, GREY)
            screen.blit(blurb, (r.centerx - blurb.get_width() // 2, r.y + 262))
            e = Entity(0, "player", "", 0, 0, 1, 0, 0, 0, cls=k, stats=dict(c.stats), equipment=dict(c.gear))
            d = derived(e)
            rows = [f"{STAT_NAMES[s]} {c.stats[s]}" for s in STATS] + [
                f"Health {d['max_hp']}", f"Damage {d['phys_min']}-{d['phys_max']}" + (f" +{d['elemental']} elemental" if d['elemental'] else ""),
                f"Crit {d['crit']}%   Dodge {d['dodge']}%",
                "Starting gear:"] + ["   " + ITEMS[g].name for g in c.gear.values()]
            for j, row in enumerate(rows):
                col, x, y = j // 7, r.x + 40 + (j // 7) * 240, r.y + 300 + (j % 7) * 26
                img = small.render(row, True, GREY if row == "Starting gear:" else WHITE)
                screen.blit(img, (x, y))
        hint = small.render("Left/Right to choose, Enter to start, Esc to go back", True, GREY)
        screen.blit(hint, (SCREEN_W // 2 - hint.get_width() // 2, SCREEN_H - 50))
        pygame.display.flip()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return None
            if ev.type == pygame.MOUSEMOTION:
                for i, r in enumerate(cards):
                    if r.collidepoint(ev.pos):
                        sel = i
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for i, r in enumerate(cards):
                    if r.collidepoint(ev.pos):
                        return keys[i]
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_LEFT, pygame.K_a):
                    sel = (sel - 1) % len(keys)
                elif ev.key in (pygame.K_RIGHT, pygame.K_d):
                    sel = (sel + 1) % len(keys)
                elif ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                    return keys[sel]
                elif ev.key == pygame.K_ESCAPE:
                    return None


def run(seed: int | None = None, max_frames: int | None = None, screenshot: str | None = None,
        script: list | None = None, cls: str | None = None) -> None:
    """Start the game. ``max_frames``/``screenshot``/``script`` are for automated testing."""
    pygame.init()
    pygame.display.set_caption("The Amulet of Granth")
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.SCALED | pygame.RESIZABLE)
    pygame.key.set_repeat(200, 90)
    clock = pygame.time.Clock()

    testing = max_frames is not None
    while True:
        if seed is not None or testing:
            choice = "new"
        else:
            choice = title_screen(screen, clock)
        if choice == "quit":
            break
        tl = tlmod.load() if choice == "continue" else None
        if tl is None:
            chosen = cls or (None if testing else class_select(screen, clock))
            if chosen is None and not testing:
                seed = None
                continue
            tl = Timeline(seed if seed is not None else int(time.time() * 1000) % 1_000_000, chosen or "warrior")
        game = Game(screen, tl)
        if not testing:
            tlmod.save(tl)

        result = None
        frames = 0
        while result is None:
            dt = min(clock.tick(FPS) / 1000, 0.05)
            if script:
                step = script.pop(0)
                if step[0] == "action":
                    game.act(step[1])
                elif step[0] == "rewind":
                    game.rewind()
                elif step[0] == "peek":
                    game.peek_toggle = step[1]
                elif step[0] == "click":
                    game.click(*step[1])
                elif step[0] == "inv":
                    game.inv_open = step[1]
                elif step[0] == "call":
                    step[1](game)
            for ev in pygame.event.get():
                result = game.handle_event(ev) or result
            game.update(dt)
            game.draw()
            pygame.display.flip()
            frames += 1
            if testing and frames >= max_frames:
                if screenshot:
                    pygame.image.save(screen, screenshot)
                pygame.quit()
                return

        if result == "quit":
            if game.state.player.alive:
                tlmod.save(game.tl)
            else:
                tlmod.delete_save()
            break
        if result == "died":
            tlmod.delete_save()
            seed = None
    pygame.quit()
