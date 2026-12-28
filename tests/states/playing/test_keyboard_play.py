"""
Classes or Structs:
    None

Purpose:
    This module tests playing on the map without the mouse.
    The weapon key must strike at full reach and never take a step.
    Looking and aiming must cost no time until the player confirms.

Description:
    A real PlayerController plays on an open field with frozen enemies.
    The modes receive plain pygame key events.
    The full PlayingState test is in test_screen_modes.
"""

from __future__ import annotations

import random

import pygame

from aog.ai.auto_attack_strategy import AutoAttackStrategy
from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.core.event_bus import EventBus
from aog.effects.effects_layer import EffectsLayer
from aog.effects.impact_tracker import ImpactTracker
from aog.settings.game_settings import GameSettings
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.game_session import GameSession
from aog.states.playing.modes.blink_mode import BlinkMode
from aog.states.playing.modes.look_mode import LookMode
from aog.states.playing.modes.map_mode import MapMode
from aog.states.playing.modes.targeting_mode import TargetingMode
from aog.states.playing.player_controller import PlayerController


def play(kit, weapon: str, *foes: tuple[int, int], klass: str = "warrior"):
    rng = random.Random(1)
    session = GameSession(
        kit.timeline(3, klass), EventBus(), EffectsLayer(rng), ImpactTracker(rng), GameSettings()
    )
    world = kit.open_field(session.world)
    slots = world.player.equipment.slots
    slots.pop("hand2", None)
    slots["hand1"] = weapon
    x, y = world.player.position.point
    monsters = []
    for dx, dy in foes:
        monster = kit.place(world, "orc", (x + dx, y + dy))
        monster.health.hp = monster.health.base_max_hp = 5000
        monster.awareness.notice((x, y))
        monster.status.buffs["frozen"] = 99
        monsters.append(monster)
    kit.rules.fov.update(world)
    session.sync(snap=True)
    pilot = AutoPilot(session, AutoExploreStrategy())
    return session, PlayerController(session, pilot, AutoAttackStrategy()), monsters


def key(mode, code: int, mod: int = 0) -> None:
    mode.handle_event(pygame.event.Event(pygame.KEYDOWN, key=code, mod=mod))


def aiming(controller) -> TargetingMode:
    keys = GameSettings().keys
    return TargetingMode(controller.aim, None, lambda pos: False, controller.use_number, keys)


def wounded(session, monster) -> bool:
    return session.world.entity(monster.eid).health.hp < 5000


def test_the_weapon_key_strikes_at_reach_and_never_steps(kit):
    for weapon, distance, works in (
        ("elven_spear", 2, True),
        ("elven_sword", 2, False),
        ("elven_sword", 1, True),
        ("elven_spear", 3, False),
    ):
        session, controller, (orc,) = play(kit, weapon, (distance, 0))
        here = session.world.player.position.point
        controller.use_weapon()
        assert wounded(session, orc) == works and bool(session.timeline.records) == works
        assert session.world.player.position.point == here


def test_the_attack_key_uses_the_reach_of_a_spear_too(kit):
    session, controller, (orc,) = play(kit, "elven_spear", (-2, 2))
    here = session.world.player.position.point
    controller.auto_attack()
    assert wounded(session, orc) and session.world.player.position.point == here


def test_several_enemies_in_reach_let_the_player_choose(kit):
    session, controller, (near, far) = play(kit, "elven_spear", (1, 0), (0, 2))
    controller.use_weapon()
    assert controller.targeting is not None and session.world.turn == 0
    mode = aiming(controller)
    key(mode, pygame.K_TAB)
    key(mode, pygame.K_TAB)
    key(mode, pygame.K_f)
    assert controller.targeting is None and controller.aim.cursor.tile is None
    assert wounded(session, far) and not wounded(session, near)


def test_a_spear_does_not_reach_a_knights_move(kit):
    session, controller, _ = play(kit, "elven_spear", (1, 2))
    assert not session.rules.reach.foes(session.world, session.world.player)


def test_a_cursor_moved_by_hand_beats_the_nearest_enemy(kit):
    session, controller, (near, far) = play(kit, "elven_sword", (3, 0), (0, 4), klass="alchemist")
    controller.aim.begin_ability("bomb")
    mode = aiming(controller)
    for _ in range(4):
        key(mode, pygame.K_s)
    assert controller.aim.cursor.tile == far.position.point and session.world.turn == 0
    key(mode, pygame.K_RETURN)
    assert wounded(session, far) and not wounded(session, near)


def test_looking_is_free_and_enter_walks_there(kit):
    session, controller, _ = play(kit, "elven_sword")
    x, y = session.world.player.position.point
    mode = LookMode(controller, GameSettings().keys)
    controller.look()
    key(mode, pygame.K_d)
    key(mode, pygame.K_s, pygame.KMOD_LSHIFT)
    assert controller.aim.cursor.tile == (x + 1, y + 5) and session.world.turn == 0
    key(mode, pygame.K_RETURN)
    assert not controller.looking and controller.autopilot.path[-1] == (x + 1, y + 5)
    controller.look()
    key(mode, pygame.K_ESCAPE)
    assert not controller.looking and controller.aim.cursor.tile is None


def test_the_large_map_travels_by_keyboard(kit):
    session, controller, _ = play(kit, "elven_sword")
    x, y = session.world.player.position.point
    mode = MapMode(controller, GameSettings().keys)
    controller.open_map()
    key(mode, pygame.K_RETURN)
    assert controller.map_open
    key(mode, pygame.K_d, pygame.KMOD_LSHIFT)
    assert controller.map_spot == (x + 5, y)
    key(mode, pygame.K_RETURN)
    assert not controller.map_open and controller.autopilot.path


def test_a_blink_is_aimed_with_the_keys(kit):
    session, controller, _ = play(kit, "elven_sword")
    world = session.world
    world.player.inventory.cells[0] = "scroll_blink"
    x, y = world.player.position.point
    controller.start_blink(0)
    mode = BlinkMode(controller, session.camera, GameSettings().keys)
    key(mode, pygame.K_RETURN)
    assert controller.blink_for == 0
    for _ in range(3):
        key(mode, pygame.K_w)
    key(mode, pygame.K_RETURN)
    assert controller.blink_for is None
    assert session.world.player.position.point == (x, y - 3)
