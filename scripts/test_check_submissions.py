"""Exercise the submission runner with intentionally invalid attempts."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class SubmissionChecks(unittest.TestCase):
    def run_attempt(self, solution, check):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scripts = root / "scripts"
            scripts.mkdir()
            runner = shutil.copy(Path(__file__).with_name("check_submissions.py"), scripts)
            problem = root / "Data Structures & Algorithms" / "example"
            problem.mkdir(parents=True)
            (problem / "submission-0.java").write_text(solution)
            (problem / "BehaviorTest.java").write_text(
                "public class BehaviorTest { public static void main(String[] args) {"
                + check + "} }"
            )
            return subprocess.run(
                [sys.executable, runner], capture_output=True, text=True
            )

    def test_accepts_java_21_api(self):
        result = self.run_attempt(
            "class Solution { int first(List<Integer> xs) { return xs.getFirst(); } }",
            "assert new Solution().first(java.util.List.of(1, 2)) == 1;",
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_api_added_after_java_25(self):
        # Comparator.max was added in Java 26.
        result = self.run_attempt(
            "class Solution { int larger(int a, int b) {"
            " return Comparator.<Integer>naturalOrder().max(a, b); } }",
            "new Solution().larger(1, 2);",
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("max", result.stderr)

    def test_failed_java_assertion_fails_check(self):
        result = self.run_attempt("class Solution {}", 'assert false : "fixture failed";')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("AssertionError: fixture failed", result.stderr)


if __name__ == "__main__":
    unittest.main()
