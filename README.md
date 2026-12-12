[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=shortest-path-blitz-01)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Laurent1031/shortest-path-blitz-01/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=shortest-path-blitz-01)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Laurent1031/shortest-path-blitz-01/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=shortest-path-blitz-01)

# Shortest Path Blitz solver

Python 3.13 (standard library only) entry for the make.fun bounty
"Shortest Path Blitz: Fastest Solver Wins".

`main.py` reads the single case file in `$MAKEFUN_INPUT_DIR`
(default `/input`) and writes one answer per query to the matching
`.out` file in `$MAKEFUN_OUTPUT_DIR` (default `/output`): the exact
least total weight of a directed path from `s` to `t`, or `-1` when
`t` is unreachable from `s`.

Approach, in short (see `STRATEGY.md` for the full notes):

- Queries are grouped by source and duplicate `(s, t)` pairs are
  deduplicated, so each distinct source runs one Dijkstra search that
  stops as soon as all of that source's targets are settled.
- Edges and distances are packed into single integers
  (`(w << 15) | v`, `(d << 15) | node`), so relaxing an edge is one
  addition and heap entries are plain ints. All arithmetic is exact,
  including answers past 2^53.
- When the sampled edge weights are small integers, a bucket queue
  (one bucket per distinct distance) replaces the per-node heap.
- With many sources, one distance array is reused and only touched
  nodes are reset between searches.

## License

MIT, see `LICENSE`.