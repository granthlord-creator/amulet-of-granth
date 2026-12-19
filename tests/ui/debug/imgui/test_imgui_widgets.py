"""
Classes or Structs:
    None

Purpose:
    This module tests the immediate-mode widgets without any window.
    Synthetic pygame events are fed to an ImguiContext and frames draw to an off-screen Surface.
    Each widget must return its result on the same frame as the input.

Description:
    A helper runs one frame: feed events, begin_frame, call the widget, end_frame.
    Widget positions are known because the layout starts at the style's padding.
    pygame is initialised with the dummy video driver set by the shared conftest.
"""

from __future__ import annotations

import pygame
import pytest

from aog.ui.debug.imgui import (
    ImguiContext,
    button,
    checkbox,
    collapsing_header,
    input_int,
    input_text,
    selectable_list,
    slider_int,
)

SIZE = (300, 400)


@pytest.fixture()
def ctx() -> ImguiContext:
    pygame.font.init()
    return ImguiContext(pygame.font.Font(None, 18))


def frame(ctx, widget, *events):
    for event in events:
        ctx.feed(event)
    ctx.begin_frame(pygame.Surface(SIZE))
    result = widget(ctx)
    ctx.end_frame()
    return result


def press(pos):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1)


def release(pos):
    return pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1)


def first_row(ctx, x=20):
    return (x, ctx.style.padding + ctx.style.row_height // 2)


def test_button_reports_click_on_the_same_frame(ctx):
    assert not frame(ctx, lambda c: button(c, "Go"))
    assert frame(ctx, lambda c: button(c, "Go"), press(first_row(ctx)))
    assert not frame(ctx, lambda c: button(c, "Go"), release(first_row(ctx)))
    assert not frame(ctx, lambda c: button(c, "Go", enabled=False), press(first_row(ctx)))


def test_checkbox_flips_value(ctx):
    assert frame(ctx, lambda c: checkbox(c, "God", False), press(first_row(ctx))) is True
    assert frame(ctx, lambda c: checkbox(c, "God", True)) is True


def test_slider_drags_and_clamps(ctx):
    draw = lambda c: slider_int(c, "Level", 5, 1, 11)  # noqa: E731
    right_edge = (SIZE[0] - ctx.style.padding - 1, first_row(ctx)[1])
    assert frame(ctx, draw, press(right_edge)) == 11
    left = (ctx.style.padding, first_row(ctx)[1])
    assert frame(ctx, draw, pygame.event.Event(pygame.MOUSEMOTION, pos=left)) == 1
    assert frame(ctx, draw, release(left)) == 5


def test_text_input_focus_typing_and_backspace(ctx):
    draw = lambda c: input_text(c, "name", "")  # noqa: E731
    frame(ctx, draw, press(first_row(ctx)))
    typed = pygame.event.Event(pygame.TEXTINPUT, text="orc")
    assert frame(ctx, draw, typed) == "orc"
    back = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_BACKSPACE, mod=0, unicode="")
    assert frame(ctx, draw, back) == "or"
    enter = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="")
    frame(ctx, draw, enter)
    assert ctx.focused is None
    assert frame(ctx, draw, pygame.event.Event(pygame.TEXTINPUT, text="x")) == "or"


def test_numeric_input_ignores_letters(ctx):
    draw = lambda c: input_int(c, "x", "X", 4)  # noqa: E731
    x = int(SIZE[0] * 0.8)
    frame(ctx, draw, press(first_row(ctx, x)))
    assert frame(ctx, draw, pygame.event.Event(pygame.TEXTINPUT, text="")) == 4
    ctx.retained["text:x"] = ""
    assert frame(ctx, draw, pygame.event.Event(pygame.TEXTINPUT, text="1a2")) == 12


def test_selectable_list_selects_filters_and_scrolls(ctx):
    entries = [(f"k{i}", f"Monster {i}") for i in range(30)]
    draw = lambda c: selectable_list(c, "mobs", entries, rows=5)  # noqa: E731
    row = ctx.style.row_height
    second_entry = (20, ctx.style.padding + row + ctx.style.spacing + 1 + row + row // 2)
    assert frame(ctx, draw, press(second_entry)) == "k1"
    wheel = pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=-2, flipped=False)
    frame(ctx, draw, pygame.event.Event(pygame.MOUSEMOTION, pos=second_entry), wheel)
    assert ctx.retained["list:mobs.scroll"] == 2 * ctx.style.scroll_step
    ctx.retained["text:mobs.filter"] = "monster 2"
    ctx.retained["list:mobs.scroll"] = 0
    first_entry = (20, second_entry[1] - row)
    assert frame(ctx, draw, release(first_entry), press(first_entry)) == "k2"


def test_collapsing_header_remembers_state(ctx):
    assert frame(ctx, lambda c: collapsing_header(c, "Spells")) is False
    assert frame(ctx, lambda c: collapsing_header(c, "Spells"), press(first_row(ctx))) is True
    assert frame(ctx, lambda c: collapsing_header(c, "Spells")) is True


def test_rows_place_widgets_side_by_side(ctx):
    def draw(c):
        c.layout.begin_row(2)
        a = c.layout.next_rect(20)
        b = c.layout.next_rect(20)
        after = c.layout.next_rect(20)
        return a, b, after

    a, b, after = frame(ctx, draw)
    assert a.y == b.y and b.x > a.right and after.y > a.bottom and after.x == a.x
