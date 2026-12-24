"""
Classes or Structs:
    TimelineHost: Test host that satisfies DebugHostProtocol on top of an arena Timeline.

Purpose:
    This module tests that the debug panel turns clicks into debug commands.
    Every section is drawn on an off-screen Surface with real content and rules.
    Clicking the right widgets must spawn monsters, toggle cheats, give items and fill the hotbar.

Description:
    TimelineHost steps commands on an arena Timeline exactly as the game session would.
    Widget positions are found by recording rectangles through a wrapped layout.
    The panel runs one immediate-mode frame per call, like the debug window does.
"""

from __future__ import annotations

import pygame
import pytest

from aog.commands.base_command import BaseCommand
from aog.components.spellbook_component import MAX_MEMORIZED
from aog.content.character_choice import CharacterChoice
from aog.ecs.world import World
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.systems.game_rules import GameRules
from aog.timeline.timeline import Timeline
from aog.ui.debug.debug_panel import DebugPanel
from aog.ui.debug.imgui import ImguiContext

SIZE = (460, 2400)


class TimelineHost:
    def __init__(self, timeline: Timeline) -> None:
        self.timeline = timeline
        self.status = ""
        self.picking: str | None = None
        self.sand_refills = 0

    @property
    def world(self) -> World:
        return self.timeline.world

    @property
    def rules(self) -> GameRules:
        return self.timeline.rules

    def act(self, command: BaseCommand) -> bool:
        return self.timeline.step(command) is not None

    def begin_pick(self, kind: str, depth: int) -> None:
        self.picking = kind

    def cancel_pick(self) -> None:
        self.picking = None

    def refill_sand(self) -> None:
        self.sand_refills += 1


@pytest.fixture()
def setup(kit):
    pygame.font.init()
    timeline = ArenaTimelineFactory(kit.rules).create(7, CharacterChoice("warrior", "human"))
    ctx = ImguiContext(pygame.font.Font(None, 20))
    return DebugPanel(), ctx, TimelineHost(timeline)


def run(panel, ctx, host, *events):
    for event in events:
        ctx.feed(event)
    panel.run_frame(ctx, pygame.Surface(SIZE), host)


def find_button(panel, ctx, host, text: str) -> tuple[int, int]:
    """Draw a frame and locate the rectangle of the button whose id contains text."""
    seen: dict[str, pygame.Rect] = {}
    original = ctx.interact

    def spy(widget_id, rect):
        seen[widget_id] = rect.copy()
        return original(widget_id, rect)

    ctx.interact = spy
    run(panel, ctx, host)
    ctx.interact = original
    match = next(rect for key, rect in seen.items() if text in key)
    return match.center


def click(panel, ctx, host, text: str) -> None:
    pos = find_button(panel, ctx, host, text)
    run(panel, ctx, host, pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))
    run(panel, ctx, host, pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1))


def test_panel_draws_every_section(setup):
    panel, ctx, host = setup
    run(panel, ctx, host)
    assert len(panel.sections) == 6


def test_toggles_send_flag_commands(setup):
    panel, ctx, host = setup
    click(panel, ctx, host, "checkbox:God mode")
    click(panel, ctx, host, "checkbox:Freeze monster AI")
    assert host.world.debug.god_mode and host.world.debug.frozen_ai
    assert [r[0] for r in host.timeline.records] == ["debug_flag", "debug_flag"]


def test_spawn_selected_monster_at_tile_and_ring(setup):
    panel, ctx, host = setup
    ctx.retained["text:spawn.kind.filter"] = "goblin"
    click(panel, ctx, host, "list:spawn.kind:goblin")
    assert ctx.retained["list:spawn.kind.selected"] == "goblin"
    click(panel, ctx, host, "button:Spawn at tile")
    px, py = host.world.player.position.point
    spawned = host.world.blocker_at(px + 3, py)
    assert spawned is not None and spawned.monster.kind == "goblin"
    click(panel, ctx, host, "button:Pick tile in game")
    assert host.picking == "goblin"
    click(panel, ctx, host, "in a ring")
    assert len(host.world.monsters()) > 1
    click(panel, ctx, host, "Clear all monsters")
    assert host.world.monsters() == []


def test_armory_gives_and_equips(setup):
    panel, ctx, host = setup
    click(panel, ctx, host, "header:Armory")
    ctx.retained["text:armory.items.filter"] = "iron greatsword"
    click(panel, ctx, host, "list:armory.items:iron_greatsword")
    click(panel, ctx, host, "button:Give to bag")
    assert "iron_greatsword" in host.world.player.inventory.cells
    click(panel, ctx, host, "armory.equip.hand1")
    assert host.world.player.equipment.slots["hand1"] == "iron_greatsword"


def test_cheat_buttons(setup):
    panel, ctx, host = setup
    host.world.player.health.hp = 1
    click(panel, ctx, host, "button:Full heal")
    assert host.world.player.health.hp == host.rules.stats.max_hp(host.world.player)
    click(panel, ctx, host, "Refill Sands")
    assert host.sand_refills == 1


def test_character_section_sets_level(setup):
    panel, ctx, host = setup
    click(panel, ctx, host, "header:Character")
    ctx.retained["char.level"] = 4
    click(panel, ctx, host, "button:Set level")
    assert host.world.player.progression.level == 4


def test_hotbar_section_adds_removes_and_clears(setup):
    panel, ctx, host = setup
    click(panel, ctx, host, "header:Spells")
    click(panel, ctx, host, "button:Learn ALL spells")
    book = host.world.player.spellbook
    assert len(book.known) > MAX_MEMORIZED and len(book.memorized) == MAX_MEMORIZED
    click(panel, ctx, host, "header:Hotbar")
    hidden = book.known[MAX_MEMORIZED]
    ctx.retained["text:hotbar.spells.filter"] = hidden
    click(panel, ctx, host, f"list:hotbar.spells:{hidden}")
    click(panel, ctx, host, "button:hotbar.toggle")
    assert hidden not in book.memorized
    click(panel, ctx, host, "button:Clear hotbar")
    assert book.memorized == []
    click(panel, ctx, host, "button:hotbar.toggle")
    assert book.memorized == [hidden]
    click(panel, ctx, host, "button:hotbar.toggle")
    assert book.memorized == []
    assert host.timeline.records[-1] == ["memorize", hidden]
