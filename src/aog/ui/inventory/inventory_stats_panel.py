"""
Classes or Structs:
    InventoryStatsPanel: Attribute and combat tables under the character figure.

Purpose:
    This module shows the full character sheet on the inventory screen.
    Attributes show their gear bonus beside the total, so players can judge equipment.
    Combat numbers, shot damage with a ready launcher, Sand and experience progress are listed too.

Description:
    InventoryStatsPanel reads derived stats from the StatsSystem and draws two columns.
    Bonuses are green when positive and red when negative.
    It runs on the main thread like every widget.
"""

from __future__ import annotations

import pygame

from aog.content.constants import STAT_NAMES, STATS
from aog.core.types import Color
from aog.ecs.world import World
from aog.rendering.constants import CYAN, GOLD, GREY, PURPLE, WHITE
from aog.rendering.text_renderer import TextRenderer
from aog.systems.game_rules import GameRules
from aog.ui.inventory.constants import PANEL

BONUS_GAIN = (110, 220, 120)
BONUS_LOSS = (230, 80, 70)
TOP = 404
ROW = 26
STAT_HINTS = ("STR damage, VIT health", "DEX crit and dodge", "INT elemental, SPD speed")


class InventoryStatsPanel:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text

    def draw(self, screen: pygame.Surface, world: World, rules: GameRules, sand: int) -> None:
        player = world.player
        d = rules.stats.derive(player)
        t = self._text
        x0 = PANEL.x + 40
        t.draw(screen, "Attributes", (x0, TOP), GOLD, 26)
        for i, stat in enumerate(STATS):
            base = player.progression.stats.get(stat, 0)
            total = d.attribute(stat)
            bonus = total - base
            y = TOP + 32 + i * ROW
            t.draw(screen, STAT_NAMES[stat], (x0, y), WHITE, 22, shadow=False)
            t.draw(screen, str(total), (x0 + 130, y), WHITE, 22, shadow=False)
            if bonus:
                t.draw(
                    screen,
                    f"({'+' if bonus > 0 else ''}{bonus})",
                    (x0 + 160, y),
                    BONUS_GAIN if bonus > 0 else BONUS_LOSS,
                    22,
                    shadow=False,
                )
        x1 = PANEL.x + 270
        t.draw(screen, "Combat", (x1, TOP), GOLD, 26)
        rows = [
            ("Health", f"{player.health.hp}/{d.max_hp}", WHITE),
            ("Damage", f"{d.phys_min}-{d.phys_max}", WHITE),
            *self._shot_rows(world, rules),
            ("Elemental", f"+{d.elemental}", PURPLE),
            ("Defense", str(d.defense), WHITE),
            ("Crit chance", f"{d.crit}%", WHITE),
            ("Dodge chance", f"{d.dodge}%", WHITE),
            ("Swing time", f"{d.attack_time}%", WHITE),
            ("Sands of Time", f"{sand}/{d.max_sand}", CYAN),
        ]
        for i, (label, value, color) in enumerate(rows):
            y = TOP + 32 + i * ROW
            t.draw(screen, label, (x1, y), WHITE, 22, shadow=False)
            t.draw(screen, value, (x1 + 150, y), color, 22, shadow=False)
        for i, hint in enumerate(STAT_HINTS):
            t.draw(screen, hint, (x0, TOP + 32 + 5 * ROW + 6 + i * 18), GREY, 18, shadow=False)
        self._draw_experience(screen, world, rules, x0)

    @staticmethod
    def _shot_rows(world: World, rules: GameRules) -> list[tuple[str, str, Color]]:
        """A Shot damage row while a launcher and matching ammunition are worn."""
        loadout = rules.ranged.loadout(world.player)
        if not loadout.ready:
            return []
        power = rules.ranged.shot_power(world.player, loadout)
        return [("Shot damage", f"{power}-{power + 2}", WHITE)]

    def _draw_experience(
        self, screen: pygame.Surface, world: World, rules: GameRules, x0: int
    ) -> None:
        progress = world.player.progression
        table = rules.content.progression
        if progress.level < table.max_level:
            text = f"{progress.xp} / {table.xp_table[progress.level + 1]}"
        else:
            text = f"{progress.xp} (max level)"
        self._text.draw(screen, "Experience", (x0, TOP + 236), GOLD, 22, shadow=False)
        self._text.draw(screen, text, (x0 + 130, TOP + 236), WHITE, 22, shadow=False)
