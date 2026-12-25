---
name: verify
description: Verify NeetCode submissions by running one the way the judge does, checking them all, and proving a wrong answer is caught. Use after adding or syncing a submission, or changing a BehaviorTest or the checker; skip for docs-only changes.
---

# Verify the submissions

Saved submissions are history: never edit them. Run everything from the repository root in one zsh or bash shell. No secrets and no server are needed.

## Launch

Needs Python 3 and JDK 25 or newer. The run uses a copy of your working tree, without ignored files and `.env*`, and a temporary home folder. The checkout and your caches stay untouched, and two runs can go side by side.

```sh
REPO=$(git rev-parse --show-toplevel); EVIDENCE=${VERIFY_EVIDENCE:-$(mktemp -d)}; RUN=$(mktemp -d) && : > "$RUN/.verify-run" || RUN=; CHECKED= JDK=
for d in "$JAVA_HOME" "$(/usr/libexec/java_home -v 25 2> /dev/null)" ~/.local/share/mise/installs/java/temurin-25; do
  "$d/bin/javac" -version 2>&1 | grep -qE '^javac (2[5-9]|[3-9][0-9])' && JDK=$d && break
done
iso() { env -i HOME="$RUN/home" TMPDIR="$RUN/tmp" JAVA_HOME="$JDK" PATH="$JDK/bin:$PATH" JAVA_TOOL_OPTIONS="-Duser.home=$RUN/home -Djava.io.tmpdir=$RUN/tmp" "$@" < /dev/null; }
files() { (cd "$REPO" && git ls-files -z -co --exclude-standard -x '.env*' | while IFS= read -r -d '' f; do [ ! -f "$f" ] || printf '%s\0' "$f"; done); }
sums() { files | (cd "$REPO" && xargs -0 shasum); }
snapshot() { (cd "$RUN/$1" && find . -type f -exec shasum {} + | sort | shasum); }
step() {
  [ -n "$CHECKED" ] || { echo "STOP: Doctor has not passed" >&2; return 1; }
  local copy=$1 name=$2 out=$EVIDENCE/$2.txt code was; shift 2
  [ "$name" != plant ] || was=$(snapshot "$copy")
  (cd "$RUN/$copy" && iso "$@") > "$out" 2>&1; code=$?
  grep -v '^Picked up' "$out"
  [ "$name" != plant ] || [ "$was" != "$(snapshot "$copy")" ] || { echo "FAILED: this planted nothing"; code=1; }
  echo "exit $code"; return $code
}
launch() {
  [ -n "$REPO" ] && [ -n "$RUN" ] && mkdir -p "$EVIDENCE" "$RUN/app" "$RUN/home" "$RUN/tmp" && sums > "$RUN/sums" &&
    files | tar -C "$REPO" --null -T - -cf "$RUN/copy.tar" && tar -xf "$RUN/copy.tar" -C "$RUN/app" && cp -R "$RUN/app" "$RUN/broken"
}
echo "RUN=$RUN EVIDENCE=$EVIDENCE"; launch; echo "launch $?"
```

`launch 0` means the copy is ready. If not, clean up and stop. Keep the `RUN=` line: a new shell needs it for Clean up.

## Doctor

```sh
checks() {
  { iso javac -version 2>&1 | grep -E '^javac (2[5-9]|[3-9][0-9])' || { echo "needs JDK 25 or newer: install it or set JAVA_HOME"; false; }; } &&
    [ -s "$RUN/sums" ] && sums | cmp - "$RUN/sums" && echo "checkout unchanged since Launch" &&
    (cd "$RUN/app" && shasum -c --quiet "$RUN/sums") && echo "copy matches checkout" &&
    (cd "$RUN/app" && iso python3 scripts/test_check_submissions.py) && echo "checker rejects bad attempts"
}
doctor() { CHECKED=; checks > "${EVIDENCE:?run Launch first}/doctor.txt" 2>&1 && CHECKED=$RUN/app; grep -v '^Picked up' "$EVIDENCE/doctor.txt"; [ -n "$CHECKED" ] || { echo "STOP: Doctor failed"; return 1; }; }
doctor
```

Expect `javac 25` or higher, then `checkout unchanged since Launch`, `copy matches checkout` and `checker rejects bad attempts`. The checks stop at the first that fails. If you edit the checkout, run Clean up, then Launch and Doctor again.

## Drive

`step app` runs a command in the copy and `step broken` in a second copy, for planted mistakes. Both save the output in `$EVIDENCE` and refuse to run until Doctor has passed.

1. Check every submission. Expect one `Checking` line per submission and `exit 0`.

```sh
step app all python3 scripts/check_submissions.py
```

2. Call one submission by hand. Expect `true`, `false`, `false`. Swap in the problem you changed, and add inputs that its `BehaviorTest.java` does not have.

```sh
P='Data Structures & Algorithms/is-anagram'
cat > "${CHECKED:?run Doctor first}/Try.java" <<'JAVA'
import java.util.*;
class Try { public static void main(String[] args) {
  for (var p : new String[][] {{"anagram", "nagaram"}, {"aab", "abb"}, {"", "a"}}) System.out.println(new Solution().isAnagram(p[0], p[1]));
} }
JAVA
step app by-hand sh -c 'cat "$1" >> Try.java && java Try.java' sh "$P/submission-4.java"
```

3. Prove that the check can fail. Make one submission compare lengths only, and remove the fixture of another problem. Expect `AssertionError: Letter multiplicity`, `Missing behavior fixture`, only those two submissions as `Failed`, and `exit 1`.

```sh
step broken plant perl -pi -e 's/return Arrays\.equals.*/return true;/' "$P/submission-4.java"
step broken plant rm 'Data Structures & Algorithms/eating-bananas/BehaviorTest.java'
step broken wrong python3 scripts/check_submissions.py
```

For a new fixture, plant the mistake that it is meant to catch.

## Clean up

Works after a failed Launch, or after `kill -9`. In a new shell, first set `RUN` and `EVIDENCE` to the values that Launch printed.

```sh
mine() {
  ps -axww -o pid=,command= | awk -v run="${RUN##*/}/" 'run != "/" && index($0, run) && $2 ~ /(^|\/)(java|javac|[Pp]ython[0-9.]*)$/ { print $1 }'
  lsof -a -u "$(id -u)" -d cwd -Fpn 2> /dev/null | awk -v run="/${RUN##*/}/" -v me=$$ '/^p/ { p = substr($0, 2) } /^n/ && run != "//" && index($0 "/", run) && p != me { print p }'
}
for i in 1 2 3 4 5 6 7 8 9 10; do [ -z "$(mine)" ] && break; kill $(mine) 2> /dev/null; sleep 0.5; done
mine | xargs kill -9 2> /dev/null; sleep 0.2; [ -n "$RUN" ] && [ -z "$(mine)" ] && echo "nothing of this run is left"
[ -f "${RUN:?}/.verify-run" ] && rm -rf "$RUN"
ls "${EVIDENCE:?}"; echo "evidence: $EVIDENCE"; git status --short
```

It stops only programs that run from, or stand in, this run's own folder. Keep `$EVIDENCE`. The checkout must show only your own changes.

## Report

Give each command, its output, the wrong answer you planted and the evidence path. Passing here is not a NeetCode verdict: time limits and hidden cases are not checked.
