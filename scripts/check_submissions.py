"""Compile judge snippets in isolation and run their colocated behavior fixtures."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
# Each worker runs short-lived JVMs. Use one processor per JVM and limit JIT
# compilation to the startup-oriented tier.
JVM_OPTIONS = ("-XX:ActiveProcessorCount=1", "-XX:TieredStopAtLevel=1")


def check_submission(submission):
    fixture = submission.with_name("BehaviorTest.java")
    if not fixture.is_file():
        raise FileNotFoundError(f"Missing behavior fixture: {fixture.relative_to(ROOT)}")

    print(f"Checking {submission.relative_to(ROOT)}", flush=True)
    with tempfile.TemporaryDirectory(prefix="neetcode-") as directory:
        work = Path(directory)
        (work / "Solution.java").write_text(
            "import java.util.*;\n" + submission.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        compiler_options = [f"-J{option}" for option in JVM_OPTIONS]
        subprocess.run(
            [
                "javac", *compiler_options, "--release", "17", "-d", directory,
                str(work / "Solution.java"), str(fixture),
            ],
            check=True,
            timeout=30,
        )
        subprocess.run(
            ["java", "-ea", *JVM_OPTIONS, "-cp", directory, "BehaviorTest"],
            check=True,
            timeout=30,
        )


def main():
    submissions = sorted((ROOT / "Data Structures & Algorithms").glob("*/submission-*.java"))
    if not submissions:
        raise SystemExit("No submissions found")

    failed = False
    with ThreadPoolExecutor(max_workers=2) as executor:
        checks = [executor.submit(check_submission, submission) for submission in submissions]
        for submission, check in zip(submissions, checks):
            try:
                check.result()
            except (OSError, subprocess.SubprocessError) as error:
                print(f"Failed {submission.relative_to(ROOT)}: {error}", file=sys.stderr)
                failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
