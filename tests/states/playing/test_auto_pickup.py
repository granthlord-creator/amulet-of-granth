"""
Classes or Structs:
    None

Purpose:
    These tests protect the auto-pickup rules and the animation speeds.
    Items may only be taken when the player chose them and no enemy is near.
    Faster animation must never change what happens in the game.

Description:
    A real GameSession walks over items on an open field.
    Two runs of the same seed are explored at different speeds and compared.
    Everything runs without a window.
"""

from __future__ import annotations

import random

from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.commands.drop_from_bag_command import DropFromBagCommand
from aog.commands.move_command import MoveCommand
from aog.core.event_bus import EventBus
from aog.effects.effects_layer import EffectsLayer
from aog.effects.impact_tracker import ImpactTracker
from aog.settings.animation_speed import AnimationSpeed
from aog.settings.game_settings import GameSettings
from aog.settings.pickup_group import PickupGroup
from aog.settings.travel_speed import TravelSpeed
from aog.states.playing.auto_pickup import AutoPickup
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.game_session import GameSession


def session_for(kit, seed, settings):
    rng, bus = random.Random(1), EventBus()
    effects, impact = EffectsLayer(rng), ImpactTracker(rng)
    session = GameSession(kit.timeline(seed), bus, effects, impact, settings)
    pickup = AutoPickup(session, settings)
    session.arrival_listeners.append(pickup.on_arrival)
    return session


def test_only_chosen_kinds_are_picked_up_and_rewind_gives_them_back(kit):
    settings = GameSettings(pickup={PickupGroup.POTIONS})
    session = session_for(kit, 1, settings)
    kit.open_field(session.world)
    x, y = session.world.player.position.point
    session.world.floor_items = {(x + 1, y): "scroll_fog", (x + 2, y): "potion_haste"}
    session.act(MoveCommand(1, 0))
    assert (x + 1, y) in session.world.floor_items
    turn = session.world.turn
    session.act(MoveCommand(1, 0))
    assert "potion_haste" in session.world.player.inventory.cells
    assert session.world.turn == turn + 2
    session.rewind()
    assert session.world.floor_items[(x + 2, y)] == "potion_haste"


def test_nothing_is_picked_up_near_enemies_or_after_dropping_it(kit):
    settings = GameSettings(pickup=set(PickupGroup))
    session = session_for(kit, 1, settings)
    kit.open_field(session.world)
    x, y = session.world.player.position.point
    session.world.player.inventory.cells[0] = "potion_haste"
    assert session.act(DropFromBagCommand(0))
    session.act(MoveCommand(1, 0))
    session.act(MoveCommand(-1, 0))
    assert (x, y) in session.world.floor_items
    session.world.floor_items[(x + 1, y)] = "scroll_fog"
    kit.spawn(session.world, "rat", 5)
    session.act(MoveCommand(1, 0))
    assert (x + 1, y) in session.world.floor_items


def test_speeds_never_change_the_game(kit):
    results, times = [], []
    for speed in TravelSpeed:
        look = AnimationSpeed.INSTANT if speed is TravelSpeed.SLOW else AnimationSpeed.NORMAL
        settings = GameSettings(
            animation=look, explore_speed=speed, pickup=set(PickupGroup)
        )
        session = session_for(kit, 3, settings)
        pilot = AutoPilot(session, AutoExploreStrategy())
        pilot.toggle_explore()
        for frame in range(40_000):
            if not pilot.exploring:
                break
            pilot.update(0.02)
        assert not pilot.exploring
        times.append(frame)
        world = session.world
        results.append((world.turn, world.player.position.point, world.player.inventory.cells))
    assert results[0][0] > 3 and all(result == results[0] for result in results)
    assert times == sorted(times, reverse=True) and times[0] > times[-1]
