"""
Classes or Structs:
    None (package exports of the bodies that can rise again).

Purpose:
    This package holds the rule that a kill in a restless place is not finished with the kill.
    Bodies stay on the ground until somebody destroys, eats or wakes them.
    Other code imports its public parts from here.

Description:
    RemainsRules leaves, breaks, eats and raises bodies.
    A body is a dead entity whose monster component names what it can rise as.
    Because it stays in the world's entity list, rewinding and floor storage cover it for free.
"""

from aog.systems.remains.remains_rules import RemainsRules

__all__ = ["RemainsRules"]
