"""
Classes or Structs:
    None (tests for giving orders to a waiting Echo).

Purpose:
    These tests make sure that a Rogue can send the Echo away right after a rewind.
    The question must never get in the way of rewinding further.
    Classes whose Echo needs no orders must not be asked at all.

Description:
    The real targeting mode gets key presses, just like in the running game.
    The rewind key goes through the controller, so holding it is covered as well.
    The Echo's place is read from the world, because that is what the rules use.
"""

from __future__ import annotations

import pygame

from aog.commands.command_factory import CommandFactory
from aog.settings.game_settings import GameSettings
from aog.states.playing.modes.targeting_mode import TargetingMode
from states.playing.test_keyboard_play import key, play


def waiting(kit, klass, turns=1):
    """A hero who has played some turns and is about to rewind."""
    session, controller, _ = play(kit, "iron_dagger", (5, 0), klass=klass)
    for _ in range(turns):
        assert session.act(CommandFactory.from_record(["wait"]))
    session.timeline.sand = 3
    keys = GameSettings().keys
    mode = TargetingMode(
        controller.aim,
        None,
        lambda pos: False,
        controller.use_number,
        keys,
        controller.hold_rewind,
    )
    return session, controller, mode


def test_a_rewind_asks_a_rogue_where_the_echo_should_go(kit):
    session, controller, _ = waiting(kit, "rogue")
    controller.rewind()
    assert controller.aim.sends_echo
    x, y = session.world.player.position.point
    controller.aim.confirm_target((x + 40, y))
    assert controller.aim.sends_echo and session.world.echo_aim is None
    controller.aim.confirm_target((x - 4, y))
    assert controller.aim.request is None and session.world.echo_aim == (x - 4, y)
    session.act(CommandFactory.from_record(["wait"]))
    assert session.world.echo.aim in ((x - 4, y), None)
    assert session.world.echo_aim is None


def test_the_rewind_key_still_goes_further_back(kit):
    session, controller, mode = waiting(kit, "rogue", turns=3)
    controller.rewind()
    key(mode, pygame.K_r)
    assert session.timeline.echo_turns == 2 and controller.rewind_held
    assert controller.aim.sends_echo
    mode.handle_event(pygame.event.Event(pygame.KEYUP, key=pygame.K_r, mod=0))
    assert not controller.rewind_held


def test_escape_lets_the_echo_choose(kit):
    session, controller, mode = waiting(kit, "rogue")
    controller.rewind()
    key(mode, pygame.K_ESCAPE)
    assert controller.aim.request is None and session.timeline.echo_turns == 1
    session.act(CommandFactory.from_record(["wait"]))
    assert session.world.echo is not None


def test_a_monk_is_only_asked_with_an_open_palm(kit):
    for talents, asked in (((), False), (("open_palm",), True)):
        session, controller, _ = waiting(kit, "monk")
        for world in (session.world, session.timeline._mementos[-1].snapshot):
            world.player.progression.talents.extend(talents)
        controller.rewind()
        assert controller.aim.sends_echo is asked


def test_other_classes_are_not_asked(kit):
    _, controller, _ = waiting(kit, "warrior")
    controller.rewind()
    assert controller.aim.request is None
