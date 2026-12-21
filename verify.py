#!/usr/bin/env python3
"""Verify girth5_n203_m1258.json two independent ways, using only the Python standard library.

1. check_graph_validity: copied verbatim (comments trimmed) from Google DeepMind's verification notebook
   maths/extremal_girth_5/verification.ipynb in https://github.com/google-deepmind/alphaevolve
   (Copyright 2026 Google LLC, Apache License 2.0).
2. A separate breadth-first search from every vertex that computes the girth (length of the shortest cycle).

Usage: python3 verify.py [graph.json]
"""
import json
import sys
from collections import deque


def check_graph_validity(n: int, edges: list[tuple[int, int]]) -> bool:
  """Checks that the graph with n nodes and given edges has no 3-cycles or 4-cycles."""
  edge_set = set()
  neighbors = [set() for _ in range(n)]

  for edge in edges:
    if len(edge) != 2:
      print(f'Graph check failed: invalid edge {edge}!')
      return False
    u, v = tuple(edge)
    if not (u in range(n) and v in range(n) and u != v):
      print(f'Graph check failed: invalid edge {edge}!')
      return False
    sorted_edge = tuple(sorted((u, v)))
    if sorted_edge in edge_set:
      print(f'Graph check failed: Edge {sorted_edge} was repeated!')
      return False

    edge_set.add(sorted_edge)
    neighbors[u].add(v)
    neighbors[v].add(u)

  for u, v in edge_set:
    common_neighbors = neighbors[u].intersection(neighbors[v])
    if common_neighbors:
      w = next(iter(common_neighbors))
      print(f'Graph check failed: 3-cycle {(u, v, w)} detected!')
      return False

  for u in range(n):
    distance_2_neighbors = dict()
    for v in neighbors[u]:
      for w in neighbors[v]:
        if w == u:
          continue
        if w in distance_2_neighbors:
          v_prime = distance_2_neighbors[w]
          print(f'Graph check failed: 4-cycle {(u, v_prime, w, v)} detected!')
          return False
        distance_2_neighbors[w] = v

  print(
      f'Verified a graph with {n} nodes and {len(edge_set)} edges without 3- or'
      ' 4-cycles.'
  )
  return True


def girth(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    best = None
    for s in range(n):
        dist = [-1] * n
        parent = [-1] * n
        dist[s] = 0
        queue = deque([s])
        while queue:
            x = queue.popleft()
            for y in adj[x]:
                if dist[y] < 0:
                    dist[y] = dist[x] + 1
                    parent[y] = x
                    queue.append(y)
                elif parent[x] != y:
                    c = dist[x] + dist[y] + 1
                    if best is None or c < best:
                        best = c
    return best


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else 'girth5_n203_m1258.json'
    data = json.load(open(path))
    n, edges = data['n'], [tuple(e) for e in data['edges']]
    ok = check_graph_validity(n, edges)
    distinct = len({tuple(sorted(e)) for e in edges})
    g = girth(n, edges)
    print(f'n = {n}, distinct edges = {distinct}, DeepMind check = {ok}, girth (BFS) = {g}')
    sys.exit(0 if ok and g is not None and g >= 5 and distinct == len(edges) else 1)
