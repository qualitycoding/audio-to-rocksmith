#!/usr/bin/env bash
# Clone the two pinned reference repos into refs/ (git-ignored; S-004).
# Rocksmith2014.NET is read-only source for porting plus MIT fixtures (S-005);
# 0x0L/rocksmith is vendored in S-020. Idempotent.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REFS="$ROOT/refs"
mkdir -p "$REFS"

RSNET_COMMIT=b87c9a3afd31c40ade9685a9244e718e7581c0cb
PYROCKSMITH_COMMIT=d21b70b926fca00c7da1409e4ccd488fefac247d

clone_at() {
    local url="$1" dir="$2" commit="$3"
    if [ -d "$dir/.git" ]; then
        git -C "$dir" fetch --depth 1 origin "$commit" || true
    else
        rm -rf "$dir"
        git clone --no-checkout --filter=blob:none "$url" "$dir" || true
    fi
    if git -C "$dir" cat-file -e "$commit^{commit}" 2>/dev/null; then
        git -C "$dir" checkout --detach "$commit"
        echo "refs: $dir @ $commit OK"
    else
        echo "refs: WARNING could not fetch $url @ $commit (network?)" >&2
        return 1
    fi
}

clone_at https://github.com/iminashi/Rocksmith2014.NET "$REFS/Rocksmith2014.NET" "$RSNET_COMMIT"
clone_at https://github.com/0x0L/rocksmith "$REFS/rocksmith" "$PYROCKSMITH_COMMIT"
