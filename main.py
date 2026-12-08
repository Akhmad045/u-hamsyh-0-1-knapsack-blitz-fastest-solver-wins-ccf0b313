"""0/1 Knapsack Blitz — fastest exact solver.

Per case, picks the cheapest exact method among:
  * all-fit (usable total weight <= W) — answer is the total value,
  * SWAR-packed capacity DP (n*W <= 2,000,000),
  * SWAR-packed value DP, min-plus (n*total value <= 2,000,000),
  * meet-in-the-middle (n <= 30).
The DP rows are packed into single Python ints (one field per capacity /
value), so each item is a handful of C-level big-int ops.

Reads /input/<id>.in, writes /output/<id>.out (argv paths override, for
local testing). Python 3.13 stdlib only.
"""

import bisect
import os
import sys

INF_COST = float("inf")


def _repunit(nfields, B):
    """int with a 1 bit at the low bit of each of nfields B-bit fields."""
    ones = 1
    k = 1
    while k < nfields:
        ones |= ones << (k * B)
        k <<= 1
    return ones & ((1 << (nfields * B)) - 1)


def _cap_dp(items, W, tot_v):
    """Max value with weight <= W. items usable, values > 0."""
    B = tot_v.bit_length() + 1
    if B < 2:
        B = 2
    nfields = W + 1
    ones = _repunit(nfields, B)
    G = ones << (B - 1)  # guard bit of each field
    full = (1 << (nfields * B)) - 1
    bm1 = B - 1
    dp = 0
    for w, v in items:
        cand = ((dp + v * ones) << (w * B)) & full
        t = (dp | G) - cand
        m = t & G
        e = m - (m >> bm1)
        dp = cand ^ ((dp ^ cand) & e)
    return (dp >> (W * B)) & ((1 << B) - 1)


def _val_dp(items, W, tot_v, tot_w):
    """Min weight per value; answer is the largest value with weight <= W."""
    max_w = 0
    for w, _v in items:
        if w > max_w:
            max_w = w
    inf = tot_w + 1
    B = (inf + max_w).bit_length() + 1
    if B < 2:
        B = 2
    nfields = tot_v + 1
    ones = _repunit(nfields, B)
    G = ones << (B - 1)
    full = (1 << (nfields * B)) - 1
    bm1 = B - 1
    infones = inf * ones
    dp = infones - inf  # field 0 = 0 (empty set), rest = INF
    for w, v in items:
        cand = ((dp + w * ones) << (v * B)) & full
        # fields below v were shifted in as 0; they must stay INF, not 0
        cand |= infones & ((1 << (v * B)) - 1)
        t = (cand | G) - dp
        m = t & G
        e = m - (m >> bm1)
        dp = cand ^ ((dp ^ cand) & e)
    # largest value whose min weight is <= W
    t = (dp | G) - (W + 1) * ones
    feas = (~t) & G
    return (feas.bit_length() - 1 - bm1) // B


def _mitm(items, W):
    # Subset sums encoded as one int: (weight << 40) | value. The value
    # field is wide enough (total value < 2**40) that adding two encoded
    # sums never carries into the weight field.
    n = len(items)
    h = n // 2
    A = items[:h]
    Bm = items[h:]

    def subsets(part):
        sums = [0]
        for w, v in part:
            add = (w << 40) | v
            sums += [s + add for s in sums if (s >> 40) + w <= W]
        return sums

    SA = subsets(A)
    SA.sort()
    ws = []
    vs = []
    best = -1
    mask40 = (1 << 40) - 1
    for s in SA:
        sv = s & mask40
        if sv > best:
            ws.append(s >> 40)
            vs.append(sv)
            best = sv
    ans = 0
    for s in subsets(Bm):
        r = W - (s >> 40)
        i = bisect.bisect_right(ws, r) - 1
        if i >= 0:
            tot = (s & mask40) + vs[i]
            if tot > ans:
                ans = tot
    return ans


def _pareto(items, W):
    """Fallback: Pareto frontier of (weight, value). Always exact."""
    frontier = [(0, 0)]
    for w, v in items:
        if w > W:
            continue
        cand = [(fw + w, fv + v) for fw, fv in frontier if fw + w <= W]
        merged = sorted(frontier + cand)
        pruned = []
        best = -1
        for fw, fv in merged:
            if fv > best:
                pruned.append((fw, fv))
                best = fv
        frontier = pruned
    return max(fv for _fw, fv in frontier)


def solve_case(items, W):
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    n = len(usable)
    tot_w = 0
    tot_v = 0
    for w, v in usable:
        tot_w += w
        tot_v += v
    if tot_w <= W:
        return tot_v
    cap_ok = n * W <= 2000000
    val_ok = n * tot_v <= 2000000
    if cap_ok or val_ok:
        Bc = tot_v.bit_length() + 1
        cost_cap = n * (W + 1) * Bc if cap_ok else INF_COST
        Bv = (tot_w + 1 + max(w for w, _ in usable)).bit_length() + 1
        cost_val = n * (tot_v + 1) * Bv if val_ok else INF_COST
        if cost_cap <= cost_val:
            return _cap_dp(usable, W, tot_v)
        return _val_dp(usable, W, tot_v, tot_w)
    if n <= 30:
        return _mitm(usable, W)
    return _pareto(usable, W)


def solve_bytes(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    T = nums[0]
    pos = 1
    out = []
    for _ in range(T):
        N = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = list(zip(nums[pos:pos + 2 * N:2], nums[pos + 1:pos + 2 * N:2]))
        pos += 2 * N
        out.append(str(solve_case(items, W)))
    return "\n".join(out) + "\n"


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        in_dir = "/input"
        names = os.listdir(in_dir)
        if len(names) != 1:
            raise SystemExit("expected exactly one file in /input")
        in_path = os.path.join(in_dir, names[0])
        os.makedirs("/output", exist_ok=True)
        out_path = os.path.join("/output", os.path.splitext(names[0])[0] + ".out")
    with open(in_path, "rb") as f:
        data = f.read()
    result = solve_bytes(data)
    with open(out_path, "w") as f:
        f.write(result)


if __name__ == "__main__":
    main(sys.argv)
