"""Spike S10d (round 4/5): compare beat-grid strategies on all five fixtures (3 steady from run.py, 2 drifting from drift.py).
A raw   : librosa beat_track beats as-is
B fit   : global constant-tempo least-squares fit (+ extension to signal bounds), then onset snap ±40 ms  [S10b]
C local : each raw beat snapped to the nearest onset within ±40 ms (no global fit); gaps > 1.5 median IBI filled by
          linear interpolation between neighbours, then snapped
D hybrid: C plus extrapolation of missing beats at both ends using the local IBI, then snap
Metric: per true beat, distance to nearest estimated beat; report max/median and fraction within 20 ms; plus counts."""
import json, os, numpy as np, librosa
OUT = os.path.dirname(os.path.abspath(__file__))
def load(fname, cut):
    ns = {"__file__": os.path.join(OUT, fname)}; exec(open(os.path.join(OUT, fname)).read().rsplit(cut, 1)[0], ns); return ns
r = load("run.py", "res = {}"); d = load("drift.py", "res = {}"); f = load("refine.py", "res = {}")
SR = r["SR"]
def onsets(y): return librosa.onset.onset_detect(y=y, sr=SR, hop_length=128, units="time", backtrack=False)
def snap(ts, on, w=0.040): return np.array([on[np.argmin(np.abs(on-t))] if len(on) and np.min(np.abs(on-t)) <= w else t for t in ts])
def raw(y):
    _, fr = librosa.beat.beat_track(y=y, sr=SR, units="frames", hop_length=256); return librosa.frames_to_time(fr, sr=SR, hop_length=256)
def local(y):
    b = raw(y); on = onsets(y); s = snap(b, on); ibi = np.median(np.diff(s)); out = [s[0]]
    for t in s[1:]:
        gap = t - out[-1]; n = int(round(gap/ibi))
        if n > 1: out += list(snap(out[-1] + np.arange(1, n)*gap/n, on))
        out.append(t)
    return np.array(out)
def hybrid(y):
    """D: C, then extrapolate at both ends with the local IBI (median of first/last 4 intervals) and snap."""
    s = local(y); on = onsets(y); dur = len(y)/SR; out = list(s)
    head = np.median(np.diff(s[:5])); tail = np.median(np.diff(s[-5:]))
    while out[0] - head >= -0.020:
        t = snap([out[0] - head], on)[0]
        if t >= out[0] - 0.5*head: break
        out.insert(0, max(t, 0.0))
    while out[-1] + tail <= dur:
        t = snap([out[-1] + tail], on)[0]
        if t <= out[-1] + 0.5*tail: break
        out.append(t)
    return np.array(out)
cases = {"click_120": r["clicks"](120, 30), "riff_120": r["riff"](120, 30, 0.5), "riff_97_offset": r["riff"](97, 30, 0.37),
         "ramp_118_122": d["ramp_riff"](118, 122, 30), "ramp_115_125": d["ramp_riff"](115, 125, 30)}
res = {}
for name, (y, truth) in cases.items():
    ests = {"A_raw": raw(y), "B_fit_snap": f["grid"](y)[1], "C_local_snap": local(y), "D_hybrid": hybrid(y)}
    res[name] = {}
    for k, est in ests.items():
        errs = np.array([np.min(np.abs(est - t)) for t in truth])
        res[name][k] = {"n_est": int(len(est)), "n_true": int(len(truth)), "max_err_ms": round(float(errs.max())*1000, 1),
                        "median_err_ms": round(float(np.median(errs))*1000, 1), "frac_within_20ms": round(float(np.mean(errs <= 0.020)), 3)}
json.dump(res, open(os.path.join(OUT, "result_compare.json"), "w"), indent=1)
for n, v in res.items(): print(n, {k: (x["frac_within_20ms"], x["max_err_ms"], f'{x["n_est"]}/{x["n_true"]}') for k, x in v.items()})
