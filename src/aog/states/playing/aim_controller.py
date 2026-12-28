"""
Classes or Structs:
    AimController: Runs mouse aiming for spells, ranged shots and class abilities.

Purpose:
    This module handles everything between choosing an aimed action and firing it.
    It starts aiming, previews the tile under the mouse, and confirms or cancels the aim.
    Keeping it apart from PlayerController keeps both small and focused.

Description:
    AimController holds the current TargetRequest and asks the matching targeting provider.
    SpellRegistry, RangedSystem and AbilityRegistry are the three TargetingProviders.
    Confirming sends the fitting command, or asks for a place after an enemy was chosen.
"""

from __future__ import annotations

from dataclasses import replace

from aog.commands.base_command import BaseCommand
from aog.commands.cast_spell_command import CastSpellCommand
from aog.commands.fire_ranged_command import FireRangedCommand
from aog.commands.move_command import MoveCommand
from aog.commands.send_echo_command import SendEchoCommand
from aog.commands.throw_brew_command import ThrowBrewCommand
from aog.commands.use_ability_command import UseAbilityCommand
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.rendering.constants import GREY
from aog.states.playing.game_session import GameSession
from aog.states.playing.map_cursor import MapCursor
from aog.states.playing.target_request import (
    ABILITY_TARGET,
    ECHO_TARGET,
    FIRE_TARGET,
    SPELL_TARGET,
    STRIKE_TARGET,
    TargetRequest,
)
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_two_step_ability import BaseTwoStepAbility
from aog.systems.game_rules import GameRules
from aog.systems.ranged.ranged_system import FIRE_SLOT
from aog.systems.targeting.target_preview import TargetPreview
from aog.systems.targeting.targeting_provider_protocol import TargetingProviderProtocol

AUTO_AIM_RANGE = 30
ECHO_HINT = "click a tile, or let it choose with Esc"


class AimController:
    def __init__(self, session: GameSession) -> None:
        self._s = session
        self.request: TargetRequest | None = None
        self.cursor = MapCursor(session)

    def begin_spell(self, key: str) -> None:
        spells, world = self._s.rules.spells, self._s.world
        spell = spells.get(key)
        reason = spells.unavailable(world, world.player, key)
        if spell is None or reason is not None:
            self._s.refuse(reason or "Unknown spell", GREY)
            return
        template = spells.template(key)
        if template is not None and template.is_self_cast:
            if not self._s.act(CastSpellCommand(key, *world.player.position.point)):
                self._s.refuse("Can't cast that now", GREY)
            return
        self.request = TargetRequest(SPELL_TARGET, key, spell.display_name)

    def begin_ability(self, key: str, bag_index: int | None = None, label: str = "") -> None:
        abilities, world = self._s.rules.abilities, self._s.world
        ability = abilities.get(key)
        reason = abilities.unavailable(world, world.player, key)
        if ability is None or reason is not None:
            self._s.refuse(reason or "Unknown ability", GREY)
            return
        self.request = TargetRequest(
            ABILITY_TARGET, key, label or ability.display_name, bag_index, hint=self._hint(key)
        )

    def _hint(self, key: str) -> str:
        """What to click first, for abilities that need an enemy and then a place."""
        world = self._s.world
        choosing = self._s.rules.abilities.needs_source(world, world.player, key)
        return "choose who" if choosing else ""

    def _choose_source(self, request: TargetRequest, tile: Point) -> Point | None:
        """Take the first of two clicks; returns the enemy when nothing else is left to ask."""
        ability, world = self._s.rules.abilities.get(request.key), self._s.world
        assert isinstance(ability, BaseTwoStepAbility)
        if ability.finished(world, tile):
            return tile
        victim = world.blocker_at(*tile)
        label = f"{request.label} the {victim.name}" if victim is not None else request.label
        self.request = replace(request, source=tile, label=label, hint="choose where")
        return None

    @staticmethod
    def _provider(rules: GameRules, kind: str) -> TargetingProviderProtocol:
        if kind == ABILITY_TARGET:
            return rules.abilities
        if kind == STRIKE_TARGET:
            return rules.reach
        if kind == ECHO_TARGET:
            return rules.echoes
        return rules.ranged if kind == FIRE_TARGET else rules.spells

    def _command(self, request: TargetRequest, tile: Point) -> BaseCommand:
        if request.bag_index is not None:
            return ThrowBrewCommand(request.bag_index, *tile)
        if request.kind == ABILITY_TARGET:
            return UseAbilityCommand(request.key, *tile, *(request.source or ()))
        if request.kind == FIRE_TARGET:
            return FireRangedCommand(*tile)
        if request.kind == ECHO_TARGET:
            return SendEchoCommand(*tile)
        if request.kind == STRIKE_TARGET:
            world = self._s.world
            return MoveCommand(*self._s.rules.reach.step(world.player, tile))
        return CastSpellCommand(request.key, *tile)

    def begin_fire(self) -> None:
        ranged, world = self._s.rules.ranged, self._s.world
        label = ranged.fire_label(world.player)
        reason = ranged.unavailable(world, world.player)
        if label is None or reason is not None:
            self._s.refuse(reason or "No ranged weapon", GREY)
            return
        self.request = TargetRequest(FIRE_TARGET, FIRE_SLOT, label)

    def begin_strike(self) -> None:
        """Let the player choose among several enemies that the weapon reaches."""
        self.request = TargetRequest(STRIKE_TARGET, STRIKE_TARGET, "Strike")

    def begin_echo(self, turns: int) -> None:
        """After a rewind, ask where the Echo should go, if it is one that takes orders."""
        self.request = None
        kind, world = self._s.rules.echoes.kind_of(self._s.world), self._s.world
        label = kind.question(world) if turns and world.player.alive else ""
        if label:
            self.request = TargetRequest(ECHO_TARGET, ECHO_TARGET, label, hint=ECHO_HINT)

    @property
    def sends_echo(self) -> bool:
        return self.request is not None and self.request.kind == ECHO_TARGET

    def foes(self) -> list[Entity]:
        """Everyone worth aiming at, the nearest first."""
        world, player = self._s.world, self._s.world.player
        if self.request is not None and self.request.kind == STRIKE_TARGET:
            return self._s.rules.reach.foes(world, player)
        seen = AbilityTargeting.visible_within(world, player, AUTO_AIM_RANGE)
        return sorted(seen, key=lambda m: (m.position.distance_to(player.position), m.eid))

    def spots(self) -> list[Point]:
        return [foe.position.point for foe in self.foes()]

    def target_preview(self, tile: Point) -> TargetPreview | None:
        request = self.request
        if request is None:
            return None
        rules, world = self._s.rules, self._s.world
        if request.source is not None:
            return rules.abilities.preview(
                world, world.player, request.key, tile, request.source
            )
        provider = self._provider(rules, request.kind)
        return provider.preview(world, world.player, request.key, tile)

    def confirm_target(self, tile: Point) -> None:
        request = self.request
        if request is None:
            return
        preview = self.target_preview(tile)
        if preview is not None and not preview.valid:
            self._s.refuse(preview.reason or "Can't aim there", GREY)
            return
        world, abilities = self._s.world, self._s.rules.abilities
        if request.kind == ABILITY_TARGET and abilities.needs_source(
            world, world.player, request.key, request.source
        ):
            source = self._choose_source(request, tile)
            if source is None:
                return
            request = replace(request, source=source)
        if self._s.act(self._command(request, tile)):
            self.request = None
        else:
            self._s.refuse("Can't aim there", GREY)

    def confirm_nearest(self) -> None:
        """Aim at the nearest visible enemy, the keyboard shortcut while targeting."""
        world = self._s.world
        if self.sends_echo:
            self.cancel()  # The Echo chooses the best place itself.
            return
        if self.request is not None and self.request.kind == ABILITY_TARGET:
            request = self.request
            tile = self._s.rules.abilities.auto_tile(
                world, world.player, request.key, request.source
            )
            if tile is None:
                self._s.refuse("Nothing to aim at", GREY)
            else:
                self.confirm_target(tile)
            return
        spots = self.spots()
        if not spots:
            self._s.refuse("No enemies in sight", GREY)
        else:
            self.confirm_target(spots[0])

    def cancel(self) -> None:
        self.request = None

    def fire_at(self, tile: Point) -> None:
        """Clicking a distant enemy with a launcher ready shoots it straight away."""
        label = self._s.rules.ranged.fire_label(self._s.world.player)
        if label is None:
            return
        self.request = TargetRequest(FIRE_TARGET, FIRE_SLOT, label)
        self.confirm_target(tile)
        self.request = None
