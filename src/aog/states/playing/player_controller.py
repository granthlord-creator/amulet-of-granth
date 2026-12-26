"""
Classes or Structs:
    PlayerController: Turns the player's intentions into commands and interface changes.

Purpose:
    This module holds every player action the keyboard, mouse and hotbar can trigger.
    It checks simple conditions first and explains refusals with a short floating message.
    It also keeps interface flags such as peek, help, the open bag and mouse targeting.

Description:
    PlayerController builds Command objects and sends them through the GameSession.
    It satisfies InventoryHostProtocol so the inventory screen can act through it.
    It runs on the main thread, and routes for clicks come from the TravelPlanner.
"""

from __future__ import annotations

from aog.ai.auto_attack_strategy import AutoAttackStrategy
from aog.commands.base_command import BaseCommand
from aog.commands.move_command import MoveCommand
from aog.commands.pick_up_command import PickUpCommand
from aog.commands.rest_command import RestCommand
from aog.commands.take_stairs_command import TakeStairsCommand
from aog.commands.use_ability_command import UseAbilityCommand
from aog.commands.use_item_command import UseItemCommand
from aog.commands.wait_command import WaitCommand
from aog.core.types import Color, Point
from aog.ecs.world import World
from aog.rendering.constants import GREY, RED
from aog.states.playing.aim_controller import AimController
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.game_session import GameSession
from aog.states.playing.target_request import TargetRequest
from aog.states.playing.travel_planner import TravelPlanner
from aog.systems.crafts.brew_rules import BOMB_KEY
from aog.systems.game_rules import GameRules
from aog.systems.ranged.ranged_system import FIRE_SLOT
from aog.ui.brew_picker_panel import BrewOption, BrewPickerPanel


class PlayerController:
    def __init__(
        self, session: GameSession, autopilot: AutoPilot, attack: AutoAttackStrategy
    ) -> None:
        self.session = session
        self.autopilot = autopilot
        self._attack = attack
        self.peek_held = False
        self.peek_toggle = False
        self.labels_held = False
        self.show_help = False
        self.paused = False
        self.inventory_open = False
        self.spellbook_open = False
        self.map_open = False
        self.settings_open = False
        self.travel = TravelPlanner(session)
        self.blink_for: int | None = None
        self.aim = AimController(session)
        self.brew_options: tuple[BrewOption, ...] = ()
        self.rewind_held = False
        self.rewind_timer = 0.0

    @property
    def world(self) -> World:
        return self.session.world

    @property
    def rules(self) -> GameRules:
        return self.session.rules

    @property
    def peek_active(self) -> bool:
        return self.peek_held or self.peek_toggle

    def release_keys(self) -> None:
        """Forget held keys, because their release goes to another screen."""
        self.peek_held = self.rewind_held = self.labels_held = False

    def act(self, command: BaseCommand) -> bool:
        return self.session.act(command)

    def flash(self, text: str, color: Color) -> None:
        self.session.refuse(text, color)

    def rewind(self) -> None:
        if self.session.rewind():
            self.autopilot.path.clear()

    def rest(self) -> None:
        reason = self.rules.rests.refusal(self.world, self.session.timeline.sand)
        if reason is not None:
            self.flash(reason, GREY)
        elif self.act(RestCommand()):
            self.autopilot.path.clear()

    def hotbar_keys(self) -> tuple[str, ...]:
        """Numbered hotbar slots: abilities, then memorized spells, then the fire slot."""
        rules, player = self.rules, self.world.player
        fire = (FIRE_SLOT,) if rules.ranged.fire_label(player) is not None else ()
        return rules.abilities.for_player(player) + rules.spells.hotbar_keys(player) + fire

    def use_ability_slot(self, index: int) -> None:
        keys = self.hotbar_keys()
        if 0 <= index < len(keys):
            self.use_slot(keys[index])

    def use_slot(self, slot_id: str) -> None:
        abilities = self.rules.abilities
        if slot_id == FIRE_SLOT:
            self.inventory_open = False
            self.release_keys()
            self.aim.begin_fire()
        elif self.rules.spells.get(slot_id) is not None:
            self.inventory_open = False
            self.release_keys()
            self.aim.begin_spell(slot_id)
        elif abilities.get(slot_id) is not None:
            reason = abilities.unavailable(self.world, self.world.player, slot_id)
            if reason is not None:
                self.flash(reason, GREY)
            elif abilities.get(slot_id).targeted:
                self.inventory_open = False
                self.release_keys()
                self._begin_ability(slot_id)
            else:
                self.act(UseAbilityCommand(slot_id))
        elif slot_id == "rewind":
            self.rewind()
        elif slot_id == "rest":
            self.rest()
        elif slot_id == "peek":
            self.peek_toggle = not self.peek_toggle
        elif slot_id == "bag":
            self.inventory_open = not self.inventory_open
            self.release_keys()
        elif slot_id == "spells":
            self.spellbook_open = not self.spellbook_open
            self.release_keys()

    def _begin_ability(self, key: str) -> None:
        """Start aiming, but let an Alchemist with potions choose one for the bomb first."""
        if key == BOMB_KEY:
            self.brew_options = BrewPickerPanel.options(self.world, self.rules)
        if not self.brew_options:
            self.aim.begin_ability(key)

    def pick_brew(self, row: int) -> None:
        if not 0 <= row < len(self.brew_options):
            return
        option, self.brew_options = self.brew_options[row], ()
        label = f"Bomb with {option.name}" if option.bag_index is not None else option.name
        self.aim.begin_ability(BOMB_KEY, option.bag_index, label)

    def pick_up(self) -> None:
        player = self.world.player
        if player.position.point not in self.world.floor_items:
            self.flash("Nothing here", GREY)
        elif player.inventory.first_free() < 0:
            self.flash("Bag is full!", RED)
        else:
            self.act(PickUpCommand())

    def take_stairs(self) -> None:
        position = self.world.player.position
        if self.world.game_map.is_stairs(position.x, position.y):
            self.act(TakeStairsCommand())
        else:
            self.flash("No stairs here", GREY)

    def use_stairs(self) -> None:
        """Take the stairs underfoot, or walk to the stairs down once they are known."""
        position = self.world.player.position
        if self.world.game_map.is_stairs(position.x, position.y):
            self.take_stairs()
            return
        stairs = self.travel.known_stairs_down()
        if stairs is None:
            self.flash("No stairs down found yet", GREY)
        else:
            self._walk(self.travel.path_to(stairs))

    def travel_to(self, tile: Point) -> None:
        """Walk to the best spot near a tile picked on a map."""
        if self.world.player.alive:
            self._walk(list(self.travel.route_near(tile)))

    def _walk(self, path: list[Point]) -> None:
        self.autopilot.exploring = False
        if path:
            self.autopilot.walk(path)
        elif not self.autopilot.path:
            self.flash("No known way there", GREY)

    @property
    def targeting(self) -> TargetRequest | None:
        return self.aim.request

    def auto_attack(self) -> None:
        if self.rules.ranged.fire_label(self.world.player) is not None:
            self.release_keys()
            self.aim.begin_fire()
            return
        decision = self._attack.decide(self.world)
        if decision is None:
            self.flash("No enemies in sight", GREY)
        else:
            self.act(MoveCommand(*decision.direction))

    def start_blink(self, bag_index: int) -> None:
        self.inventory_open = False
        self.blink_for = bag_index

    def blink_at(self, tile: Point) -> None:
        index, self.blink_for = self.blink_for, None
        if not self.act(UseItemCommand(index, *tile)):
            self.blink_for = index
            self.flash("Can't blink there", GREY)
        else:
            self.session.banner.hide()

    def cancel_blink(self) -> None:
        index, self.blink_for = self.blink_for, None
        self.session.banner.hide()
        if not self.rules.naming.is_known(self.world, self.world.player.inventory.cells[index]):
            self.act(UseItemCommand(index))

    def click_tile(self, tile: Point) -> None:
        world, (tx, ty) = self.world, tile
        if not world.player.alive or not world.game_map.in_bounds(tx, ty):
            return
        player = world.player.position
        if (tx, ty) == player.point:
            if (tx, ty) in world.floor_items:
                self.pick_up()
            elif world.game_map.is_stairs(tx, ty):
                self.take_stairs()
            else:
                self.act(WaitCommand())
            return
        target = world.blocker_at(tx, ty)
        if (
            target is not None
            and world.is_visible(tx, ty)
            and max(abs(tx - player.x), abs(ty - player.y)) > 1
            and self.rules.ranged.fire_label(world.player) is not None
        ):
            self.aim.fire_at(tile)
            return
        if target is not None and max(abs(tx - player.x), abs(ty - player.y)) == 1:
            self.act(MoveCommand(tx - player.x, ty - player.y))
            return
        self.autopilot.walk(self.travel.path_to(tile))
