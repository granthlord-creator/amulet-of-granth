"""
Classes or Structs:
    GameRules: Container that wires every rule system together.

Purpose:
    This module builds the rule systems once and hands them around as one object.
    Commands, the timeline and tests all need the same set of collaborators.
    It is the single place where dependency injection for the rules happens.

Description:
    GameRules is a frozen dataclass of systems created by the build class method.
    Systems are constructed in dependency order so each receives the ones it needs.
    It holds no game state, so one instance serves the live world and every simulated copy.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.ai.monster_brain import MonsterBrain
from aog.content.content_registry import ContentRegistry
from aog.factories.dungeon_factory import DungeonFactory
from aog.factories.floor_populator import FloorPopulator
from aog.factories.gift_roller import GiftRoller
from aog.factories.loot_factory import LootFactory
from aog.factories.monster_factory import MonsterFactory
from aog.factories.pastime_assigner import PastimeAssigner
from aog.factories.scene_director import SceneDirector
from aog.factories.theme_area_stager import ThemeAreaStager
from aog.systems.abilities.ability_registry import AbilityRegistry
from aog.systems.abilities.divine.footnote_ability import FootnoteAbility
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.bag_sorter import BagSorter
from aog.systems.bombs.bomb_zone_effect import BombZoneEffect
from aog.systems.bones.bone_rules import BoneRules
from aog.systems.bones.rise_zone_effect import RiseZoneEffect
from aog.systems.bosses.brazier_system import BrazierSystem
from aog.systems.bosses.coals_zone_effect import CoalsZoneEffect
from aog.systems.bosses.slam_zone_effect import SlamZoneEffect
from aog.systems.champions.burst_zone_effect import BurstZoneEffect
from aog.systems.champions.champion_endings import ChampionEndings
from aog.systems.champions.champion_hits import ChampionHits
from aog.systems.champions.champion_spoils import ChampionSpoils
from aog.systems.champions.echo_zone_effect import EchoZoneEffect
from aog.systems.charges.charge_rules import ChargeRules
from aog.systems.coffins.coffin_system import CoffinSystem
from aog.systems.cold_wave.cold_wave_effect import ColdWaveEffect
from aog.systems.combat_system import CombatSystem
from aog.systems.court.court_system import CourtSystem
from aog.systems.court.hands_effect import HandsEffect
from aog.systems.court.sweep_effect import SweepEffect
from aog.systems.court.veil_effect import VeilEffect
from aog.systems.crafts.brew_rules import BrewRules
from aog.systems.crafts.caltrops import Caltrops
from aog.systems.crafts.flask_rules import FlaskRules
from aog.systems.crafts.floor_traps import FloorTraps
from aog.systems.crafts.holy_ground_effect import HolyGroundEffect
from aog.systems.crafts.holy_retribution import HolyRetribution
from aog.systems.crafts.kunai_payload import KunaiPayload
from aog.systems.crafts.pilgrim_ground_effect import PilgrimGroundEffect
from aog.systems.crafts.pool_effects import AcidPoolEffect, TarFireEffect, ToxicCloudEffect
from aog.systems.crafts.shot_tricks import ShotTricks
from aog.systems.crafts.sticky_tar import StickyTar
from aog.systems.crafts.thrown_weapons import ThrownWeapons
from aog.systems.crafts.weapon_sets import WeaponSets
from aog.systems.death_system import DeathSystem
from aog.systems.echo.echo_performer import EchoPerformer
from aog.systems.echo.echo_replayer import EchoReplayer
from aog.systems.echo.echo_steps import EchoSteps
from aog.systems.echo.echo_system import EchoSystem
from aog.systems.echo.kinds.echo_toolkit import EchoToolkit
from aog.systems.echo.kinds.barbed_arrows import BarbedArrows
from aog.systems.elements.absorb_rules import AbsorbRules
from aog.systems.elements.burst_effects import BurstEffects
from aog.systems.elements.conduit_zone_effect import ConduitZoneEffect
from aog.systems.elements.constants import ELEMENTS
from aog.systems.elements.element_bolt_payload import ElementBoltPayload
from aog.systems.elements.element_control import ElementControl
from aog.systems.elements.element_reactions import ElementReactions
from aog.systems.elements.element_strike import ElementStrike
from aog.systems.elements.element_wall import ElementWall
from aog.systems.equip_preview import EquipPreview
from aog.systems.equipment_system import EquipmentSystem
from aog.systems.experience_system import ExperienceSystem
from aog.systems.faith.anvil_zone_effect import AnvilZoneEffect
from aog.systems.faith.constants import FOOTNOTE
from aog.systems.faith.faith_system import FaithSystem
from aog.systems.faith.footnote_rules import FootnoteRules
from aog.systems.faith.thicket import Thicket
from aog.systems.floor_system import FloorSystem
from aog.systems.fov_system import FovSystem
from aog.systems.habits.habit_strike import HabitStrike
from aog.systems.habits.repel_habit import RepelHabit
from aog.systems.habits.shove_habit import ShoveHabit
from aog.systems.habits.ward_off import WardOff
from aog.systems.habits.weapon_reach import WeaponReach
from aog.systems.item_effects.item_effect_registry import ItemEffectRegistry
from aog.systems.item_naming_system import ItemNamingSystem
from aog.systems.item_stacks import ItemStacks
from aog.systems.item_use_system import ItemUseSystem
from aog.systems.level_up_system import LevelUpSystem
from aog.systems.loot_interest import LootInterest
from aog.systems.loot_system import LootSystem
from aog.systems.mana.mana_system import ManaSystem
from aog.systems.pastime_system import PastimeSystem
from aog.systems.projectiles.payload_registry import PayloadRegistry
from aog.systems.projectiles.projectile_system import ProjectileSystem
from aog.systems.ranged.fletcher import Fletcher
from aog.systems.ranged.missile_strike import MissileStrike
from aog.systems.ranged.ranged_system import RangedSystem
from aog.systems.rest_system import RestSystem
from aog.systems.spells.spell_learning import SpellLearning
from aog.systems.spells.spell_registry import SpellRegistry
from aog.systems.stat_breakdown_system import StatBreakdownSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.status_system import StatusSystem
from aog.systems.stealth_system import StealthSystem
from aog.systems.time_system import TimeSystem
from aog.systems.trade.gold_system import GoldSystem
from aog.systems.trade.hero_taste import HeroTaste
from aog.systems.trade.item_appraiser import ItemAppraiser
from aog.systems.trade.shop_founder import ShopFounder
from aog.systems.trade.shop_stocker import ShopStocker
from aog.systems.trade.trade_system import TradeSystem
from aog.systems.traits.character_setup import CharacterSetup
from aog.systems.traits.consumable_rules import ConsumableRules
from aog.systems.traits.equipment_rules import EquipmentRules
from aog.systems.traits.modifier_system import ModifierSystem
from aog.systems.traits.perk_system import PerkSystem
from aog.systems.traits.talent_system import TalentSystem
from aog.systems.trinkets.potion_traits import PotionTraits
from aog.systems.twins.twin_rules import TwinRules
from aog.systems.twins.twin_zone_effect import TwinZoneEffect
from aog.systems.webs.web_rules import WebRules
from aog.systems.webs.web_zone_effect import WebZoneEffect
from aog.systems.zones.zone_effect_registry import ZoneEffectRegistry
from aog.systems.zones.zone_system import ZoneSystem
from aog.world.generators.level_generator import LevelGenerator


@dataclass(frozen=True, slots=True)
class GameRules:
    content: ContentRegistry
    stats: StatsSystem
    fov: FovSystem
    naming: ItemNamingSystem
    loot: LootSystem
    monsters: MonsterFactory
    levels: LevelGenerator
    combat: CombatSystem
    status: StatusSystem
    time: TimeSystem
    equipment: EquipmentSystem
    floors: FloorSystem
    items: ItemUseSystem
    abilities: AbilityRegistry
    modifiers: ModifierSystem
    perks: PerkSystem
    level_ups: LevelUpSystem
    gear_rules: EquipmentRules
    setup: CharacterSetup
    afflictions: AfflictionSystem
    projectiles: ProjectileSystem
    zones: ZoneSystem
    spells: SpellRegistry
    ranged: RangedSystem
    mana: ManaSystem
    rests: RestSystem
    breakdown: StatBreakdownSystem
    stealth: StealthSystem
    preview: EquipPreview
    sorter: BagSorter
    echoes: EchoSystem
    braziers: BrazierSystem
    coffins: CoffinSystem
    court: CourtSystem
    interest: LootInterest
    sets: WeaponSets
    brews: BrewRules
    thrown: ThrownWeapons
    talents: TalentSystem
    habits: HabitStrike
    reach: WeaponReach
    faith: FaithSystem
    footnotes: FootnoteRules
    thicket: Thicket
    gold: GoldSystem
    trade: TradeSystem

    @classmethod
    def build(cls, content: ContentRegistry) -> GameRules:
        modifiers = ModifierSystem(content)
        stats, fov = StatsSystem(content, modifiers), FovSystem(modifiers)
        gear_rules = EquipmentRules(content, modifiers)
        perks = PerkSystem(content, modifiers, stats, gear_rules)
        naming = ItemNamingSystem(content)
        loot_factory, monsters = LootFactory(content), MonsterFactory(content)
        loot = LootSystem(content, loot_factory)
        zones = ZoneSystem(ZoneEffectRegistry())
        experience = ExperienceSystem(content, perks)
        endings, bones = ChampionEndings(zones), BoneRules(zones)
        twins = TwinRules(zones)
        faith = FaithSystem(content, stats, monsters)
        gold, appraiser = GoldSystem(content), ItemAppraiser(content)
        taste = HeroTaste(content, gear_rules, SpellLearning(content, modifiers))
        founder = ShopFounder(content, ShopStocker(content, loot_factory, taste, appraiser))
        spoils = ChampionSpoils(content, loot_factory, taste)
        death = DeathSystem(
            content, experience, loot, modifiers, endings, bones, twins, faith, spoils
        )
        combat = CombatSystem(content, stats, death, ChampionHits(zones))
        afflictions, thicket = AfflictionSystem(death, stats), Thicket(stats, death)
        mana = ManaSystem(stats)
        status = StatusSystem(content, stats, death, fov, afflictions, mana)
        projectiles = ProjectileSystem(PayloadRegistry(), modifiers)
        zones.effects.register(BurstZoneEffect())
        zones.effects.register(AnvilZoneEffect())
        zones.effects.register(EchoZoneEffect(content, stats, afflictions))
        zones.effects.register(CoalsZoneEffect(stats, afflictions))
        zones.effects.register(BombZoneEffect(stats, afflictions))
        zones.effects.register(SlamZoneEffect(stats, afflictions))
        zones.effects.register(RiseZoneEffect())
        zones.effects.register(TwinZoneEffect())
        zones.effects.register(WebZoneEffect(content, afflictions))
        zones.effects.register(ColdWaveEffect(stats, afflictions))
        for landing in (SweepEffect, HandsEffect, VeilEffect):
            zones.effects.register(landing(stats, afflictions))
        zones.effects.register(HolyGroundEffect(combat.outgoing, death))
        zones.effects.register(PilgrimGroundEffect(combat.outgoing, death))
        projectiles.payloads.register(KunaiPayload(MissileStrike(combat, stats, death), stats))
        control = ElementControl(afflictions)
        reactions = ElementReactions(combat, stats, control)
        strike = ElementStrike(combat, stats, reactions)
        zones.effects.register(ConduitZoneEffect())
        for element in ELEMENTS:
            projectiles.payloads.register(ElementBoltPayload(element, strike))
        spells = SpellRegistry(
            content, combat, stats, fov, projectiles, zones, afflictions, reactions, mana
        )
        ranged = RangedSystem(content, combat, stats, projectiles, afflictions, death)
        ranged.tricks.update(ShotTricks(stats, afflictions, ranged.resolver).handlers)
        ranged.tricks.update(RepelHabit(ShoveHabit(combat, stats)).handlers)
        levels = LevelGenerator(content)
        populator = FloorPopulator(content, monsters, loot_factory)
        director = SceneDirector(content, monsters, loot_factory)
        areas = ThemeAreaStager(monsters, loot_factory)
        dungeon = DungeonFactory(
            content, levels, populator, PastimeAssigner(content), director, areas
        )
        equipment = EquipmentSystem(content, stats)
        stealth = StealthSystem(content, stats)
        charges = ChargeRules(stats, afflictions)
        ai = MonsterBrain(combat, spells, zones, monsters, projectiles, charges, gold)
        court = CourtSystem(monsters)
        pastimes = PastimeSystem()
        habits = HabitStrike(combat, stats)
        sets = WeaponSets(content, stats, equipment, gear_rules)
        thrown = ThrownWeapons(content, sets, loot)
        brews = BrewRules(stats, afflictions)
        for pool in (TarFireEffect(death), AcidPoolEffect(death), ToxicCloudEffect(brews)):
            zones.effects.register(pool)
        abilities = AbilityRegistry(
            content,
            combat,
            stats,
            fov,
            zones,
            projectiles,
            sets,
            brews,
            gear_rules.oath,
            thrown,
            strike,
            BurstEffects(stats, afflictions, control),
            AbsorbRules(mana),
            afflictions,
            ranged,
        )
        footnote = abilities.get(FOOTNOTE)
        assert isinstance(footnote, FootnoteAbility)
        footnote.rules = FootnoteRules(content, abilities, spells)
        performer = EchoPerformer(combat, abilities, spells, ranged)
        BarbedArrows(stats, afflictions, ranged.resolver)
        echoes = EchoSystem(
            EchoToolkit(
                stats,
                fov,
                combat,
                death,
                afflictions,
                zones,
                abilities,
                spells,
                ranged,
                brews,
                FlaskRules(stats, zones),
                performer,
                EchoReplayer(stats, fov, performer),
                EchoSteps(combat, stats, fov),
                gear_rules.oath,
            )
        )
        gifts = GiftRoller(content, loot_factory)
        effects = ItemEffectRegistry(
            content, stats, fov, naming, equipment, afflictions, gifts, gear_rules
        )
        return cls(
            content=content,
            stats=stats,
            fov=fov,
            naming=naming,
            loot=loot,
            monsters=monsters,
            levels=levels,
            combat=combat,
            status=status,
            time=TimeSystem(
                stats,
                status,
                ai,
                fov,
                projectiles,
                zones,
                stealth,
                echoes,
                pastimes,
                HolyRetribution(combat, stats),
                court,
                FloorTraps(Caltrops(stats, death), ElementWall(strike), StickyTar(stats), thicket),
                WardOff(combat),
            ),
            equipment=equipment,
            floors=FloorSystem(
                content, dungeon, fov, Fletcher(content, modifiers), WebRules(zones), founder
            ),
            items=ItemUseSystem(
                content, effects, ConsumableRules(content, modifiers), PotionTraits(stats)
            ),
            abilities=abilities,
            modifiers=modifiers,
            perks=perks,
            level_ups=LevelUpSystem(content, stats, ranged),
            gear_rules=gear_rules,
            setup=CharacterSetup(content, modifiers, perks),
            afflictions=afflictions,
            projectiles=projectiles,
            zones=zones,
            spells=spells,
            ranged=ranged,
            mana=mana,
            rests=RestSystem(stats, mana),
            breakdown=StatBreakdownSystem(content, stats, naming, ranged),
            stealth=stealth,
            preview=EquipPreview(content, stats, equipment),
            sorter=BagSorter(content, naming),
            echoes=echoes,
            braziers=BrazierSystem(zones),
            coffins=CoffinSystem(loot),
            court=court,
            interest=LootInterest(content, naming, stats),
            sets=sets,
            brews=brews,
            thrown=thrown,
            talents=TalentSystem(content),
            habits=habits,
            reach=WeaponReach(habits),
            faith=faith,
            footnotes=footnote.rules,
            thicket=thicket,
            gold=gold,
            trade=TradeSystem(appraiser, naming, ItemStacks(content)),
        )
