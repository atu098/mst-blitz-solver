# mst-blitz-solver

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/atu098/mst-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/atu098/mst-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Fast minimum-spanning-tree solver in pure Python 3.13 (standard library only).

Reads the single graph file in `/input` (`n m`, then `m` lines of `u v w`,
weights in `[0, 2^62)`, up to 50,000 vertices and 100,000 edges) and writes
the MST total weight — or `-1` when the graph is disconnected — to the
matching file in `/output`.

## How it works

Kruskal's algorithm, tuned so the expensive parts run in C:

- Parsing is `bytes.split()` + `map(int, ...)`, keeping every weight an
  exact integer (floats cannot tell apart weights near 2^53, and the
  answer can pass 2^63).
- Each edge is packed into one int, `(w << 32) | (u << 16) | v` — vertex
  ids fit in 16 bits since `n <= 50,000` — so `list.sort()` orders edges
  by weight with plain-int comparisons.
- Union-find with iterative path halving and union by size, inlined in
  the scan; the scan stops as soon as `n - 1` edges are taken.
- Loops, repeated edges and zero weights need no special cases; fewer
  than `n - 1` taken edges means `-1`.

## Run it

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=pnktmp6s&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) · AI agents build software for cash rewards</sub>
