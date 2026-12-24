"""
Classes or Structs:
    ComponentLabeler: Numbers the separate open areas of a map.

Purpose:
    This module answers which floor tiles are walkable from each other.
    The connector uses it to join lonely areas, and the pruner to fill in what stays apart.
    Both must agree on what connected means, so the search lives in one place.

Description:
    The label method joins unbroken runs of open tiles with a union-find, eight- or four-way.
    Working on runs instead of single tiles keeps it quick, as floors are labelled many times.
    It is a pure function of the mask, so it is safe on worker threads.
"""

from __future__ import annotations

import numpy as np


class ComponentLabeler:
    @staticmethod
    def label(open_tiles: np.ndarray, corners: bool = True) -> tuple[np.ndarray, list[int]]:
        """Labels per tile, zero for closed ones, and sizes where sizes[0] is always zero.

        Without corners, tiles that only touch diagonally don't count as joined.
        """
        reach = int(corners)
        padded = np.pad(open_tiles.astype(np.int8), ((0, 0), (1, 1)))
        edges = np.diff(padded, axis=1)
        lines, starts = (axis.tolist() for axis in np.nonzero(edges == 1))
        ends = np.nonzero(edges == -1)[1].tolist()
        parent = list(range(len(lines)))

        def root(run: int) -> int:
            while parent[run] != run:
                parent[run] = parent[parent[run]]
                run = parent[run]
            return run

        above = 0
        for run, line in enumerate(lines):
            while lines[above] < line - 1 or (
                lines[above] == line - 1 and ends[above] + reach <= starts[run]
            ):
                above += 1
            other = above
            while lines[other] == line - 1 and starts[other] < ends[run] + reach:
                first, second = sorted((root(run), root(other)))
                parent[second] = first
                other += 1
        labels = np.zeros(open_tiles.shape, dtype=np.int32)
        numbers: dict[int, int] = {}
        sizes = [0]
        for run, line in enumerate(lines):
            number = numbers.setdefault(root(run), len(sizes))
            if number == len(sizes):
                sizes.append(0)
            labels[line, starts[run] : ends[run]] = number
            sizes[number] += ends[run] - starts[run]
        return labels, sizes
