"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the choices a player makes before a skill goes off.
    An Alchemist picks the potion for a bomb, and a Monk picks whom to throw.
    The game must never choose for them, and a cancelled aim must cost nothing.

Description:
    A real GameSession and PlayerController are used, as in the playing screen.
    BrewPickMode gets real pygame events, so the key bindings are covered as well.
    The last test replays the recorded commands and compares both worlds.
"""

from __future__ import annotations

import random

import pygame

from aog.ai.auto_attack_strategy import AutoAttackStrategy
from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.commands.command_factory import CommandFactory
from aog.core.event_bus import EventBus
from aog.effects.effects_layer import EffectsLayer
from aog.effects.impact_tracker import ImpactTracker
from aog.rendering.font_book import FontBook
from aog.settings.game_settings import GameSettings
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.game_session import GameSession
from aog.states.playing.modes.brew_pick_mode import BrewPickMode
from aog.states.playing.player_controller import PlayerController
from aog.timeline.world_fingerprint import WorldFingerprint
from aog.ui.brew_picker_panel import BrewPickerPanel
from aog.ui.hotbar import Hotbar
from aog.ui.theme import UiTheme


def play(kit, klass: str):
    pygame.init()
    rng = random.Random(1)
    timeline = kit.timeline(3, klass)
    session = GameSession(
        timeline, EventBus(), EffectsLayer(rng), ImpactTracker(rng), GameSettings()
    )
    kit.open_field(session.world)
    pilot = AutoPilot(session, AutoExploreStrategy())
    return session, PlayerController(session, pilot, AutoAttackStrategy())


def foe(kit, world, dx: int, dy: int = 0, kind: str = "orc"):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = 500
    return monster


def test_a_bomb_without_potions_goes_straight_to_aiming(kit):
    session, controller = play(kit, "alchemist")
    foe(kit, session.world, 3)
    session.world.player.inventory.cells[:] = ["potion_healing"] + [None] * 15
    controller.use_slot("bomb")
    assert not controller.brew_options and controller.targeting.key == "bomb"


def test_the_chosen_potion_is_used_only_when_the_bomb_flies(kit):
    session, controller = play(kit, "alchemist")
    world = session.world
    target, cells = foe(kit, world, 3), world.player.inventory.cells
    cells[:] = ["potion_might", "potion_healing", "potion_might", "potion_sloth"] + [None] * 12
    controller.use_slot("bomb")
    names = [option.name for option in controller.brew_options]
    assert names == ["Plain bomb", "Potion of Might", "Potion of Sloth"]
    assert controller.brew_options[1].count == 2 and controller.targeting is None

    controller.pick_brew(1)
    controller.aim.cancel()
    assert cells[0] == "potion_might" and world.turn == 0

    controller.use_slot("bomb")
    controller.pick_brew(1)
    controller.aim.confirm_target(target.position.point)
    assert cells[0] is None and cells[2] == "potion_might" and target.health.hp < 500
    assert world.player.craft.brew == "potion_might" and world.player.craft.brew_bombs == 2


def test_the_picker_reads_keys_and_clicks(kit):
    session, controller = play(kit, "alchemist")
    foe(kit, session.world, 3)
    session.world.player.inventory.cells[0] = "potion_might"
    hotbar = Hotbar(UiTheme.build(FontBook()))
    panel = BrewPickerPanel(UiTheme.build(FontBook()), None, hotbar)
    mode = BrewPickMode(controller, panel, GameSettings().keys)

    def press(key: int) -> None:
        mode.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))

    controller.use_slot("bomb")
    press(pygame.K_ESCAPE)
    assert not controller.brew_options and controller.targeting is None
    controller.use_slot("bomb")
    press(pygame.K_1)
    assert controller.targeting.bag_index is None
    controller.aim.cancel()
    controller.use_slot("bomb")
    count = len(controller.brew_options)
    spots = ((x, y) for y in range(720) for x in range(360, 700, 20))
    row = next(p for p in spots if panel.hit(controller.brew_options, p) == count - 1)
    mode.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=row))
    assert controller.targeting.bag_index is not None


def test_a_monk_says_who_flies_and_where(kit):
    session, controller = play(kit, "monk")
    world = session.world
    near, other = foe(kit, world, 1), foe(kit, world, -1)
    x, y = world.player.position.point
    controller.use_slot("throw")
    controller.aim.confirm_target((x + 3, y))
    assert controller.targeting.source is None  # nobody stands there
    controller.aim.confirm_target(other.position.point)
    assert controller.targeting.source == (x - 1, y)
    controller.aim.confirm_target((x - 1, y + 2))
    assert controller.targeting is None
    assert session.timeline.records[-1] == ["ability", "throw", x - 1, y + 2, x - 1, y]
    assert near.health.hp == 500


def test_a_troll_is_vaulted_with_one_click(kit):
    session, controller = play(kit, "monk")
    world = session.world
    foe(kit, world, 1)
    troll = foe(kit, world, -1, kind="troll")
    x, _ = world.player.position.point
    controller.use_slot("throw")
    controller.aim.confirm_target(troll.position.point)
    assert controller.targeting is None and world.player.position.point[0] < x - 1


def test_a_throw_without_a_name_is_refused_in_a_crowd(kit):
    session, _ = play(kit, "monk")
    world = session.world
    foe(kit, world, 1)
    foe(kit, world, -1)
    x, y = world.player.position.point
    assert kit.perform(world, "ability", "throw", x + 3, y) is None


def test_a_mixed_bomb_replays_the_same(kit):
    worlds = []
    for _ in range(2):
        world = kit.open_field(kit.world(5, "alchemist"))
        target = foe(kit, world, 3)
        index = kit.put(world, "potion_poison")
        record = CommandFactory.from_record(
            ["throw_brew", index, *target.position.point]
        ).to_record()
        assert kit.perform(world, *record) is not None
        worlds.append(WorldFingerprint.of(world))
    assert worlds[0] == worlds[1]
