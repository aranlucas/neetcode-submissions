// Exercise the submission runner with intentionally invalid attempts.
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { copyFileSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));

function runAttempt(solution, check) {
  const root = mkdtempSync(path.join(tmpdir(), "check-submissions-test-"));
  try {
    mkdirSync(path.join(root, "scripts"));
    const runner = path.join(root, "scripts", "check_submissions.mjs");
    copyFileSync(path.join(here, "check_submissions.mjs"), runner);
    const problem = path.join(root, "Data Structures & Algorithms", "example");
    mkdirSync(problem, { recursive: true });
    writeFileSync(path.join(problem, "submission-0.java"), solution);
    writeFileSync(
      path.join(problem, "BehaviorTest.java"),
      `public class BehaviorTest { public static void main(String[] args) {${check}} }`,
    );
    return spawnSync(process.execPath, [runner], { encoding: "utf8" });
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}

test("accepts java 21 api", () => {
  const result = runAttempt(
    "class Solution { int first(List<Integer> xs) { return xs.getFirst(); } }",
    "assert new Solution().first(java.util.List.of(1, 2)) == 1;",
  );
  assert.equal(result.status, 0, result.stderr);
});

test("rejects api added after java 25", () => {
  // Comparator.max was added in Java 26.
  const result = runAttempt(
    "class Solution { int larger(int a, int b) {" +
      " return Comparator.<Integer>naturalOrder().max(a, b); } }",
    "new Solution().larger(1, 2);",
  );
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /max/);
});

test("failed java assertion fails check", () => {
  const result = runAttempt("class Solution {}", 'assert false : "fixture failed";');
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /AssertionError: fixture failed/);
});
