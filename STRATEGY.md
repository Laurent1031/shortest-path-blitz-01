# Strategy

## Problem shape

One case per run: `N` up to 25,000, `M` up to 60,000 directed edges with
integer weights 0..10^12, `Q` up to 50,000 queries `(s, t)`, and a total
reach (summed over distinct query sources) of at most 160,000. Answers
are exact integers, some past 2^53. Scoring is CPU time among entries
that pass every hidden test, so the program is built to spend as little
time as possible in parsing, graph building, and searching alike.

## Key ideas

1. **Stream parsing.** `map(int, data.split())` is consumed as an
   iterator: header, then edges via `islice` + `zip(it, it, it)`, then
   queries. No intermediate list of all integers is built.

2. **Packed-integer edges and distances.** Node ids are below 32768, so
   an edge is stored as `(w << 15) | v` and a distance `d` to node `x`
   as `(d << 15) | x`. Relaxation is a single addition
   `k = (d << 15) + edge`; `v = k & 32767`; and `k` compares correctly
   against `v`'s stored packed distance (equal low bits). Heap entries
   are the same packed ints, so `heapq` never compares tuples and no
   tuple is allocated per edge or per push. Exactness is preserved:
   packed values stay below 2^70 and Python ints are exact.

3. **One search per distinct source, early stop.** Queries are grouped
   by source with duplicate `(s, t)` pairs deduplicated (repeated-pair
   tests collapse to a handful of targets). `s == t` answers 0 without
   a search. A bytearray marks the current source's unsettled targets;
   the search stops the moment the last one is settled instead of
   exploring the whole reach.

4. **Queue chosen by weight scale.** The first up-to-2048 edges are
   sampled while building the graph. If their weights are all small
   (<= 64) on a large graph with few sources, many nodes share a
   distance, so a bucket queue is used: a dict from packed distance to
   the list of nodes at that distance, with a heap over distinct
   distances only. This is correct for any weights (the sample only
   picks the faster queue); on the small-weight/tie-heavy shape it
   beats the per-node heap, while on wide-weight shapes (road grids,
   fan-outs, chains) the plain packed heap is faster and is kept.

5. **Distance-array reuse for many sources.** With few sources a fresh
   `[INF] * n` per source is cheapest. With many sources (small-graph
   tests with hundreds of sources) one array is reused and only the
   nodes a search touched are reset, avoiding an O(n) allocation and
   fill per source.

6. **Degenerate cases.** `M == 0` is answered directly while parsing
   queries. Self-loops and parallel edges need no special handling:
   with non-negative weights a self-loop can never improve its own
   node's distance, and parallel edges relax independently.

## What was measured and rejected

- Tuple edges `(v, w)` with tuple heap entries: slower in both build
  and search than the packed encoding.
- Parallel adjacency lists (`zip(vs, ws)`): slower.
- Bucket queue on wide-weight graphs: much slower (nearly every
  distance is distinct, so dict/list overhead replaces one heap push).
- Circular Dial buckets: needs the exact maximum weight; computing it
  over all edges costs more across all tests than it saves on the
  small-weight one. The bucket queue needs no maximum.
- Sorting high-degree adjacency lists: the scan + sort cost offsets
  the small search gain.
- Bidirectional search per query: query grouping already reuses each
  source's search across all its targets, and reverse adjacency would
  cost a second graph build.
