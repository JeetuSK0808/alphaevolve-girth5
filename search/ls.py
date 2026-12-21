#!/usr/bin/env python3
"""Local search for ex(n; {C3, C4}) (DeepMind AlphaEvolve 'extremal girth 5').  Moves:
  - add any edge uv with dist(u, v) >= 4 (keeps girth >= 5);
  - vertex reinsertion: strip all edges at v, reconnect v to a maximum set S of vertices pairwise at distance >= 3
    (S = max clique of the complement of the square of G - v), chosen at random among maxima; accepted if the edge count
    does not drop (plateau moves allowed) -- with prob p also accept a loss of 1.
Usage: ls.py n seconds seed [start.json]   (start defaults to AlphaEvolve's graph for n)"""
import json, os, random, sys, time
H = os.path.dirname(os.path.abspath(__file__))
def bits(x):
    while x:
        b = x & -x; yield b.bit_length() - 1; x ^= b
def maxclique(cand_mask, nbr, rnd, limit_nodes=200000):
    """max clique in graph given by nbr bitmasks restricted to cand_mask; greedy-coloring bound (Tomita MCQ)."""
    best = [0]; bestset = [[]]; nodes = [0]
    def color_sort(P):
        order, cols = [], []
        U = P; k = 0
        while U:
            k += 1; Q = U
            while Q:
                b = Q & -Q; v = b.bit_length() - 1; Q &= ~nbr[v] & ~b; U &= ~b; order.append(v); cols.append(k)
        return order, cols
    def expand(R, P):
        nodes[0] += 1
        if nodes[0] > limit_nodes: return
        order, cols = color_sort(P)
        for i in range(len(order) - 1, -1, -1):
            if len(R) + cols[i] <= best[0]: return
            v = order[i]; R.append(v); NP = P & nbr[v]
            if NP: expand(R, NP)
            elif len(R) > best[0]: best[0] = len(R); bestset[0] = list(R)
            elif len(R) == best[0] and rnd.random() < 0.5: bestset[0] = list(R)
            R.pop(); P &= ~(1 << v)
    expand([], cand_mask)
    return bestset[0]
class G:
    def __init__(s, n, E):
        s.n = n; s.adj = [0] * n
        for u, v in E: s.adj[u] |= 1 << v; s.adj[v] |= 1 << u
    def m(s): return sum(bin(a).count('1') for a in s.adj) // 2
    def ball2(s, v):
        r = s.adj[v]
        for u in bits(s.adj[v]): r |= s.adj[u]
        return r | (1 << v)
    def ball3(s, v):
        b2 = s.ball2(v); r = b2
        for u in bits(b2 & ~s.adj[v] & ~(1 << v)): r |= s.adj[u]
        return r
    def add_edges(s, rnd):
        added = 0; vs = list(range(s.n)); rnd.shuffle(vs)
        for u in vs:
            free = ((1 << s.n) - 1) & ~s.ball3(u)
            while free:
                c = list(bits(free)); v = rnd.choice(c)
                s.adj[u] |= 1 << v; s.adj[v] |= 1 << u; added += 1
                free &= ~s.ball3(u)
        return added
    def reinsert(s, v, rnd):
        old = s.adj[v]
        for u in bits(old): s.adj[u] &= ~(1 << v)
        s.adj[v] = 0
        full = ((1 << s.n) - 1) & ~(1 << v)
        # complement of square of G - v, on vertices != v
        b2 = [s.ball2(u) for u in range(s.n)]
        cnb = [full & ~b2[u] for u in range(s.n)]
        S = maxclique(full, cnb, rnd)
        return old, S
    def apply(s, v, S):
        for u in S: s.adj[u] |= 1 << v; s.adj[v] |= 1 << u
    def check(s):
        for u in range(s.n):
            for v in bits(s.adj[u]):
                if v > u and s.adj[u] & s.adj[v]: return False
            for w in range(u + 1, s.n):
                if bin(s.adj[u] & s.adj[w]).count('1') > 1: return False
        return True
    def edges(s): return [(u, v) for u in range(s.n) for v in bits(s.adj[u]) if v > u]
if __name__ == '__main__':
    n, secs, seed = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); rnd = random.Random(seed)
    E = json.load(open(sys.argv[4]))[str(n)] if len(sys.argv) > 4 else json.load(open(os.path.join(H, 'ae_graphs.json')))[str(n)]
    g = G(n, E); start = g.m(); g.add_edges(rnd); cur = g.m(); best = cur; bestE = g.edges()
    print(f'n={n} start {start} after greedy add {cur}', flush=True)
    t0 = time.time(); it = 0; stale = 0
    while time.time() - t0 < secs:
        it += 1; stale += 1
        if stale > 3000:  # kick: strip r random vertices, reinsert them one by one (exact), then greedy-add edges
            r = rnd.randint(2, 6); vs = rnd.sample(range(n), r); stale = 0
            for v in vs:
                for u in bits(g.adj[v]): g.adj[u] &= ~(1 << v)
                g.adj[v] = 0
            for v in vs:
                _, S = g.reinsert(v, rnd); g.apply(v, S)
            g.add_edges(rnd)
            if g.m() < best - 6:  # drifted too far: restart from best
                g = G(n, bestE)
            continue
        degs = [bin(a).count('1') for a in g.adj]
        mind = min(degs)
        v = rnd.choice([u for u in range(n) if degs[u] <= mind + 1]) if rnd.random() < 0.5 else rnd.randrange(n)
        old, S = g.reinsert(v, rnd)
        delta = len(S) - bin(old).count('1')
        if delta >= 0 or rnd.random() < 0.02: g.apply(v, S)
        else: g.apply(v, list(bits(old)))
        if delta != 0: g.add_edges(rnd)
        cur = g.m()
        if cur > best:
            assert g.check(); best = cur; bestE = g.edges(); stale = 0
            json.dump({str(n): bestE}, open(os.path.join(H, f'best_{n}_s{seed}.json'), 'w'))
            print(f'  it {it} t={time.time()-t0:.0f}s NEW BEST {best}', flush=True)
    print(f'n={n} done it={it} best {best} (AlphaEvolve {start})', flush=True)
