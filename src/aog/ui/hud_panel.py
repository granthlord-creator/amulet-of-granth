"""
Classes or Structs:
    HudPanel: Draws the title, floor line, statuses, health and mana bars, Sand and banners.

Purpose:
    This module shows the player's most important numbers at a glance.
    Health, mana, Sand, active statuses and the current floor are always on screen.
    Banners announce floors and level-ups, and a hint appears once a floor is cleared.

Description:
    HudPanel reads a HudState snapshot and derived stats from the StatsSystem.
    Sand is drawn as one small hourglass per point of maximum Sand.
    It runs on the main thread like every widget.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import CYAN, GOLD, GREY, RED, SCREEN_HEIGHT, SCREEN_WIDTH, WHITE
from aog.rendering.text_renderer import TextRenderer
from aog.systems.constants import BUFFS
from aog.ui.hud_state import HudState

POISON_TEXT = (120, 230, 80)
BLEED_TEXT = (230, 60, 60)
HP_COLOR = (190, 40, 40)
HP_BACK = (60, 15, 15)
EMPTY_SAND = (70, 60, 40)
MANA_COLOR = (50, 90, 210)
MANA_BACK = (15, 20, 60)
MANA_WIDTH = 280


class HudPanel:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        world, player = hud.world, hud.world.player
        t = self._text
        t.draw(screen, "THE AMULET OF GRANTH", (16, 12), GOLD, 26)
        last = hud.rules.content.last_floor
        t.draw(
            screen,
            f"Ashen Halls {world.floor}/{last}: {world.floor_state.name}   Turn {world.turn}   "
            f"Kills {world.kills}   Seed {world.seed}",
            (16, 36),
            GREY,
            22,
        )
        self._draw_statuses(screen, hud)
        if hud.exploring:
            t.draw(
                screen,
                "Exploring... (any key stops)",
                (SCREEN_WIDTH // 2, 110),
                GOLD,
                26,
                center=True,
            )
        if hud.blinking:
            t.draw(
                screen,
                "BLINK: click a spot you can see (Esc to cancel)",
                (SCREEN_WIDTH // 2, 110),
                CYAN,
                26,
                center=True,
            )
        max_hp = hud.rules.stats.max_hp(player)
        self._bar(
            screen,
            16,
            SCREEN_HEIGHT - 66,
            280,
            22,
            player.health.hp / max_hp,
            HP_COLOR,
            HP_BACK,
            f"HP {player.health.hp}/{max_hp}",
        )
        self._draw_mana(screen, hud)
        self._draw_sand(screen, hud)

    def _draw_mana(self, screen: pygame.Surface, hud: HudState) -> None:
        player, mana = hud.world.player, hud.rules.mana
        top = mana.max_mana(player)
        if player.mana is None or top <= 0:
            return
        now = mana.current(player)
        label = f"MP {now}/{top}"
        y = SCREEN_HEIGHT - 92
        self._bar(screen, 16, y, MANA_WIDTH, 22, now / top, MANA_COLOR, MANA_BACK, label)

    def draw_banners(self, screen: pygame.Surface, hud: HudState) -> None:
        world = hud.world
        if hud.banner_visible:
            self._text.draw(
                screen, hud.banner_text, (SCREEN_WIDTH // 2, 150), GOLD, 34, center=True
            )
        if not world.monsters() and not world.won and world.game_map.stairs_down:
            self._text.draw(
                screen,
                "Floor cleared! Find the stairs down.",
                (SCREEN_WIDTH // 2, 190),
                GOLD,
                26,
                center=True,
            )
        self._text.draw(screen, "F1: help", (16, 60), GREY, 18)

    def _draw_statuses(self, screen: pygame.Surface, hud: HudState) -> None:
        status = hud.world.player.status
        x, y = 16, SCREEN_HEIGHT - 120
        if status.poison_turns:
            x += (
                self._text.draw(
                    screen,
                    f"Poisoned {status.poison}/turn ({status.poison_turns})",
                    (x, y),
                    POISON_TEXT,
                    22,
                )
                + 16
            )
        if status.bleed_turns:
            damage = hud.rules.stats.bleed_damage(hud.world.player)
            x += (
                self._text.draw(
                    screen, f"Bleeding {damage}/turn ({status.bleed_turns})", (x, y), BLEED_TEXT, 22
                )
                + 16
            )
        for buff, turns in sorted(status.buffs.items()):
            color = RED if buff == "sloth" else CYAN
            x += (
                self._text.draw(screen, f"{BUFFS[buff].display_name} ({turns})", (x, y), color, 22)
                + 16
            )

    def _draw_sand(self, screen: pygame.Surface, hud: HudState) -> None:
        self._text.draw(screen, "Sands of Time", (16, SCREEN_HEIGHT - 34), CYAN, 22)
        for i in range(hud.max_sand):
            x, y = 140 + i * 24, SCREEN_HEIGHT - 36
            color = GOLD if i < hud.sand else EMPTY_SAND
            pygame.draw.polygon(
                screen,
                (0, 0, 0),
                [
                    (x - 1, y - 1),
                    (x + 17, y - 1),
                    (x + 8, y + 10),
                    (x + 17, y + 21),
                    (x - 1, y + 21),
                    (x + 8, y + 10),
                ],
            )
            pygame.draw.polygon(screen, color, [(x, y), (x + 16, y), (x + 8, y + 10)])
            pygame.draw.polygon(screen, color, [(x, y + 20), (x + 16, y + 20), (x + 8, y + 10)])

    def _bar(
        self,
        screen: pygame.Surface,
        x: int,
        y: int,
        w: int,
        h: int,
        fraction: float,
        color: tuple[int, int, int],
        back: tuple[int, int, int],
        label: str,
    ) -> None:
        filled = int(w * max(0.0, fraction))
        pygame.draw.rect(screen, (0, 0, 0), (x - 2, y - 2, w + 4, h + 4))
        pygame.draw.rect(screen, back, (x, y, w, h))
        pygame.draw.rect(screen, color, (x, y, filled, h))
        pygame.draw.rect(screen, tuple(min(255, c + 50) for c in color), (x, y, filled, 3))
        self._text.draw(screen, label, (x + 8, y + 3), WHITE, 22)
