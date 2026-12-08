"""Exact 0/1 knapsack solver for the make.fun "0/1 Knapsack Blitz" bounty.

Reads a batch of cases from /input/<id>.in and writes one answer line per
case to /output/<id>.out (standard input is closed, standard output is not
read, so everything goes through files). For local testing you may pass the
input and output paths explicitly:  python3 main.py in.txt out.txt

Input format: first line T, then per case a line "N W", then N lines
"weight value". Output: one line per case, the exact maximum total value.

Every case meets at least one of four bounds, and the solver picks the
cheapest exact method per case:
  (1) n*W small        -> DP over capacities (classic 1-D table, reversed loop)
  (2) n*total-value small -> DP over values (min weight per value)
  (3) n <= 30          -> meet in the middle (sorted prefix-max + bisect)
  (4) everything fits  -> answer is the total value (checked first)
Zero-value items never help and are dropped; items heavier than W are
unusable and dropped before any method runs. A Pareto-frontier pass is kept
as a fallback for any case the three bounds above do not cover.
"""

import os
import sys
from bisect import bisect_right

INF = 10 ** 30


def dp_capacity(items, W):
    """Max value with capacity W. items: list of (weight, value)."""
    dp = [0] * (W + 1)
    for wt, v in items:
        for w in range(W, wt - 1, -1):
            nv = dp[w - wt] + v
            if nv > dp[w]:
                dp[w] = nv
    return dp[W]


def dp_value(items, total_value, W):
    """Max value whose minimum weight fits in W. items: (weight, value)."""
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for wt, v in items:
        for x in range(total_value, v - 1, -1):
            nw = dp[x - v] + wt
            if nw < dp[x]:
                dp[x] = nw
    for x in range(total_value, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def _subsets(half, W):
    """All (weight, value) subset sums of half that fit in W."""
    subs = [(0, 0)]
    for wt, v in half:
        subs += [(w + wt, val + v) for w, val in subs if w + wt <= W]
    return subs


def meet_in_middle(items, W):
    """Exact meet in the middle for n <= ~34."""
    n = len(items)
    h = n // 2
    right = _subsets(items[h:], W)
    right.sort()
    # Keep only pairs whose value strictly improves as weight grows.
    ws = []
    best = []
    m = -1
    for w, v in right:
        if v > m:
            m = v
            ws.append(w)
            best.append(v)
    ans = 0
    for w, v in _subsets(items[:h], W):
        i = bisect_right(ws, W - w) - 1
        if i >= 0:
            tot = v + best[i]
            if tot > ans:
                ans = tot
    return ans


def frontier(items, W):
    """Pareto-frontier DP; always correct, used only as a fallback."""
    pairs = [(0, 0)]
    for wt, v in items:
        new = [(w + wt, val + v) for w, val in pairs if w + wt <= W]
        merged = sorted(pairs + new)
        pruned = []
        m = -1
        for w, val in merged:
            if val > m:
                m = val
                pruned.append((w, val))
        pairs = pruned
    return pairs[-1][1] if pairs else 0


def solve_case(raw_items, W):
    """raw_items: list of (weight, value) as read; returns max total value."""
    usable = []
    total_w = 0
    total_v = 0
    for wt, v in raw_items:
        if wt <= W and v > 0:
            usable.append((wt, v))
            total_w += wt
            total_v += v
    n = len(usable)
    if n == 0:
        return 0
    if total_w <= W:
        return total_v
    cap_cost = n * W
    val_cost = n * total_v
    # Meet in the middle costs ~2^(n/2) subset builds plus a sort.
    mitm_cost = (1 << (n // 2 + 1)) * 20 if n <= 34 else None
    best = None
    best_cost = None
    if cap_cost <= 2000000:
        best, best_cost = "cap", cap_cost
    if val_cost <= 2000000 and (best_cost is None or val_cost < best_cost):
        best, best_cost = "val", val_cost
    if mitm_cost is not None and (best_cost is None or mitm_cost < best_cost):
        best, best_cost = "mitm", mitm_cost
    if best == "cap":
        return dp_capacity(usable, W)
    if best == "val":
        return dp_value(usable, total_v, W)
    if best == "mitm":
        return meet_in_middle(usable, W)
    return frontier(usable, W)


def solve(data):
    """data: raw input bytes -> answer lines as one string."""
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    i = 0
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        n = nums[i]
        w = nums[i + 1]
        i += 2
        items = []
        for _ in range(n):
            items.append((nums[i], nums[i + 1]))
            i += 2
        out.append(str(solve_case(items, w)))
    return "\n".join(out) + "\n"


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        in_dir = "/input"
        names = sorted(fn for fn in os.listdir(in_dir) if fn.endswith(".in"))
        if not names:
            raise SystemExit("no .in file found in /input")
        in_path = os.path.join(in_dir, names[0])
        out_dir = "/output"
        os.makedirs(out_dir, exist_ok=True)
        base = os.path.basename(in_path)[:-3]
        out_path = os.path.join(out_dir, base + ".out")
    with open(in_path, "rb") as f:
        data = f.read()
    result = solve(data)
    with open(out_path, "w") as f:
        f.write(result)


if __name__ == "__main__":
    main(sys.argv)
