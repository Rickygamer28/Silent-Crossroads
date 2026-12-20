#!/bin/sh
# Runs generate_all.sh twice and fails if the second run changes anything: every generator must reach its final
# output in one run (a file that only settles on the second run means a step reads something a later step writes).
set -e
cd "$(dirname "$0")/.."
sh tools/generate_all.sh > /tmp/check_stable_1.log
snap=$(mktemp -d)
cp -r src "$snap/"
cp tools/*.json "$snap/" 2>/dev/null || true
sh tools/generate_all.sh > /tmp/check_stable_2.log
if ! diff -rq "$snap/src" src; then
    echo "check_stable: the second run changed the files above"; exit 1
fi
for f in tools/*.json; do cmp -s "$f" "$snap/$(basename "$f")" || { echo "check_stable: $f changed on the second run"; exit 1; }; done
rm -rf "$snap"
echo "check_stable: one run is enough"
