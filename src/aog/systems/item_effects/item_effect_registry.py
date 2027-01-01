"""
Classes or Structs:
    ItemEffectRegistry: Maps each consumable item key to its effect Strategy.

Purpose:
    This module wires every scroll and potion to the class that implements it.
    Item use looks up the effect by key instead of a long chain of if statements.
    Effects get their collaborators injected once, here.

Description:
    ItemEffectRegistry builds one instance of every BaseItemEffect subclass with its dependencies.
    Buff potions share TimedBuffEffect, and every spell tome gets a TomeEffect bound to its spell.
    The get method returns the effect for a consumable key.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.factories.gift_roller import GiftRoller
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.equipment_system import EquipmentSystem
from aog.systems.fov_system import FovSystem
from aog.systems.item_effects.acquirement_effect import AcquirementEffect
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.item_effects.blink_effect import BlinkEffect
from aog.systems.item_effects.elemental_enchant_effect import ElementalEnchantEffect
from aog.systems.item_effects.enchant_armor_effect import EnchantArmorEffect
from aog.systems.item_effects.enchant_weapon_effect import EnchantWeaponEffect
from aog.systems.item_effects.fear_effect import FearEffect
from aog.systems.item_effects.fog_effect import FogEffect
from aog.systems.item_effects.fortitude_effect import FortitudeEffect
from aog.systems.item_effects.healing_effect import HealingEffect
from aog.systems.item_effects.identify_effect import IdentifyEffect
from aog.systems.item_effects.mana_effect import ManaEffect
from aog.systems.item_effects.noise_effect import NoiseEffect
from aog.systems.item_effects.poison_cloud_effect import PoisonCloudEffect
from aog.systems.item_effects.poison_potion_effect import PoisonPotionEffect
from aog.systems.item_effects.purity_effect import PurityEffect
from aog.systems.item_effects.teleport_effect import TeleportEffect
from aog.systems.item_effects.timed_buff_effect import TimedBuffEffect
from aog.systems.item_effects.tome_effect import TomeEffect
from aog.systems.item_effects.transfer_effect import TransferEffect
from aog.systems.item_naming_system import ItemNamingSystem
from aog.systems.spells.spell_learning import SpellLearning
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.equipment_rules import EquipmentRules


class ItemEffectRegistry:
    def __init__(
        self,
        content: ContentRegistry,
        stats: StatsSystem,
        fov: FovSystem,
        naming: ItemNamingSystem,
        equipment: EquipmentSystem,
        afflictions: AfflictionSystem,
        gifts: GiftRoller,
        gear_rules: EquipmentRules,
    ) -> None:
        self._effects: dict[str, BaseItemEffect] = {
            "scroll_enchant_weapon": EnchantWeaponEffect(content, equipment, naming),
            "scroll_enchantment": ElementalEnchantEffect(content, naming),
            "scroll_enchant_armor": EnchantArmorEffect(content, naming, stats.modifiers),
            "scroll_transfer": TransferEffect(content, naming),
            "scroll_fear": FearEffect(afflictions),
            "scroll_poison": PoisonCloudEffect(afflictions),
            "scroll_acquirement": AcquirementEffect(gifts, gear_rules),
            "scroll_noise": NoiseEffect(),
            "scroll_fog": FogEffect(fov),
            "scroll_identify": IdentifyEffect(content, naming),
            "scroll_teleport": TeleportEffect(fov),
            "scroll_blink": BlinkEffect(fov),
            "potion_healing": HealingEffect(stats),
            "potion_mana": ManaEffect(stats),
            "potion_magic": TimedBuffEffect("arcane", stats.modifiers),
            "potion_purity": PurityEffect(stats),
            "potion_haste": TimedBuffEffect("haste", stats.modifiers),
            "potion_might": TimedBuffEffect("might", stats.modifiers),
            "potion_stoneskin": TimedBuffEffect("stoneskin", stats.modifiers),
            "potion_sloth": TimedBuffEffect("sloth", stats.modifiers),
            "potion_fortitude": FortitudeEffect(stats),
            "potion_poison": PoisonPotionEffect(),
        }
        learning = SpellLearning(content, stats.modifiers)
        for key, item in content.items.items():
            if item.kind == "tome" and item.teaches:
                self._effects[key] = TomeEffect(learning, item.teaches)

    def get(self, key: str) -> BaseItemEffect:
        return self._effects[key]
