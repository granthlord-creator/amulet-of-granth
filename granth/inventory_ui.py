"""Inventory and character sheet screen.

Left: a big version of your character surrounded by the 11 gear slots, with
your stats underneath. Right: the bag. Drag and drop or double-click to
equip, unequip and rearrange; drag an item off the panel to drop it.
"""

from __future__ import annotations

import pygame

from . import sprites
from .data import CLASSES, ELEMENTS, INVENTORY_SIZE, ITEMS, SLOT_NAMES, SLOTS, STAT_NAMES, STATS, XP_TABLE, \
    MAX_LEVEL, split_key
from .game import derived

GOLD = (240, 200, 90)
WHITE = (240, 236, 228)
GREY = (150, 145, 140)
GREEN = (110, 220, 120)
RED = (230, 80, 70)
CYAN = (120, 210, 255)
PURPLE = (200, 120, 255)

PANEL = pygame.Rect(120, 40, 1040, 640)
SLOT = 56
CELL = 56
BAG_COLS, BAG_ROWS = 6, 5
BAG_ORIGIN = (700, 130)
FIG_SIZE = 168
FIG_CENTER = (390, 232)

SLOT_POS = {
    "helmet": (362, 66),
    "cape": (226, 140), "hand1": (226, 204), "gloves": (226, 268), "ring1": (226, 332),
    "amulet": (498, 140), "hand2": (498, 204), "belt": (498, 268), "ring2": (498, 332),
    "armor": (326, 332), "boots": (398, 332),
}
DOUBLE_CLICK_MS = 350


def item_lines(key: str, state) -> list[tuple[str, tuple]]:
    it = ITEMS[key]
    if it.consumable:
        verb = "read" if it.kind == "scroll" else "drink"
        lines = [(state.item_name(key), WHITE)]
        if state.is_known(key):
            lines.append((it.desc, GREY))
        else:
            lines += [(f"Unknown {it.kind}. {verb.title()} it to find out what it does,", GREY),
                      ("or use a Scroll of Identify on it.", GREY)]
        lines.append((f"Double-click to {verb} (takes a turn).", CYAN))
        return lines
    _, plus, elem = split_key(key)
    elem = elem or it.element
    kind = {"weapon": "Weapon (either hand)", "offhand": "Off-hand (either hand)",
            "ring": "Ring"}.get(it.kind, it.kind.title())
    lines = [(state.item_name(key), GOLD if it.unique else (CYAN if plus or elem else WHITE)), (kind, GREY)]
    if it.attack:
        lines.append((f"Weapon damage {it.attack + plus}" + (f" (+{plus} enchanted)" if plus else ""), WHITE))
        speed = "fast" if it.attack_time < 100 else "slow" if it.attack_time > 100 else "normal"
        lines.append((f"Swing time {it.attack_time}% ({speed})", WHITE))
    if it.two_handed:
        lines.append(("Two-handed: uses both hands", GOLD))
    if it.elemental:
        lines.append((f"+{it.elemental} elemental damage", PURPLE))
    if elem:
        lines.append((f"{ELEMENTS[elem][0]}: {ELEMENTS[elem][2]}", ELEMENTS[elem][1]))
    if it.kind != "weapon" and plus:
        lines.append((f"+{it.defense + plus} Defense (+{plus} enchanted)", WHITE))
    elif it.defense:
        lines.append((f"+{it.defense} Defense", WHITE))
    if it.max_hp:
        lines.append((f"+{it.max_hp} Max HP", WHITE))
    for s in STATS:
        v = it.stats.get(s)
        if v:
            lines.append((f"{'+' if v > 0 else ''}{v} {STAT_NAMES[s]}", GREEN if v > 0 else RED))
    if it.sand:
        lines.append((f"+{it.sand} Sands of Time", CYAN))
    if it.lifesteal:
        lines.append((f"Lifesteal: heal {it.lifesteal}% of damage you deal", RED))
    if it.thorns:
        lines.append((f"Thorns: {it.thorns} damage to anything that hits you", GREEN))
    if it.regen:
        lines.append((f"Regeneration: heal {'much ' if it.regen > 1 else ''}faster", GREEN))
    if it.unique:
        lines.append(("Unique", GOLD))
    return lines


def draw_tooltip(screen, fonts, lines, pos) -> None:
    font = fonts[22]
    w = max(font.size(t)[0] for t, _ in lines) + 20
    h = len(lines) * 22 + 14
    x, y = pos
    x = min(x, screen.get_width() - w - 6)
    y = min(y, screen.get_height() - h - 6)
    pygame.draw.rect(screen, (0, 0, 0), (x - 2, y - 2, w + 4, h + 4))
    pygame.draw.rect(screen, (28, 22, 34), (x, y, w, h))
    pygame.draw.rect(screen, (110, 95, 120), (x, y, w, h), 1)
    for i, (t, c) in enumerate(lines):
        screen.blit(font.render(t, True, c), (x + 10, y + 7 + i * 22))


class InventoryScreen:
    def __init__(self, game):
        self.game = game
        self.pick_for: int | None = None    # bag index of a Scroll of Identify waiting for a target
        self.drag: tuple | None = None      # ("inv", idx) | ("slot", name)
        self.press: tuple | None = None     # where the mouse went down
        self.press_pos = (0, 0)
        self.dragging = False
        self.last_click: tuple = (None, 0)  # (source, ticks)
        self.fig_cache: dict = {}

    # ------------------------------------------------------------ helpers
    @property
    def player(self):
        return self.game.state.player

    def bag_rect(self, i: int) -> pygame.Rect:
        c, r = i % BAG_COLS, i // BAG_COLS
        return pygame.Rect(BAG_ORIGIN[0] + c * (CELL + 4), BAG_ORIGIN[1] + r * (CELL + 4), CELL, CELL)

    def slot_rect(self, slot: str) -> pygame.Rect:
        return pygame.Rect(*SLOT_POS[slot], SLOT, SLOT)

    def hit(self, pos) -> tuple | None:
        for s in SLOTS:
            if self.slot_rect(s).collidepoint(pos):
                return ("slot", s)
        for i in range(INVENTORY_SIZE):
            if self.bag_rect(i).collidepoint(pos):
                return ("inv", i)
        return None

    def item_at(self, src) -> str | None:
        if src is None:
            return None
        if src[0] == "inv":
            return self.player.inventory[src[1]]
        return self.player.equipment.get(src[1])

    def act(self, action) -> None:
        if not self.game.act(action):
            self.game.flash_message("Can't do that", GREY)

    # ------------------------------------------------------------- input
    def handle_event(self, ev) -> bool:
        """Returns False when the screen should close."""
        if self.pick_for is not None:
            return self._handle_pick(ev)
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_i, pygame.K_ESCAPE, pygame.K_c):
            return False
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 3:  # right-click: use / equip too
            src = self.hit(ev.pos)
            if src and self.item_at(src):
                self.double_click(src)
            return True
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if not PANEL.collidepoint(ev.pos):
                return False
            src = self.hit(ev.pos)
            if src and self.item_at(src):
                now = pygame.time.get_ticks()
                if self.last_click[0] == src and now - self.last_click[1] < DOUBLE_CLICK_MS:
                    self.double_click(src)
                    self.last_click = (None, 0)
                    self.press = None
                    return True
                self.press, self.press_pos, self.dragging = src, ev.pos, False
        elif ev.type == pygame.MOUSEMOTION and self.press:
            if abs(ev.pos[0] - self.press_pos[0]) + abs(ev.pos[1] - self.press_pos[1]) > 5:
                self.dragging = True
        elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1 and self.press:
            src, self.press = self.press, None
            if self.dragging:
                self.dragging = False
                self.last_click = (None, 0)
                self.drop(src, ev.pos)
            else:  # a plain click: remember it for double-click detection
                self.last_click = (src, pygame.time.get_ticks())
        return True

    def _handle_pick(self, ev) -> bool:
        """Identify: click an unknown item to learn what it is."""
        i = self.pick_for
        cancel = ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE
        if ev.type == pygame.MOUSEBUTTONDOWN:
            src = self.hit(ev.pos)
            key = self.item_at(src)
            if src and src[0] == "inv" and key and src[1] != i and not self.game.state.is_known(key):
                self.pick_for = None
                self.act(("use", i, src[1]))
                return True
            cancel = ev.button == 3
        if cancel:
            self.pick_for = None
            if not self.game.state.is_known(self.player.inventory[i]):
                self.act(("use", i))  # read it but picked nothing: wasted
        return True

    def use(self, i: int) -> None:
        """Read or drink bag item i. Identify and Blink ask for a target first."""
        state = self.game.state
        key = self.player.inventory[i]
        if key == "scroll_identify":
            unknown = [j for j, k in enumerate(self.player.inventory) if k and j != i and not state.is_known(k)]
            if not unknown:
                if state.is_known(key):
                    self.game.flash_message("Nothing to identify", GREY)
                else:
                    self.act(("use", i))
                return
            self.pick_for = i
        elif key == "scroll_blink":
            self.game.start_blink(i)
        else:
            self.act(("use", i))

    def double_click(self, src) -> None:
        p = self.player
        if src[0] == "slot":
            self.act(("unequip", src[1], -1))
            return
        key = p.inventory[src[1]]
        if ITEMS[key].consumable:
            self.use(src[1])
            return
        slots = ITEMS[key].slots
        slot = next((s for s in slots if s not in p.equipment), slots[0])
        self.act(("equip", src[1], slot))

    def drop(self, src, pos) -> None:
        key = self.item_at(src)
        if key is None:
            return
        dst = self.hit(pos)
        p = self.player
        if dst is None:
            if not PANEL.collidepoint(pos):  # dragged off the panel: drop on the floor
                self.act(("drop_inv", src[1]) if src[0] == "inv" else ("drop_slot", src[1]))
            return
        if dst == src:
            return
        if src[0] == "inv" and dst[0] == "inv":
            self.act(("inv_move", src[1], dst[1]))
        elif src[0] == "inv" and dst[0] == "slot":
            if dst[1] in ITEMS[key].slots:
                self.act(("equip", src[1], dst[1]))
            elif ITEMS[key].consumable:
                self.game.flash_message("Double-click to use it", GREY)
            else:
                self.game.flash_message(f"That doesn't go in the {SLOT_NAMES[dst[1]]} slot", GREY)
        elif src[0] == "slot" and dst[0] == "inv":
            other = p.inventory[dst[1]]
            if other is None:
                self.act(("unequip", src[1], dst[1]))
            elif src[1] in ITEMS[other].slots:
                self.act(("equip", dst[1], src[1]))  # swap them
            else:
                self.act(("unequip", src[1], -1))
        else:
            if dst[1] in ITEMS[key].slots:
                self.act(("slot_swap", src[1], dst[1]))
            else:
                self.game.flash_message(f"That doesn't go in the {SLOT_NAMES[dst[1]]} slot", GREY)

    # -------------------------------------------------------------- draw
    def _figure(self):
        p = self.player
        key = (tuple(sorted(p.equipment.items())), p.cls)
        if key not in self.fig_cache:
            self.fig_cache = {key: sprites.big_player(p.equipment, CLASSES[p.cls].tunic, FIG_SIZE)}
        return self.fig_cache[key]

    def draw(self, screen) -> None:
        g, fonts = self.game, self.game.fonts
        p = self.player
        shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 150))
        screen.blit(shade, (0, 0))
        pygame.draw.rect(screen, (0, 0, 0), PANEL.inflate(6, 6))
        pygame.draw.rect(screen, (24, 19, 30), PANEL)
        pygame.draw.rect(screen, (110, 95, 120), PANEL, 2)
        pygame.draw.line(screen, (60, 50, 70), (650, PANEL.y + 20), (650, PANEL.bottom - 20), 2)

        g._text(f"Level {p.xl} {CLASSES[p.cls].name}", (FIG_CENTER[0], PANEL.y + 8), GOLD, 26, center=True)

        g._text("Bag", (BAG_ORIGIN[0], PANEL.y + 50), GOLD, 26)
        n = sum(1 for k in p.inventory if k)
        g._text(f"{n}/{INVENTORY_SIZE}", (BAG_ORIGIN[0] + 6 * (CELL + 4) - 50, PANEL.y + 54), GREY, 22)

        # Figure on a pedestal
        pygame.draw.ellipse(screen, (12, 10, 16), (FIG_CENTER[0] - 70, FIG_CENTER[1] + 60, 140, 26))
        fig = self._figure()
        screen.blit(fig, (FIG_CENTER[0] - FIG_SIZE // 2, FIG_CENTER[1] - FIG_SIZE // 2))

        mouse = pygame.mouse.get_pos()
        drag_key = self.item_at(self.press) if self.dragging else None

        for s in SLOTS:
            r = self.slot_rect(s)
            key = p.equipment.get(s)
            valid = drag_key is not None and s in ITEMS[drag_key].slots
            self._cell(screen, r, key, hidden=self.dragging and self.press == ("slot", s),
                       border=GREEN if valid else None, hover=r.collidepoint(mouse))
            if not key:
                lbl = fonts[18].render(SLOT_NAMES[s], True, (95, 85, 105))
                screen.blit(lbl, (r.centerx - lbl.get_width() // 2, r.centery - 7))

        for i in range(INVENTORY_SIZE):
            r = self.bag_rect(i)
            self._cell(screen, r, p.inventory[i], hidden=self.dragging and self.press == ("inv", i),
                       hover=r.collidepoint(mouse))

        self._draw_stats(screen)

        if self.pick_for is not None:
            for j, k in enumerate(p.inventory):
                if k and j != self.pick_for and not g.state.is_known(k):
                    pygame.draw.rect(screen, CYAN, self.bag_rect(j).inflate(4, 4), 3)
            g._text("Scroll of Identify: click an unknown item (Esc to cancel)",
                    (BAG_ORIGIN[0], PANEL.y + 14), CYAN, 22)

        help_y = BAG_ORIGIN[1] + BAG_ROWS * (CELL + 4) + 14
        for i, t in enumerate(["Drag items to equip, unequip or rearrange.",
                               "Double-click (or right-click) to equip, take off or use.",
                               "Drag an item off this window to drop it.",
                               "Equipping takes a turn. Sorting your bag is free.",
                               "Press I or Esc to close."]):
            g._text(t, (BAG_ORIGIN[0], help_y + i * 22), GREY, 22, shadow=False)

        if self.dragging and drag_key:
            icon = sprites.icon_for(self.game.state, drag_key, 48)
            screen.blit(icon, (mouse[0] - 24, mouse[1] - 24))
        else:
            hov = self.hit(mouse)
            key = self.item_at(hov)
            if key:
                lines = item_lines(key, g.state)
                if hov[0] == "inv" and not ITEMS[key].consumable:
                    worn = [p.equipment[s] for s in ITEMS[key].slots if s in p.equipment]
                    if worn:
                        lines.append(("Wearing: " + ", ".join(g.state.item_name(w) for w in worn), GREY))
                draw_tooltip(screen, fonts, lines, (mouse[0] + 18, mouse[1] + 18))

    def _cell(self, screen, r, key, hidden=False, border=None, hover=False) -> None:
        pygame.draw.rect(screen, (0, 0, 0), r.inflate(4, 4))
        pygame.draw.rect(screen, (52, 44, 60) if hover else (38, 32, 46), r)
        if key and ITEMS[key].unique:
            pygame.draw.rect(screen, (70, 56, 30), r)
        pygame.draw.rect(screen, border or ((200, 160, 80) if key and ITEMS[key].unique else (80, 68, 90)), r, 2)
        if key and not hidden:
            screen.blit(sprites.icon_for(self.game.state, key, 48), (r.x + 4, r.y + 4))

    def _draw_stats(self, screen) -> None:
        g, p = self.game, self.player
        d = derived(p)
        x0, y0 = PANEL.x + 40, 404
        g._text("Attributes", (x0, y0), GOLD, 26)
        for i, s in enumerate(STATS):
            base = p.stats.get(s, 0)
            bonus = d[s] - base
            y = y0 + 32 + i * 26
            g._text(STAT_NAMES[s], (x0, y), WHITE, 22, shadow=False)
            g._text(str(d[s]), (x0 + 130, y), WHITE, 22, shadow=False)
            if bonus:
                g._text(f"({'+' if bonus > 0 else ''}{bonus})", (x0 + 160, y), GREEN if bonus > 0 else RED, 22,
                        shadow=False)

        x1 = PANEL.x + 270
        g._text("Combat", (x1, y0), GOLD, 26)
        rows = [
            ("Health", f"{p.hp}/{d['max_hp']}", WHITE),
            ("Damage", f"{d['phys_min']}-{d['phys_max']}", WHITE),
            ("Elemental", f"+{d['elemental']}", PURPLE),
            ("Defense", str(d["defense"]), WHITE),
            ("Crit chance", f"{d['crit']}%", WHITE),
            ("Dodge chance", f"{d['dodge']}%", WHITE),
            ("Swing time", f"{d['attack_time']}%", WHITE),
            ("Sands of Time", f"{g.tl.sand}/{d['max_sand']}", CYAN),
        ]
        for i, (label, val, col) in enumerate(rows):
            y = y0 + 32 + i * 26
            g._text(label, (x1, y), WHITE, 22, shadow=False)
            g._text(val, (x1 + 150, y), col, 22, shadow=False)

        for i, hint in enumerate(("STR damage, VIT health", "DEX crit and dodge", "INT elemental, SPD speed")):
            g._text(hint, (x0, y0 + 32 + 5 * 26 + 6 + i * 18), GREY, 18, shadow=False)
        nxt = f"{p.xp} / {XP_TABLE[p.xl + 1]}" if p.xl < MAX_LEVEL else f"{p.xp} (max level)"
        g._text("Experience", (x0, y0 + 236), GOLD, 22, shadow=False)
        g._text(nxt, (x0 + 130, y0 + 236), WHITE, 22, shadow=False)
