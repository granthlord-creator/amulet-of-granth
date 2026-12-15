"""
Classes or Structs:
    StatsSystem: Computes derived stats, speed and action times for any entity.

Purpose:
    This module turns base attributes, level, gear, enchantments and buffs into final numbers.
    It also answers how long a move or an attack takes for players and monsters alike.
    Every rule that needs a total asks this system instead of adding numbers itself.

Description:
    StatsSystem reads the ProgressionComponent and EquipmentComponent of the player.
    The best weapon counts fully, a second weapon adds half, and the slowest weapon sets the swing
    time.
    Monsters use their template for speed and swing time and their components for health and
    defence.
"""

from __future__ import annotations

from aog.content.monster_template import MonsterTemplate
from aog.core.item_key import ItemKey
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.systems.constants import (
    BASE_CRIT,
    BASE_HP,
    BASE_SAND,
    BLEED_PCT,
    FIRE_ELEMENTAL_BONUS,
    HASTE_SPEED,
    HP_PER_VIT,
    MAX_CRIT,
    MAX_DODGE,
    MIGHT_DAMAGE,
    MIN_REGEN_EVERY,
    MIN_SPEED,
    OTHER_ELEMENTAL_BONUS,
    REGEN_EVERY,
    SLOTH_SPEED,
    STONESKIN_DEFENSE,
)
from aog.systems.derived_stats import DerivedStats


class StatsSystem(BaseSystem):
    def derive(self, player: Entity) -> DerivedStats:
        assert player.progression is not None and player.equipment is not None
        normal_speed = self._content.progression.normal_speed
        stats = dict(player.progression.stats)
        defense = max_hp = elemental = sand = lifesteal = thorns = regen = 0
        weapons: list[tuple[int, int]] = []
        procs: list[str] = []
        for key in player.equipment.slots.values():
            item = self._content.item(key)
            parsed = ItemKey.parse(key)
            element = parsed.element or item.element
            lifesteal += item.lifesteal
            thorns += item.thorns
            regen += item.regen
            for stat, value in item.stats.items():
                stats[stat] = stats.get(stat, 0) + value
            defense += item.defense
            max_hp += item.max_hp
            elemental += item.elemental
            sand += item.sand
            if item.kind == "weapon":
                weapons.append((item.attack + parsed.plus, item.attack_time))
            else:
                defense += parsed.plus
            if element:
                procs.append(element)
                elemental += FIRE_ELEMENTAL_BONUS if element == "fire" else OTHER_ELEMENTAL_BONUS
        buffs = player.status.buffs
        if "haste" in buffs:
            stats["spd"] = stats.get("spd", normal_speed) + HASTE_SPEED
        if "sloth" in buffs:
            stats["spd"] = stats.get("spd", normal_speed) - SLOTH_SPEED
        if "stoneskin" in buffs:
            defense += STONESKIN_DEFENSE
        weapons.sort(key=lambda w: w[0], reverse=True)
        weapon = (weapons[0][0] + sum(a // 2 for a, _ in weapons[1:])) if weapons else 1
        if "might" in buffs:
            weapon += MIGHT_DAMAGE
        attack_time = max((t for _, t in weapons), default=100)
        strength, vit, dex, intel = (max(0, stats.get(s, 0)) for s in ("str", "vit", "dex", "int"))
        phys = weapon + strength // 2
        hp_per_level = self._content.progression.hp_per_level
        return DerivedStats(
            strength=strength,
            vitality=vit,
            dexterity=dex,
            intelligence=intel,
            speed=max(MIN_SPEED, stats.get("spd", normal_speed)),
            max_hp=BASE_HP
            + HP_PER_VIT * vit
            + hp_per_level * (player.progression.level - 1)
            + max_hp,
            weapon=weapon,
            attack_time=attack_time,
            phys_min=phys,
            phys_max=phys + 2,
            elemental=intel // 2 + elemental,
            defense=defense,
            crit=min(MAX_CRIT, BASE_CRIT + dex),
            dodge=min(MAX_DODGE, dex * 3 // 2),
            max_sand=BASE_SAND + sand,
            procs=tuple(procs),
            lifesteal=lifesteal,
            thorns=thorns,
            regen_every=max(MIN_REGEN_EVERY, REGEN_EVERY // (1 + regen)),
        )

    def max_hp(self, entity: Entity) -> int:
        return self.derive(entity).max_hp if entity.is_player else entity.health.base_max_hp

    def defense(self, entity: Entity) -> int:
        return self.derive(entity).defense if entity.is_player else entity.combat.base_defense

    def speed(self, entity: Entity) -> int:
        if entity.is_player:
            return self.derive(entity).speed
        return self._template(entity).speed

    def move_time(self, entity: Entity) -> int:
        return 1000 // max(1, self.speed(entity))

    def attack_time(self, entity: Entity) -> int:
        if entity.is_player:
            pct = self.derive(entity).attack_time
        else:
            pct = self._template(entity).attack_time
        return self.move_time(entity) * pct // 100

    def bleed_damage(self, entity: Entity) -> int:
        bleed = entity.status.bleed
        return max(1, self.max_hp(entity) * BLEED_PCT * bleed // 100) if bleed else 0

    def clamp_hp(self, entity: Entity) -> None:
        entity.health.hp = min(entity.health.hp, self.max_hp(entity))

    def _template(self, entity: Entity) -> MonsterTemplate:
        assert entity.monster is not None
        return self._content.monsters[entity.monster.kind]
