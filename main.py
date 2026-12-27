#!/usr/bin/env python3
"""Sliding 15-Puzzle Blitz: Fastest Solver.

Reads a solvable 4x4 sliding puzzle from stdin (16 integers, 0 = blank)
and prints the minimum number of single-tile slides to reach
1 2 3 ... 15 0.

Algorithm: A* search
  - state packed into a 64-bit int (4 bits per cell)
  - heuristic = Manhattan distance (maintained incrementally per move)
                + linear-conflict bonus (2 per tile that must leave its
                  goal row/column, via longest-increasing-subsequence;
                  this form is admissible, so the answer is optimal)
  - neighbours generated with bit operations only
Pure standard library.
"""
import sys
from heapq import heappush, heappop

GOAL = 0
for _i in range(16):
    GOAL |= ((_i + 1) & 15) << (4 * _i)  # cell i holds i+1, last cell 0

# MD[tile][pos]: Manhattan distance of tile (1..15) at pos to its goal cell
MD = [[0] * 16 for _ in range(16)]
for t in range(1, 16):
    gr, gc = divmod(t - 1, 4)
    for p in range(16):
        r, c = divmod(p, 4)
        MD[t][p] = abs(r - gr) + abs(c - gc)

GOAL_ROW = [0] * 16
GOAL_COL = [0] * 16
for t in range(1, 16):
    GOAL_ROW[t], GOAL_COL[t] = divmod(t - 1, 4)

# NEIGHBORS[blank] = tuple of (cell, 4*cell) that can slide into the blank
NEIGHBORS = []
for p in range(16):
    r, c = divmod(p, 4)
    nb = []
    if r > 0:
        nb.append((p - 4, 4 * (p - 4)))
    if r < 3:
        nb.append((p + 4, 4 * (p + 4)))
    if c > 0:
        nb.append((p - 1, 4 * (p - 1)))
    if c < 3:
        nb.append((p + 1, 4 * (p + 1)))
    NEIGHBORS.append(tuple(nb))
NEIGHBORS = tuple(NEIGHBORS)
MD = tuple(tuple(row) for row in MD)

# Per-line linear-conflict cache: line 0..3 = rows, 4..7 = columns.
# Key is the line's 16-bit pattern (4 nibbles); patterns repeat heavily
# across the search, so most heuristic evaluations become dict lookups.
_LC_CACHE = [dict() for _ in range(8)]


def _line_bonus(line, pattern):
    cache = _LC_CACHE[line]
    b = cache.get(pattern)
    if b is not None:
        return b
    seq = []
    if line < 4:  # row: keep tiles whose goal row is this row
        for k in range(4):
            t = (pattern >> (4 * k)) & 15
            if t and GOAL_ROW[t] == line:
                seq.append(GOAL_COL[t])
    else:  # column
        c = line - 4
        for k in range(4):
            t = (pattern >> (4 * k)) & 15
            if t and GOAL_COL[t] == c:
                seq.append(GOAL_ROW[t])
    b = 2 * _conflicts(seq)
    cache[pattern] = b
    return b


def linear_conflict(state):
    """2 * (min tiles that must leave their goal row/col). Admissible."""
    total = 0
    for r in range(4):
        total += _line_bonus(r, (state >> (16 * r)) & 0xFFFF)
    for c in range(4):
        s = 4 * c
        pattern = ((state >> s) & 15) | (((state >> (s + 16)) & 15) << 4) \
            | (((state >> (s + 32)) & 15) << 8) \
            | (((state >> (s + 48)) & 15) << 12)
        total += _line_bonus(4 + c, pattern)
    return total


def _conflicts(seq):
    """len(seq) - length of longest increasing subsequence."""
    n = len(seq)
    if n < 2:
        return 0
    # seq elements are distinct values in 0..3, n <= 4: tiny DP
    best = [1] * n
    lis = 1
    for i in range(n):
        bi = 1
        si = seq[i]
        for j in range(i):
            if seq[j] < si and best[j] + 1 > bi:
                bi = best[j] + 1
        best[i] = bi
        if bi > lis:
            lis = bi
    return n - lis


def solve(tiles):
    state = 0
    blank = -1
    md = 0
    for i, t in enumerate(tiles):
        state |= t << (4 * i)
        if t == 0:
            blank = i
        else:
            md += MD[t][i]
    if state == GOAL:
        return 0

    # heap entries: (f, -g, state, blank, md)  -- prefer deeper nodes on ties
    start_h = md + linear_conflict(state)
    heap = [(start_h, 0, state, blank, md)]
    best_g = {state: 0}

    while heap:
        f, neg_g, state, blank, md = heappop(heap)
        g = -neg_g
        if best_g.get(state, -1) < g:
            continue  # stale entry
        if state == GOAL:
            return g
        ng = g + 1
        blank_shift = 4 * blank
        for p, shift in NEIGHBORS[blank]:
            tile = (state >> shift) & 15
            # move tile into blank: clear its cell, write it at blank cell
            ns = (state & ~(15 << shift)) | (tile << blank_shift)
            if best_g.get(ns, 1 << 30) <= ng:
                continue
            best_g[ns] = ng
            nmd = md + MD[tile][blank] - MD[tile][p]
            if ns == GOAL:
                return ng
            h = nmd + linear_conflict(ns)
            heappush(heap, (ng + h, -ng, ns, p, nmd))
    return -1  # unsolvable (spec guarantees solvable)


def main():
    data = sys.stdin.read().split()
    tiles = [int(x) for x in data[:16]]
    if len(tiles) < 16:
        return
    sys.stdout.write(str(solve(tiles)) + "\n")


if __name__ == "__main__":
    main()
