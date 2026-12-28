"""
Classes or Structs:
    CharacterPreviewPanel: Shows the chosen race and class side by side with their results.

Purpose:
    This module lets the player judge a hero before starting a run.
    Race and class stand in separate columns, so it is clear which one gives what.
    A table below adds both to the starting gear and shows the attributes that result.

Description:
    CharacterPreviewPanel builds a sample hero with the PlayerFactory for each new choice.
    Numbers come from the StatsSystem, and samples are cached by CharacterChoice (Flyweight).
    Texts come from TraitLines, and everything is drawn with the injected UiTheme.
"""

from __future__ import annotations

import pygame

from aog.app.game_assets import GameAssets
from aog.content.character_choice import CharacterChoice
from aog.content.constants import STAT_NAMES, STATS
from aog.core.types import Color
from aog.ecs.entity import Entity
from aog.factories.player_factory import PlayerFactory
from aog.systems.constants import LEVEL_UP_PERKS
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import (
    BODY,
    BRASS_LIGHT,
    FAINT,
    GAIN,
    LOSS,
    MANA_TEXT,
    MUTED,
    SAND,
    SOURCE_COLORS,
    TIME,
)
from aog.ui.tooltip import Line
from aog.ui.trait_lines import TraitLines

FIGURE = 96
TEXT_X = 26 + FIGURE + 14
POWER_X = TEXT_X + 60
PADDING = 26
LINE = 22
TEXT_LINE = 20
COLUMNS_TOP = 138
POWERS_TOP, TIGHT_POWERS_TOP = 52, 44
POWER_ROW, TIGHT_POWER_ROW = 26, 21
POWER_ROWS = 3
TABLE_TOP = 412
TABLE = (("Race", "race", 196), ("Class", "class", 256), ("Gear", "gear", 312))
TOTAL_X = 372
RESULT_X = 424


class CharacterPreviewPanel:
    def __init__(self, theme: UiTheme, assets: GameAssets) -> None:
        self._theme = theme
        self._assets = assets
        self._heroes: dict[CharacterChoice, Entity] = {}

    def hero(self, choice: CharacterChoice) -> Entity:
        if choice not in self._heroes:
            factory = PlayerFactory(self._assets.content)
            self._heroes[choice] = factory.create(choice.class_key, choice.race_key)
        return self._heroes[choice]

    def draw(self, screen: pygame.Surface, rect: pygame.Rect, choice: CharacterChoice) -> None:
        self._theme.frames.window(screen, rect)
        self._draw_head(screen, rect, choice)
        content, column = self._assets.content, (rect.w - PADDING * 3) // 2
        race, klass = content.races[choice.race_key], content.classes[choice.class_key]
        left, right = rect.x + PADDING, rect.x + PADDING * 2 + column
        top = rect.y + COLUMNS_TOP
        points = TraitLines.points(race.stats, signed=True)
        lines = [(race.blurb, MUTED), (points, BODY), *TraitLines.pros_and_cons(race)]
        self._column(screen, (left, top, column), f"{race.name} (race)", "race", lines)
        points = TraitLines.points(klass.stats, signed=False)
        lines = [(klass.blurb, MUTED), (points, BODY), *TraitLines.pros_and_cons(klass)]
        self._column(screen, (right, top, column), f"{klass.name} (class)", "class", lines)
        self._draw_table(screen, rect, choice)
        self._draw_results(screen, rect, choice)

    def _draw_head(
        self, screen: pygame.Surface, rect: pygame.Rect, choice: CharacterChoice
    ) -> None:
        content, hero = self._assets.content, self.hero(choice)
        tunic, skin = content.classes[choice.class_key].tunic, content.races[choice.race_key].skin
        figure = self._assets.atlas.figure(dict(hero.equipment.slots), tunic, FIGURE, skin)
        screen.blit(figure, (rect.x + PADDING, rect.y + 26))
        powers = self.powers(choice)
        tight = len(powers) > POWER_ROWS
        step = TIGHT_POWER_ROW if tight else POWER_ROW
        x, y = rect.x + TEXT_X, rect.y + (TIGHT_POWERS_TOP if tight else POWERS_TOP) - 34
        self._theme.text.draw(screen, choice.title(content), (x, y), BRASS_LIGHT, 34)
        y += 34
        for number, key, description in powers:
            self._theme.keys.draw(screen, str(number), (x, y))
            screen.blit(self._theme.powers.icon(key), (x + 26, y - 1))
            self._theme.text.draw(screen, description, (rect.x + POWER_X, y + 5), BODY)
            y += step

    def powers(self, choice: CharacterChoice) -> list[tuple[int, str, str]]:
        """Each ability with its button, and what the button becomes with other gear."""
        abilities, hero = self._assets.rules.abilities, self.hero(choice)
        rows = [(n, key, "") for n, key in enumerate(abilities.for_player(hero), start=1)]
        rows = sorted([*rows, *abilities.other_forms(hero)], key=lambda row: row[0])
        return [
            (
                number,
                key,
                f"{f'{gear}, ' if gear else ''}{abilities.get(key).display_name}: "
                f"{abilities.get(key).summary}",
            )
            for number, key, gear in rows
        ]

    def _column(
        self,
        screen: pygame.Surface,
        place: tuple[int, int, int],
        title: str,
        source: str,
        lines: list[Line],
    ) -> None:
        x, y, width = place
        text = self._theme.text
        text.draw(screen, title, (x, y), SOURCE_COLORS[source])
        self._theme.frames.divider(screen, x, y + 20, width)
        y += 32
        for sentence, color in lines:
            for i, line in enumerate(text.wrap(sentence, width - 16)):
                text.draw(screen, line, (x + (16 if i else 0), y), color)
                y += TEXT_LINE

    def _draw_table(
        self, screen: pygame.Surface, rect: pygame.Rect, choice: CharacterChoice
    ) -> None:
        text, content, hero = self._theme.text, self._assets.content, self.hero(choice)
        derived = self._assets.rules.stats.derive(hero)
        x, y = rect.x + PADDING, rect.y + TABLE_TOP
        self._theme.frames.divider(screen, x, y - 14, rect.w - PADDING * 2)
        for label, source, right in TABLE:
            text.draw(screen, label, (x + right, y), SOURCE_COLORS[source], right=True)
        text.draw(screen, "Total", (x + TOTAL_X, y), BODY, right=True)
        race, klass = content.races[choice.race_key], content.classes[choice.class_key]
        for row, stat in enumerate(STATS, start=1):
            line_y = y + row * LINE
            text.draw(screen, STAT_NAMES[stat], (x, line_y), BODY)
            given = {"race": race.stats.get(stat, 0), "class": klass.stats.get(stat, 0)}
            total = derived.attribute(stat)
            given["gear"] = sum(
                content.item(key).stats.get(stat, 0) for key in hero.equipment.slots.values()
            )
            for _, source, right in TABLE:
                amount = given[source]
                number = str(amount) if source == "class" else f"{amount:+d}"
                shown = number if amount else "-"
                color = LOSS if amount < 0 else SOURCE_COLORS[source] if amount else FAINT
                text.draw(screen, shown, (x + right, line_y), color, right=True)
            text.draw(screen, str(total), (x + TOTAL_X, line_y), BODY, right=True)

    def _draw_results(
        self, screen: pygame.Surface, rect: pygame.Rect, choice: CharacterChoice
    ) -> None:
        hero, rules = self.hero(choice), self._assets.rules
        d, text = rules.stats.derive(hero), self._theme.text
        extra, shot = f" +{d.elemental}" if d.elemental else "", rules.ranged.damage_text(hero)
        blow = ("sword", BODY, f"{d.phys_min}-{d.phys_max}{extra} damage")
        results: tuple[tuple[str, Color, str], ...] = (
            ("heart", LOSS, f"{d.max_hp} health"),
            ("gem", MANA_TEXT, f"{rules.stats.max_mana(hero)} mana"),
            ("bow", BODY, f"{shot} damage") if shot else blow,
            ("shield", TIME, f"{d.defense} defense"),
            ("star", SAND, f"{d.crit}% crit"),
            ("boot", BRASS_LIGHT, f"{d.dodge}% dodge"),
            ("sand", SAND, f"{d.max_sand} Sands"),
            ("clock", MUTED, f"{d.attack_time}% swing time"),
        )
        x, y = rect.x + RESULT_X, rect.y + TABLE_TOP
        text.draw(screen, "All together", (x, y), BODY)
        for i, (icon, color, label) in enumerate(results):
            place = (x + i % 2 * 190, y + 22 + i // 2 * 24)
            self._theme.icons.draw(screen, icon, color, place)
            text.draw(screen, label, (place[0] + 28, place[1] + 4), BODY)
        perks = self._assets.content.perks.values() if LEVEL_UP_PERKS else ()
        if any(p.is_combo and p.allowed_for(choice.race_key, choice.class_key) for p in perks):
            note = "This pairing hides a secret combo perk."
            text.draw(screen, note, (x, y + 124), GAIN)
