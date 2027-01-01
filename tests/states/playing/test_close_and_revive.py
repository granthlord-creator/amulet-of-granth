"""
Classes or Structs:
    None (tests for the X on windows, reviving with Sands and unwanted items).

Purpose:
    These tests check the comfort features a mouse player relies on.
    They also check that death is final unless the run was started as Merciful.
    Items left behind on purpose must stay ignored, even after a saved run is loaded.

Description:
    Window tests click the real CloseButton rectangle on a running PlayingState.
    Revival tests use a bare Timeline and compare world fingerprints.
    Auto-explore tests ask LootInterest and AutoPilot on an open field.
"""
from __future__ import annotations

import pygame
import pytest
from test_auto_pickup import session_for
from test_screen_modes import advance, machine, press  # noqa: F401

from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.commands.drop_from_bag_command import DropFromBagCommand
from aog.commands.drop_worn_item_command import DropWornItemCommand
from aog.commands.pick_up_command import PickUpCommand
from aog.content.character_choice import CharacterChoice
from aog.settings.game_settings import GameSettings
from aog.settings.pickup_group import PickupGroup
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.playing_state import PlayingState
from aog.timeline.world_fingerprint import WorldFingerprint
from aog.ui.theme.close_button import CloseButton


def click(state, pos):
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        state.handle_event(pygame.event.Event(kind, button=1, pos=pos))


@pytest.mark.parametrize(
    "flag", ["inventory_open", "spellbook_open", "map_open", "show_help", "paused"]
)
def test_the_x_closes_every_window(machine, flag):  # noqa: F811
    state = advance(machine, PlayingState)
    setattr(state.controller, flag, True)
    window = state.mode.window
    assert window is not None
    click(state, CloseButton.rect(window).center)
    assert not getattr(state.controller, flag) and state.session.world.turn == 0
    assert not state.controller.autopilot.path


def test_the_x_leaves_the_settings_one_page_at_a_time(machine):  # noqa: F811
    state = advance(machine, PlayingState)
    state.controller.settings_open = True
    screen = state.settings
    screen.page = screen.keys
    click(state, CloseButton.rect(screen.page.window).center)
    assert screen.page is screen.main and state.controller.settings_open
    click(state, CloseButton.rect(screen.page.window).center)
    assert not state.controller.settings_open


def fallen(kit, sands_revive):
    timeline = kit.serializer.new_timeline(4, CharacterChoice("warrior", "human", sands_revive))
    prints = []
    for _ in range(6):
        prints.append(WorldFingerprint.of(timeline.world))
        kit.step(timeline, "wait")
    timeline.world.player.health.hp, timeline.world.player.alive = 0, False
    return timeline, prints


def test_death_is_final_by_default(kit):
    timeline, _ = fallen(kit, False)
    assert timeline.sand == 3 and not timeline.can_rewind() and not timeline.rewind()


def test_a_merciful_run_trades_every_sand_for_one_death(kit):
    timeline, prints = fallen(kit, True)
    timeline.sand = 1
    assert timeline.revive_turns == 3 and timeline.rewind()
    assert timeline.world.player.alive and timeline.sand == 0
    assert WorldFingerprint.of(timeline.world) == prints[3]
    timeline.world.player.alive = False
    assert not timeline.can_rewind()


def test_the_difficulty_and_dropped_items_survive_saving(kit):
    timeline = kit.serializer.new_timeline(4, CharacterChoice("warrior", "human", True))
    slots = timeline.world.player.equipment.slots
    slot = next(name for name, key in slots.items() if key)
    timeline.step(DropWornItemCommand(slot))
    assert len(timeline.world.left_behind) == 1
    loaded = kit.serializer.restore(
        type(kit.serializer.to_record(timeline)).from_json(
            kit.serializer.to_record(timeline).to_json()
        )
    )
    assert loaded.choice.sands_revive and len(loaded.world.left_behind) == 1
    assert loaded.world.left_behind == timeline.world.left_behind


def test_dropped_items_are_ignored_until_picked_up_by_hand(kit):
    session = session_for(kit, 1, GameSettings(pickup=set(PickupGroup)))
    world = kit.open_field(session.world)
    world.floor_items.clear()
    x, y = world.player.position.point
    world.floor_items[(x, y)] = "copper_ring"
    world.player.inventory.cells[0] = "potion_haste"
    assert session.act(DropFromBagCommand(0))
    spot = next(p for p, key in world.floor_items.items() if key == "potion_haste")
    unwanted = session.rules.interest.unwanted
    assert spot != (x, y) and unwanted(world) == {spot}
    world.player.position.move_to(*spot)
    assert session.act(PickUpCommand())
    session.world.floor_items[spot] = "potion_haste"
    assert unwanted(session.world) == set()


@pytest.mark.parametrize("key", ["potion_poison", "potion_sloth", "scroll_noise"])
def test_only_known_harmful_items_are_ignored(kit, key):
    session = session_for(kit, 1, GameSettings(pickup=set(PickupGroup)))
    world = kit.open_field(session.world)
    session.explored[:] = True
    x, y = world.player.position.point
    world.floor_items = {(x + 3, y): key}
    world.gold_piles.clear()
    unwanted = session.rules.interest.unwanted
    assert unwanted(world) == set()
    world.identification.learn(key)
    assert unwanted(world) == {(x + 3, y)}
    pilot = AutoPilot(session, AutoExploreStrategy())
    pilot.toggle_explore()
    pilot.update(1.0)
    assert not pilot.exploring and session.world.player.position.point == (x, y)


def test_alchemists_still_collect_bad_potions(kit):
    world = kit.timeline(1, "alchemist").world
    x, y = world.player.position.point
    world.floor_items = {(x + 1, y): "potion_poison", (x + 2, y): "scroll_noise"}
    world.identification.learn("scroll_noise")
    assert kit.rules.interest.unwanted(world) == {(x + 2, y)}
