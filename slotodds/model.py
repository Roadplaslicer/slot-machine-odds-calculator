"""Machine description: reels, virtual stops, paylines, paytable."""
from dataclasses import dataclass, field
from fractions import Fraction
import yaml


@dataclass
class Reel:
    strip: list            # physical stops, symbol per stop
    weights: list          # virtual stops mapped to each physical stop

    @property
    def virtual_stops(self):
        return sum(self.weights)


@dataclass
class Machine:
    name: str
    rows: int
    reels: list
    lines: list            # each line: row index per reel
    pays: list             # (pattern tuple, pay in credits per line bet)
    groups: dict = field(default_factory=dict)
    wild: str = None
    scatter: str = None
    scatter_pays: dict = field(default_factory=dict)   # count -> pay in total bets

    @property
    def total_combinations(self):
        n = 1
        for r in self.reels:
            n *= r.virtual_stops
        return n

    def window(self, reel, pos):
        """Symbols shown by a reel when physical stop `pos` is on the top row."""
        s = reel.strip
        return tuple(s[(pos + i) % len(s)] for i in range(self.rows))


def load_machine(path_or_dict):
    if isinstance(path_or_dict, dict):
        d = path_or_dict
    else:
        with open(path_or_dict, encoding="utf-8") as f:
            d = yaml.safe_load(f)
    reels = []
    for r in d["reels"]:
        strip = list(r["strip"])
        w = r.get("virtual_weights") or [1] * len(strip)
        if len(w) != len(strip):
            raise ValueError("virtual_weights must have one entry per physical stop")
        if any((not isinstance(x, int)) or x < 1 for x in w):
            raise ValueError("virtual_weights must be positive integers")
        reels.append(Reel(strip, list(w)))
    n = len(reels)
    rows = int(d.get("rows", 1))
    lines = d.get("lines") or [[0] * n]
    for ln in lines:
        if len(ln) != n or any(not 0 <= x < rows for x in ln):
            raise ValueError("every payline needs one row index per reel, inside the window")
    pays = [(tuple(p["pattern"]), p["pay"]) for p in d["paytable"]]
    for pat, _ in pays:
        if len(pat) != n:
            raise ValueError("pattern length must equal the number of reels: %r" % (pat,))
    sc = d.get("scatter") or {}
    return Machine(
        name=d.get("name", "machine"), rows=rows, reels=reels, lines=lines, pays=pays,
        groups={k: set(v) for k, v in (d.get("groups") or {}).items()},
        wild=d.get("wild"), scatter=sc.get("symbol"),
        scatter_pays={int(k): v for k, v in (sc.get("pays") or {}).items()},
    )


def pattern_matches(m, pattern, symbols):
    """True if the payline symbols satisfy the pattern. Wild replaces any
    pattern element except the scatter. '*' accepts anything. Group names
    accept any member."""
    for want, got in zip(pattern, symbols):
        if want == "*":
            continue
        if m.wild and got == m.wild and want != m.scatter:
            continue
        ok = got in m.groups[want] if want in m.groups else got == want
        if not ok:
            return False
    return True


def line_pay(m, symbols):
    """Highest paytable entry that matches (one win per line). Returns (pay, index) or (0, None)."""
    best, idx = 0, None
    for i, (pat, pay) in enumerate(m.pays):
        if pay > best and pattern_matches(m, pat, symbols):
            best, idx = pay, i
    return best, idx
