import unittest

from minidiff.unified import unified_diff


class UnifiedTests(unittest.TestCase):
    def test_identical_returns_empty_string(self):
        self.assertEqual(unified_diff(["a", "b"], ["a", "b"]), "")

    def test_headers_and_one_hunk(self):
        text = unified_diff(["a", "b", "c"], ["a", "x", "c"], from_label="old.txt", to_label="new.txt")
        lines = text.splitlines()
        self.assertEqual(lines[0], "--- old.txt")
        self.assertEqual(lines[1], "+++ new.txt")
        self.assertTrue(lines[2].startswith("@@ -1,3 +1,3 @@"))
        self.assertEqual(lines[3:], [" a", "-b", "+x", " c"])

    def test_context_limits_surrounding_lines(self):
        a = [f"line{i}" for i in range(20)]
        b = list(a)
        b[10] = "changed"
        text = unified_diff(a, b, context=1)
        body = [line for line in text.splitlines() if line[:1] in (" ", "-", "+") and not line.startswith(("---", "+++"))]
        self.assertEqual(body, [" line9", "-line10", "+changed", " line11"])

    def test_two_separate_hunks(self):
        a = [f"line{i}" for i in range(20)]
        b = list(a)
        b[2] = "first"
        b[17] = "second"
        text = unified_diff(a, b, context=1)
        headers = [line for line in text.splitlines() if line.startswith("@@")]
        self.assertEqual(len(headers), 2)

    def test_hunks_merge_when_close(self):
        a = [f"line{i}" for i in range(10)]
        b = list(a)
        b[3] = "one"
        b[5] = "two"
        text = unified_diff(a, b, context=3)
        headers = [line for line in text.splitlines() if line.startswith("@@")]
        self.assertEqual(len(headers), 1)

    def test_insertion_only_hunk_header(self):
        text = unified_diff(["a", "c"], ["a", "b", "c"], context=3)
        header = [line for line in text.splitlines() if line.startswith("@@")][0]
        self.assertEqual(header, "@@ -1,2 +1,3 @@")

    def test_empty_old_file(self):
        text = unified_diff([], ["a", "b"], from_label="empty", to_label="full")
        self.assertIn("+a", text)
        header = [line for line in text.splitlines() if line.startswith("@@")][0]
        self.assertEqual(header, "@@ -0,0 +1,2 @@")


if __name__ == "__main__":
    unittest.main()
