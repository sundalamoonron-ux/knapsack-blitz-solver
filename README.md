[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/sundalamoonron-ux/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/sundalamoonron-ux/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz — Fastest Solver

Exact 0/1 knapsack solver in Python 3.13, standard library only, written for
the [make.fun bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

## Run

```sh
python3 main.py
```

The program reads the batch from `/input/<id>.in` (the only file in `/input`)
and writes one answer line per case to `/output/<id>.out`. Standard input is
closed and standard output is not read. For local testing, pass the paths
explicitly: `python3 main.py in.txt out.txt`.

## Strategy

Every case meets at least one of four bounds, and the solver picks the
cheapest exact method per case:

- **All items fit** — the answer is the total value (checked first).
- **n × W small** — DP over capacities, classic 1-D table, reversed loop.
- **n × total value small** — DP over values (minimum weight per value).
- **n ≤ 30** — meet in the middle (subset sums, sorted prefix-max + bisect).
- A Pareto-frontier pass is kept as a fallback for any case the bounds above
  do not cover.

Items heavier than the capacity are dropped first, zero-value items never
help and are dropped too, and the whole input is parsed in one bulk
`map(int, data.split())` pass. Per-case dispatch keeps the work close to the
cheapest method the case allows.
