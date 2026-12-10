# Environment

## Python (verified on Linux x86-64 in spikes S3 and S5)
- CPython **3.11** (tested 3.11.16). 3.12+ unsupported: C-011.
- Lock: `requirements.lock` (SHA-256 `bd9f4dfc164d36dd2cf8f7d5cb70428f64c7b5815196bc2f9241676e59fb6e69`). Key pins: construct 2.10.70, cryptography 50.0.1, pillow 12.3.0, basic-pitch 0.4.0, tensorflow 2.15.0.post1, numpy 1.26.4, librosa 0.11.0, scipy 1.17.1, resampy 0.4.2, **setuptools 80.10.2 (must stay <81, C-012)**, mir-eval 0.8.2, pretty-midi 0.2.11.post0, soundfile 0.14.0.

Setup (commands executed in spike S3, using uv):
```bash
pip install uv
uv python install 3.11
uv venv -p 3.11 .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
uv pip install -r requirements.lock
python -c "import basic_pitch, tensorflow, construct, cryptography, PIL; print(tensorflow.__version__)"   # expect 2.15.0
```
Install (S-004 onwards): `uv pip install -r requirements-linux.lock -r requirements-dev.lock` (bench: `-r requirements-bench.lock`).
Locks created in S-004 (per OS, hashed, `uv pip compile`): `requirements-{linux,win,mac}.lock` (runtime incl. pyloudnorm, matplotlib, defusedxml), `requirements-dev.lock` (pytest, pytest-timeout, hypothesis, pip-audit, lxml 5.3.0, psutil), `requirements-bench.lock` (mir_eval, jams, pyyaml, soundfile, librosa). S-004 recomputes and records the lock hashes; the hash above is the v3 spike lock and is superseded.

### S-004 lock record (2026-12-11, `uv 0.13.13`)
| lock | SHA-256 |
|---|---|
| requirements-linux.lock | `aaab4e5d27b0ad77738a9752e5dac984b761d7a5e754f62f9fa5b59a5fcc8369` |
| requirements-win.lock | `0f89eea2205227be769a44c04e521cf54aadae35297f5fdd07cb6598dc75aa2d` |
| requirements-mac.lock | `4c167b9891eea5fcb724e6ec190fd9c887024bfe59f3295b413648355cf00818` |
| requirements-dev.lock | `e7541005f9d06e50c901f8554d1ec3fd75729d941b15cdc6b898e45cdcf0efc5` |
| requirements-bench.lock | `5f0e99da6130f46f6138182fdcd2fbd8468e311f1ec64401a838fb38ba01cc07` |

Conflict record (D-027 item 2): a `--universal` lock that includes basic-pitch's
platform-split tensorflow pins (`tensorflow==2.15.0.post1` is a Linux-only
repack) cannot be installed together with the per-OS runtime locks. Resolution:
`requirements-dev.lock` and `requirements-bench.lock` are compiled universal
from standalone inputs (`requirements-dev.in`, `requirements-bench.in`) that
contain no ML packages, so runtime + dev + bench install together on one
interpreter (verified with `uv pip install --dry-run` against CPython 3.11.18).
macOS resolves the CoreML backend (`coremltools`), Linux/Windows resolve
TensorFlow (R-116); G-001 numbers are valid for Linux + TensorFlow only.
Runtime pins: tensorflow 2.15.0.post1 (linux), numpy 1.26.4, setuptools 80.10.2 (<81, C-012).
The asset table (name, pinned URL, SHA-256) is `scripts/assets.json` (D-029 item 5).
macOS: basic-pitch may resolve to CoreML instead of TensorFlow (C-038); S-004 records the backend per OS in `results/env.json`; G-001 numbers are valid for Linux + TensorFlow only.

## .NET: development-only, once (v3.1)
Nothing in the build, the wheel, the locks, product CI or runtime needs .NET. Rocksmith2014.NET is read as source (for porting), its MIT fixtures are copied into
`tests/fixtures/rsnet/` (S-005), and it is run **once** (S-005) with an exact .NET 10.0.x SDK (upstream has no `global.json`), on an x64 machine, in a disposable directory, to generate `tests/oracle/**` (D-020). Vendored code:
- `a2rs/_vendor/rocksmith/` ← 0x0L/rocksmith @ d21b70b926fca00c7da1409e4ccd488fefac247d (MIT), one patch (D-003).
- `a2rs/_vendor/res/rsenumerable_{root,song}.flat`, `a2rs/_vendor/wwise_templates/wwise20{19,21,22,23}.zip` ← Rocksmith2014.NET @ b87c9a3 (MIT).

## Node (development/CI only, A-016)
Node 22 + `psarcjs@1.3.2` installed with `npm ci --ignore-scripts` from the committed `tools/crosscheck/package-lock.json`; its unused native image module is stubbed
(see research/spikes/S6-psarcjs-crosscheck). Used only by the T-068 CI job.

## Wwise (proprietary — requires G-000 acceptance, A-010)
- 2019.x, 2021.x, 2022.x, 2023.x (C-015); the supported set is whatever S-023/G-002 verified; 2024+ needs R10. The launcher may no longer offer older versions (R-117). Windows: Program Files\Audiokinetic or `WWISEROOT`. macOS: /Applications/Audiokinetic. Linux: Windows build under Wine at `~/.wine/drive_c/Program Files (x86)/Audiokinetic`.
- Installed by the user through the Audiokinetic Launcher with their own account. Never downloaded or redistributed by this project.

## Threads / determinism
- `OMP_NUM_THREADS=4`, `TF_NUM_INTRAOP_THREADS=4`, `TF_NUM_INTEROP_THREADS=1`, `TF_DETERMINISTIC_OPS=1`, `PYTHONHASHSEED=0`, `--seed 0`.
