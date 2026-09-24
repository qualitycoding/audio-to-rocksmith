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
Dev-only additions (S-004 adds them to `requirements-dev.lock`): pytest, pytest-timeout, hypothesis, pip-audit, matplotlib, lxml (XSD validation, T-020; lxml 5.3.0 used in spike S9).

## No .NET (v3)
Nothing in build, test or runtime needs .NET. Rocksmith2014.NET is read as source (for porting) and its MIT test
fixtures are copied into `tests/fixtures/rsnet/` (S-003). Vendored code:
- `a2rs/_vendor/rocksmith/` ← 0x0L/rocksmith @ d21b70b926fca00c7da1409e4ccd488fefac247d (MIT), one patch (D-003).
- `a2rs/_vendor/res/rsenumerable_{root,song}.flat`, `a2rs/_vendor/wwise_templates/wwise20{19,21,22,23}.zip` ← Rocksmith2014.NET @ b87c9a3 (MIT).

## Node (development/CI only, A-016)
Node 22 + `psarcjs@1.3.2` installed with `npm install --ignore-scripts`; its unused native image module is stubbed
(see research/spikes/S6-psarcjs-crosscheck). Used only by the T-068 CI job.

## Wwise (proprietary — requires G-000 acceptance, A-010)
- Any of 2019.x, 2021.x, 2022.x, 2023.x (C-015). Windows: Program Files\Audiokinetic or `WWISEROOT`. macOS: /Applications/Audiokinetic. Linux: Windows build under Wine at `~/.wine/drive_c/Program Files (x86)/Audiokinetic`.
- Installed by the user through the Audiokinetic Launcher with their own account. Never downloaded or redistributed by this project.

## Threads / determinism
- `OMP_NUM_THREADS=4`, `TF_NUM_INTRAOP_THREADS=4`, `TF_NUM_INTEROP_THREADS=1`, `TF_DETERMINISTIC_OPS=1`, `PYTHONHASHSEED=0`, `--seed 0`.
