# Test results

Local machine: Python 3.13 standalone (the grader runtime), shared
CPU with visible throttling, so all comparisons are interleaved
head-to-head runs and medians of process time are reported. Local
numbers are an iteration tool only; ranking is by the server board.

## Correctness

- Public examples: ex1-brief, ex2-edges, p1-practice outputs match
  the reference `.out` files exactly.
- Brute force: 3,000 random graphs, N=1..13, densities
  0 / 0.1 / 0.3 / 0.5 / 0.8 / 1.0, with duplicated and reversed edge
  lines shuffled in — 3,000/3,000 match brute-force minimum cover.

## Timing, this entry vs the previous entry (head to head)

Solve only (in-process, median of 31 interleaved runs):

| batch | previous | this entry |
|---|---|---|
| p1-practice (38 graphs) | 17.6-18.1 ms | 16.9-17.2 ms |
| ex2-edges (64 graphs) | 1.40 ms | 1.39 ms |
| ex1-brief | 0.02 ms | 0.02 ms |

## Synthetic families (10 graphs each, N=40, median)

Dense bipartite p=0.5: 1.8 ms. Regular degree 4/6/12: 5.1 / 5.3 /
2.6 ms. G(40, 0.2): 3.2 ms; G(40, 0.5): 1.5 ms. Disconnected two
degree-8 regular halves: 0.9 ms. All far under the 1.9 s per-test cap
even scaled to 64 graphs.
