"""
Classes or Structs:
    CombatStatSources: Lists what feeds each combat number, such as Health or Damage.

Purpose:
    This module explains every combat number on the character sheet.
    Players asked which part comes from their race, class, perks, gear and attributes.
    Each method mirrors one rule of the StatsSystem and only names the pieces.

Description:
    CombatStatSources has one method per number and is looked up by name in a small table.
    Shared trait, gear and spell effect lookups come from the injected TraitSources.
    The breakdown tests compare the sums with the StatsSystem, so both always agree.
"""

from __future__ import annotations

from dataclasses import replace

from aog.content import modifier_keys as mk
from aog.content.constants import STAT_NAMES
from aog.content.content_registry import ContentRegistry
from aog.core.item_key import ItemKey
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.constants import (
    BASE_CRIT,
    BASE_HP,
    BASE_MANA,
    BASE_SAND,
    FIRE_ELEMENTAL_BONUS,
    FRAIL_HP_PER_TWO_VIT,
    HP_PER_VIT,
    MANA_PER_INT,
    MANA_PER_LEVEL,
    MARTIAL_DODGE,
    MIGHT_DAMAGE,
    OTHER_ELEMENTAL_BONUS,
    RAMPAGE_DEFENSE,
    STONE_SKIN_BASE,
    STONESKIN_DEFENSE,
)
from aog.systems.damage_scaling import DamageScaling
from aog.systems.faith.constants import TEMPER, TEMPER_DEFENSE
from aog.systems.faith.fresh_gear import FreshGear
from aog.systems.derived_stats import DerivedStats
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.systems.gear_traits.armour_traits import ArmourTraits
from aog.systems.ranged.ranged_system import RangedSystem
from aog.systems.stat_source import ATTRIBUTE, BASE, CLASS, GEAR, LEVEL, StatSource
from aog.systems.trait_sources import TraitSources
from aog.systems.traits.gear_defense import GearDefense
from aog.systems.traits.gear_profile import GearProfile

COMBAT_STATS: tuple[str, ...] = (
    "max_hp",
    "max_mana",
    "damage",
    "shot",
    "elemental",
    "defense",
    "crit",
    "dodge",
    "stealth",
    "attack_time",
    "max_sand",
)
MARTIAL_LABEL = "Martial arts"


class CombatStatSources:
    def __init__(
        self, content: ContentRegistry, traits: TraitSources, ranged: RangedSystem
    ) -> None:
        self._content = content
        self._traits = traits
        self._ranged = ranged

    def of(self, world: World, key: str, derived: DerivedStats) -> list[StatSource]:
        """The sources of one of COMBAT_STATS."""
        sources = getattr(self, f"_{key}")(world, world.player, derived)
        return self._moody(sources, derived) if key in ("damage", "shot") else sources

    @staticmethod
    def _moody(sources: list[StatSource], derived: DerivedStats) -> list[StatSource]:
        """Add what a Boastful, Jealous or Patient weapon changes at the very end."""
        plain = sum(source.amount for source in sources)
        change = SetupTraits.shown(plain, derived.mods) - plain
        return [*sources, StatSource(GEAR, "Trait of your weapon", change)]

    @staticmethod
    def _attribute(derived: DerivedStats, key: str, up: int, down: int = 1) -> StatSource:
        value = derived.attribute(key)
        return StatSource(ATTRIBUTE, f"{STAT_NAMES[key]} {value}", value * up // down)

    def _max_hp(self, world: World, player: Entity, d: DerivedStats) -> list[StatSource]:
        frail = self._traits.has(player, mk.FRAIL)
        vitality = (FRAIL_HP_PER_TWO_VIT, 2) if frail else (HP_PER_VIT, 1)
        levels = self._content.progression.hp_per_level * (player.progression.level - 1)
        sources = [
            StatSource(BASE, "Everyone", BASE_HP),
            self._attribute(d, "vit", *vitality),
            StatSource(LEVEL, "Level-ups", levels),
            *self._traits.gear(world, player, lambda item, _: item.max_hp),
        ]
        plain = sum(source.amount for source in sources)
        return sources + self._traits.steps(
            player, mk.MAX_HP_PCT, lambda pct: int(plain * (max(0, 100 + pct) / 100))
        )

    def _max_mana(self, world: World, player: Entity, d: DerivedStats) -> list[StatSource]:
        if self._traits.has(player, mk.BLOOD_MAGIC):
            return []
        return [
            StatSource(BASE, "Everyone", BASE_MANA),
            self._attribute(d, "int", MANA_PER_INT),
            StatSource(LEVEL, "Level-ups", MANA_PER_LEVEL * (player.progression.level - 1)),
            *self._traits.gear(world, player, lambda item, _: item.mana),
        ]

    def _damage(self, world: World, player: Entity, d: DerivedStats) -> list[StatSource]:
        sources = self._fists(world, player) if d.martial else self._weapons(world, player)
        sources += self._traits.buff(player, "might", MIGHT_DAMAGE)
        weapon = sum(source.amount for source in sources)
        if d.finesse:
            raised = DamageScaling.finesse(weapon, d.dexterity) - weapon
            label = f"{STAT_NAMES['dex']} {d.dexterity}"
            sources.append(StatSource(ATTRIBUTE, label, raised))
            if d.martial:
                fist = weapon + raised
                heavier = fist * (100 + d.mods.get(mk.FIST_WEIGHT)) // 100 - fist
                sources.append(StatSource(GEAR, "Weight of your gloves", heavier))
            return self._cut(player, sources, mk.WEAK_MELEE)
        raised = DamageScaling.melee(weapon, d.strength) - weapon
        sources.append(StatSource(ATTRIBUTE, f"{STAT_NAMES['str']} {d.strength}", raised))
        if not GearProfile.of(player, self._content).two_handed:
            return self._cut(player, sources, mk.WEAK_MELEE)
        keys = (mk.TWO_HAND_PENALTY, mk.TWO_HAND_CLUMSY, mk.WEAK_MELEE)
        return self._cut(player, sources, *keys)

    def _cut(self, player: Entity, sources: list[StatSource], *keys: str) -> list[StatSource]:
        """Add what each of these weaknesses takes away from everything before it."""
        for key in keys:
            plain = sum(source.amount for source in sources)
            sources += self._traits.steps(
                player, key, lambda pct, top=plain: max(1, top * max(0, 100 - pct) // 100)
            )
        return sources

    def _fists(self, world: World, player: Entity) -> list[StatSource]:
        return [
            *self._traits.mods(player, mk.MARTIAL_ARTS),
            *self._traits.gear(
                world, player, lambda item, key: item.fists + (key.plus if item.fists else 0)
            ),
        ]

    def _weapons(self, world: World, player: Entity) -> list[StatSource]:
        rows = self._traits.gear(world, player, lambda item, key: item.attack + key.plus)
        keys = list(player.equipment.slots.values())
        rows = [
            replace(row, amount=row.amount + self._fresh(player, key, row.amount))
            for row, key in zip(rows, keys)
        ]
        weapons = [
            row
            for row, key in zip(rows, keys)
            if self._content.item(key).kind == "weapon"
        ]
        weapons.sort(key=lambda source: source.amount, reverse=True)
        return (weapons[:1] or [StatSource(BASE, "Bare hands", 1)]) + [
            StatSource(GEAR, f"{extra.label} (off hand, half)", extra.amount // 2)
            for extra in weapons[1:]
        ]

    def _fresh(self, player: Entity, key: str, value: int) -> int:
        """What Gorrum's gift adds to a piece that is new."""
        return FreshGear.extra(player, self._traits.modifiers.of(player), key, value)

    def _shot(self, world: World, player: Entity, d: DerivedStats) -> list[StatSource]:
        loadout = self._ranged.loadout(player)
        launcher, ammo = loadout.launcher, loadout.ammo
        if launcher is None or ammo is None:
            return []
        plus = ItemKey.parse(loadout.launcher_key).plus
        base = launcher.ranged_attack + plus + ammo.ranged_attack
        raised = DamageScaling.shot(base, d.dexterity, launcher.launcher) - base
        return [
            StatSource(GEAR, launcher.name, launcher.ranged_attack + plus),
            StatSource(GEAR, ammo.name, ammo.ranged_attack),
            StatSource(ATTRIBUTE, f"{STAT_NAMES['dex']} {d.dexterity}", raised),
        ]

    def _elemental(self, world: World, player: Entity, d: DerivedStats) -> list[StatSource]:
        def amount(item, key: ItemKey) -> int:
            element = key.element or item.element
            if not element:
                return item.elemental
            fire = element == "fire"
            return item.elemental + (FIRE_ELEMENTAL_BONUS if fire else OTHER_ELEMENTAL_BONUS)

        sources = self._traits.gear(world, player, amount)
        plain = sum(source.amount for source in sources)
        return sources + self._traits.steps(
            player, mk.ELEMENTAL_PCT, lambda pct: max(0, plain * (100 + pct) // 100)
        )

    def _defense(self, world: World, player: Entity, d: DerivedStats) -> list[StatSource]:
        def amount(item, key: ItemKey) -> int:
            return GearDefense.of(item, key.plus)

        stone = STONE_SKIN_BASE + player.progression.level
        traits = self._traits
        sources = [
            *traits.mods(player, mk.DEFENSE),
            *traits.mods(player, mk.STONE_SKIN, stone),
            *traits.gear(world, player, amount),
            StatSource(GEAR, "Fresh Off the Anvil", self._fresh_armor(player)),
            *traits.buff(player, "stoneskin", STONESKIN_DEFENSE),
            *traits.buff(player, TEMPER, self._tempered(player)),
            *traits.buff(player, "rampage", -RAMPAGE_DEFENSE),
            *traits.buffs(player, lambda bonus: bonus.defense),
        ]
        plain = sum(source.amount for source in sources)
        extra = ArmourTraits.stubborn(d.mods, player.health.hp, d.max_hp, plain)
        return [*sources, StatSource(GEAR, "Stubborn", extra)] if extra else sources

    def _fresh_armor(self, player: Entity) -> int:
        worn = player.equipment.slots.values()
        armor = {k: GearDefense.of(self._content.item(k), ItemKey.parse(k).plus) for k in worn}
        return sum(self._fresh(player, key, armor[key]) for key in worn)

    @staticmethod
    def _tempered(player: Entity) -> int:
        return TEMPER_DEFENSE * player.faith.tempered if player.faith is not None else 0

    def _crit(self, world: World, player: Entity, d: DerivedStats) -> list[StatSource]:
        return [
            StatSource(BASE, "Everyone", BASE_CRIT),
            self._attribute(d, "dex", 1),
            *self._traits.mods(player, mk.CRIT),
            *self._traits.gear(world, player, lambda item, _: item.crit),
        ]

    def _dodge(self, world: World, player: Entity, d: DerivedStats) -> list[StatSource]:
        heavy = GearProfile.of(player, self._content).heavy_pieces
        return [
            self._attribute(d, "dex", 3, 2),
            *self._traits.mods(player, mk.DODGE),
            StatSource(CLASS, MARTIAL_LABEL, MARTIAL_DODGE if d.martial else 0),
            *self._traits.mods(player, mk.HEAVY_DODGE_PENALTY, -heavy),
        ]

    def _stealth(self, world: World, player: Entity, d: DerivedStats) -> list[StatSource]:
        noise = GearProfile.of(player, self._content).noise
        return [
            self._attribute(d, "dex", 1),
            *self._traits.mods(player, mk.STEALTH),
            *self._traits.gear(world, player, lambda item, _: item.stealth),
            StatSource(GEAR, "Heavy gear", -noise),
        ]

    def _attack_time(self, world: World, player: Entity, d: DerivedStats) -> list[StatSource]:
        if d.martial:
            return [StatSource(CLASS, MARTIAL_LABEL, d.attack_time)]
        rows = self._traits.gear(
            world, player, lambda item, _: item.attack_time if item.kind == "weapon" else 0
        )
        slowest = max(rows, key=lambda source: source.amount, default=None)
        if slowest is None or not slowest.amount:
            return [StatSource(BASE, "Bare hands", d.attack_time)]
        return [slowest]

    def _max_sand(self, world: World, player: Entity, d: DerivedStats) -> list[StatSource]:
        return [
            StatSource(BASE, "Everyone", BASE_SAND),
            *self._traits.mods(player, mk.SAND),
            *self._traits.gear(world, player, lambda item, _: item.sand),
        ]
