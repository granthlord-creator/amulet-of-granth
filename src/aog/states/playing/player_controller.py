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
from aog.commands.make_potion_command import MakePotionCommand
from aog.commands.move_command import MoveCommand
from aog.commands.pick_up_command import PickUpCommand
from aog.commands.rest_command import RestCommand
from aog.commands.take_stairs_command import TakeStairsCommand
from aog.commands.use_ability_command import UseAbilityCommand
from aog.commands.use_item_command import UseItemCommand
from aog.commands.wait_command import WaitCommand
from aog.commands.use_portal_command import UsePortalCommand
from aog.core.types import Color, Point
from aog.ecs.world import World
from aog.input.constants import REWIND_HOLD_DELAY
from aog.rendering.constants import GREY, RED
from aog.states.playing.aim_controller import AimController
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.floor_atlas import FloorAtlas
from aog.states.playing.game_session import GameSession
from aog.states.playing.shop_visit import ShopVisit
from aog.states.playing.target_request import TargetRequest
from aog.states.playing.travel_planner import TravelPlanner
from aog.states.playing.voyage import Voyage
from aog.systems.crafts.brew_rules import BOMB_KEY
from aog.systems.faith.constants import LOUD_NOISE
from aog.systems.game_rules import GameRules
from aog.systems.travel_rules import TravelRules
from aog.ui.brew_picker_panel import BrewOption, BrewPickerPanel
from aog.ui.closed_place import ClosedPlace
from aog.ui.hotbar_powers import HotbarPowers
from aog.ui.travel.known_floor import KnownFloor, KnownPlace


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
        self.map_spot: Point | None = None
        self.looking = False
        self.altar_open = False
        self._dared: tuple[str, int] | None = None
        self.settings_open = False
        self.travel = TravelPlanner(session)
        self.voyage = Voyage(session, autopilot, self.travel)
        self.shop = ShopVisit(session, autopilot, self.travel)
        self._atlas = FloorAtlas(session)
        self.travel_open = False
        self.known_floors: tuple[KnownFloor, ...] = ()
        self.way_back: KnownPlace | None = None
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

    def leave_screens(self) -> None:
        """Close everything that is open over the map and stop aiming."""
        self.release_keys()
        self.inventory_open = self.spellbook_open = self.map_open = False
        self.travel_open = False
        self.shop.close()
        self.brew_options, self.blink_for = (), None
        self.aim.cancel()
        self.stop_looking()

    def act(self, command: BaseCommand) -> bool:
        if self._holds_back(command.warning(self.world, self.rules)):
            return True
        return self.session.act(command)

    def _holds_back(self, deed: str) -> bool:
        """Ask once before the deed that the hero's god can't forgive; a second try does it."""
        god = self.rules.faith.hates(self.world, deed)
        dare = (deed, self.session.timeline.revision)
        if god is None or self._dared == dare:
            return False
        self._dared = dare
        self.flash(f"{god} hates that! Again to do it", RED)
        return True

    def flash(self, text: str, color: Color) -> None:
        self.session.refuse(text, color)

    def rewind(self) -> None:
        if self.session.rewind():
            self.voyage.cancel()
            self.shop.close()
            self.autopilot.path.clear()
            self.aim.begin_echo(self.session.timeline.echo_turns)

    def hold_rewind(self, held: bool) -> None:
        """Pressing the key rewinds at once, and keeping it down goes on after a moment."""
        if held:
            self.rewind()
            self.rewind_timer = REWIND_HOLD_DELAY
        self.rewind_held = held

    def rest(self) -> None:
        reason = self.rules.rests.refusal(self.world, self.session.timeline.dreams)
        if reason is not None:
            self.flash(reason, GREY)
        elif self.act(RestCommand()):
            self.autopilot.path.clear()

    def hotbar_powers(self) -> HotbarPowers:
        """The abilities and memorized spells, in the rows the player's settings ask for."""
        rules, player = self.rules, self.world.player
        return HotbarPowers(
            ClosedPlace.bar(rules, player),
            rules.spells.hotbar_keys(player),
            self.session.settings.spells_first,
        )

    def use_number(self, number: int, shifted: bool) -> None:
        """Use the power on a number key, counted from zero."""
        power = self.hotbar_powers().at(number, shifted)
        if power is not None:
            self.use_slot(power)

    def use_slot(self, slot_id: str) -> None:
        abilities, level = self.rules.abilities, ClosedPlace.level(slot_id)
        if level is not None:
            self.flash(f"Opens at level {level}", GREY)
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
                self.brew_options = BrewPickerPanel.recipes(self.world, self.rules, slot_id)
                if not self.brew_options:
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
        elif slot_id == "travel":
            self.open_travel()

    def _begin_ability(self, key: str) -> None:
        """Start aiming, but let an Alchemist with potions choose one for the bomb first."""
        if self.rules.abilities.get(key).loud and self._holds_back(LOUD_NOISE):
            return
        if key == BOMB_KEY:
            self.brew_options = BrewPickerPanel.options(self.world, self.rules)
        if not self.brew_options:
            self.aim.begin_ability(key)

    def pick_brew(self, row: int) -> None:
        if not 0 <= row < len(self.brew_options):
            return
        option, self.brew_options = self.brew_options[row], ()
        if option.ability != BOMB_KEY:
            if not self.act(MakePotionCommand(option.ability, option.icon)):
                self.flash("Your bag is full", GREY)
            return
        label = f"Bomb with {option.name}" if option.bag_index is not None else option.name
        self.aim.begin_ability(BOMB_KEY, option.bag_index, label)

    def pick_up(self) -> None:
        if self.world.player.position.point not in self.world.floor_items:
            self.flash("Nothing here", GREY)
        elif not self.act(PickUpCommand()):
            self.flash("Bag is full!", RED)

    def take_stairs(self) -> None:
        position = self.world.player.position
        if self.world.game_map.is_stairs(position.x, position.y):
            self.act(TakeStairsCommand())
        else:
            self.flash("No stairs here", GREY)

    def use_stairs(self) -> None:
        """Take the stairs underfoot, or walk to the stairs down once they are known."""
        position = self.world.player.position
        if position.point in self.world.portals:
            self.act(UsePortalCommand())
            return
        if self.pray():
            return
        if not self.world.game_map.is_stairs(position.x, position.y) and self.shop.open_here():
            return
        if self.world.game_map.is_stairs(position.x, position.y):
            self.take_stairs()
            return
        stairs = self.travel.way_out()
        if stairs is None:
            self.flash("No stairs down found yet", GREY)
        else:
            self._walk(self.travel.path_to(stairs))

    def step(self, dx: int, dy: int) -> None:
        """One step with the keyboard; walking into a merchant starts to trade."""
        player = self.world.player.position
        if (player.x + dx, player.y + dy) in self.world.shops and self.shop.open_here():
            self.release_keys()
        else:
            self.act(MoveCommand(dx, dy))

    def pray(self) -> bool:
        """Open the window of the altar underfoot; False when there is none."""
        if self.rules.faith.altar_here(self.world) is None:
            return False
        self.release_keys()
        self.altar_open = True
        return True

    def walk_to(self, tile: Point) -> None:
        """Walk to exactly this tile."""
        if self.world.player.alive and tile != self.world.player.position.point:
            self._walk(self.travel.path_to(tile))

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
        foes = self.rules.reach.foes(self.world, self.world.player)
        if foes:
            self._strike(foes[0].position.point)
            return
        decision = self._attack.decide(self.world)
        if decision is None:
            self.flash("No enemies in sight", GREY)
        else:
            self.act(MoveCommand(*decision.direction))

    def _strike(self, tile: Point) -> None:
        self.act(MoveCommand(*self.rules.reach.step(self.world.player, tile)))

    def use_weapon(self) -> None:
        """Shoot, or strike as far as the weapon reaches, but never take a step."""
        if self.rules.ranged.fire_label(self.world.player) is not None:
            self.release_keys()
            self.aim.begin_fire()
            return
        foes = self.rules.reach.foes(self.world, self.world.player)
        if not foes:
            self.flash("No enemy in your weapon's reach", GREY)
        elif len(foes) == 1:
            self._strike(foes[0].position.point)
        else:
            self.release_keys()
            self.aim.begin_strike()

    def look_spots(self) -> list[Point]:
        """Enemies first, then items and stairs the player knows of, each from near to far."""
        world, explored = self.world, self.session.explored
        stairs = (world.game_map.stairs_down, world.game_map.stairs_up)
        marks = [spot for spot in (*world.floor_items, *stairs) if spot and explored[spot]]
        here = world.player.position
        marks.sort(key=lambda s: (max(abs(s[0] - here.x), abs(s[1] - here.y)), s))
        return [*self.aim.spots(), *marks]

    def look(self) -> None:
        self.release_keys()
        self.looking = True
        self.aim.cursor.put((self.aim.spots() or [self.world.player.position.point])[0])

    def stop_looking(self) -> None:
        self.looking = False
        self.aim.cursor.hide()

    def open_map(self) -> None:
        self.release_keys()
        self.map_open, self.map_spot = True, None

    def open_travel(self) -> None:
        """Show every known floor; a walk that is under way ends here."""
        self.release_keys()
        self.autopilot.reset()
        self.known_floors, self.way_back = self._atlas.floors(), None
        origin = self.voyage.origin
        if origin is not None and origin[0] != self.world.floor:
            floor, spot = origin
            label = f"Back to where you were on {self.world.content.place_name(floor)}"
            self.way_back = self._atlas.place(floor, spot, label)
        self.travel_open = True

    def travel_refusal(self) -> str | None:
        return TravelRules.refusal(self.world)

    def set_out(self, place: KnownPlace | None) -> None:
        """Begin a trip to a place from the travel window."""
        if place is None or (place.spot is None and place.floor == self.world.floor):
            return
        reason = self.travel_refusal()
        if reason is None and not place.reachable:
            reason = "No known way there"
        self.travel_open = False
        if reason is not None:
            self.flash(reason, GREY)
        else:
            self.voyage.begin(place)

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
            elif not self.pray():
                self.act(WaitCommand())
            return
        if tile in world.shops and self.session.explored[tile]:
            if not self.shop.call_on(tile):
                self.flash("No known way there", GREY)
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
