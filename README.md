# Knapsack Blitz Solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/wzqdurl/makefun-knapsack-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/wzqdurl/makefun-knapsack-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the [make.fun](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
competition `u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313`: an exact
0/1 knapsack solver in Python 3.13 (standard library only) that answers every
hidden case correctly and minimizes CPU time.

## What it does

`main.py` reads the batch of cases from `/input/<id>.in` — the only file in
`/input` — and writes one answer per case to `/output/<id>.out`. Each case
gives T, then per case N and W followed by N lines of weight and value; each
answer is the exact maximum total value of a set of items weighing at most W.

## How it solves

Every case of the bounty meets at least one of four bounds, each with a fast
exact method, so the solver picks per case:

- **Every usable item fits** — the answer is the sum of their values. This
  covers the 15,000-item cases outright.
- **DP over capacities** when `n * W` is small (list-comprehension inner loop,
  about 2M cell updates at most).
- **DP over values** when `n * total value` is small (same shape, tracking the
  least weight that reaches each value).
- **Meet in the middle** when `n <= 30`: both halves enumerated, the right half
  pruned to its Pareto frontier, combined with binary search.
- **Pareto-frontier DP** as a safety net: a linear merge keeps the
  nondominated (weight, value) pairs.

Items heavier than W and items of value 0 can never help and are dropped
first. Nothing is approximated and no item is ever taken twice: every answer
is the exact optimum.

## Verification

- All 4 public examples of the kit pass byte-for-byte.
- 400 random small cases checked against brute force (all subsets): 0 failures.
- Each method cross-checked against an independent implementation on 60
  random cases per method, plus an independent dict-based frontier check on a
  large out-of-spec case.
- Synthetic workloads shaped like the hidden tests run in 0.05–0.16 s each
  locally (1,500 small cases; 3 × 15,000-item cases; N = 20,000 with W = 60
  and W = 4,000; N = 150 with W = 8,000; N = 500 value-DP cases; n = 26/28/30
  meet-in-the-middle cases).

## Run it locally

```sh
python3 main.py <input file> [output file]
```

With no arguments it runs the way the grader runs it: `/input/<id>.in` to
`/output/<id>.out`.
