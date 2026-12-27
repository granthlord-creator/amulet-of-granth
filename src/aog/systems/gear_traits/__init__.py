"""
Classes or Structs:
    None (package marker).

Purpose:
    This package holds the rules behind the traits of Awakened weapons, shields and armour.
    Each file covers one moment, such as striking, blocking or making a kill.
    The combat and movement systems stay small because they only call in here.

Description:
    Every trait is a modifier that the ModifierSystem collects from worn items.
    The rules read those modifiers and never look at item keys.
    None of them rolls a die of its own, so other runs stay unchanged.
"""
