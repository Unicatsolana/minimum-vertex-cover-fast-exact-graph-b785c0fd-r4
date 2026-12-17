# Candidates considered

Scoring is least CPU time among exact entries. Every candidate was
measured head to head, interleaved, against the previous entry on the
public batches (p1-practice: 38 random-regular graphs, N=40, degree
4-13; ex2-edges: 64 mixed edge cases) and on synthetic random /
regular / bipartite / disconnected graphs. Numbers are local Python
3.13 process-time medians; the grader subtracts a null-entry control
and its board numbers are the only ranking evidence.

## Chosen changes over the previous entry

1. **Ungated bipartite shortcut.** The previous entry only tried
   Koenig's theorem at average degree <= 6. The bitset two-colouring
   fails within a few frontier steps on non-bipartite graphs, so
   running it always costs nothing measurable on p1-practice, and
   dense bipartite graphs (where every clique is a single edge and
   the clique-cover bound is weak) are answered by matching instead
   of search.
2. **Subtraction mask removal.** Vertices leave the remaining mask by
   `rest -= BIT[v]` instead of `rest ^= BIT[v]` (the bit is known
   set): about 8% off the search loop on p1-practice.
3. **Packed cover entries.** Vertex and clique index in one int
   (`v | color << 6`), one append instead of two, branch loop over
   `reversed(verts)`.
4. **Two-ended greedy seed.** A second greedy independent set taking
   lowest-numbered vertices first seeds the incumbent alongside the
   highest-first one, for about ten AND operations.
5. **Component split kept ungated for N >= 28.** Skipping it above
   average degree 6 saved about 1% on connected graphs but cost 3x
   on disconnected dense components (two degree-8 regular halves:
   2.9 ms vs 0.9 ms per 10 graphs), so the split stays.

Together: p1-practice solve 17.6 -> 16.9-17.2 ms median interleaved
against the previous entry, ex2-edges unchanged within noise.

## Rejected, with measurements

- **Colour-cutoff cover** (stop building cliques at the incumbent
  bound, branch the uncoloured rest): the uncoloured vertices still
  have to be branched, and the proof obligation does not shrink;
  slower than the full cover at every cutoff offset tried, and the
  naive early-return form is incorrect once the incumbent improves
  mid-branch.
- **Multi-seed greedy incumbents** (stride orders, degree orders):
  seeds land at alpha-2 or so and the search finds a better incumbent
  almost immediately; extra seeds only added overhead. The cheap
  second seed from the other numbering end is kept.
- **Local-search incumbent** ((1,2)-swap improvement with plateau
  perturbation): reached alpha on 22/38 p1 graphs from one start but
  cost about 8 ms doing it, more than the search time it saved.
- **Root colouring reuse** (filter the root cover order for children
  instead of recolouring): the uncompressed colour bound weakens too
  much; several times slower.
- **Degree-tier clique picks** (choose clique members from static
  degree tiers): node count drops but the per-pick tier scan costs
  more than it saves.
- **Memoisation** of visited alive masks: subproblems rarely repeat;
  a memoised include/exclude search took 124 ms on p1-practice.
- **Leaf reduction on denser graphs** (gate at average degree 4):
  slower on p1-practice; kept gated at 3.
- **Index-loop parsing** instead of slice parsing: identical timing;
  slices kept.
