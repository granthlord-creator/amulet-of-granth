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
    Confirming sends the command that fits the request, and self spells are cast at once.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand
from aog.commands.cast_spell_command import CastSpellCommand
from aog.commands.fire_ranged_command import FireRangedCommand
from aog.commands.use_ability_command import UseAbilityCommand
from aog.core.types import Point
from aog.rendering.constants import GREY
from aog.states.playing.game_session import GameSession
from aog.states.playing.target_request import (
    ABILITY_TARGET,
    FIRE_TARGET,
    SPELL_TARGET,
    TargetRequest,
)
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.game_rules import GameRules
from aog.systems.ranged.ranged_system import FIRE_SLOT
from aog.systems.targeting.target_preview import TargetPreview
from aog.systems.targeting.targeting_provider_protocol import TargetingProviderProtocol

AUTO_AIM_RANGE = 30


class AimController:
    def __init__(self, session: GameSession) -> None:
        self._s = session
        self.request: TargetRequest | None = None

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

    def begin_ability(self, key: str) -> None:
        abilities, world = self._s.rules.abilities, self._s.world
        ability = abilities.get(key)
        reason = abilities.unavailable(world, world.player, key)
        if ability is None or reason is not None:
            self._s.refuse(reason or "Unknown ability", GREY)
            return
        self.request = TargetRequest(ABILITY_TARGET, key, ability.display_name)

    @staticmethod
    def _provider(rules: GameRules, kind: str) -> TargetingProviderProtocol:
        if kind == ABILITY_TARGET:
            return rules.abilities
        return rules.ranged if kind == FIRE_TARGET else rules.spells

    @staticmethod
    def _command(request: TargetRequest, tile: Point) -> BaseCommand:
        if request.kind == ABILITY_TARGET:
            return UseAbilityCommand(request.key, *tile)
        if request.kind == FIRE_TARGET:
            return FireRangedCommand(*tile)
        return CastSpellCommand(request.key, *tile)

    def begin_fire(self) -> None:
        ranged, world = self._s.rules.ranged, self._s.world
        label = ranged.fire_label(world.player)
        reason = ranged.unavailable(world, world.player)
        if label is None or reason is not None:
            self._s.refuse(reason or "No ranged weapon", GREY)
            return
        self.request = TargetRequest(FIRE_TARGET, FIRE_SLOT, label)

    def target_preview(self, tile: Point) -> TargetPreview | None:
        request = self.request
        if request is None:
            return None
        rules, world = self._s.rules, self._s.world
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
        if self._s.act(self._command(request, tile)):
            self.request = None
        else:
            self._s.refuse("Can't aim there", GREY)

    def confirm_nearest(self) -> None:
        """Aim at the nearest visible enemy, the keyboard shortcut while targeting."""
        world = self._s.world
        if self.request is not None and self.request.kind == ABILITY_TARGET:
            tile = self._s.rules.abilities.auto_tile(world, world.player, self.request.key)
            if tile is None:
                self._s.refuse("Nothing to aim at", GREY)
            else:
                self.confirm_target(tile)
            return
        target = AbilityTargeting.nearest_visible(world, world.player, AUTO_AIM_RANGE)
        if target is None:
            self._s.refuse("No enemies in sight", GREY)
        else:
            self.confirm_target(target.position.point)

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
