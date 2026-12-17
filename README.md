# Fastest Python 3.13 Maze Shortest-Path Solver

[![competition](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/ovokai/maze-solver-20261218/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/ovokai/maze-solver-20261218/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Reads the single `*.in` file from `MAKEFUN_INPUT_DIR` (default `/input`),
solves every maze in it (mazes separated by one empty line), and writes
one answer per line to `<same-stem>.out` in `MAKEFUN_OUTPUT_DIR`
(default `/output`). Each answer is the fewest 4-directional moves from
`S` to `E`, or `-1` when `E` is unreachable. Python 3.13, standard
library only, no network.

## Algorithm

Breadth-first search directly on the raw bytes of each maze, tuned for
least CPU time:

- With `stride = cols + 1`, the neighbours of cell `p` are `p-1`,
  `p+1`, `p-stride`, `p+stride` — no divmod, no `(row, col)` tuples.
  The newline at each row end acts as a wall, so moves never wrap.
- One `bytes.translate` pass maps walls/newlines to `1` and open cells
  to `0`, so "blocked or visited" is a single truthiness test.
- A padding row of `1`s above and below removes all bounds checks
  from the inner loop.
- Frontier-list BFS with the four neighbour checks unrolled; the goal
  test is a C-speed `goal in nxt` list scan per level.

This design was picked by benchmarking against a parsed-grid `deque`
BFS, a queue-based raw-bytes BFS, bidirectional BFS, and a big-int
bitboard BFS on generated ~320k-cell mazes (open, random-wall, perfect
maze, comb, unreachable). It was fastest or tied-fastest on every
layout, roughly 2x faster than the deque BFS, and matched an
independent reference BFS on thousands of random small mazes.

## Run

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 main.py
```
