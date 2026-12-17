#!/usr/bin/env python3
"""Fastest maze shortest-path solver (make.fun).

Reads the single *.in file from MAKEFUN_INPUT_DIR (default /input),
solves every maze in it, and writes one answer per line to
<same-stem>.out inside MAKEFUN_OUTPUT_DIR (default /output).
Each answer is the fewest 4-directional moves from S to E, or -1
when E is unreachable.

Algorithm (chosen by benchmarking several approaches on generated
~320k-cell mazes; this one was fastest or tied-fastest on open,
random-wall, perfect-maze, comb and unreachable layouts, roughly
2x faster than a parsed-grid deque BFS and uniformly faster than
bidirectional BFS):

* Work directly on the raw bytes of a maze.  With stride = cols + 1,
  the four neighbours of cell p are p-1, p+1, p-stride, p+stride --
  no divmod, no (row, col) tuples.  The newline at each row end acts
  as a wall, so left/right moves can never wrap to another row.
* One bytes.translate pass (C speed) maps walls and newlines to 1
  and every open cell to 0, so "blocked or already visited" is a
  single truthiness test, and visiting a cell is grid[p] = 1.
* A padding row of 1s above and below the grid makes every neighbour
  index valid, so the inner loop needs no bounds checks at all.
* Breadth-first search by frontier lists: each level expands the
  whole frontier into the next list with the four neighbour checks
  unrolled.  The goal test is `goal in nxt`, a C-speed list scan,
  instead of a Python-level comparison per neighbour.
"""

import os

# Translate table: '#' (35) and '\n' (10) -> 1 (blocked), else 0 (open).
_TABLE = bytes(1 if i in (35, 10) else 0 for i in range(256))


def solve_maze(data):
    """Fewest moves from S to E in one maze given as raw bytes, or -1."""
    nl = data.find(b"\n")
    stride = (nl if nl != -1 else len(data)) + 1
    start = data.index(83) + stride  # 'S', shifted past the top pad row
    goal = data.index(69) + stride   # 'E'
    pad = b"\x01" * stride
    grid = bytearray(pad)
    grid += data.translate(_TABLE)
    grid += pad
    grid[start] = 1

    frontier = [start]
    dist = 0
    while frontier:
        dist += 1
        nxt = []
        append = nxt.append
        for pos in frontier:
            nb = pos - 1
            if not grid[nb]:
                grid[nb] = 1
                append(nb)
            nb = pos + 1
            if not grid[nb]:
                grid[nb] = 1
                append(nb)
            nb = pos - stride
            if not grid[nb]:
                grid[nb] = 1
                append(nb)
            nb = pos + stride
            if not grid[nb]:
                grid[nb] = 1
                append(nb)
        if goal in nxt:
            return dist
        frontier = nxt
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()

    answers = [str(solve_maze(block))
               for block in data.strip(b"\n").split(b"\n\n") if block]

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, name[:-3] + ".out")
    with open(out_path, "wb") as fh:
        fh.write(("\n".join(answers) + "\n").encode("ascii"))
    os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
