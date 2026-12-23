#!/usr/bin/env bash
set -euo pipefail

check_branch() (
    commit=$1
    destination=$2
    if [[ "$destination" == refs/heads/main ]] ||
        ! base=$(git rev-parse --verify --quiet refs/remotes/origin/main); then
        base="$commit^"
    fi

    tree=$(git merge-tree --write-tree "$base" "$commit")
    git diff --check "$base" "$tree"

    temp=$(mktemp -d)
    trap 'rm -rf "$temp"' EXIT
    mkdir "$temp/checkout"
    export GIT_INDEX_FILE="$temp/index"
    git read-tree "$tree"
    git checkout-index --all --prefix="$temp/checkout/"
    python3 "$temp/checkout/scripts/check_submissions.py"
    if [[ -f "$temp/checkout/scripts/test_check_submissions.py" ]]; then
        python3 "$temp/checkout/scripts/test_check_submissions.py"
    fi
)

while read -r local_ref local_sha remote_ref _; do
    if [[ "$local_ref" != '(delete)' && "$remote_ref" == refs/heads/* ]]; then
        check_branch "$local_sha" "$remote_ref"
    fi
done
