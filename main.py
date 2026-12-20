"""Futoshiki Blitz: fastest inequality grid solver.

Reads a batch of puzzles from /input/<id>.in and writes solved grids to
/output/<id>.out; with no /input/*.in files it falls back to stdin ->
stdout (the public sample mode).

Format: line 1 is T. Each puzzle: 'N K' (4 <= N <= 8), then N lines of
N integers (0 = empty), then K lines 'r1 c1 r2 c2' meaning
grid[r1][c1] < grid[r2][c2]. Every row/column holds 1..N once and each
puzzle has a unique solution. Output: N lines of space-separated ints
per puzzle.
"""
import os
import sys


def solve_puzzle(n, grid, ineqs):
    """Return the solved grid as a flat list, via domain propagation.

    Domains are bitmasks (bit v-1 set = value v still possible).
    Propagation to a fixpoint: singleton cells clear their row/column
    peers, hidden singles in a row/column get assigned, and every
    inequality a < b is arc-consistent (a loses values >= max(b),
    b loses values <= min(a)). Branching picks the smallest domain > 1.
    """
    cells = n * n
    full = (1 << n) - 1
    rows = [[r * n + c for c in range(n)] for r in range(n)]
    cols = [[r * n + c for r in range(n)] for c in range(n)]
    units = rows + cols
    peers = []
    for r in range(n):
        for c in range(n):
            peers.append([r * n + cc for cc in range(n) if cc != c]
                         + [rr * n + c for rr in range(n) if rr != r])

    # Longest inequality chains below/above each cell bound its value:
    # a cell with a chain of L cells forced below it is at least L+1.
    greater = [[] for _ in range(cells)]   # cells that must exceed i
    lesser = [[] for _ in range(cells)]    # cells that must be below i
    for a, b in ineqs:
        greater[a].append(b)
        lesser[b].append(a)

    def chain_lens(nxt):
        """Longest directed chain starting at each cell (memoised DFS;
        the inequality graph of a uniquely-solvable puzzle is acyclic,
        and the visiting set keeps a stray cycle from recursing forever).
        """
        memo = [-1] * cells

        def dfs(u, visiting):
            if memo[u] >= 0:
                return memo[u]
            if u in visiting:
                return -1
            visiting.add(u)
            best = 0
            for w in nxt[u]:
                cand = dfs(w, visiting) + 1
                if cand > best:
                    best = cand
            visiting.discard(u)
            memo[u] = best
            return best

        return [dfs(i, set()) for i in range(cells)]

    below = chain_lens(lesser)    # longest chain forced under each cell
    above = chain_lens(greater)   # longest chain forced over each cell

    dom0 = []
    for i in range(cells):
        if grid[i]:
            dom0.append(1 << (grid[i] - 1))
        else:
            lo = below[i]       # values <= lo are impossible
            hi = n - above[i]   # values > hi are impossible
            mask = 0
            for v in range(lo + 1, hi + 1):
                mask |= 1 << (v - 1)
            dom0.append(mask & full)

    def propagate(dom):
        """Prune dom in place to a fixpoint; False if a domain empties."""
        changed = True
        while changed:
            changed = False
            for i in range(cells):
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:  # singleton: clear peers
                    for p in peers[i]:
                        if dom[p] & d:
                            dom[p] &= ~d
                            if dom[p] == 0:
                                return False
                            changed = True
            for unit in units:  # hidden singles
                for v in range(n):
                    bit = 1 << v
                    spot = -1
                    count = 0
                    for i in unit:
                        if dom[i] & bit:
                            count += 1
                            spot = i
                            if count > 1:
                                break
                    if count == 0:
                        return False
                    if count == 1 and dom[spot] != bit:
                        dom[spot] = bit
                        changed = True
            for a, b in ineqs:  # arc consistency for a < b
                da, db = dom[a], dom[b]
                if da == 0 or db == 0:
                    return False
                max_b = db.bit_length()          # largest value in db
                min_a = (da & -da).bit_length()  # smallest value in da
                na = da & ((1 << (max_b - 1)) - 1) if max_b > 1 else 0
                nb = db & ~((1 << min_a) - 1)
                if na != da:
                    if na == 0:
                        return False
                    dom[a] = na
                    changed = True
                if nb != db:
                    if nb == 0:
                        return False
                    dom[b] = nb
                    changed = True
        return True

    def search(dom):
        if not propagate(dom):
            return None
        pick, pick_size = -1, n + 1
        for i in range(cells):
            size = dom[i].bit_count()
            if 1 < size < pick_size:
                pick, pick_size = i, size
                if size == 2:
                    break
        if pick == -1:
            return [dom[i].bit_length() for i in range(cells)]
        d = dom[pick]
        while d:
            bit = d & -d
            d ^= bit
            nxt = dom[:]
            nxt[pick] = bit
            got = search(nxt)
            if got is not None:
                return got
        return None

    return search(dom0)


def solve_text(text):
    nums = list(map(int, text.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]; pos += 1
    out_lines = []
    for _ in range(t):
        if pos + 1 >= len(nums):
            break
        n, k = nums[pos], nums[pos + 1]; pos += 2
        grid = nums[pos:pos + n * n]; pos += n * n
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]; pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        solved = solve_puzzle(n, grid, ineqs)
        for r in range(n):
            out_lines.append(" ".join(str(solved[r * n + c])
                                      for c in range(n)))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def main():
    files = []
    if os.path.isdir("/input"):
        files = sorted(f for f in os.listdir("/input")
                       if f.endswith(".in"))
    if files:
        os.makedirs("/output", exist_ok=True)
        for f in files:
            with open(os.path.join("/input", f)) as fh:
                result = solve_text(fh.read())
            with open(os.path.join("/output", f[:-3] + ".out"), "w") as fh:
                fh.write(result)
    else:
        sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
