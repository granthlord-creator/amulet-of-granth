"""
Classes or Structs:
    None

Purpose:
    This module tests that a hero can be given a name.
    Typing must not steer the lists, although W, A, S and D do that elsewhere on the screen.
    The name has to follow the hero into the run and onto every screen that shows it.

Description:
    Tests send the same key and text events that pygame sends while somebody types.
    The name travels through the real screens of the state machine into the timeline.
    The longest name is measured against every place it is drawn in.
"""

from __future__ import annotations

from dataclasses import replace
from itertools import product

import pygame
import pytest
from test_screen_modes import advance, machine, press  # noqa: F401

from aog.content.character_choice import CharacterChoice
from aog.persistence.save_summary import SaveSummary
from aog.rendering.font_book import FontBook
from aog.states.character_select_state import NAME_BOX, NAME_COLUMN, PREVIEW
from aog.states.playing.playing_state import PlayingState
from aog.ui.character_preview_panel import TEXT_X
from aog.ui.constants import SUMMARY_PLATE
from aog.ui.end_screen_overlay import TITLE_SIZES, WINDOW
from aog.ui.inventory.inventory_gear_panel import NAME_SIZE
from aog.ui.inventory.inventory_gear_panel import WIDTH as GEAR_WIDTH
from aog.ui.name_field import MAX_NAME, NameField
from aog.ui.new_game_warning import WINDOW as WARNING_WINDOW
from aog.ui.new_game_warning import NewGameWarning


@pytest.fixture
def select(machine):  # noqa: F811
    state = advance(machine, PlayingState)
    machine.change(state._states.character_select(None))
    machine.apply_pending()
    return machine.current


def write(state, text):
    for letter in text:
        press(state, pygame.key.key_code(letter.lower()))
        state.handle_event(pygame.event.Event(pygame.TEXTINPUT, text=letter))


def click(state, pos):
    state.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))


def test_typing_names_the_hero_and_moves_nothing(machine, select):  # noqa: F811
    click(select, NAME_BOX.center)
    write(select, "Wasd  Q")
    assert select.choice.name == "Wasd Q" and select.selected == [0, 0, 0]
    press(select, pygame.K_BACKSPACE)
    assert select.choice.name == "Wasd"
    select.draw(pygame.Surface((1280, 720)))
    press(select, pygame.K_RETURN)
    machine.apply_pending()
    play = advance(machine, PlayingState)
    assert play is not select and play.session.timeline.choice.name == "Wasd"
    play.draw(pygame.Surface((1280, 720)))


def test_letters_outside_the_field_still_choose(select):
    write(select, "sd")
    assert select.choice.name == "" and select.selected[0] == 1 and select.column == 1


def test_tab_reaches_the_field_and_leaves_it(select):
    for _ in range(NAME_COLUMN):
        press(select, pygame.K_TAB)
    assert select.column == NAME_COLUMN
    press(select, pygame.K_TAB)
    assert select.column == 0


@pytest.mark.parametrize(
    "typed, name",
    [
        ("Şükrü Iğdır", "Sukru Igdir"),
        ("  Bo\n\t", "Bo"),
        ("D'Arc-Lee 2.", "D'Arc-Lee 2."),
        ("<b>龍", "b"),
        ("x" * 40, "x" * MAX_NAME),
    ],
)
def test_only_signs_the_font_knows_are_kept(typed, name):
    field = NameField(None)
    field.type(typed)
    assert field.name == name


def test_every_hero_has_a_title(kit):
    content = kit.content
    assert content.titles.keys() == content.races.keys()
    assert all(row.keys() == content.classes.keys() for row in content.titles.values())
    titles = {title for row in content.titles.values() for title in row.values()}
    assert len(titles) == len(content.races) * len(content.classes)
    orc = CharacterChoice("warrior", "orc", name="Grumbold")
    assert orc.full_name(content) == "Grumbold the Warchief"
    assert replace(orc, name="").full_name(content) == "The Warchief"
    assert orc.kind(content) == "Orc Warrior"


def test_the_longest_name_and_title_fit_everywhere(kit):
    fonts, name, content = FontBook(), "W" * MAX_NAME, kit.content
    assert fonts.width(name, 22) + fonts.width("Level 40", 22) < SUMMARY_PLATE.w - 40
    assert fonts.width(name, NAME_SIZE) <= GEAR_WIDTH
    for klass, race in product(content.classes, content.races):
        choice = CharacterChoice(klass, race, name=name)
        full = choice.full_name(content)
        line = NewGameWarning.describe(SaveSummary(choice, 40, 15), content)
        assert fonts.width(line, 22) < WARNING_WINDOW.w - 40
        assert fonts.width(full, 26) < WARNING_WINDOW.w - 40
        assert fonts.width(full, 34) < PREVIEW.w - TEXT_X - 20
        assert fonts.width(f"{full} has fallen", TITLE_SIZES[-1]) <= WINDOW.w - 40
        for text in (f"the {choice.title(content)}", choice.kind(content)):
            assert fonts.width(text, 22) <= GEAR_WIDTH
        assert fonts.width(choice.kind(content), 22) + 90 < SUMMARY_PLATE.w
