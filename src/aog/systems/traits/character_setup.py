"""
Classes or Structs:
    CharacterSetup: Applies race and class traits that act once when a new run begins.

Purpose:
    This module finishes a new character after the world has been built.
    Alchemists start knowing every potion, and the Ashborn start with their first mutation.
    Doing it here keeps the world factory free of race and class knowledge.

Description:
    CharacterSetup satisfies the CharacterSetupProtocol that WorldFactory receives.
    It reads Modifiers from ModifierSystem and delegates mutations to PerkSystem.
    The mutation comes from the seeded random stream, so a seed always gives the same one.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.ecs.world import World
from aog.systems.traits.modifier_system import ModifierSystem
from aog.systems.traits.perk_system import PerkSystem


class CharacterSetup:
    def __init__(
        self, content: ContentRegistry, modifiers: ModifierSystem, perks: PerkSystem
    ) -> None:
        self._content = content
        self._modifiers = modifiers
        self._perks = perks

    def prepare(self, world: World) -> None:
        mods = self._modifiers.of(world.player)
        for key in self._content.consumable_keys:
            item = self._content.items[key]
            if item.familiar or (item.kind == "potion" and mods.has(mk.KNOW_POTIONS)):
                world.identification.learn(key)
        if mods.has(mk.MUTATIONS):
            self._perks.mutate(world)
