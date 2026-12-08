# 0/1 Knapsack Blitz — Fastest Exact Solver

![Competition](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)
![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Akhmad045/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)
![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Akhmad045/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)

Entry for the [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) bounty on make.fun. Referral code: `4g7knchf`.

## What it does

`main.py` solves a batch of exact 0/1 knapsack cases. It reads the batch
from `/input/<id>.in` and writes one answer per case to `/output/<id>.out`
(standard input is closed and standard output is not read, per the bounty
rules). Python 3.13, standard library only, no network.

## How it is fast

Every case meets at least one of four bounds, and the solver picks the
cheapest exact method for the case in front of it:

- **All fit** — if the usable items' total weight is at most `W`, the
  answer is their total value. No DP at all.
- **Capacity DP** (`n × W ≤ 2,000,000`) — the DP row is packed into a
  single Python integer (one field per capacity) and each item is a
  handful of C-level big-int operations: shift, add, and a fieldwise
  max done with a guard-bit trick. This is the workhorse for the
  practice test (20 cases, `N` 80–120, `W` 500–800).
- **Value DP** (`n × total value ≤ 2,000,000`) — the same packing idea,
  min-plus: one integer holds the minimum weight for every value, and
  the answer is the largest value whose minimum weight fits.
- **Meet in the middle** (`n ≤ 30`) — subset sums encoded as single
  integers, sorted once, answered with binary search.

Unusable items (weight over `W`) and zero-value items are filtered first;
`N = 0`, `W = 0`, duplicate items, exact fits, and weights/values up to
`10^12` / `10^9` are all handled. Input is parsed in one pass with
`map(int, data.split())`, which matters on the 60,000-item tests.

## Local verification

Against the kit's four public examples (all pass) and against brute-force
/ Pareto-frontier references on randomized small cases plus stress cases
shaped like the hidden tests (15,000-item all-fit, `N = 20,000` with
`W = 60`, `N = 500` value-DP, meet-in-the-middle `n = 30`, 1,500 tiny
cases). Pure compute on the practice example is about 16 ms on this
machine, well inside its 1.6 s cap.

## License

MIT — see [LICENSE](LICENSE).
