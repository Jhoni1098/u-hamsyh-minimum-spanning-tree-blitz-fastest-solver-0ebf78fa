# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![Make.fun](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![Rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Jhoni1098/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![Reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Jhoni1098/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

A fast exact Kruskal solver in pure Python 3.13 (`main.py`, standard library
only). It reads the single graph file in the input directory
(`MAKEFUN_INPUT_DIR`, falling back to `/input`) and writes the answer to the
matching `.out` file in the output directory (`MAKEFUN_OUTPUT_DIR`, falling
back to `/output`): the exact minimum spanning tree total weight, or `-1`
when the graph is not connected.

Approach, chosen for low constant factors at the stated limits
(n <= 50,000, m <= 100,000, weights < 2^62):

- Parse the whole file in one C-level pass. The input is plain decimal
  numbers separated by single spaces and newlines, so swapping those
  separators for commas makes it a JSON array of integers, which the
  standard library's C scanner (`_json.make_scanner`, with a
  `split()`/`int()` fallback) parses faster than tokenising by hand.
  The three strided slices then give endpoints and weights.
- Pack each edge into a single Python int, `(w << 17) | index`
  (m <= 100,000 < 2^17), and sort the packed ints with the built-in sort.
  Sorting plain ints avoids tuple comparisons and keeps the weight in
  the high bits, so numeric order is exactly weight order for
  arbitrary-precision weights.
- When the input lines are short the weights have few digits; if the
  largest weight is at most 128, counting buckets by weight replace
  packing and sorting (a large win on many-repeated-weights graphs).
- Scan edges in ascending order with an iterative union-find (path
  halving, union by size, all inlined with local variable bindings),
  stopping as soon as n - 1 edges are taken. The running total is a
  Python int, so answers past 2^63 stay exact. Self-loops and parallel
  edges need no special handling: a loop's endpoints always share a
  root, and parallel edges are considered in weight order.
- Trivial cases (`n == 1`, or fewer than n - 1 edges) are answered from
  the header alone without parsing the edge list. The answer file is
  written and closed before `os._exit(0)`, skipping interpreter
  shutdown work over the large temporary lists.

Correctness was checked against the public examples (including the practice
case) and against an independent Prim implementation on many random graphs
covering disconnected graphs, self-loops, parallel edges, zero weights and
weights near 2^62.
