"""
Classes or Structs:
    None

Purpose:
    These tests protect the explanations of special words and active effects.
    Every effect in the game needs a sentence, including ones added later.
    The second box must stay on the screen and off the first box.

Description:
    A fake clock replaces the real one, so waiting is instant.
    Real content lines are searched for keywords.
    Boxes are drawn on a plain surface with the real theme.
"""

from __future__ import annotations

import pygame
import pytest

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.font_book import FontBook
from aog.rendering.pixel_font.glyphs import GLYPHS
from aog.systems.constants import BUFFS
from aog.ui.keywords import BuffText, ExplainedTooltip, KeywordGlossary
from aog.ui.keywords.constants import FORGET_MS, KEYWORDS, LINGER_MS, MAX_WORDS, WORD_WIDTH
from aog.ui.theme import UiTheme
from aog.ui.tooltip import Tooltip

WHITE = (255, 255, 255)


@pytest.fixture(autouse=True)
def still_mouse(monkeypatch):
    monkeypatch.setattr(pygame.mouse, "get_pos", lambda: (90, 90))


def find(*texts):
    return KeywordGlossary.find([(text, WHITE) for text in texts])


def test_words_are_found_whole_and_in_reading_order():
    assert find("Frost: slows, chance to freeze", "Bleeding wounds") == (
        "Slowed",
        "Frozen",
        "Bleed",
    )
    assert find("A plain blockade of critics") == ()
    assert find("Thorns: 2 damage to anything that hits you") == ()
    assert find("  Crit +2%") == ()
    assert len(find("bleed burn poison frozen stunned")) == MAX_WORDS


def test_every_effect_is_explained_with_known_letters():
    texts = [BuffText.of(buff) for buff in BUFFS] + [text for _, text in KEYWORDS.values()]
    assert all(texts)
    assert not set("".join([*texts, *KEYWORDS])) - set(GLYPHS) - {" "}


def test_the_box_opens_only_after_the_mouse_rests(monkeypatch):
    now, drawn = [0], []
    tooltip = ExplainedTooltip(UiTheme.build(FontBook()), lambda: now[0])
    monkeypatch.setattr(tooltip._side, "draw", lambda screen, lines, pos: drawn.append(lines))
    screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

    def rest(until):
        while now[0] < until:
            now[0] += 50
            tooltip.draw(screen, [("Bleed", WHITE)], (100, 100))

    rest(LINGER_MS - 50)
    assert not drawn
    rest(LINGER_MS + 100)
    assert drawn
    drawn.clear()
    now[0] += FORGET_MS + 50
    tooltip.draw(screen, [("Bleed", WHITE)], (100, 100))
    assert not drawn


def test_the_second_box_never_covers_the_first():
    theme, window = UiTheme.build(FontBook()), pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
    for theme.reading.large in (False, True):
        first = (560, 300) if theme.reading.large else (408, 300)
        size = Tooltip(theme, WORD_WIDTH).size(
            KeywordGlossary.lines(tuple(KEYWORDS)[:MAX_WORDS])
        )
        for x in range(6, SCREEN_WIDTH - first[0] - 6, 40):
            box = pygame.Rect((x, 50), first)
            side = pygame.Rect(ExplainedTooltip.place(box, size), size)
            assert not side.colliderect(box) and window.contains(side), x
