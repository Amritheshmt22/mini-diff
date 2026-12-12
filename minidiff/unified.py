"""Render a diff as a unified diff, the format `diff -u` and `git diff` use.

A unified diff shows changed lines with a little context, grouped into hunks
with a header like:

    @@ -1,4 +1,5 @@

meaning "the first side starts at line 1 and covers 4 lines, the second side
starts at line 1 and covers 5 lines". Anything not inside a hunk is unchanged
and is not printed, which is what keeps a diff of a 5000-line file readable.
"""
from __future__ import annotations

from typing import Sequence

from .myers import Op, diff_lines

DEFAULT_CONTEXT = 3


def _hunks(ops: list[Op], context: int) -> list[tuple[int, int]]:
    """Group the changed positions into [start, end) index ranges.

    Indices are kept rather than slicing the op list, because the same op can
    appear more than once (two identical context lines) and searching for it
    again would find the wrong one.
    """
    changed = [i for i, (kind, _) in enumerate(ops) if kind != "equal"]
    if not changed:
        return []

    spans: list[tuple[int, int]] = []
    start = max(0, changed[0] - context)
    end = min(len(ops), changed[0] + context + 1)
    for index in changed[1:]:
        if index - context <= end:
            end = min(len(ops), index + context + 1)
        else:
            spans.append((start, end))
            start = max(0, index - context)
            end = min(len(ops), index + context + 1)
    spans.append((start, end))
    return spans


def unified_diff(
    a: Sequence[str],
    b: Sequence[str],
    from_label: str = "a",
    to_label: str = "b",
    context: int = DEFAULT_CONTEXT,
) -> str:
    """Return the unified diff text, or an empty string when the inputs match."""
    ops = diff_lines(a, b)
    hunks = _hunks(ops, context)
    if not hunks:
        return ""

    out = [f"--- {from_label}", f"+++ {to_label}"]

    # Line numbers on both sides, advanced one op at a time so each hunk
    # header can be computed from where the previous hunk left off.
    line_a = 1
    line_b = 1
    consumed = 0
    for start, end in hunks:
        while consumed < start:
            kind = ops[consumed][0]
            if kind != "insert":
                line_a += 1
            if kind != "delete":
                line_b += 1
            consumed += 1

        hunk = ops[start:end]
        start_a, start_b = line_a, line_b
        count_a = sum(1 for kind, _ in hunk if kind != "insert")
        count_b = sum(1 for kind, _ in hunk if kind != "delete")
        # A zero-length side is written as the line before it, like diff(1).
        header_a = f"{start_a - 1 if count_a == 0 else start_a},{count_a}"
        header_b = f"{start_b - 1 if count_b == 0 else start_b},{count_b}"
        out.append(f"@@ -{header_a} +{header_b} @@")

        for kind, line in hunk:
            prefix = {"equal": " ", "delete": "-", "insert": "+"}[kind]
            out.append(prefix + line)
            if kind != "insert":
                line_a += 1
            if kind != "delete":
                line_b += 1
            consumed += 1

    return "\n".join(out) + "\n"
