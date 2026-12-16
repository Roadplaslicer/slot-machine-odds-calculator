"""Exact analysis. Reels are independent, so each payline is a product of
per-reel symbol counts. RTP is the sum over paylines (plus scatter).
Hit frequency needs the joint outcome of all lines, so it enumerates the
distinct windows each reel can show, not every virtual stop."""
from collections import Counter
from fractions import Fraction
from itertools import product
from .model import line_pay


class Report:
    pass


def _line_counts(m, li):
    """Per reel: Counter symbol -> virtual stops showing it on this line."""
    out = []
    for r, reel in enumerate(m.reels):
        row = m.lines[li][r]
        c = Counter()
        for pos, w in enumerate(reel.weights):
            c[m.window(reel, pos)[row]] += w
        out.append(c)
    return out


def line_outcomes(m, li):
    """List of (symbols, virtual-stop combinations, pay, pay_entry_index) for one payline,
    paying outcomes only."""
    per = _line_counts(m, li)
    res = []
    for combo in product(*[list(c) for c in per]):
        pay, idx = line_pay(m, combo)
        if pay:
            n = 1
            for c, s in zip(per, combo):
                n *= c[s]
            res.append((combo, n, pay, idx))
    return res


def scatter_distribution(m):
    """Probability (Fraction) of k scatter symbols in the whole window."""
    if not m.scatter:
        return {0: Fraction(1)}
    dist = {0: Fraction(1)}
    for reel in m.reels:
        per = Counter()
        tot = reel.virtual_stops
        for pos, w in enumerate(reel.weights):
            per[sum(1 for s in m.window(reel, pos) if s == m.scatter)] += w
        new = Counter()
        for k, p in dist.items():
            for j, w in per.items():
                new[k + j] += p * Fraction(w, tot)
        dist = dict(new)
    return dist


def analyze(m):
    rep = Report()
    total = m.total_combinations
    n_lines = len(m.lines)
    rep.total_combinations = total
    rep.bet = n_lines                     # one credit per line
    rep.line_rows = []                    # (line, symbols, combos, pay, entry)
    rtp = Fraction(0)
    for li in range(n_lines):
        for combo, n, pay, idx in line_outcomes(m, li):
            rep.line_rows.append((li, combo, n, pay, idx))
            rtp += Fraction(n * pay, total)
    rep.scatter_rows = []
    sd = scatter_distribution(m)
    for k, pay in sorted(m.scatter_pays.items()):
        p = sum(v for kk, v in sd.items() if kk == k)
        # a count above the largest listed pay uses the highest listed count at or below it
        rep.scatter_rows.append((k, p, pay))
    # counts above a listed one pay the highest listed entry that is <= count
    sc_ev = Fraction(0)
    ks = sorted(m.scatter_pays)
    rep.scatter_paid_prob = Fraction(0)
    for cnt, p in sd.items():
        elig = [k for k in ks if k <= cnt]
        if elig:
            sc_ev += p * m.scatter_pays[elig[-1]]
            rep.scatter_paid_prob += p
    rep.scatter_rtp = sc_ev / 1          # pay is in total bets, bet = 1 total unit
    rep.line_rtp = rtp / n_lines          # per unit of total bet
    rep.rtp = rep.line_rtp + rep.scatter_rtp
    rep.hit_frequency = _hit_frequency(m)
    return rep


def _hit_frequency(m):
    """P(spin pays anything) by enumerating distinct windows per reel."""
    groups = []
    for reel in m.reels:
        c = Counter()
        for pos, w in enumerate(reel.weights):
            c[m.window(reel, pos)] += w
        groups.append(list(c.items()))
    total = m.total_combinations
    hits = 0
    ks = sorted(m.scatter_pays)
    for combo in product(*groups):
        weight = 1
        wins = [w for _, w in combo]
        for w in wins:
            weight *= w
        cols = [c for c, _ in combo]
        paid = False
        for ln in m.lines:
            if line_pay(m, [cols[r][ln[r]] for r in range(len(cols))])[0]:
                paid = True
                break
        if not paid and ks:
            cnt = sum(1 for col in cols for s in col if s == m.scatter)
            paid = any(k <= cnt for k in ks)
        if paid:
            hits += weight
    return Fraction(hits, total)
