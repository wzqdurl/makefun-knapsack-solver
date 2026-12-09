"""Exact 0/1 knapsack solver (Python 3.13, standard library only).

Reads the single batch file from /input/<id>.in and writes one answer
per case to /output/<id>.out. Standard input is closed and standard
output is not read, so all I/O goes through those files.

For each case the solver picks, case by case, the exact method that is
fast under a bound the case meets:

* every usable item fits -> the sum of their values;
* DP over capacities when n * W is small;
* DP over values when n * total value is small;
* meet in the middle when n is at most 30;
* a Pareto-frontier DP as a safety net for anything else.

Only items with weight at most W and value above 0 can ever help, so
the rest are dropped first. No item is ever taken twice and no
approximation is used anywhere: every answer is the exact optimum.
"""

import os
import sys
from bisect import bisect_right

INF = 1 << 62


def dp_capacity(items, W):
    """Max value with capacity W; cost is about n * W cell updates."""
    dp = [0] * (W + 1)
    for w, v in items:
        # dp[c] = max(dp[c], dp[c - w] + v) for c >= w. The comprehension
        # reads the old row (the slice is a copy) and replaces the tail.
        dp[w:] = [a if a >= b + v else b + v
                  for a, b in zip(dp[w:], dp)]
    return dp[W]


def dp_value(items, W, total_value):
    """Max value with capacity W; cost is about n * total_value updates.

    dp[x] is the least weight reaching value exactly x.
    """
    dp = [0] + [INF] * total_value
    for w, v in items:
        dp[v:] = [a if a <= b + w else b + w
                  for a, b in zip(dp[v:], dp)]
    for x in range(total_value, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def _subsets(part, W):
    """All (weight, value) pairs of subsets of part that fit in W."""
    sums = [(0, 0)]
    for w, v in part:
        sums += [(sw + w, sv + v) for sw, sv in sums if sw + w <= W]
    return sums


def meet_in_middle(items, W):
    """Exact meet in the middle; cost is about 2 ** (n / 2)."""
    half = len(items) // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    right.sort()
    # Keep, for each weight, the best value seen so far: a right subset
    # is useful only when its value beats every lighter right subset.
    weights = []
    best = []
    top = -1
    for w, v in right:
        if v > top:
            weights.append(w)
            best.append(v)
            top = v
    ans = 0
    for w, v in left:
        i = bisect_right(weights, W - w) - 1
        if i >= 0:
            got = v + best[i]
            if got > ans:
                ans = got
    return ans


def pareto_frontier(items, W):
    """Exact sparse DP over nondominated (weight, value) pairs.

    Both lists merged here are sorted by weight with strictly
    increasing values, so a linear merge keeps the Pareto set.
    """
    front = [(0, 0)]
    for w, v in items:
        new = [(sw + w, sv + v) for sw, sv in front if sw + w <= W]
        merged = []
        i = j = 0
        nf, nn = len(front), len(new)
        top = -1
        while i < nf or j < nn:
            if j >= nn or (i < nf and (front[i][0] < new[j][0] or
                    (front[i][0] == new[j][0] and
                     front[i][1] >= new[j][1]))):
                sw, sv = front[i]
                i += 1
            else:
                sw, sv = new[j]
                j += 1
            if sv > top:
                merged.append((sw, sv))
                top = sv
        front = merged
    return front[-1][1]


def solve_case(items, W):
    """Exact optimum for one case; items is a list of (weight, value)."""
    if W <= 0:
        return 0
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v

    n = len(usable)
    cap_cost = n * W if W <= 4_000_000 else None
    val_cost = n * total_v if total_v <= 4_000_000 else None
    mitm_cost = (1 << (n // 2)) if n <= 32 else None

    costs = [(c, m) for c, m in
             ((cap_cost, "cap"), (val_cost, "val"), (mitm_cost, "mitm"))
             if c is not None]
    if costs:
        _, method = min(costs)
    else:
        method = "frontier"

    if method == "cap":
        return dp_capacity(usable, W)
    if method == "val":
        return dp_value(usable, W, total_v)
    if method == "mitm":
        return meet_in_middle(usable, W)
    return pareto_frontier(usable, W)


def solve(data):
    """Solve a whole batch; data holds every integer of the input file."""
    nums = iter(map(int, data.split()))
    t = next(nums)
    answers = []
    for _ in range(t):
        n = next(nums)
        w = next(nums)
        items = [(next(nums), next(nums)) for _ in range(n)]
        answers.append(str(solve_case(items, w)))
    return ("\n".join(answers) + "\n").encode()


def main(argv):
    if len(argv) > 1:
        # Local use: main.py <input file> [output file].
        with open(argv[1], "rb") as f:
            out = solve(f.read())
        if len(argv) > 2:
            with open(argv[2], "wb") as f:
                f.write(out)
        else:
            sys.stdout.buffer.write(out)
        return 0

    # The harness mounts the case at /input and takes outputs from /output;
    # it also names both mounts in the environment (MAKEFUN_INPUT_DIR and
    # MAKEFUN_OUTPUT_DIR), which is how they arrive on drivers that run the
    # program on the host instead of in a container. Read the variables
    # first so the entry works under either driver, falling back to the
    # literal paths the rules name.
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [name for name in os.listdir(input_dir)
             if name.endswith(".in")]
    names.sort()
    in_path = os.path.join(input_dir, names[0])
    case_id = names[0][:-3]
    with open(in_path, "rb") as f:
        out = solve(f.read())
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, case_id + ".out"), "wb") as f:
        f.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
