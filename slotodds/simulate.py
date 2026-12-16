"""Monte Carlo cross-check of the exact result."""
import random
from .model import line_pay


def simulate(m, spins, seed=1):
    rng = random.Random(seed)
    tables = [[p for p, w in enumerate(r.weights) for _ in range(w)] for r in m.reels]
    ks = sorted(m.scatter_pays)
    paid_total, hits = 0.0, 0
    for _ in range(spins):
        cols = [m.window(r, rng.choice(t)) for r, t in zip(m.reels, tables)]
        pay = 0.0
        for ln in m.lines:
            pay += line_pay(m, [cols[r][ln[r]] for r in range(len(cols))])[0] / len(m.lines)
        if ks:
            cnt = sum(1 for c in cols for s in c if s == m.scatter)
            el = [k for k in ks if k <= cnt]
            if el:
                pay += m.scatter_pays[el[-1]]
        paid_total += pay
        hits += pay > 0
    return paid_total / spins, hits / spins
