import contextlib
import io
import os
import tempfile
import unittest

from minidiff.cli import main


class CliTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.old = os.path.join(self.dir.name, "old.txt")
        self.new = os.path.join(self.dir.name, "new.txt")
        self._write(self.old, "a\nb\nc\n")
        self._write(self.new, "a\nx\nc\n")

    def tearDown(self):
        self.dir.cleanup()

    def _write(self, path, text):
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)

    def run_cli(self, argv):
        """Run the CLI and capture its output so test logs stay readable."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = main(argv)
        return code, out.getvalue()

    def test_different_files_exit_1(self):
        code, out = self.run_cli([self.old, self.new])
        self.assertEqual(code, 1)
        self.assertIn("@@ -1,3 +1,3 @@", out)

    def test_identical_files_exit_0(self):
        code, out = self.run_cli([self.old, self.old])
        self.assertEqual(code, 0)
        self.assertEqual(out, "")

    def test_missing_file_exit_2(self):
        code, out = self.run_cli([self.old, os.path.join(self.dir.name, "nope.txt")])
        self.assertEqual(code, 2)
        self.assertIn("minidiff:", out)

    def test_stat_flag(self):
        code, out = self.run_cli(["--stat", self.old, self.new])
        self.assertEqual(code, 1)
        self.assertEqual(out.strip(), "1 insertion(s), 1 deletion(s)")

    def test_quiet_flag(self):
        code, out = self.run_cli(["-q", self.old, self.new])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")

    def test_context_flag(self):
        code, out = self.run_cli(["-U", "0", self.old, self.new])
        self.assertEqual(code, 1)
        self.assertNotIn(" a", out)


if __name__ == "__main__":
    unittest.main()
