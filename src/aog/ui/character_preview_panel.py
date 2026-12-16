"""
Classes or Structs:
    CharacterPreviewPanel: Draws the chosen race and class pairing on the character screen.

Purpose:
    This module shows exactly what a race and class pairing starts with before a run begins.
    Figure, starting numbers, abilities, strengths and weaknesses are all on one panel.
    Pairings that hide a combo perk get a teaser line, without spoiling the perk itself.

Description:
    CharacterPreviewPanel builds a throwaway player with PlayerFactory and asks for its totals.
    The race's skin and the class's tunic colour the figure from the SpriteAtlas.
    Previews are cached per pairing, since the numbers never change while the screen is open.
"""

from __future__ import annotations

import pygame

from aog.content.character_choice import CharacterChoice
from aog.content.content_registry import ContentRegistry
from aog.core.types import Color
from aog.factories.player_factory import PlayerFactory
from aog.rendering.constants import GOLD, GREEN, GREY, RED, WHITE
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.rendering.text_renderer import TextRenderer
from aog.systems.game_rules import GameRules

FIGURE = 150
LINE = 21
PRO_COLOR = GREEN
CON_COLOR = (235, 110, 100)


class CharacterPreviewPanel:
    def __init__(
        self, text: TextRenderer, content: ContentRegistry, rules: GameRules, atlas: SpriteAtlas
    ) -> None:
        self._text = text
        self._content = content
        self._rules = rules
        self._atlas = atlas
        self._cache: dict[CharacterChoice, list[tuple[str, Color, int]]] = {}

    def draw(self, screen: pygame.Surface, rect: pygame.Rect, choice: CharacterChoice) -> None:
        content = self._content
        race, klass = content.races[choice.race_key], content.classes[choice.class_key]
        pygame.draw.rect(screen, (0, 0, 0), rect.inflate(6, 6))
        pygame.draw.rect(screen, (26, 20, 32), rect)
        pygame.draw.rect(screen, (110, 95, 120), rect, 2)
        player = PlayerFactory(content).create(choice.class_key, choice.race_key)
        figure = self._atlas.figure(dict(player.equipment.slots), klass.tunic, FIGURE, race.skin)
        screen.blit(figure, (rect.x + 10, rect.y + 10))
        self._text.draw(screen, choice.title(content), (rect.x + 175, rect.y + 16), GOLD, 34)
        y = rect.y + 60
        for line, color, size in self._lines(choice)[:3]:
            self._text.draw(screen, line, (rect.x + 175, y), color, size, shadow=False)
            y += LINE
        y = rect.y + FIGURE + 24
        for line, color, size in self._lines(choice)[3:]:
            if y > rect.bottom - LINE:
                break
            self._text.draw(screen, line, (rect.x + 20, y), color, size, shadow=False)
            y += LINE if line else LINE // 2

    def _lines(self, choice: CharacterChoice) -> list[tuple[str, Color, int]]:
        if choice not in self._cache:
            self._cache[choice] = self._build(choice)
        return self._cache[choice]

    def _build(self, choice: CharacterChoice) -> list[tuple[str, Color, int]]:
        content, rules = self._content, self._rules
        race, klass = content.races[choice.race_key], content.classes[choice.class_key]
        player = PlayerFactory(content).create(choice.class_key, choice.race_key)
        d = rules.stats.derive(player)
        stats = "   ".join(
            f"{name} {d.attribute(key)}"
            for key, name in (("str", "STR"), ("vit", "VIT"), ("dex", "DEX"), ("int", "INT"))
        )
        lines: list[tuple[str, Color, int]] = [
            (stats + f"   SPD {d.speed}", WHITE, 20),
            (f"Health {d.max_hp}   Damage {d.phys_min}-{d.phys_max} +{d.elemental}", WHITE, 20),
            (
                f"Defense {d.defense}   Crit {d.crit}%   Dodge {d.dodge}%   Sand {d.max_sand}",
                WHITE,
                20,
            ),
            (race.blurb + " " + klass.blurb, GREY, 20),
            ("", WHITE, 20),
            ("Abilities (keys 1-3)", GOLD, 22),
        ]
        for key in rules.abilities.for_player(player):
            ability = rules.abilities.get(key)
            if ability is not None:
                lines.append(("  " + ability.description, WHITE, 18))
        lines.append(("", WHITE, 20))
        lines.append((f"{race.name} and {klass.name}", GOLD, 22))
        lines += [("  + " + pro, PRO_COLOR, 18) for pro in race.pros + klass.pros]
        lines += [("  - " + con, CON_COLOR, 18) for con in race.cons + klass.cons]
        if any(p.allowed_for(race.key, klass.key) for p in content.perks.values() if p.is_combo):
            lines.append(("  * This pairing hides a secret combo perk...", RED, 18))
        return lines
