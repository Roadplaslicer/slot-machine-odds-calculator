# Slot Machine Odds Calculator

A slot machine odds calculator turns two things, the reel strips and the paytable, into every combination probability, the hit frequency and the RTP. Each combination's probability is the product of the virtual stops that show its symbols on each reel, divided by the product of all virtual stops.

![Slot machine odds calculator: three reel strips with a payline and probability bars](assets/banner.webp)

This is a small Python package. You describe a machine in YAML, run one command, and get a PAR-sheet CSV with the probability, the "1 in N" odds and the RTP contribution of every paying outcome. All arithmetic is exact (integer counts and fractions), and the tests check it against a brute-force walk over every virtual stop.

The two example machines are invented. Providers do not publish the real reel strips or virtual-stop maps of their games, so no file here describes a real slot. If you want the RTP figures providers do publish, start from the [slot RTP database](https://roadplaslicer.github.io/slot-rtp-data/what-is-rtp/?utm_source=github&utm_medium=readme&utm_campaign=Roadplaslicer).

18+. Every slot pays back less than it takes in over time. Nothing in this repository changes that, and no reel layout is a system for winning. If gambling stops being fun, [GambleAware](https://www.gambleaware.org/) offers free, confidential help.

## Quick start

```bash
pip install -r requirements.txt        # PyYAML only
python -m slotodds examples/classic-3reel.yaml --par par.csv
python -m unittest -q tests.test_slotodds
```

Output for the classic example:

```text
combinations       447636
RTP, total         90.4351%
hit frequency      17.9327%  (1 in 5.58)
```

## Reel strips and virtual stops

A reel strip is the ordered list of symbols printed on a reel. In the YAML it is `strip`. A mechanical reel with 22 stops gives 22 x 22 x 22 = 10,648 combinations, which is too few for a large jackpot at a sensible price. Modern machines pick a number from a random number generator and map it to a physical stop through a table. Each physical stop gets a number of virtual stops, so a symbol can be printed once on the strip and still be rare.

```yaml
reels:
  - strip:           [SEVEN, BLANK, BAR1, BLANK, CHERRY, ...]
    virtual_weights: [1,     4,     3,    4,     3,      ...]
```

In the classic example each strip has 22 physical stops, but the reels have 73, 73 and 84 virtual stops, so there are 447,636 equally likely combinations. The SEVEN is one stop in 22 on every strip, yet 1 in 447,636 spins lines up three of them.

The mapping matters more than the strip. Keep the same strips and the same paytable but give every physical stop a single virtual stop, and the classic machine's RTP rises to 148.05% with a hit frequency of 21.35%. Only the virtual-stop table takes it down to 90.44%.

## Combination probabilities

For one payline the reels are independent. Let `n_r(s)` be the number of virtual stops on reel `r` that put symbol `s` on that line, and `V_r` the virtual stops of the reel. Then

```text
P(a, b, c) = n_1(a) * n_2(b) * n_3(c) / (V_1 * V_2 * V_3)
```

The package applies the paytable to every symbol triple, keeps the highest matching entry per line, and records the integer count of combinations. Patterns can use `*` for any symbol, a group such as `ANYBAR`, and a wild that substitutes for everything except the scatter.

## Hit frequency

Hit frequency is the share of spins that pay anything. Per-line odds are not enough for it, because on a multi-line machine one spin can win on several lines at once. The package therefore enumerates the distinct windows each reel can show and weights them by their virtual stops, which stays exact and keeps a 3-reel, 5-line machine to a few thousand cases.

| Machine | Combinations | RTP | Hit frequency |
|---|---|---|---|
| Classic 3-reel, one line | 447,636 | 90.4351% | 17.9327% (1 in 5.58) |
| 3x3, five lines, wild and scatter | 60,840 | 92.3550% | 50.3731% (1 in 1.99) |

A high hit frequency does not mean a high RTP. The second machine pays something on half of its spins, but its most common win, three LEAF, returns 4 credits on a 5-credit bet. For how results spread around the average, see [slot volatility explained with simulated sessions](https://roadplaslicer.github.io/slot-rtp-data/slot-volatility/?utm_source=github&utm_medium=readme&utm_campaign=Roadplaslicer).

## RTP as a sum over paylines

RTP is the sum, over every paying outcome on every line, of probability times pay, divided by the number of lines (one credit per line), plus the scatter term paid on the total bet.

```text
RTP = ( sum over lines, sum over outcomes of P x pay ) / lines  +  sum of P(scatter count) x scatter pay
```

The classic machine, broken down by paytable entry (a combination that matches several entries is counted once, at its best pay):

| Paytable entry | Pay | Combinations | RTP | 1 in |
|---|---|---|---|---|
| SEVEN SEVEN SEVEN | 1500 | 1 | 0.3351% | 447,636 |
| BAR3 BAR3 BAR3 | 300 | 1 | 0.0670% | 447,636 |
| BAR2 BAR2 BAR2 | 150 | 324 | 10.8570% | 1,381.6 |
| BAR1 BAR1 BAR1 | 60 | 1,296 | 17.3713% | 345.4 |
| CHERRY CHERRY CHERRY | 30 | 648 | 4.3428% | 690.8 |
| ANYBAR ANYBAR ANYBAR | 12 | 5,067 | 13.5834% | 88.3 |
| CHERRY CHERRY * | 8 | 8,424 | 15.0551% | 53.1 |
| CHERRY * * | 2 | 64,512 | 28.8234% | 6.9 |

The two top prizes add 0.40 points to an RTP of 90.44%. The rest comes from small, frequent wins, and the jackpot mostly changes how a session feels. A million-spin simulation of this machine (`--simulate 1000000`, seed 1) gives 91.2734%, nearly a point above the exact figure. A 1-in-447,636 prize shows up only two or three times in a million spins, so the estimate wanders, and the exact figure from the package is the one to trust.

## Building a PAR sheet

`--par par.csv` writes one row per paying outcome, then a footer with totals.

```text
line,outcome,pay_per_line_bet,combinations,probability,one_in,rtp_contribution_pct
1,SEVEN SEVEN SEVEN,1500,1,0.0000022340,447636.00,0.335094
1,BAR2 BAR2 BAR2,150,324,0.0007238024,1381.59,10.857036
...
total_combinations,447636
rtp_total_pct,90.435086
hit_frequency_pct,17.932651
```

Ready-made sheets are in `examples/`. The `rtp_contribution_pct` column of a sheet adds up to the total RTP, and a test checks that. Real PAR sheets are the manufacturers' probability accounting documents, and regulators use them to approve a game. Harrigan and Dixon describe what they contain and what they imply for players in ["PAR Sheets, probabilities, and slot machine play"](https://doi.org/10.4309/jgi.2009.23.5) (Journal of Gambling Issues). Pennsylvania's slot machine design rules, for instance, require that every possible combination be available for random selection on each play ([58 Pa. Code 461a.7](https://law.cornell.edu/regulations/pennsylvania/58-Pa-Code-SS-461a-7)), which matches the equal-chance virtual stops modelled here.

## Example machines

| File | Reels x rows | Lines | Features |
|---|---|---|---|
| `examples/classic-3reel.yaml` | 3 x 1 | 1 | `ANYBAR` group, cherry pays on reel 1 |
| `examples/video-3x3-five-lines.yaml` | 3 x 3 | 5 | wild, 3-scatter pay on total bet |

Use it from Python as well:

```python
from slotodds import load_machine, analyze

m = load_machine("examples/video-3x3-five-lines.yaml")
rep = analyze(m)
print(f"{m.total_combinations} combinations")
print(f"RTP {float(rep.rtp):.4%}, hit frequency {float(rep.hit_frequency):.4%}")
```

```text
60840 combinations
RTP 92.3550%, hit frequency 50.3731%
```

Limits: one win per line (the highest), wins counted left to right, no free spins, cascades or other bonus features. Hit-frequency enumeration grows with the product of the distinct windows per reel, so machines with five long strips are slow in pure Python.

## FAQ

### How do you calculate slot machine odds?

Count, for each reel, the virtual stops that show each symbol on the payline. Multiply those counts across the reels and divide by the product of the virtual stops. The result is the probability of that exact combination.

### What is a virtual stop?

A virtual stop is one entry in the table that maps a random number to a physical reel stop. Giving a stop many virtual stops makes its symbol common, and giving it one makes it rare, whatever the strip shows.

### How is hit frequency different from RTP?

Hit frequency counts how often a spin pays anything. RTP is the average amount returned per unit staked. A machine can pay often in small amounts and still have a low RTP.

### Can I use the real reel strips of a slot I play?

Only if you have them from a legitimate source. Providers do not publish them, and the examples here are invented. The RTP a provider publishes is the figure to compare against.

### Does knowing the odds help me win?

No. The calculator shows what a configuration returns on average, and the house edge is the part you cannot change.

## License

MIT, see `LICENSE`. The example machines are invented configurations and carry no third-party data.

Last updated: 16 December 2026.
