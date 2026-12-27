# Sliding 15-Puzzle Blitz: Fastest Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/yyyu07/makefun-sliding15-1227b/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/yyyu07/makefun-sliding15-1227b/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Reads a solvable 4x4 sliding puzzle from stdin (16 integers, `0` = blank,
any whitespace) and prints the minimum number of single-tile slides needed
to reach `1 2 3 ... 15 0`.

## Approach

A* search in pure Python (standard library only), tuned for speed:

- Board packed into a 64-bit integer, 4 bits per cell; moves are bit ops.
- Heuristic = Manhattan distance (maintained incrementally per move)
  + linear-conflict bonus. The bonus counts, per goal row/column, the
  minimum number of tiles that must leave the line (via longest increasing
  subsequence) times 2 — an admissible form, so the result is optimal.
- Linear-conflict values are cached per 16-bit row/column pattern, turning
  most heuristic evaluations into dictionary lookups.
- Heap ties break toward deeper nodes to reach the goal sooner.

Verified on the sample (answer 9), the solved board (0), a one-move board,
and random non-backtracking scrambles up to 80 moves (optimal answers up
to 48), checking each answer against the scramble length and parity.

## Run

```bash
python3 main.py
```

Example:

```text
$ printf '2 3 7 4\n1 5 0 8\n9 6 10 12\n13 14 11 15\n' | python3 main.py
9
```

## License

MIT
