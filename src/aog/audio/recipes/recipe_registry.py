"""
Classes or Structs:
    RecipeRegistry: Maps every SoundCue to the recipe that synthesizes it.

Purpose:
    This module is the one place that decides what each sound in the game is made of.
    Tuning a sound means changing one line here instead of hunting through feedback code.
    It also guarantees that every cue has a recipe before rendering starts.

Description:
    RecipeRegistry is a Factory that builds a configured BaseSoundRecipe Strategy for every cue.
    The pitches of magic chords are written in hertz and drawn from D Dorian to match the music.
    The registry is created once inside the render job, so it never crosses threads.
"""

from __future__ import annotations

from aog.audio.recipes.arms_handling_recipe import ArmsHandlingRecipe
from aog.audio.recipes.armor_hurt_recipe import ArmorHurtRecipe
from aog.audio.recipes.bow_shot_recipe import BowShotRecipe
from aog.audio.recipes.base_sound_recipe import BaseSoundRecipe
from aog.audio.recipes.bell_recipe import BellRecipe
from aog.audio.recipes.body_fall_recipe import BodyFallRecipe, FallStyle
from aog.audio.recipes.clink_recipe import ClinkRecipe
from aog.audio.recipes.equip_recipe import EquipRecipe
from aog.audio.recipes.fanfare_recipe import FanfareRecipe
from aog.audio.recipes.goods_handling_recipe import GoodsHandlingRecipe
from aog.audio.recipes.gore_recipe import GoreRecipe
from aog.audio.recipes.interface_recipe import InterfaceRecipe, InterfaceTouch
from aog.audio.recipes.liquid_recipe import LiquidKind, LiquidRecipe
from aog.audio.recipes.omen_recipe import OmenKind, OmenRecipe
from aog.audio.recipes.remains_recipe import RemainsRecipe
from aog.audio.recipes.shimmer_recipe import ShimmerRecipe
from aog.audio.recipes.stairs_recipe import StairsRecipe
from aog.audio.recipes.weapon_impact_recipe import ImpactStyle, WeaponImpactRecipe
from aog.audio.recipes.whoosh_recipe import WhooshRecipe
from aog.audio.sound_cue import SoundCue

D5, E5, F5, A5, C6, D6, E6, A6 = 587.3, 659.3, 698.5, 880.0, 1046.5, 1174.7, 1318.5, 1760.0
FS5, FS6 = 740.0, 1480.0


class RecipeRegistry:
    def __init__(self) -> None:
        self._recipes: dict[SoundCue, BaseSoundRecipe] = {
            SoundCue.HIT_BLADE: WeaponImpactRecipe(ImpactStyle.BLADE),
            SoundCue.HIT_BLUNT: WeaponImpactRecipe(ImpactStyle.BLUNT),
            SoundCue.HIT_AXE: WeaponImpactRecipe(ImpactStyle.AXE),
            SoundCue.HIT_BITE: WeaponImpactRecipe(ImpactStyle.BITE, 0.9),
            SoundCue.HIT_BONE: WeaponImpactRecipe(ImpactStyle.BONE, 0.9),
            SoundCue.HIT_SPECTRAL: WeaponImpactRecipe(ImpactStyle.SPECTRAL, 0.85),
            SoundCue.THORNS: WeaponImpactRecipe(ImpactStyle.THORNS, 0.6),
            SoundCue.CRIT_GORE: GoreRecipe(),
            SoundCue.HURT_MAIL: ArmorHurtRecipe(metal=True),
            SoundCue.HURT_LEATHER: ArmorHurtRecipe(metal=False),
            SoundCue.MISS: WhooshRecipe(0.22, 350, 2200, 0.5),
            SoundCue.DODGE: WhooshRecipe(0.18, 500, 3000, 0.5, cloth=True),
            SoundCue.CLEAVE: WhooshRecipe(0.42, 250, 1800, 0.85, swirl=True),
            SoundCue.DEATH_BODY: BodyFallRecipe(FallStyle.BODY),
            SoundCue.DEATH_BONES: BodyFallRecipe(FallStyle.BONES),
            SoundCue.DEATH_SPECTRAL: BodyFallRecipe(FallStyle.SPECTRAL),
            SoundCue.PLAYER_DEATH: BellRecipe(98.0, 1.6, 0.95, thud=True, wet=0.45),
            SoundCue.REMAINS_SWELL: RemainsRecipe(bursting=False, level=0.6),
            SoundCue.REMAINS_BURST: RemainsRecipe(bursting=True, level=0.85),
            SoundCue.REWIND: BellRecipe(392.0, 0.18, 0.5, reverse=True, wet=0.2),
            SoundCue.IDENTIFY: BellRecipe(E6, 0.25, 0.45),
            SoundCue.POISON_TICK: LiquidRecipe(LiquidKind.POISON, 0.45),
            SoundCue.BLEED_TICK: LiquidRecipe(LiquidKind.BLEED, 0.45),
            SoundCue.POTION: LiquidRecipe(LiquidKind.POTION, 0.6),
            SoundCue.PICKUP: ClinkRecipe(bounce=False, level=0.5),
            SoundCue.LOOT_DROP: ClinkRecipe(bounce=True, level=0.45),
            SoundCue.EQUIP_WEAPON: EquipRecipe(weapon=True),
            SoundCue.EQUIP_ARMOR: EquipRecipe(weapon=False),
            SoundCue.SCROLL: ShimmerRecipe((A5, D6, E6), 0.9, 0.05, 0.5, scroll=True),
            SoundCue.ENCHANT: ShimmerRecipe((D5, A5, D6, FS6, A6), 1.4, 0.06, 0.6, rush=True),
            SoundCue.HEAL: ShimmerRecipe((D5, FS5, A5, D6), 1.2, 0.08, 0.45),
            SoundCue.STATUS_BUFF: ShimmerRecipe((A5, D6, E6), 0.8, 0.05, 0.4),
            SoundCue.TELEPORT: ShimmerRecipe(
                (E5, A5, C6, E6, A6), 0.6, 0.025, 0.55, rush=True, pop=True
            ),
            SoundCue.ELEMENT_PROC: ShimmerRecipe((F5, C6), 0.35, 0.02, 0.45, crackle=True),
            SoundCue.LEVEL_UP: FanfareRecipe(grand=False),
            SoundCue.VICTORY: FanfareRecipe(grand=True),
            SoundCue.NOTICE: OmenRecipe(OmenKind.NOTICE, 0.4),
            SoundCue.STATUS_BAD: OmenRecipe(OmenKind.CURSE, 0.4),
            SoundCue.SHRIEK: OmenRecipe(OmenKind.SHRIEK, 0.6),
            SoundCue.FOG: OmenRecipe(OmenKind.FOG, 0.45),
            SoundCue.STAIRS: StairsRecipe(),
            SoundCue.TAKE_BLADE: ArmsHandlingRecipe("blade", False, 0.5),
            SoundCue.DROP_BLADE: ArmsHandlingRecipe("blade", True, 0.55),
            SoundCue.TAKE_BLUNT: ArmsHandlingRecipe("blunt", False, 0.6),
            SoundCue.DROP_BLUNT: ArmsHandlingRecipe("blunt", True, 0.75),
            SoundCue.TAKE_AXE: ArmsHandlingRecipe("axe", False, 0.55),
            SoundCue.DROP_AXE: ArmsHandlingRecipe("axe", True, 0.65),
            SoundCue.DRAW_BOW: BowShotRecipe(False, 0.35),
            SoundCue.LOOSE_BOW: BowShotRecipe(True, 0.6),
            SoundCue.TAKE_BOW: ArmsHandlingRecipe("bow", False, 0.5),
            SoundCue.DROP_BOW: ArmsHandlingRecipe("bow", True, 0.5),
            SoundCue.TAKE_AMMO: ArmsHandlingRecipe("ammo", False, 0.4),
            SoundCue.DROP_AMMO: ArmsHandlingRecipe("ammo", True, 0.45),
            SoundCue.TAKE_METAL: ArmsHandlingRecipe("metal", False, 0.45),
            SoundCue.DROP_METAL: ArmsHandlingRecipe("metal", True, 0.6),
            SoundCue.TAKE_POTION: GoodsHandlingRecipe("potion", False, 0.45),
            SoundCue.DROP_POTION: GoodsHandlingRecipe("potion", True, 0.5),
            SoundCue.TAKE_PAPER: GoodsHandlingRecipe("paper", False, 0.35),
            SoundCue.DROP_PAPER: GoodsHandlingRecipe("paper", True, 0.35),
            SoundCue.TAKE_BOOK: GoodsHandlingRecipe("book", False, 0.45),
            SoundCue.DROP_BOOK: GoodsHandlingRecipe("book", True, 0.6),
            SoundCue.TAKE_CLOTH: GoodsHandlingRecipe("cloth", False, 0.35),
            SoundCue.DROP_CLOTH: GoodsHandlingRecipe("cloth", True, 0.4),
            SoundCue.TAKE_TRINKET: GoodsHandlingRecipe("trinket", False, 0.35),
            SoundCue.DROP_TRINKET: GoodsHandlingRecipe("trinket", True, 0.4),
            SoundCue.HANDBELL: BellRecipe(740.0, 0.7, 0.75, wet=0.4),
            SoundCue.GREAT_BELL: BellRecipe(73.4, 2.6, 0.95, thud=True, wet=0.5),
            SoundCue.UI_MOVE: InterfaceRecipe(InterfaceTouch.MOVE, 0.16),
            SoundCue.UI_PRESS: InterfaceRecipe(InterfaceTouch.PRESS, 0.3),
            SoundCue.UI_BACK: InterfaceRecipe(InterfaceTouch.BACK, 0.26),
            SoundCue.UI_DENIED: InterfaceRecipe(InterfaceTouch.DENIED, 0.3),
        }
        missing = set(SoundCue) - set(self._recipes)
        if missing:
            raise ValueError(f"sound cues without a recipe: {sorted(c.value for c in missing)}")

    def recipe(self, cue: SoundCue) -> BaseSoundRecipe:
        return self._recipes[cue]

    def cues(self) -> list[SoundCue]:
        return list(self._recipes)
