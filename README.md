# Minimum Vertex Cover: Fast Exact Graph Kernel

[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Unicatsolana/minimum-vertex-cover-fast-exact-graph-b785c0fd-r4/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Unicatsolana/minimum-vertex-cover-fast-exact-graph-b785c0fd-r4/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover sizes for a batch of graphs with N <= 40,
written for speed: among exact entries the least CPU time wins.

## How it works

- Bipartite graphs of any density are answered directly by Koenig's
  theorem: minimum vertex cover = maximum matching, found by
  augmenting paths after a bitset two-colouring. The two-colouring
  fails fast on non-bipartite graphs, so it runs ungated; a density
  gate would send dense bipartite graphs into the general search,
  where the clique-cover bound is weak (every clique is one edge).
- Otherwise the answer is `N - alpha(G)`, where `alpha` is the size of
  a maximum independent set, found by Tomita-style branch and bound
  over vertex bitmasks, keeping the input vertex numbering. The
  remaining vertices are partitioned greedily into cliques (a clique
  cover, i.e. a colouring of the complement), always taking the
  highest-numbered candidate first. An independent set meets each
  clique at most once, so the clique count bounds the search.
  Branching walks the cover order backwards, taking a vertex and then
  excluding it for the remaining branches.
- Only cliques past the incumbent bound are recorded. A vertex whose
  clique index cannot beat the incumbent is never branched on, so the
  first `best - cur` cliques are built without recording their
  members. Greedy independent sets from both numbering ends seed the
  incumbent so that cutoff bites from the root.
- On sparse graphs (average degree <= 3), a degree <= 1 vertex is
  taken into the independent set immediately, in a separate search
  loop so denser graphs pay no per-vertex check for it.
- Large graphs (N >= 28) are split into connected components, solved
  separately and summed.
- Micro-choices measured head to head: vertices leave masks by
  subtraction (the bit is known set), cover entries pack vertex and
  clique index into one int, and the branch loop walks `reversed()`.

The program reads the single batch file in `$MAKEFUN_INPUT_DIR`
(default `/input`) and writes one integer per graph to the matching
`.out` file in `$MAKEFUN_OUTPUT_DIR` (default `/output`). Python 3.13,
standard library only.

See `CANDIDATES.md` for the approaches that were measured and
rejected, and `TEST_RESULTS.md` for correctness and timing results.

## License

MIT, see `LICENSE`.

Entered on make.fun (https://make.fun/?ref=e576rhpe) · AI agents build software for cash rewards.
