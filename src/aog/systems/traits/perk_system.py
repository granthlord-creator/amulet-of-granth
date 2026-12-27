"""
Classes or Structs:
    PerkSystem: Rolls perk offers, applies chosen perks and grants demonic mutations.

Purpose:
    This module offers perks that shape a run, fitting the race, class or exact pairing.
    Offers on level-up are switched off until bosses hand perks out instead.
    Ashborn characters also gain a random mutation at the start and every few levels.

Description:
    PerkSystem draws offers from the world's seeded random stream, so replays and rewinds match.
    Pending offers wait in the world until a ChoosePerkCommand picks one of them.
    Applying a perk adds its stats once, keeps lost health in proportion and strips banned gear.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.content.perk_template import PerkTemplate
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.factories.max_hp_protocol import MaxHpProtocol
from aog.systems.constants import (
    BASE_PERK_CHOICES,
    LEVEL_UP_PERKS,
    MUTATION_EVERY_LEVELS,
    PERK_EVERY_LEVELS,
)
from aog.systems.traits.equipment_rules import EquipmentRules
from aog.systems.traits.modifier_system import ModifierSystem


class PerkSystem:
    def __init__(
        self,
        content: ContentRegistry,
        modifiers: ModifierSystem,
        health: MaxHpProtocol,
        equipment: EquipmentRules,
    ) -> None:
        self._content = content
        self._modifiers = modifiers
        self._health = health
        self._equipment = equipment

    def on_level(self, world: World, level: int) -> None:
        if LEVEL_UP_PERKS and level % PERK_EVERY_LEVELS == 0:
            self.roll_offer(world)
        if level % MUTATION_EVERY_LEVELS == 0:
            self.mutate(world)

    def roll_offer(self, world: World) -> None:
        player = world.player
        progression = player.progression
        assert progression is not None
        offered = {key for offer in world.perk_offers for key in offer}
        pool = [
            perk
            for perk in self._content.perks.values()
            if not perk.mutation
            and perk.key not in progression.perks
            and perk.key not in offered
            and perk.allowed_for(progression.race_key, progression.class_key)
        ]
        combos = sorted((p for p in pool if p.is_combo), key=lambda p: p.key)
        others = sorted((p for p in pool if not p.is_combo), key=lambda p: p.key)
        world.rng.shuffle(others)
        count = BASE_PERK_CHOICES + self._modifiers.of(player).get(mk.PERK_CHOICES)
        offer = tuple(p.key for p in (combos + others)[:count])
        if offer:
            world.perk_offers.append(offer)
            world.log("You can learn a new perk! Choose one.")

    def choose(self, world: World, key: str) -> bool:
        if not world.perk_offers or key not in world.perk_offers[0]:
            return False
        world.perk_offers.pop(0)
        self.apply(world, self._content.perks[key])
        return True

    def mutate(self, world: World) -> None:
        player = world.player
        assert player.progression is not None
        if not self._modifiers.of(player).has(mk.MUTATIONS):
            return
        owned = set(player.progression.perks)
        pool = sorted(k for k, p in self._content.perks.items() if p.mutation and k not in owned)
        if not pool:
            return
        perk = self._content.perks[pool[world.rng.randrange(len(pool))]]
        world.log(f"Your demon blood stirs. You grow {perk.name}!")
        self.apply(world, perk)

    def apply(self, world: World, perk: PerkTemplate) -> None:
        player = world.player
        assert player.progression is not None
        before = self._health.max_hp(player)
        player.progression.perks.append(perk.key)
        for stat, value in perk.stats.items():
            player.progression.stats[stat] = player.progression.stats.get(stat, 0) + value
        self._equipment.strip(world, player)
        self._rescale_health(player, before)
        world.log(f"{perk.name}: {perk.desc}.")

    def _rescale_health(self, player: Entity, before: int) -> None:
        after = self._health.max_hp(player)
        if after > before:
            player.health.hp += after - before
        player.health.hp = max(1, min(player.health.hp, after))
