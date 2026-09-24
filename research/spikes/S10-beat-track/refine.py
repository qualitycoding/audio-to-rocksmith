"""Spike S10b: fix for S10. Fit a constant-tempo grid to beat_track output (least squares on beat index),
extend it to cover the whole signal, then snap each grid beat to the nearest detected onset within ±40 ms
(onsets from librosa.onset.onset_detect, hop 128, no backtrack). Same fixtures and metric as run.py."""
import json, os, importlib.util, numpy as np, librosa
OUT = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(OUT, "run.py")).read().split("res = {}")[0]; ns = {"__file__": os.path.join(OUT, "run.py")}; exec(src, ns)
SR, clicks, riff = ns["SR"], ns["clicks"], ns["riff"]
def grid(y):
    _, frames = librosa.beat.beat_track(y=y, sr=SR, units="frames", hop_length=256)
    b = librosa.frames_to_time(frames, sr=SR, hop_length=256)
    k = np.arange(len(b)); period, t0 = np.polyfit(k, b, 1)
    dur = len(y)/SR; kk = np.arange(int(np.floor(-t0/period)), int(np.ceil((dur-t0)/period)))
    g = t0 + kk*period; g = g[(g >= 0) & (g < dur)]
    on = librosa.onset.onset_detect(y=y, sr=SR, hop_length=128, units="time", backtrack=False)
    snapped = np.array([on[np.argmin(np.abs(on-t))] if len(on) and np.min(np.abs(on-t)) <= 0.040 else t for t in g])
    return g, snapped
res = {}
for name, (y, truth) in {"click_120": clicks(120, 30), "riff_120": riff(120, 30, 0.5), "riff_97_offset": riff(97, 30, 0.37)}.items():
    out = {}
    for label, est in zip(("fit_only", "fit_plus_onset_snap"), grid(y)):
        errs = np.array([np.min(np.abs(est - t)) for t in truth])
        out[label] = {"n_est": int(len(est)), "n_true": int(len(truth)), "max_err_ms": round(float(errs.max())*1000, 1),
                      "median_err_ms": round(float(np.median(errs))*1000, 1), "frac_within_20ms": round(float(np.mean(errs <= 0.020)), 3)}
    res[name] = out
json.dump(res, open(os.path.join(OUT, "result_refine.json"), "w"), indent=1); print(json.dumps(res, indent=1))
