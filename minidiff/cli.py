"""Command line entry point: python3 -m minidiff OLD NEW.

Exit codes follow diff(1): 0 when the files match, 1 when they differ,
2 when something went wrong (missing file, bad argument).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .myers import diff_lines
from .unified import DEFAULT_CONTEXT, unified_diff


def read_lines(path: str) -> list[str]:
    text = Path(path).read_text(encoding="utf-8")
    lines = text.splitlines()
    return lines


def summary(a: list[str], b: list[str]) -> str:
    added = removed = 0
    for kind, _ in diff_lines(a, b):
        if kind == "insert":
            added += 1
        elif kind == "delete":
            removed += 1
    if not added and not removed:
        return "files are identical"
    return f"{added} insertion(s), {removed} deletion(s)"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="minidiff", description="Show the difference between two text files.")
    parser.add_argument("old", help="original file")
    parser.add_argument("new", help="changed file")
    parser.add_argument("-U", "--context", type=int, default=DEFAULT_CONTEXT, help="context lines around each change")
    parser.add_argument("--stat", action="store_true", help="print a one-line summary instead of the diff")
    parser.add_argument("-q", "--quiet", action="store_true", help="print nothing, only set the exit code")
    args = parser.parse_args(argv)

    try:
        a = read_lines(args.old)
        b = read_lines(args.new)
    except OSError as err:
        print(f"minidiff: {err}", file=sys.stderr)
        return 2
    except UnicodeDecodeError:
        print(f"minidiff: {args.old}/{args.new} is not UTF-8 text", file=sys.stderr)
        return 2

    same = a == b
    if not args.quiet:
        if args.stat:
            print(summary(a, b))
        else:
            text = unified_diff(a, b, from_label=args.old, to_label=args.new, context=args.context)
            if text:
                print(text, end="")
    return 0 if same else 1


if __name__ == "__main__":
    raise SystemExit(main())
