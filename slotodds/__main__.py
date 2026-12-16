import argparse
from .model import load_machine
from .engine import analyze
from .par import write_par_csv
from .simulate import simulate


def main():
    ap = argparse.ArgumentParser(prog="slotodds", description="Exact slot odds from reel strips and a paytable.")
    ap.add_argument("machine", help="YAML machine file")
    ap.add_argument("--par", help="write the PAR-sheet CSV to this path")
    ap.add_argument("--simulate", type=int, metavar="SPINS", help="also run a seeded Monte Carlo check")
    a = ap.parse_args()
    m = load_machine(a.machine)
    rep = write_par_csv(m, a.par) if a.par else analyze(m)
    print("machine            %s" % m.name)
    print("reels x rows       %d x %d, %d line(s)" % (len(m.reels), m.rows, len(m.lines)))
    print("combinations       %d" % rep.total_combinations)
    print("RTP, lines         %.4f%%" % (float(rep.line_rtp) * 100))
    print("RTP, scatter       %.4f%%" % (float(rep.scatter_rtp) * 100))
    print("RTP, total         %.4f%%" % (float(rep.rtp) * 100))
    print("hit frequency      %.4f%%  (1 in %.2f)" % (float(rep.hit_frequency) * 100, 1 / float(rep.hit_frequency)))
    print()
    print("%-28s %8s %14s %10s %9s" % ("paytable entry", "pay", "combinations", "RTP %", "1 in"))
    agg = {}
    for li, combo, n, pay, idx in rep.line_rows:
        agg[idx] = agg.get(idx, 0) + n
    for idx in sorted(agg, key=lambda i: -m.pays[i][1]):
        pat, pay = m.pays[idx]
        n = agg[idx]
        print("%-28s %8s %14d %10.4f %9.1f" % (" ".join(pat), pay, n,
              100 * n * pay / rep.total_combinations / len(m.lines), rep.total_combinations / n))
    if a.simulate:
        print()
        r, h = simulate(m, a.simulate)
        print("simulated (%d spins, seed 1): RTP %.4f%%, hit frequency %.4f%%" % (a.simulate, r * 100, h * 100))


main()
