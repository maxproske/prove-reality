#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
go test tools/batch.go tools/batch_test.go
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
go build -o "$work/fast" tools/batch.go
c++ -O3 -Wall -Wextra -std=c++20 tools/batch-check/sweep.cpp -o "$work/sweep"
cd "$work"
./sweep > oracle
cut -d' ' -f1-3 oracle > all.in
cut -d' ' -f1-4 oracle > expected
./fast < all.in | cmp - expected
./fast -tape < all.in > tapes
./sweep oracle < tapes
awk 'NF==9 {seen["k"$9]=1} END {for (k in seen) n++; print n, "distinct action strings"}' tapes
# Reject a changed distance, an action forbidden by its mask, a missing
# witness, and a changed decision. Keep all other records intact.
for change in '$8++' '$9="1" substr($9,2)' 'NF=4' '$4=0'; do
    awk "NR==1 { $change } { print }" tapes > bad
    if ./sweep oracle < bad; then
        echo "accepted corruption: $change" >&2
        exit 1
    fi
done
if [[ ${1:-} == --bench ]]; then
    cat > verify <<'SH'
#!/bin/bash
set -eo pipefail
./"$1" -tape | ./sweep oracle
SH
    chmod +x verify
    hyperfine -N --runs 2 --input all.in './verify fast'
fi
