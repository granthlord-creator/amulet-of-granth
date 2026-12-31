"""
Classes or Structs:
    Host: Smallest stand-in for the screen that owns the bag.

Purpose:
    These tests check scrolls that ask for an item before they are read.
    Transfer destroys something, so a wrong target must never be accepted.
    Enchant Weapon must let casters choose between their weapon and their orb.

Description:
    Commands are performed with the numbers of ItemCells, as saved runs contain them.
    The bag screen is driven with real mouse events on the places of the cells.
    Refused commands are checked to leave the scroll and all items alone.
"""

from __future__ import annotations

import pygame

from aog.systems.item_cells import ItemCells
from aog.ui.inventory.inventory_controller import InventoryController
from aog.ui.inventory.inventory_layout import InventoryLayout


class Host:
    def __init__(self, kit, world) -> None:
        self.kit, self.world, self.rules = kit, world, kit.rules

    def act(self, command) -> bool:
        return command.execute(self.world, self.rules) is not None

    def flash(self, text, color) -> None: ...

    def start_blink(self, bag_index) -> None: ...


def field(kit, *bag: str, **worn: str):
    world = kit.open_field(kit.world(3))
    player = world.player
    player.equipment.slots.clear()
    player.equipment.slots.update(worn)
    player.inventory.cells[:] = [None] * len(player.inventory.cells)
    player.inventory.cells[: len(bag)] = bag
    return world


def test_a_trait_moves_onto_a_plain_weapon(kit):
    world = field(
        kit, "scroll_transfer", "iron_sword@awakened2.dueling+1", hand1="elven_sword+2"
    )
    cells, hand = world.player.inventory.cells, ItemCells.of_slot("hand1")
    assert kit.perform(world, "use", 0, 1, hand) is not None
    assert cells[0] is None and cells[1] is None
    assert world.player.equipment.slots["hand1"] == "elven_sword@awakened5.dueling+2"
    assert kit.content.item("elven_sword@awakened5.dueling+2").name == "Dueling Elven Sword"


def test_elements_and_fussy_schools_move_too(kit):
    for source, plain, made in (
        ("iron_sword~fire", "steel_mace+1", "steel_mace+1~fire"),
        ("oak_staff@awakened2.fussy.frost:25", "yew_wand", "yew_wand@awakened3.fussy.frost:25"),
        (
            "iron_sword@awakened2.str:2.crit:3~fire",
            "steel_mace",
            "steel_mace@awakened3.str:2.crit:3~fire",
        ),
        ("iron_sword~fire", "steel_mace", "steel_mace~fire"),
        (
            "iron_helm@awakened2.watchful.vit:2.frost:9",
            "steel_helm",
            "steel_helm@awakened3.watchful.vit:2.frost:9",
        ),
        ("iron_helm@awakened2.watchful", "steel_helm", "steel_helm@awakened3.watchful"),
    ):
        world = field(kit, "scroll_transfer", source, plain)
        assert kit.perform(world, "use", 0, 1, 2) is not None
        assert world.player.inventory.cells[:3] == [None, None, made]


def test_wrong_targets_keep_the_scroll(kit):
    bag = (
        "scroll_transfer",
        "iron_sword@awakened2.dueling",
        "steel_mace",
        "steel_sword@awakened3.eager",
        "ring@awakened3.vengeful.str:1",
        "steel_sword",
    )
    world = field(kit, *bag)
    for target in ((), (1,), (1, 2), (1, 3), (4, 5), (5, 1), (2, 5), (1, 40), (1, 0)):
        time = world.time
        assert kit.perform(world, "use", 0, *target) is None, target
        assert tuple(world.player.inventory.cells[:6]) == bag and world.time == time
    empty = field(kit, "scroll_transfer", "steel_mace")
    assert kit.perform(empty, "use", 0) is None
    assert empty.player.inventory.cells[0] == "scroll_transfer"


def test_enchant_weapon_can_go_into_the_orb(kit):
    for target, made in (((), "hand1"), ((ItemCells.of_slot("hand2"),), "hand2")):
        world = field(kit, "scroll_enchant_weapon", hand1="yew_wand", hand2="yew_orb")
        assert kit.perform(world, "use", 0, *target) is not None
        slots = world.player.equipment.slots
        assert [slot for slot, key in slots.items() if key.endswith("+1")] == [made]
    alone = field(kit, "scroll_enchant_weapon", hand2="yew_orb")
    kit.perform(alone, "use", 0)
    assert alone.player.equipment.slots["hand2"] == "yew_orb+1"
    shield = field(kit, "scroll_enchant_weapon", hand1="yew_wand", hand2="steel_buckler")
    assert kit.perform(shield, "use", 0, ItemCells.of_slot("hand2")) is None


def click(controller: InventoryController, rect: pygame.Rect) -> None:
    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center)
    controller.handle_event(event, 0)


def test_the_bag_screen_asks_for_both_items(kit):
    world = field(
        kit, "scroll_transfer", "iron_sword@awakened2.dueling", "steel_mace", hand1="steel_sword"
    )
    layout = InventoryLayout(len(world.player.inventory.cells))
    controller = InventoryController(Host(kit, world), layout)
    controller.use(0)
    assert controller.choices() == (1,)
    click(controller, layout.bag_rect(2))
    assert controller.picked == ()
    click(controller, layout.bag_rect(1))
    assert controller.choices() == (ItemCells.of_slot("hand1"),)
    click(controller, layout.slot_rect("hand1"))
    assert controller.pick_for is None
    assert world.player.equipment.slots["hand1"] == "steel_sword@awakened3.dueling"


def test_cancelling_a_pick_keeps_everything(kit):
    world = field(kit, "scroll_enchant_weapon", hand1="yew_wand", hand2="yew_orb")
    world.identification.learn("scroll_enchant_weapon")
    controller = InventoryController(Host(kit, world), InventoryLayout(20))
    controller.use(0)
    assert len(controller.choices()) == 2
    controller.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE), 0)
    assert controller.pick_for is None
    assert world.player.inventory.cells[0] == "scroll_enchant_weapon"
