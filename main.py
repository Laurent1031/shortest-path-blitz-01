"""Shortest Path Blitz solver.

Reads the single case in $MAKEFUN_INPUT_DIR (default /input) and writes
answers to $MAKEFUN_OUTPUT_DIR (default /output).

Encoding trick: nodes are < 32768, so an edge u->v of weight w is stored
as the single int (w << 15) | v, and a distance d to node x is stored
(and heap-ordered) as (d << 15) | x.  Relaxing an edge is then one
addition: k = (d << 15) + edge, with v = k & 32767, and k compares
correctly against the stored encoded distance of v.  All arithmetic is
exact integer arithmetic, so answers past 2**53 stay exact.
"""

from heapq import heappop, heappush
from itertools import islice
from os import environ, listdir

INF = 1 << 72  # encoded distances stay below 2**70 (path <= 25000 * 10**12)


def main():
    indir = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outdir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = ""
    for fn in listdir(indir):
        if fn.endswith(".in"):
            name = fn
            break
    with open(indir + "/" + name, "rb") as f:
        data = f.read()

    it = map(int, data.split())
    n = next(it)
    m = next(it)
    q = next(it)
    ans = ["0"] * q  # s == t queries keep "0"; answers are stored
    # as strings so each distinct answer is converted only once

    if m == 0:
        for i, (s, t) in enumerate(zip(it, it)):
            if s != t:
                ans[i] = "-1"
    else:
        adj = [[] for _ in range(n)]
        # Sample the first edges' weights to pick the queue strategy.
        # The bucket queue below is correct for any weights; the sample
        # only decides whether it is likely to be the faster queue.
        smax = 0
        head = m if m < 2048 else 2048
        eit = islice(it, 3 * head)
        for u, v, w in zip(eit, eit, eit):
            if w > smax:
                smax = w
            adj[u].append((w << 15) | v)
        eit = islice(it, 3 * (m - head))
        for u, v, w in zip(eit, eit, eit):
            adj[u].append((w << 15) | v)

        # Group queries by source, deduplicating (s, t) pairs.
        groups = {}
        for i, (s, t) in enumerate(zip(it, it)):
            if s == t:
                continue
            g = groups.get(s)
            if g is None:
                groups[s] = {t: [i]}
            else:
                lst = g.get(t)
                if lst is None:
                    g[t] = [i]
                else:
                    lst.append(i)

        mark = bytearray(n)  # targets of the current source not yet settled
        push = heappush
        pop = heappop

        if smax <= 64 and m >= 8000 and len(groups) <= 8:
            # Small integer weights: many nodes share a distance, so keep
            # one bucket per distinct distance and heap only the distances.
            for s, g in groups.items():
                for t in g:
                    mark[t] = 1
                left = len(g)
                dist = [INF] * n
                dist[s] = s
                buckets = {0: [s]}
                heap = [0]
                while heap:
                    ds = pop(heap)
                    for u in buckets.pop(ds):
                        if (ds | u) != dist[u]:
                            continue
                        if mark[u]:
                            mark[u] = 0
                            left -= 1
                            if not left:
                                break
                        for e in adj[u]:
                            k = ds + e
                            v = k & 32767
                            if k < dist[v]:
                                dist[v] = k
                                nds = k & ~32767
                                b = buckets.get(nds)
                                if b is None:
                                    buckets[nds] = [v]
                                    push(heap, nds)
                                else:
                                    b.append(v)
                    if not left:
                        break
                for t, idxs in g.items():
                    d = dist[t]
                    val = "-1" if d == INF else str(d >> 15)
                    for i in idxs:
                        ans[i] = val
                    mark[t] = 0
        elif len(groups) <= 16:
            # Few sources: a fresh distance array per source is cheapest.
            for s, g in groups.items():
                for t in g:
                    mark[t] = 1
                left = len(g)
                dist = [INF] * n
                dist[s] = s
                heap = [s]
                while heap:
                    key = pop(heap)
                    u = key & 32767
                    if key != dist[u]:
                        continue
                    if mark[u]:
                        mark[u] = 0
                        left -= 1
                        if not left:
                            break
                    ds = key & ~32767
                    for e in adj[u]:
                        k = ds + e
                        v = k & 32767
                        if k < dist[v]:
                            dist[v] = k
                            push(heap, k)
                for t, idxs in g.items():
                    d = dist[t]
                    val = "-1" if d == INF else str(d >> 15)
                    for i in idxs:
                        ans[i] = val
                    mark[t] = 0
        else:
            # Many sources with small reach: one distance array, reset
            # only the nodes a search actually touched.
            dist = [INF] * n
            for s, g in groups.items():
                for t in g:
                    mark[t] = 1
                left = len(g)
                dist[s] = s
                touched = [s]
                heap = [s]
                while heap:
                    key = pop(heap)
                    u = key & 32767
                    if key != dist[u]:
                        continue
                    if mark[u]:
                        mark[u] = 0
                        left -= 1
                        if not left:
                            break
                    ds = key & ~32767
                    for e in adj[u]:
                        k = ds + e
                        v = k & 32767
                        if k < dist[v]:
                            if dist[v] == INF:
                                touched.append(v)
                            dist[v] = k
                            push(heap, k)
                for t, idxs in g.items():
                    d = dist[t]
                    val = "-1" if d == INF else str(d >> 15)
                    for i in idxs:
                        ans[i] = val
                    mark[t] = 0
                for v in touched:
                    dist[v] = INF

    with open(outdir + "/" + name[:-3] + ".out", "wb") as f:
        f.write(("\n".join(ans) + "\n").encode())


main()
