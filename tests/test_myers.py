import random
import unittest

from minidiff.myers import diff_lines, edit_distance, lcs_length


def apply_ops(a, b, ops):
    """Rebuild b from a by following the edit script; catches ordering bugs."""
    rebuilt = []
    for kind, line in ops:
        if kind in ("equal", "delete"):
            assert a, "script deletes more lines than exist"
            assert a[0] == line, f"script says {line!r} but a has {a[0]!r}"
            a = a[1:]
            if kind == "equal":
                rebuilt.append(line)
        else:
            rebuilt.append(line)
    assert not a, "script left lines of a unused"
    return rebuilt


class MyersTests(unittest.TestCase):
    def test_identical_sequences_are_all_equal(self):
        lines = ["a", "b", "c"]
        ops = diff_lines(lines, lines)
        self.assertEqual(ops, [("equal", "a"), ("equal", "b"), ("equal", "c")])
        self.assertEqual(edit_distance(lines, lines), 0)

    def test_single_insert(self):
        ops = diff_lines(["a", "c"], ["a", "b", "c"])
        self.assertEqual(ops, [("equal", "a"), ("insert", "b"), ("equal", "c")])
        self.assertEqual(edit_distance(["a", "c"], ["a", "b", "c"]), 1)

    def test_single_delete(self):
        ops = diff_lines(["a", "b", "c"], ["a", "c"])
        self.assertEqual(ops, [("equal", "a"), ("delete", "b"), ("equal", "c")])

    def test_replace_block(self):
        ops = diff_lines(["a", "b"], ["x", "y"])
        self.assertEqual(edit_distance(["a", "b"], ["x", "y"]), 4)
        self.assertEqual(apply_ops(["a", "b"], ["x", "y"], ops), ["x", "y"])

    def test_empty_inputs(self):
        self.assertEqual(diff_lines([], []), [])
        self.assertEqual(diff_lines([], ["a"]), [("insert", "a")])
        self.assertEqual(diff_lines(["a"], []), [("delete", "a")])

    def test_edit_distance_matches_lcs(self):
        # The shortest edit script is n + m - 2*LCS by definition; if the two
        # disagree the backtracking is wrong.
        rng = random.Random(1234)
        alphabet = ["a", "b", "c", "d"]
        for _ in range(200):
            a = [rng.choice(alphabet) for _ in range(rng.randint(0, 12))]
            b = [rng.choice(alphabet) for _ in range(rng.randint(0, 12))]
            expected = len(a) + len(b) - 2 * lcs_length(a, b)
            self.assertEqual(edit_distance(a, b), expected, f"a={a} b={b}")

    def test_scripts_always_rebuild_the_target(self):
        rng = random.Random(99)
        alphabet = ["x", "y", "z"]
        for _ in range(100):
            a = [rng.choice(alphabet) for _ in range(rng.randint(0, 10))]
            b = [rng.choice(alphabet) for _ in range(rng.randint(0, 10))]
            self.assertEqual(apply_ops(list(a), b, diff_lines(a, b)), b, f"a={a} b={b}")

    def test_repeated_lines(self):
        a = ["same", "same", "same"]
        b = ["same", "same"]
        self.assertEqual(edit_distance(a, b), 1)


if __name__ == "__main__":
    unittest.main()
