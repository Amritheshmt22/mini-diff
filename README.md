# mini-diff

A line diff tool in Python that implements **Myers' algorithm** and prints
unified diffs - the format `diff -u` and `git diff` use. No difflib, no
dependencies, 21 tests.

```
$ python3 -m minidiff examples/old.txt examples/new.txt
--- examples/old.txt
+++ examples/new.txt
@@ -1,4 +1,4 @@
 the quick brown fox
-jumps over
+leaps over
 the lazy dog
-and then sleeps
+and then sleeps peacefully
```

## What it does

- Compares two text files line by line and finds the **shortest edit script**
  (the fewest insertions and deletions that turn one into the other).
- Prints a unified diff with `---`/`+++` headers and `@@ -a,b +c,d @@` hunks,
  with a configurable number of context lines (`-U`, default 3).
- `--stat` prints just `2 insertion(s), 2 deletion(s)`; `-q` prints nothing.
- Exit codes follow `diff(1)`: `0` identical, `1` different, `2` error - so it
  drops into a shell script or a CI check unchanged.

## How it works

```
old file ─┐
          ├─▶ myers.diff_lines ──▶ [("equal","a"), ("delete","b"), ("insert","x")] ─┐
new file ─┘        (shortest script)                                               │
                                                                                   ▼
                                                        unified.unified_diff ──▶ text
                                                        (group into hunks, number lines)
```

**Myers' algorithm, in one paragraph.** Picture a grid where the axes are the
two files and each cell is a pair of lines. Moving right deletes a line,
moving down inserts one, and moving diagonally is free when the two lines are
equal. A diff is a path from the top-left to the bottom-right; the shortest
path is the smallest diff. Myers walks the diagonals of that grid one "edit
distance" at a time, keeping only the furthest point reached on each diagonal,
and the first time it reaches the corner it stops. That is O((n+m)·D) instead
of the O(n·m) of a plain dynamic-programming table, so nearly identical files -
the normal case for source code - diff almost instantly.

The implementation has two halves, and the second is where most bugs live:

1. `_shortest_edit_trace` does the forward walk and saves a snapshot of the
   frontier for every distance.
2. `_backtrack` walks those snapshots backwards, collecting the edits. The
   snapshots are what make the path recoverable: without them you know the
   shortest *length* but not the *script*.

**Hunks.** Once the ops exist, unchanged stretches are cut down to `context`
lines and the rest is grouped into hunks. Line numbers are tracked as the ops
are consumed rather than by searching the op list again - the same context line
can appear twice, and searching for it would find the wrong occurrence (that
was a real bug here, caught by the duplicate-line case).

## Key files

| File | What is inside |
| --- | --- |
| `minidiff/myers.py` | The algorithm: forward walk, backtrack, `diff_lines`, `edit_distance`, plus an LCS helper used by the tests. |
| `minidiff/unified.py` | Hunk grouping and unified diff rendering. |
| `minidiff/cli.py` | Argument parsing, file reading, `--stat`, `-q`, `-U`, exit codes. |
| `minidiff/__main__.py` | Lets `python3 -m minidiff` work. |
| `examples/old.txt`, `examples/new.txt` | The pair used in the example above. |
| `tests/test_myers.py` | 8 tests, including 300 randomised cases cross-checked against LCS. |
| `tests/test_unified.py` | 7 tests: headers, context limits, hunk merging, empty files. |
| `tests/test_cli.py` | 6 tests: exit codes and output for each flag. |

## How to run

Needs Python 3.10+. Nothing to install.

```bash
# diff two files
python3 -m minidiff examples/old.txt examples/new.txt

# one-line summary, or silence with only the exit code
python3 -m minidiff --stat examples/old.txt examples/new.txt
python3 -m minidiff -q examples/old.txt examples/new.txt; echo $?

# no context lines
python3 -m minidiff -U 0 examples/old.txt examples/new.txt

# tests
python3 -m unittest discover -s tests -t .
```

## What I learned

- **The algorithm is the easy half; recovering the path is the hard half.**
  Knowing the minimum number of edits is a few lines of code. Knowing *which*
  lines changed means keeping snapshots of the frontier, and that is where the
  index arithmetic gets subtle.
- **Randomised cross-checks catch what examples miss.** The claim "this is the
  shortest script" is testable: the edit distance must equal
  `n + m - 2·LCS`. 200 random pairs against that identity found nothing wrong
  after the backtrack was right, which is more convincing than three examples.
- **Identical lines break naive bookkeeping.** My first hunk renderer looked up
  each hunk in the op list by value, so a file with repeated context lines got
  the wrong starting line number. Indices, not values.
- **Exit codes are part of the interface.** `0/1/2` is what makes a tool usable
  in a script, and it costs three lines.

## Limits and next steps

- Line-based only: no word-level or character-level diffing inside a changed line.
- No binary detection, no encoding handling beyond UTF-8.
- `--stat` counts lines, not git-style `+`/`-` bars.
- No three-way merge, no `--color`, no side-by-side view.
- Next steps: word-level intra-line diff for readability, a patch applier
  (the inverse of this), and patience/heuristics for large files with many
  changes where Myers degrades to O(n·m).

## AI assistance

Built with an AI pair programmer (Instinct) writing code, tests and this README
alongside me. The algorithm choice, the debugging (the duplicate-line hunk bug
above) and running the test suite were done in the same session. Treat it as
AI-assisted work, not purely hand-written code.
