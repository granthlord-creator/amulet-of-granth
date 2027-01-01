"""
Classes or Structs:
    StatsSystem: Computes derived stats, speed and action times for any entity.

Purpose:
    This module turns attributes, level, gear, race, class, perks and buffs into final numbers.
    It also answers maximum mana and how long a move or an attack takes for anyone.
    Every rule that needs a total asks this system instead of adding numbers itself.

Description:
    StatsSystem reads the player's progression and gear, then applies TraitStatRules for mods.
    The best weapon counts fully, a second weapon adds half, and the slowest one sets swing time.
    Monsters use their template for speed and swing time and their components for the rest.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.content.gear_rank_catalog import GearRankCatalog
from aog.content.monster_template import MonsterTemplate
from aog.core.item_key import ItemKey
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.systems.bosses.constants import ENRAGE_SPEED_PCT
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.constants import (
    BASE_CRIT,
    BASE_HP,
    BASE_MANA,
    BASE_SAND,
    BLEED_PCT,
    BUFF_BONUSES,
    DRUM_HASTE_PCT,
    ENCHANT_SPELL_POWER,
    FINESSE_STYLES,
    FIRE_ELEMENTAL_BONUS,
    HASTE_SPEED,
    MAX_CRIT,
    MANA_PER_INT,
    MANA_PER_LEVEL,
    MAX_DODGE,
    MIGHT_DAMAGE,
    MIN_SPEED,
    OTHER_ELEMENTAL_BONUS,
    SLOTH_SPEED,
    MONSTER_HASTE_PCT,
    MONSTER_SLOW_PCT,
    STONESKIN_DEFENSE,
)
from aog.systems.crafts.constants import SUNDER_DEFENSE_PCT, SUNDERED
from aog.systems.damage_scaling import DamageScaling
from aog.systems.derived_stats import DerivedStats
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.faith.constants import TEMPER, TEMPER_DEFENSE
from aog.systems.faith.fresh_gear import FreshGear
from aog.systems.gear_traits.armour_traits import ArmourTraits
from aog.systems.habits.constants import BATTERED, BROKEN_STAMP, FIST_WEIGHT_TIME
from aog.systems.habits.focus_habit import FocusHabit
from aog.systems.traits.gear_defense import GearDefense
from aog.systems.traits.gear_profile import GearProfile
from aog.systems.traits.modifier_system import ModifierSystem
from aog.systems.traits.resistance_rules import ResistanceRules
from aog.systems.traits.trait_stat_rules import TraitStatRules


class StatsSystem(BaseSystem):
    def __init__(self, content: ContentRegistry, modifiers: ModifierSystem | None = None) -> None:
        super().__init__(content)
        self.modifiers = modifiers or ModifierSystem(content)

    def derive(self, player: Entity) -> DerivedStats:
        assert player.progression is not None and player.equipment is not None
        normal_speed = self._content.progression.normal_speed
        stats = dict(player.progression.stats)
        defense = max_hp = elemental = sand = lifesteal = thorns = regen = stealth = 0
        block = crit = spell_power = fists = mana = 0
        weapons: list[tuple[int, int, bool]] = []
        procs: list[str] = []
        worn_resists: dict[str, int] = {}
        mods = self.modifiers.of(player)
        sure_footed = mods.has(mk.HEAVY_NO_SLOW)
        for key in player.equipment.slots.values():
            item = self._content.item(key)
            parsed = ItemKey.parse(key)
            element = parsed.element or item.element
            lifesteal += item.lifesteal
            stealth += item.stealth
            block += item.block
            crit += item.crit
            spell_power += item.spell_power
            if GearRankCatalog.is_magic(item):
                spell_power += ENCHANT_SPELL_POWER * parsed.plus
                spell_power += FreshGear.extra(player, mods, key, item.spell_power)
            fists += item.fists + (parsed.plus if item.fists else 0)
            mana += item.mana
            thorns += item.thorns
            regen += item.regen
            for stat, value in item.stats.items():
                if sure_footed and item.heavy and stat == "spd" and value < 0:
                    continue
                stats[stat] = stats.get(stat, 0) + value
            for kind, value in item.resists.items():
                worn_resists[kind] = worn_resists.get(kind, 0) + value
            armor = GearDefense.of(item, parsed.plus)
            defense += armor + FreshGear.extra(player, mods, key, armor)
            max_hp += item.max_hp
            elemental += item.elemental
            sand += item.sand
            if item.kind == "weapon":
                light = item.style in FINESSE_STYLES
                attack = item.attack + parsed.plus
                attack += FreshGear.extra(player, mods, key, attack)
                weapons.append((attack, item.attack_time, light))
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
        if TEMPER in buffs and player.faith is not None:
            defense += TEMPER_DEFENSE * player.faith.tempered
        damage_pct = 0
        for bonus in (BUFF_BONUSES[k] for k in sorted(buffs) if k in BUFF_BONUSES):
            for stat, value in bonus.stats.items():
                stats[stat] = stats.get(stat, normal_speed if stat == "spd" else 0) + value
            defense, thorns = defense + bonus.defense, thorns + bonus.thorns
            lifesteal, regen = lifesteal + bonus.lifesteal, regen + bonus.regen
            damage_pct += bonus.damage_pct
            spell_power += bonus.spell_power
        weapons.sort(key=lambda w: w[0], reverse=True)
        weapon = (weapons[0][0] + sum(w[0] // 2 for w in weapons[1:])) if weapons else 1
        attack_time = max((w[1] for w in weapons), default=100)
        traits = TraitStatRules(
            mods, GearProfile.of(player, self._content), player.progression.level, buffs
        )
        if traits.martial:
            weapon, attack_time = traits.martial_weapon() + fists, traits.martial_attack_time()
            if mods.has(mk.FIST_WEIGHT):
                attack_time = FIST_WEIGHT_TIME
        elif mods.has(mk.IMPATIENT):
            attack_time = attack_time * (100 - mods.get(mk.IMPATIENT)) // 100
        if "might" in buffs:
            weapon += MIGHT_DAMAGE
        strength, vit, dex, intel = (max(0, stats.get(s, 0)) for s in ("str", "vit", "dex", "int"))
        finesse = traits.martial or bool(weapons and weapons[0][2])
        if finesse:
            phys = DamageScaling.finesse(weapon, dex)
        else:
            phys = traits.two_hand_damage(DamageScaling.melee(weapon, strength))
        if traits.martial:
            phys = phys * (100 + mods.get(mk.FIST_WEIGHT)) // 100
        phys = traits.weak_arm(phys)
        hp_per_level = self._content.progression.hp_per_level
        base_hp = BASE_HP + traits.health_from(vit) + hp_per_level * (player.progression.level - 1)
        max_health = max(1, traits.max_hp(base_hp + max_hp))
        defense += traits.defense()
        defense += ArmourTraits.stubborn(mods, player.health.hp, max_health, defense)
        speed = max(MIN_SPEED, stats.get("spd", normal_speed) + traits.speed())
        if mods.has(mk.MARCHING_BOOTS) and player.health.hp * 2 < max_health:
            speed = speed * (100 + mods.get(mk.MARCHING_BOOTS)) // 100
        derived = DerivedStats(
            strength=strength,
            vitality=vit,
            dexterity=dex,
            intelligence=intel,
            speed=speed,
            max_hp=max_health,
            weapon=weapon,
            attack_time=attack_time,
            phys_min=phys,
            phys_max=phys + 2,
            elemental=traits.elemental(elemental),
            defense=defense,
            crit=min(MAX_CRIT, BASE_CRIT + dex + crit + traits.crit()),
            dodge=traits.dodge(min(MAX_DODGE, dex * 3 // 2)),
            max_sand=BASE_SAND + sand + traits.sand(),
            procs=traits.procs(procs),
            lifesteal=lifesteal + traits.lifesteal(),
            thorns=thorns + traits.thorns(),
            regen_every=traits.regen_every(regen),
            crit_mult=traits.crit_mult(),
            block=traits.block() + block,
            damage_pct=traits.damage_pct() + damage_pct,
            martial=traits.martial,
            finesse=finesse,
            stealth=traits.stealth(dex, stealth),
            spell_power=spell_power,
            mana=mana,
            mods=mods,
            resists=ResistanceRules.of(mods, worn_resists),
        )
        return EchoRules.weaken(derived) if player.is_echo else derived

    def max_hp(self, entity: Entity) -> int:
        return self.derive(entity).max_hp if entity.is_player else entity.health.base_max_hp

    def max_mana(self, entity: Entity) -> int:
        """Maximum mana from Intelligence and level; creatures without progression have none."""
        if entity.progression is None:
            return 0
        derived = self.derive(entity)
        if derived.mods.has(mk.BLOOD_MAGIC):
            return 0
        level = entity.progression.level
        return (
            BASE_MANA
            + MANA_PER_INT * derived.intelligence
            + MANA_PER_LEVEL * (level - 1)
            + derived.mana
        )

    def ability_damage(self, player: Entity, power: int) -> int:
        """An ability's base power raised by Intelligence, level and elemental talents."""
        return max(1, power * self.ability_pct(player) // 100)

    def ability_pct(self, player: Entity) -> int:
        assert player.progression is not None
        stats = self.derive(player)
        whole = DamageScaling.ability_pct(
            stats.intelligence,
            player.progression.level,
            stats.mods.get(mk.ELEMENTAL_PCT) + stats.spell_power,
        )
        return whole * (100 + FocusHabit.pct(player, stats.mods)) // 100

    def defense(self, entity: Entity) -> int:
        if entity.is_player:
            return self.derive(entity).defense
        buffs, defense = entity.status.buffs, entity.combat.base_defense
        if "melted" in buffs:
            return 0
        if SUNDERED in buffs:
            defense = defense * SUNDER_DEFENSE_PCT // 100
        broken = entity.status.stamps.get(BROKEN_STAMP, 0) if BATTERED in buffs else 0
        return defense * (100 - broken) // 100

    def speed(self, entity: Entity) -> int:
        if entity.is_player:
            return self.derive(entity).speed
        template = self._template(entity)
        laden = entity.monster is not None and entity.monster.laden
        speed = template.laden_speed if laden and template.laden_speed else template.speed
        buffs = entity.status.buffs
        if "slowed" in buffs:
            speed = speed * (100 - MONSTER_SLOW_PCT) // 100
        if "hasted" in buffs:
            speed = speed * (100 + MONSTER_HASTE_PCT) // 100
        elif "drummed" in buffs:
            speed = speed * (100 + DRUM_HASTE_PCT) // 100
        if entity.monster is not None and entity.monster.brain.enraged:
            speed = speed * (100 + ENRAGE_SPEED_PCT) // 100
        return max(1, ChampionRules.speed(entity, speed))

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
