"""
Classes or Structs:
    None (package marker).

Purpose:
    This package holds the rules behind the traits of Awakened rings, amulets, capes and belts.
    Each file covers one moment, such as striking, being hit or drinking a potion.
    The combat and item systems stay small because they only call in here.

Description:
    Every trait is a modifier that the ModifierSystem collects from worn items.
    The rules read those modifiers and never look at item keys.
    Dice are only rolled for heroes who wear the matching trait, so other runs stay unchanged.
"""
