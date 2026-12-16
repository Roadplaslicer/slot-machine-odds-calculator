"""PAR-sheet style table: one row per paying outcome."""
import csv
from fractions import Fraction
from .engine import analyze

HEADER = ["line", "outcome", "pay_per_line_bet", "combinations", "probability",
          "one_in", "rtp_contribution_pct"]


def par_rows(m, rep=None):
    rep = rep or analyze(m)
    total, n_lines = rep.total_combinations, len(m.lines)
    rows = []
    for li, combo, n, pay, _ in rep.line_rows:
        p = Fraction(n, total)
        rows.append([li + 1, " ".join(combo), pay, n, float(p), float(1 / p),
                     float(p * pay / n_lines * 100)])
    rows.sort(key=lambda r: (-r[2], r[0], r[1]))
    return rows


def write_par_csv(m, path):
    rep = analyze(m)
    rows = par_rows(m, rep)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        for r in rows:
            w.writerow([r[0], r[1], r[2], r[3], "%.10f" % r[4], "%.2f" % r[5], "%.6f" % r[6]])
        if m.scatter:
            for k, p, pay in rep.scatter_rows:
                w.writerow(["scatter", "%d x %s" % (k, m.scatter), "%s (x total bet)" % pay,
                            "", "%.10f" % float(p), "%.2f" % (1 / float(p)) if p else "",
                            "%.6f" % float(p * pay * 100)])
        w.writerow([])
        w.writerow(["total_combinations", rep.total_combinations])
        w.writerow(["lines", len(m.lines)])
        w.writerow(["rtp_lines_pct", "%.6f" % (float(rep.line_rtp) * 100)])
        w.writerow(["rtp_scatter_pct", "%.6f" % (float(rep.scatter_rtp) * 100)])
        w.writerow(["rtp_total_pct", "%.6f" % (float(rep.rtp) * 100)])
        w.writerow(["hit_frequency_pct", "%.6f" % (float(rep.hit_frequency) * 100)])
    return rep
