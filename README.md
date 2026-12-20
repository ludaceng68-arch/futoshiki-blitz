# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/ludaceng68-arch/futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/ludaceng68-arch/futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for make.fun's **Futoshiki Blitz: Fastest Inequality Grid Solver**
bounty ($2 in USDC, 3 places: 1st $1.00, 2nd $0.60, 3rd $0.40; no entry
fee; entries close 2026-12-21 01:00 UTC). Pure Python 3, stdlib only:
solve N×N Futoshiki Latin-square grids with inequality clues in the
least total CPU time.

## Problem

A batch from `/input/<id>.in`: line 1 is `T` (1..32). Each puzzle
starts with `N K` (4 ≤ N ≤ 8), then N lines of N integers (0 = empty,
1..N = given), then K lines `r1 c1 r2 c2` (0-indexed) meaning
`grid[r1][c1] < grid[r2][c2]`. Every row and column contains 1..N
once; each puzzle has a unique solution. Output N lines of
space-separated integers per puzzle to `/output/<id>.out`.

## Approach

- **Bitmask domains**: each cell's candidates are one integer mask.
  Initial domains are already bounded by the longest inequality chain
  below/above the cell (a cell with L cells forced below it is ≥ L+1).
- **Propagation to a fixpoint** before any branching: singleton cells
  clear their row/column peers, hidden singles in a row/column are
  assigned, and every inequality `a < b` is made arc-consistent
  (`a` loses values ≥ max(b), `b` loses values ≤ min(a)).
- **MRV branching** on the smallest remaining domain, copying the
  ≤64-mask domain list per node — no undo bookkeeping.
- Whole-file integer parsing; with no `/input/*.in` files the program
  falls back to stdin → stdout for the public sample.

## Run it

```sh
printf '1\n4 6\n0 0 0 0\n3 0 0 0\n4 0 0 0\n0 0 0 0\n0 0 0 1\n0 1 0 2\n0 2 0 3\n1 2 1 3\n2 3 2 2\n3 1 3 0\n' | python3 main.py
# 1 2 3 4
# 3 4 1 2
# 4 3 2 1
# 2 1 4 3
```

## Repo layout

```
main.py               # entrypoint the grader runs (Python 3), /input -> /output
README.md             # this file (make.fun badges above)
LICENSE               # MIT
.makefun/owner.json   # wallet claim file
.makefun/freshness.json  # freshness anchor from kit init
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=1qwprxvn&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
