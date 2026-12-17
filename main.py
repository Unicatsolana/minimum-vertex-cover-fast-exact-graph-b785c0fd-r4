# SPDX-License-Identifier: MIT
"""Minimum vertex cover, exact, for batches of graphs with N <= 40.

Answer per graph is N - alpha(G).  Bipartite graphs of any density are
answered by Koenig's theorem (minimum cover = maximum matching, found
by augmenting paths after a bitset two-colouring); the two-colouring
fails fast on non-bipartite graphs, so it runs ungated.  Otherwise
alpha (maximum independent set) is found by Tomita-style branch and
bound over vertex bitmasks: a greedy clique cover of the remaining
graph (highest-numbered candidate first) bounds the search, branching
walks the cover order backwards, and only cliques past the incumbent
bound are recorded, with a greedy independent set seeding the
incumbent (seeded from both numbering ends).  Sparse graphs (average degree <= 3) also take degree <= 1
vertices immediately, in a separate search loop; large graphs split
into connected components.  Vertices are removed from masks by
subtraction (the bit is known set), and cover entries pack vertex and
clique index into one int, both measured faster than the obvious forms.

Reads the batch file in $MAKEFUN_INPUT_DIR (default /input), writes
one integer per graph to $MAKEFUN_OUTPUT_DIR (default /output).
Standard library only.  See README.md for the full description.
"""

import os

BIT = tuple(1 << i for i in range(40))
BL = int.bit_length
BC = int.bit_count


def alpha(adj, n, deg_sum):
    """Size of a maximum independent set of the graph given by adj masks."""
    full = (1 << n) - 1
    ncadj = [full & ~(adj[v] | BIT[v]) for v in range(n)]
    best = 0

    def rec(alive, cur, adj=adj, ncadj=ncadj, BIT=BIT, BL=BL):
        nonlocal best
        while alive:
            verts = []
            va = verts.append
            rest = alive
            color = 0
            limit = best - cur
            while rest and color < limit:
                color += 1
                cand = rest
                while cand:
                    v = BL(cand) - 1
                    rest -= BIT[v]
                    cand &= adj[v]
            while rest:
                color += 1
                cand = rest
                while cand:
                    v = BL(cand) - 1
                    va(v | (color << 6))
                    rest -= BIT[v]
                    cand &= adj[v]
            if color <= limit:
                return
            avail = alive
            for x in reversed(verts):
                if cur + (x >> 6) <= best:
                    return
                v = x & 63
                rec(avail & ncadj[v], cur + 1)
                avail -= BIT[v]
            return
        if cur > best:
            best = cur

    def rec_leaf(alive, cur, adj=adj, ncadj=ncadj, BIT=BIT, BL=BL, BC=BC):
        nonlocal best
        while alive:
            verts = []
            va = verts.append
            rest = alive
            color = 0
            leaf = -1
            limit = best - cur
            while rest and color < limit and leaf < 0:
                color += 1
                cand = rest
                while cand:
                    v = BL(cand) - 1
                    if BC(adj[v] & alive) <= 1:
                        leaf = v
                        break
                    rest -= BIT[v]
                    cand &= adj[v]
            while rest and leaf < 0:
                color += 1
                cand = rest
                while cand:
                    v = BL(cand) - 1
                    if BC(adj[v] & alive) <= 1:
                        leaf = v
                        break
                    va(v | (color << 6))
                    rest -= BIT[v]
                    cand &= adj[v]
            if leaf >= 0:
                cur += 1
                alive &= ncadj[leaf]
                continue
            if color <= limit:
                return
            avail = alive
            for x in reversed(verts):
                if cur + (x >> 6) <= best:
                    return
                v = x & 63
                rec_leaf(avail & ncadj[v], cur + 1)
                avail -= BIT[v]
            return
        if cur > best:
            best = cur

    search = rec_leaf if deg_sum <= 3 * n else rec

    def run(comp):
        nonlocal best
        alive = comp
        cur = 0
        while alive:
            v = BL(alive) - 1
            cur += 1
            alive &= ncadj[v]
        best = cur
        if comp == full:
            alive = comp
            cur = 0
            while alive:
                b = alive & -alive
                cur += 1
                alive &= ncadj[BL(b) - 1]
            if cur > best:
                best = cur
        search(comp, 0)
        return best

    if n < 28:
        return run(full)
    # Split into connected components; alpha adds over components.
    alive = full
    total = 0
    while alive:
        lsb = alive & -alive
        comp = lsb
        frontier = lsb
        while frontier:
            nb = 0
            f = frontier
            while f:
                b = f & -f
                nb |= adj[BL(b) - 1]
                f -= b
            frontier = nb & alive & ~comp
            comp |= frontier
        alive ^= comp
        total += run(comp)
    return total


def bipartite_cover(adj, n):
    """Minimum vertex cover size if the graph is bipartite, else None."""
    full = (1 << n) - 1
    seen = 0
    left = 0
    while seen != full:
        rest = full & ~seen
        frontier = rest & -rest
        seen |= frontier
        side = 0
        while frontier:
            if side == 0:
                left |= frontier
            nb = 0
            f = frontier
            while f:
                b = f & -f
                v = BL(b) - 1
                f -= b
                if adj[v] & frontier:
                    return None
                nb |= adj[v]
            frontier = nb & ~seen
            seen |= frontier
            side ^= 1
    match = [-1] * n

    def augment(u, seen_v):
        nb = adj[u]
        while nb:
            b = nb & -nb
            v = BL(b) - 1
            nb -= b
            if seen_v[v]:
                continue
            seen_v[v] = True
            if match[v] < 0 or augment(match[v], seen_v):
                match[v] = u
                return True
        return False

    size = 0
    while left:
        b = left & -left
        left -= b
        if augment(BL(b) - 1, [False] * n):
            size += 1
    return size


def solve_one(n, us, vs):
    adj = [0] * n
    for u, v in zip(us, vs):
        adj[u] |= BIT[v]
        adj[v] |= BIT[u]
    cover = bipartite_cover(adj, n)
    if cover is not None:
        return cover
    return n - alpha(adj, n, sum(map(BC, adj)))


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(x for x in os.listdir(in_dir) if x.endswith(".in"))
    if not names:
        names = sorted(os.listdir(in_dir))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()

    nums = list(map(int, data.split()))

    answers = []
    p = 1
    for _ in range(nums[0]):
        n = nums[p]
        m = nums[p + 1]
        p += 2
        us = nums[p:p + 2 * m:2]
        vs = nums[p + 1:p + 2 * m:2]
        p += 2 * m
        answers.append(str(solve_one(n, us, vs)))

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    out_path = os.path.join(out_dir, out_name)
    try:
        fh = open(out_path, "wb")
    except FileNotFoundError:
        os.makedirs(out_dir, exist_ok=True)
        fh = open(out_path, "wb")
    with fh:
        fh.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
