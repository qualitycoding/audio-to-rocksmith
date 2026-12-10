#!/usr/bin/env bash
# Run the CI steps locally, in order (PROTOCOL.md; used when the session token
# lacks the `workflow` scope and CI done-whens must be verified locally).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "== install locks (uv, python 3.11) =="
uv pip install -r requirements-linux.lock -r requirements-dev.lock -r requirements-bench.lock ${VIRTUAL_ENV:+--python "$VIRTUAL_ENV/bin/python"}

echo "== dotnet shim (NFR-6 evidence) =="
SHIMDIR="$(mktemp -d)"
cat > "$SHIMDIR/dotnet" <<SH
#!/usr/bin/env bash
echo "dotnet invoked: \$*" >> "$SHIMDIR/dotnet-shim.log"
exit 127
SH
chmod +x "$SHIMDIR/dotnet"
export PATH="$SHIMDIR:$PATH"

echo "== fetch refs and assets =="
bash scripts/fetch_refs.sh
A2RS_ASSET_DIR="${A2RS_ASSET_DIR:-$ROOT/.assets}" python scripts/fetch_assets.py

echo "== build info =="
python scripts/write_build_info.py

echo "== pytest =="
set +e
python -m pytest -q -m "not datasets and not wwise_host"
code=$?
set -e
if [ "$code" -ne 0 ] && [ "$code" -ne 5 ]; then
    echo "pytest failed with $code" >&2
    exit "$code"
fi

echo "== dotnet shim assertion =="
if [ -f "$SHIMDIR/dotnet-shim.log" ]; then
    cat "$SHIMDIR/dotnet-shim.log"
    echo "FAIL: dotnet was invoked during the test run" >&2
    exit 1
fi
echo "OK: dotnet shim log empty"
