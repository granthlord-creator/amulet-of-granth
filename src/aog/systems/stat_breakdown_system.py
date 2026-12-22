"""
Classes or Structs:
    StatBreakdownSystem: System that splits every character number into its sources.

Purpose:
    This module answers which part of a number comes from class, levels, gear or magic.
    The character sheet, the class screen and tooltips all read from it.
    A new kind of source, such as a race, only has to be added here and in StatSource.

Description:
    The system collects sources with the same rules as StatsSystem and compares the sums.
    StatsSystem stays the only authority, and any limit it applies is listed as its own source.
    Reading a breakdown never changes the player, so it is safe to call every frame.
"""

from __future__ import annotations

from aog.content.constants import STAT_NAMES, STATS
from aog.content.content_registry import ContentRegistry
from aog.core.item_key import ItemKey
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.constants import (
    BASE_CRIT,
    BASE_HP,
    BASE_SAND,
    BUFFS,
    FIRE_ELEMENTAL_BONUS,
    HASTE_SPEED,
    HP_PER_VIT,
    MIGHT_DAMAGE,
    OTHER_ELEMENTAL_BONUS,
    SLOTH_SPEED,
    STONESKIN_DEFENSE,
)
from aog.systems.item_naming_system import ItemNamingSystem
from aog.systems.stat_source import (
    ATTRIBUTE,
    BASE,
    CLASS,
    GEAR,
    LEVEL,
    MAGIC,
    StatBreakdown,
    StatSource,
)
from aog.systems.stats_system import StatsSystem

COMBAT_STATS: tuple[str, ...] = (
    "max_hp",
    "damage",
    "elemental",
    "defense",
    "crit",
    "dodge",
    "attack_time",
    "max_sand",
)


class StatBreakdownSystem(BaseSystem):
    def __init__(
        self, content: ContentRegistry, stats: StatsSystem, naming: ItemNamingSystem
    ) -> None:
        super().__init__(content)
        self._stats = stats
        self._naming = naming

    def breakdown(self, world: World, key: str) -> StatBreakdown:
        """The sources of an attribute such as str, or of one of COMBAT_STATS."""
        player = world.player
        derived = self._stats.derive(player)
        if key in STATS:
            total, sources = derived.attribute(key), self._attribute(world, player, key)
        else:
            total = derived.phys_min if key == "damage" else getattr(derived, key)
            sources = getattr(self, f"_{key}")(world, player)
        return self._balanced(total, sources)

    @staticmethod
    def _balanced(total: int, sources: list[StatSource]) -> StatBreakdown:
        kept = [source for source in sources if source.amount]
        gap = total - sum(source.amount for source in kept)
        if gap:
            kept.append(StatSource(BASE, "Limit reached", gap))
        return StatBreakdown(total, tuple(kept))

    def level_gains(self, class_key: str, level: int) -> dict[str, int]:
        """Attribute points a class has gained from levels alone."""
        cycle = self._content.classes[class_key].level_stats or ("vit",)
        gains = dict.fromkeys(STATS, 0)
        for step in range(level - 1):
            gains[cycle[step % len(cycle)]] += 1
        return gains

    def _attribute(self, world: World, player: Entity, key: str) -> list[StatSource]:
        progress = player.progression
        template = self._content.classes[progress.class_key]
        innate = template.stats.get(key, 0)
        levels = self.level_gains(progress.class_key, progress.level)[key]
        lasting = progress.stats.get(key, 0) - innate - levels
        sources = [
            StatSource(CLASS, f"{template.name} class", innate),
            StatSource(LEVEL, "Level-ups", levels),
            *self._gear(world, player, lambda item, _: item.stats.get(key, 0)),
            StatSource(MAGIC, "Lasting magic", lasting),
        ]
        if key == "spd":
            sources += self._buff(player, "haste", HASTE_SPEED)
            sources += self._buff(player, "sloth", -SLOTH_SPEED)
        return sources

    def _gear(self, world: World, player: Entity, amount) -> list[StatSource]:
        """One source per worn item; amount maps an item and its parsed key to a number."""
        return [
            StatSource(
                GEAR,
                self._naming.name(world, key),
                amount(self._content.item(key), ItemKey.parse(key)),
            )
            for key in player.equipment.slots.values()
        ]

    @staticmethod
    def _buff(player: Entity, key: str, amount: int) -> list[StatSource]:
        turns = player.status.buffs.get(key)
        if turns is None:
            return []
        return [StatSource(MAGIC, f"{BUFFS[key].display_name} ({turns} turns)", amount)]

    def _from_attribute(self, player: Entity, key: str, up: int, down: int = 1) -> StatSource:
        value = self._stats.derive(player).attribute(key)
        return StatSource(ATTRIBUTE, f"{STAT_NAMES[key]} {value}", value * up // down)

    def _max_hp(self, world: World, player: Entity) -> list[StatSource]:
        levels = self._content.progression.hp_per_level * (player.progression.level - 1)
        return [
            StatSource(BASE, "Everyone", BASE_HP),
            self._from_attribute(player, "vit", HP_PER_VIT),
            StatSource(LEVEL, "Level-ups", levels),
            *self._gear(world, player, lambda item, _: item.max_hp),
        ]

    def _damage(self, world: World, player: Entity) -> list[StatSource]:
        weapons = [
            source
            for source, key in zip(
                self._gear(world, player, lambda item, key: item.attack + key.plus),
                player.equipment.slots.values(),
            )
            if self._content.item(key).kind == "weapon"
        ]
        weapons.sort(key=lambda source: source.amount, reverse=True)
        sources = weapons[:1] or [StatSource(BASE, "Bare hands", 1)]
        sources += [
            StatSource(GEAR, f"{extra.label} (off hand, half)", extra.amount // 2)
            for extra in weapons[1:]
        ]
        sources.append(self._from_attribute(player, "str", 1, 2))
        return sources + self._buff(player, "might", MIGHT_DAMAGE)

    def _elemental(self, world: World, player: Entity) -> list[StatSource]:
        def amount(item, key: ItemKey) -> int:
            element = key.element or item.element
            if not element:
                return item.elemental
            fire = element == "fire"
            return item.elemental + (FIRE_ELEMENTAL_BONUS if fire else OTHER_ELEMENTAL_BONUS)

        return [self._from_attribute(player, "int", 1, 2), *self._gear(world, player, amount)]

    def _defense(self, world: World, player: Entity) -> list[StatSource]:
        def amount(item, key: ItemKey) -> int:
            return item.defense + (0 if item.kind == "weapon" else key.plus)

        return self._gear(world, player, amount) + self._buff(
            player, "stoneskin", STONESKIN_DEFENSE
        )

    def _crit(self, world: World, player: Entity) -> list[StatSource]:
        return [StatSource(BASE, "Everyone", BASE_CRIT), self._from_attribute(player, "dex", 1)]

    def _dodge(self, world: World, player: Entity) -> list[StatSource]:
        return [self._from_attribute(player, "dex", 3, 2)]

    def _attack_time(self, world: World, player: Entity) -> list[StatSource]:
        weapons = [
            StatSource(GEAR, self._naming.name(world, key), self._content.item(key).attack_time)
            for key in player.equipment.slots.values()
            if self._content.item(key).kind == "weapon"
        ]
        slowest = max(weapons, key=lambda source: source.amount, default=None)
        return [slowest or StatSource(BASE, "Bare hands", 100)]

    def _max_sand(self, world: World, player: Entity) -> list[StatSource]:
        return [
            StatSource(BASE, "Everyone", BASE_SAND),
            *self._gear(world, player, lambda item, _: item.sand),
        ]
