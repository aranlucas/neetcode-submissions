---
name: verify
description: Verify NeetCode submissions by running one the way the judge does, checking them all, and proving a wrong answer is caught. Use after adding or syncing a submission, or changing a BehaviorTest or the checker; skip for docs-only changes.
---

# Verify the submissions

Saved submissions are history. Break them only in a copy. Run everything from the repository root in one shell.

## Launch

Needs Python 3 and JDK 25 or newer.

```sh
JDK=$(mise where java@temurin-25 2> /dev/null || /usr/libexec/java_home -v 25 2> /dev/null) && export JAVA_HOME="$JDK" PATH="$JDK/bin:$PATH"
javac -version
OUT=$(mktemp -d); git ls-files -z | xargs -0 tar -cf - | tar -xf - -C "$OUT"
```

Ready when it prints `javac 25` or higher. On macOS `java_home` can hand back an older JDK, and then every submission fails with `release version 25 not supported`.

## Drive

1. Call one submission by hand. Expect `true`, `false`, `false`. Swap in the problem you changed, and add inputs its `BehaviorTest.java` does not have.

   ```sh
   P='Data Structures & Algorithms/is-anagram'
   { cat "$P/submission-4.java"; echo 'for (var p : new String[][] {{"anagram", "nagaram"}, {"aab", "abb"}, {"", "a"}}) System.out.println(new Solution().isAnagram(p[0], p[1]))'; } | jshell -s -
   ```

2. Check them all. Expect `exit 0` and one `Checking` line per submission.

   ```sh
   python3 scripts/check_submissions.py; echo "exit $?"
   ```

3. Prove the check can fail. In the copy, make one submission compare lengths only and remove another problem's fixture. Expect `exit 1`, `AssertionError: Letter multiplicity`, `Missing behavior fixture`, and only those two submissions listed as `Failed`.

   ```sh
   perl -pi -e 's/return Arrays\.equals.*/return true;/' "$OUT/$P/submission-4.java"
   rm "$OUT/Data Structures & Algorithms/eating-bananas/BehaviorTest.java"
   python3 "$OUT/scripts/check_submissions.py" 2>&1 | grep -E 'AssertionError|^Failed'; echo "exit ${pipestatus[1]:-${PIPESTATUS[0]}}"
   ```

   For a new fixture, do the same with the mistake that fixture is meant to catch.

## Clean up

```sh
rm -rf "$OUT"; git status --porcelain
```

## Report

Give each command, its output, and the wrong answer you planted. Passing here is not a NeetCode verdict; time limits and hidden cases are not checked.
