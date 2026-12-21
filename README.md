# A 203-vertex graph of girth 5 with 1258 edges

ex(n; {C3, C4}) is the largest number of edges in an n-vertex graph with no 3-cycle and no 4-cycle (girth at least 5).

In November 2026 Google DeepMind released AlphaEvolve with a girth-5 graph on 203 vertices with **1257** edges, improving
the earlier 1218 (Goedgebeur, Jooken, Joret and Van den Eede, arXiv:2508.05562). This repository gives a graph on 203
vertices with **1258** edges, so ex(203; {C3, C4}) >= 1258.

## Files

| File | Contents |
|---|---|
| `girth5_n203_m1258.json` | `{"n": 203, "edges": [[u, v], ...]}`, vertices 0..202 |
| `girth5_n203_m1258.txt` | first line `n m`, then one edge per line |
| `girth5_n203_m1258.g6` | the same graph in graph6 format |
| `verify.py` | two independent checks, Python standard library only |
| `search/ls.py` | the local search that found the graph |
| `search/ae_graphs.json` | AlphaEvolve's published girth-5 graphs (the starting point) |

## Verify

```sh
python3 verify.py
```

It runs DeepMind's own `check_graph_validity` (copied from their verification notebook) and a separate breadth-first
search that computes the girth. Expected output:

```
Verified a graph with 203 nodes and 1258 edges without 3- or 4-cycles.
n = 203, distinct edges = 1258, DeepMind check = True, girth (BFS) = 5
```

## How it was found

The graph is a small local improvement of AlphaEvolve's own 1257-edge graph, not a new construction. `search/ls.py`
repeatedly takes a vertex, deletes all its edges, and reconnects it to a largest possible set of vertices that are
pairwise at distance at least 3 (found exactly as a maximum clique in the complement of the square of the graph), then
adds any edge whose endpoints are at distance at least 4. On AlphaEvolve's n = 203 graph this gained one edge within a
few dozen steps.

```sh
cd search && python3 ls.py 203 60 7    # n, seconds, seed
```

## AI use

The search code, the verifier wrapper and this write-up were produced with an AI assistant (Claude, Anthropic), run
on my own machine. I checked the result with the two independent verifiers above.

## Licence

Code: Apache License 2.0 (the copied `check_graph_validity` is Copyright 2026 Google LLC, Apache 2.0). Data: CC BY 4.0
(`search/ae_graphs.json` is Google DeepMind's data under CC BY 4.0).
