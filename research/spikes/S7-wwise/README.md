# S7 — Wwise real-host self-test (S-023, C-015/C-040)

`scripts/wwise_selftest.py --wav <in.wav> --out <out.wem>` converts a WAV with
`a2rs.wwise.convert` (real `WwiseConsole` discovered via `WWISEROOT`, standard
install locations, or `A2RS_WWISE_CONSOLE`) and validates the WEM header
(RIFF/WAVE, 48 kHz, 2 channels, `u32@40 == 3` as `Wwise.fs fixHeader` writes).
Standard library + soundfile only; runs on a host without the TensorFlow stack.

The **human** runs this on each host right after S-023 and pastes the output
below (C-015, C-040). Until a row is filled with exit 0, that platform/year is
unverified and `a2rs build` on it is unsupported.

Wwise versions the Audiokinetic Launcher offers today: _(human fills in; the
supported set is 2019/2021/2022/2023, the years with vendored MIT templates)_

| Host OS | Wwise year | Console path | Result (exit code + output) | Date |
|---|---|---|---|---|
| Windows (primary) | | | | |
| macOS | | | | |
| Linux + Wine | | | | |
