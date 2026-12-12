"""Myers' O(ND) difference algorithm.

The idea: two sequences can be turned into each other with edits (delete a
line, insert a line). Myers' algorithm finds the shortest such edit script by
walking diagonals of the edit graph, one "edit distance" at a time, keeping
only the furthest x reached on each diagonal. The first time the walk reaches
the bottom-right corner, that is the shortest script.

This file has two parts: the forward walk (which records, for every distance,
the frontier it had reached) and the backtrack (which walks those snapshots
backwards to recover the actual edits).

Why it matters: a naive diff compares every line against every other line
(O(n*m) time and memory). Myers is O((n+m)*D) where D is the number of
differences - so nearly identical files diff almost instantly, which is the
common case for source code.
"""
from __future__ import annotations

from typing import Sequence

# An op is (kind, line) with kind in {"equal", "delete", "insert"}.
Op = tuple[str, str]


def _shortest_edit_trace(a: Sequence[str], b: Sequence[str]):
    """Run the forward walk and return the per-distance frontier snapshots."""
    n, m = len(a), len(b)
    max_d = n + m
    # v[k] is the furthest x reached on diagonal k = x - y.
    v: dict[int, int] = {1: 0}
    trace: list[dict[int, int]] = []

    for d in range(max_d + 1):
        trace.append(dict(v))
        for k in range(-d, d + 1, 2):
            # Move down (insert from b) or right (delete from a), whichever
            # frontier is further along, then slide along the diagonal while
            # the lines match.
            if k == -d or (k != d and v.get(k - 1, 0) < v.get(k + 1, 0)):
                x = v.get(k + 1, 0)
            else:
                x = v.get(k - 1, 0) + 1
            y = x - k
            while x < n and y < m and a[x] == b[y]:
                x += 1
                y += 1
            v[k] = x
            if x >= n and y >= m:
                return trace, d
    raise AssertionError("unreachable: the walk always terminates")


def _backtrack(trace: list[dict[int, int]], a: Sequence[str], b: Sequence[str]) -> list[Op]:
    """Walk the snapshots backwards to turn the frontier into real edits."""
    x, y = len(a), len(b)
    ops: list[Op] = []

    for d in range(len(trace) - 1, -1, -1):
        v = trace[d]
        k = x - y
        if k == -d or (k != d and v.get(k - 1, -1) < v.get(k + 1, -1)):
            prev_k = k + 1
        else:
            prev_k = k - 1
        prev_x = v.get(prev_k, 0)
        prev_y = prev_x - prev_k

        while x > prev_x and y > prev_y:
            ops.append(("equal", a[x - 1]))
            x -= 1
            y -= 1

        if d == 0:
            break
        if x == prev_x:
            ops.append(("insert", b[y - 1]))
            y -= 1
        else:
            ops.append(("delete", a[x - 1]))
            x -= 1

    ops.reverse()
    return ops


def diff_lines(a: Sequence[str], b: Sequence[str]) -> list[Op]:
    """Return the shortest edit script turning a into b."""
    trace, _ = _shortest_edit_trace(a, b)
    return _backtrack(trace, a, b)


def edit_distance(a: Sequence[str], b: Sequence[str]) -> int:
    """Number of inserted plus deleted lines in the shortest script."""
    return sum(1 for kind, _ in diff_lines(a, b) if kind != "equal")


def lcs_length(a: Sequence[str], b: Sequence[str]) -> int:
    """Longest common subsequence length, used by the tests as a cross-check."""
    previous = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        current = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                current[j] = previous[j - 1] + 1
            else:
                current[j] = max(previous[j], current[j - 1])
        previous = current
    return previous[len(b)]
