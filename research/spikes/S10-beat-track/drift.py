"""Spike S10c (round 4, adversarial): how does the D-006 grid (constant-tempo fit + onset snap) behave when the
tempo drifts? Riff (as run.py) with tempo ramping linearly 118 -> 122 BPM and 115 -> 125 BPM over 30 s.
Also reports the inter-beat-interval coefficient of variation (CV) that D-006 uses for its 'unsteady' warning."""
import json, os, numpy as np, librosa
OUT = os.path.dirname(os.path.abspath(__file__))
ns = {"__file__": os.path.join(OUT, "run.py")}; exec(open(os.path.join(OUT, "run.py")).read().split("res = {}")[0], ns)
SR, ks = ns["SR"], ns["ks"]
ns2 = {"__file__": os.path.join(OUT, "refine.py")}; exec(open(os.path.join(OUT, "refine.py")).read().rsplit("res = {}", 1)[0], ns2)
grid = ns2["grid"]
def ramp_riff(b0, b1, dur, t0=0.5):
    beats = [t0]
    while beats[-1] < dur - 1.0:
        frac = beats[-1]/dur; beats.append(beats[-1] + 60/(b0 + (b1-b0)*frac))
    beats = np.array(beats); y = np.zeros(int(dur*SR)); p = [40, 47, 52, 45, 43, 50]
    for k, b in enumerate(beats):
        s = ks(440*2**((p[k % 6]-69)/12), 0.25); i = int(b*SR); y[i:i+len(s)] += s[:len(y)-i]
    return y/np.abs(y).max()*0.8, beats
res = {}
for name, (b0, b1) in {"ramp_118_122": (118, 122), "ramp_115_125": (115, 125)}.items():
    y, truth = ramp_riff(b0, b1, 30)
    _, frames = librosa.beat.beat_track(y=y, sr=SR, units="frames", hop_length=256)
    raw = librosa.frames_to_time(frames, sr=SR, hop_length=256); cv = float(np.std(np.diff(raw))/np.mean(np.diff(raw)))
    out = {"ibi_cv_from_beat_track": round(cv, 4)}
    for label, est in zip(("fit_only", "fit_plus_onset_snap"), grid(y)):
        errs = np.array([np.min(np.abs(est - t)) for t in truth])
        out[label] = {"max_err_ms": round(float(errs.max())*1000, 1), "median_err_ms": round(float(np.median(errs))*1000, 1),
                      "frac_within_20ms": round(float(np.mean(errs <= 0.020)), 3)}
    res[name] = out
json.dump(res, open(os.path.join(OUT, "result_drift.json"), "w"), indent=1); print(json.dumps(res, indent=1))
