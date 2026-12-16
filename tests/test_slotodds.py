import csv, io, os, sys, tempfile, unittest
from fractions import Fraction
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from slotodds import load_machine, analyze, write_par_csv
from slotodds.model import line_pay
from slotodds.simulate import simulate

EX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "examples")


def tiny(weights=(1, 1), wild=None):
    d = {"rows": 1,
         "reels": [{"strip": ["A", "B"], "virtual_weights": list(weights)} for _ in range(3)],
         "paytable": [{"pattern": ["A", "A", "A"], "pay": 10}]}
    if wild:
        d["reels"][1]["strip"] = ["A", "W"]
        d["wild"] = "W"
    return load_machine(d)


def brute(m):
    """Independent check: walk every virtual stop combination, no grouping."""
    tables = [[p for p, w in enumerate(r.weights) for _ in range(w)] for r in m.reels]
    n = len(m.lines)
    pay_sum, hits, total = Fraction(0), 0, 0
    ks = sorted(m.scatter_pays)
    for stops in product(*tables):
        cols = [m.window(r, p) for r, p in zip(m.reels, stops)]
        pay = Fraction(0)
        for ln in m.lines:
            pay += Fraction(line_pay(m, [cols[r][ln[r]] for r in range(len(cols))])[0], n)
        cnt = sum(1 for c in cols for s in c if s == m.scatter) if m.scatter else 0
        el = [k for k in ks if k <= cnt]
        if el:
            pay += m.scatter_pays[el[-1]]
        pay_sum += pay
        hits += pay > 0
        total += 1
    return pay_sum / total, Fraction(hits, total)


class Tiny(unittest.TestCase):
    def test_hand_computed_rtp(self):
        rep = analyze(tiny())
        self.assertEqual(rep.total_combinations, 8)
        self.assertEqual(rep.rtp, Fraction(10, 8))          # one winning combo of eight
        self.assertEqual(rep.hit_frequency, Fraction(1, 8))

    def test_virtual_stops_change_odds(self):
        rep = analyze(tiny(weights=(3, 1)))                  # A is 3 of 4 virtual stops per reel
        self.assertEqual(rep.total_combinations, 64)
        self.assertEqual(rep.hit_frequency, Fraction(27, 64))
        self.assertEqual(rep.rtp, Fraction(270, 64))

    def test_wild_substitutes(self):
        rep = analyze(tiny(wild=True))                       # middle reel: A or W, both complete the line
        self.assertEqual(rep.hit_frequency, Fraction(1, 4))

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            load_machine({"reels": [{"strip": ["A"], "virtual_weights": [0]}], "paytable": []})
        with self.assertRaises(ValueError):
            load_machine({"reels": [{"strip": ["A", "B"]}], "paytable": [{"pattern": ["A", "A"], "pay": 1}]})


class Examples(unittest.TestCase):
    def check(self, name):
        m = load_machine(os.path.join(EX, name))
        rep = analyze(m)
        rtp, hit = brute(m)
        self.assertEqual(rep.rtp, rtp)
        self.assertEqual(rep.hit_frequency, hit)
        return m, rep

    def test_classic_matches_brute_force(self):
        m, rep = self.check("classic-3reel.yaml")
        self.assertEqual(rep.total_combinations, 447636)
        self.assertAlmostEqual(float(rep.rtp), 0.904351, places=6)
        self.assertAlmostEqual(float(rep.hit_frequency), 0.179327, places=6)

    def test_video_matches_brute_force(self):
        m, rep = self.check("video-3x3-five-lines.yaml")
        self.assertEqual(rep.total_combinations, 60840)
        self.assertAlmostEqual(float(rep.rtp), 0.923550, places=6)
        self.assertAlmostEqual(float(rep.hit_frequency), 0.503731, places=6)

    def test_par_sheet_sums_to_rtp(self):
        for name in ("classic-3reel.yaml", "video-3x3-five-lines.yaml"):
            m = load_machine(os.path.join(EX, name))
            with tempfile.TemporaryDirectory() as d:
                path = os.path.join(d, "par.csv")
                rep = write_par_csv(m, path)
                with open(path, encoding="utf-8") as f:
                    rows = list(csv.reader(f))
            parts = [float(r[6]) for r in rows[1:] if r and (r[0].isdigit() or r[0] == "scatter")]
            self.assertAlmostEqual(sum(parts), float(rep.rtp) * 100, places=3)

    def test_simulation_agrees(self):
        m = load_machine(os.path.join(EX, "video-3x3-five-lines.yaml"))
        r, h = simulate(m, 200000, seed=7)
        self.assertAlmostEqual(r, float(analyze(m).rtp), delta=0.02)
        self.assertAlmostEqual(h, float(analyze(m).hit_frequency), delta=0.005)


if __name__ == "__main__":
    unittest.main()
