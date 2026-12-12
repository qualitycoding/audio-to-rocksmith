#!/usr/bin/env bash
# Clone the two pinned reference repos into refs/ (git-ignored; S-004) and
# extract the MIT fixtures into tests/fixtures/rsnet/ (S-005a; D-028 item 3:
# fetched, never committed; verified against MANIFEST.sha256).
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
        git -C "$dir" checkout --detach "$commit" --quiet
        echo "refs: $dir @ $commit OK"
    else
        echo "refs: WARNING could not fetch $url @ $commit (network?)" >&2
        return 1
    fi
}

clone_at https://github.com/iminashi/Rocksmith2014.NET "$REFS/Rocksmith2014.NET" "$RSNET_COMMIT"
clone_at https://github.com/0x0L/rocksmith "$REFS/rocksmith" "$PYROCKSMITH_COMMIT"

# --- S-005a: fixture extraction (git show keeps bytes exact; no checkout
# conversion). Logical names and purposes live in MANIFEST.md / PATHS.md.
extract_fixtures() {
    local repo="$REFS/Rocksmith2014.NET"
    local dest="$ROOT/tests/fixtures/rsnet"
    mkdir -p "$dest"
    local files=(
        tests/Rocksmith2014.Conversion.Tests/instrumental.xml
        tests/Rocksmith2014.Conversion.Tests/instrumental.sng
        tests/Rocksmith2014.DLCProject.Tests/instrumental.xml
        tests/Rocksmith2014.DLCProject.Tests/instrumental_capo.xml
        tests/Rocksmith2014.SNG.Tests/packed_pc.sng
        tests/Rocksmith2014.SNG.Tests/packed_mac.sng
        tests/Rocksmith2014.SNG.Tests/unpacked.sng
        tests/Rocksmith2014.PSARC.Tests/test_p.psarc
        tests/Rocksmith2014.PSARC.Tests/partially_compressed_test_p.psarc
        tests/Rocksmith2014.IntegrationTests/psarc/test_p.psarc
        tests/Rocksmith2014.IntegrationTests/project/arr_lead_RS2.xml
        tests/Rocksmith2014.IntegrationTests/project/arr_bass_RS2.xml
        tests/Rocksmith2014.IntegrationTests/project/BWV0573.wem
        tests/Rocksmith2014.IntegrationTests/project/BWV0573_preview.wem
        tests/Rocksmith2014.IntegrationTests/project/cover.png
        tests/Rocksmith2014.Audio.Tests/BWV0573_wave.wav
        tests/Rocksmith2014.Audio.Tests/BWV0573_wwise.wem
        tests/Rocksmith2014.Audio.Tests/BWV0573_vorbis.ogg
        tests/Rocksmith2014.Audio.Tests/BWV0573_flac.flac
        tests/Rocksmith2014.DLCProject.Tests/test.bnk
        tests/Rocksmith2014.DLCProject.Tests/test.xblock
    )
    local f
    for f in "${files[@]}"; do
        mkdir -p "$dest/$(dirname "$f")"
        git -C "$repo" show "$RSNET_COMMIT:$f" > "$dest/$f"
    done
    git -C "$repo" show "$RSNET_COMMIT:LICENSE" > "$dest/LICENSE-Rocksmith2014.NET"
    echo "fixtures: ${#files[@]} files extracted to $dest"
    (cd "$dest" && sha256sum -c MANIFEST.sha256) || {
        echo "fixtures: MANIFEST check FAILED" >&2
        return 1
    }

    # D-027 item 10 (CR-701): all eight oracle XMLs live at
    # tests/oracle/xml/<case>.xml; the four upstream ones are copied
    # byte-for-byte at fetch time so no third-party bytes are committed
    # (D-028 item 3).  fix_ms and the flat_* XMLs are our own generated
    # inputs and stay committed.
    local oracle_xml="$ROOT/tests/oracle/xml"
    mkdir -p "$oracle_xml"
    local case_xmls=(
        "fix_instrumental:tests/Rocksmith2014.DLCProject.Tests/instrumental.xml"
        "fix_instrumental_capo:tests/Rocksmith2014.DLCProject.Tests/instrumental_capo.xml"
        "fix_lead:tests/Rocksmith2014.IntegrationTests/project/arr_lead_RS2.xml"
        "fix_bass:tests/Rocksmith2014.IntegrationTests/project/arr_bass_RS2.xml"
    )
    local cx
    for cx in "${case_xmls[@]}"; do
        local case="${cx%%:*}" src="${cx#*:}"
        git -C "$repo" show "$RSNET_COMMIT:$src" > "$oracle_xml/$case.xml"
    done
    echo "oracle xml: ${#case_xmls[@]} upstream XMLs materialised in $oracle_xml"
}

if [ "${SKIP_FIXTURES:-0}" != "1" ]; then
    extract_fixtures
fi
