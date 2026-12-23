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

    def test_rejects_api_added_after_java_17(self):
        result = self.run_attempt(
            "class Solution { int first(List<Integer> xs) { return xs.getFirst(); } }",
            "new Solution().first(java.util.List.of(1));",
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("getFirst", result.stderr)

    def test_failed_java_assertion_fails_check(self):
        result = self.run_attempt("class Solution {}", 'assert false : "fixture failed";')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("AssertionError: fixture failed", result.stderr)


if __name__ == "__main__":
    unittest.main()
