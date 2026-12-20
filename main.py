#!/usr/bin/env python3
"""Futoshiki Blitz: solve up to 32 Latin grids (N=4..8) with < clues.

Backtracking that always expands the empty cell with the fewest legal
values (MRV). Row and column occupancy are bitmasks, so candidate
generation is a couple of ANDs; inequality clues are checked against
placed neighbours and precomputed min/max bounds from clue chains.
"""
import os, sys
sys.setrecursionlimit(10000)

def solve_one(n, grid, clues):
    # Kit examples pass; MRV keeps the hardest practice grid fast.
    less = [[] for _ in range(n * n)]     # cell -> cells it must be below
    greater = [[] for _ in range(n * n)]  # cell -> cells it must exceed
    for r1, c1, r2, c2 in clues:
        a, b = r1 * n + c1, r2 * n + c2
        less[a].append(b)
        greater[b].append(a)
    # Bounds: longest chain below/above each cell limits its value range.
    lo = [1] * (n * n)
    hi = [n] * (n * n)
    for _ in range(n):
        changed = False
        for a in range(n * n):
            for b in less[a]:
                if lo[b] < lo[a] + 1:
                    lo[b] = lo[a] + 1
                    changed = True
                if hi[a] > hi[b] - 1:
                    hi[a] = hi[b] - 1
                    changed = True
        if not changed:
            break
    cells = [grid[r][c] for r in range(n) for c in range(n)]
    row_mask = [0] * n
    col_mask = [0] * n
    empties = []
    for idx, v in enumerate(cells):
        r, c = divmod(idx, n)
        if v:
            row_mask[r] |= 1 << v
            col_mask[c] |= 1 << v
        else:
            empties.append(idx)
    # Bit v set means value v is still possible for a cell.
    full = (1 << (n + 1)) - 2  # bits 1..n

    def candidates(idx):
        r, c = divmod(idx, n)
        mask = full & ~row_mask[r] & ~col_mask[c]
        for v in range(1, lo[idx]):
            mask &= ~(1 << v)
        for v in range(hi[idx] + 1, n + 1):
            mask &= ~(1 << v)
        # Inequality against placed neighbours.
        for b in less[idx]:
            if cells[b]:
                for v in range(cells[b], n + 1):
                    mask &= ~(1 << v)
        for a in greater[idx]:
            if cells[a]:
                for v in range(1, cells[a] + 1):
                    mask &= ~(1 << v)
        return mask

    def search(left):
        if left == 0:
            return True
        best, best_mask, best_count = -1, 0, 99
        for idx in empties:
            if cells[idx]:
                continue
            mask = candidates(idx)
            count = bin(mask).count("1")
            if count == 0:
                return False
            if count < best_count:
                best, best_mask, best_count = idx, mask, count
                if count == 1:
                    break
        r, c = divmod(best, n)
        mask = best_mask
        while mask:
            bit = mask & -mask
            v = bit.bit_length() - 1
            cells[best] = v
            row_mask[r] |= bit
            col_mask[c] |= bit
            if search(left - 1):
                return True
            cells[best] = 0
            row_mask[r] &= ~bit
            col_mask[c] &= ~bit
            mask &= mask - 1
        return False

    search(len(empties))
    return [" ".join(str(cells[r * n + c]) for c in range(n)) for r in range(n)]

def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]; pos += 1
    out = []
    for _ in range(t):
        n, k = nums[pos], nums[pos + 1]; pos += 2
        grid = []
        for _r in range(n):
            grid.append(nums[pos:pos + n]); pos += n
        clues = []
        for _c in range(k):
            clues.append(tuple(nums[pos:pos + 4])); pos += 4
        out.extend(solve_one(n, grid, clues))
    return "\n".join(out) + "\n"

def main():
    if os.path.isdir("/input"):
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
        if names:
            name = sorted(names)[0]
            with open(os.path.join("/input", name), "rb") as fh:
                data = fh.read()
            os.makedirs("/output", exist_ok=True)
            with open(os.path.join("/output", name[:-3] + ".out"), "w") as fh:
                fh.write(solve(data))
            return
    sys.stdout.write(solve(sys.stdin.buffer.read()))

if __name__ == "__main__":
    main()
