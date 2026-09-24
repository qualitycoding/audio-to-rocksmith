"""Spike S10: can librosa 0.11 beat_track recover a steady grid well enough for T-017 (every beat within 20 ms)?
Cases (seed 0, 22050 Hz): pure click 120 BPM; plucked-note riff at 120 BPM on beats + offbeats (Karplus-Strong, as S3);
the same riff at 97 BPM with the first note at 0.37 s. Reports per-beat error after matching to truth."""
import json, os, numpy as np, librosa
SR = 22050; rng = np.random.default_rng(0); OUT = os.path.dirname(os.path.abspath(__file__))
def ks(f, dur, decay=0.996):
    n = int(dur*SR); p = int(round(SR/f)); buf = rng.uniform(-1, 1, p); o = np.empty(n)
    for i in range(n):
        o[i] = buf[i % p]; buf[i % p] = decay*0.5*(buf[i % p]+buf[(i+1) % p])
    return o
def clicks(bpm, dur, t0=0.0):
    beats = np.arange(t0, dur, 60/bpm); return librosa.clicks(times=beats, sr=SR, length=int(dur*SR)), beats
def riff(bpm, dur, t0):
    y = np.zeros(int(dur*SR)); beats = np.arange(t0, dur-0.5, 60/bpm); pitches = [40, 47, 52, 45, 43, 50]
    for k, b in enumerate(beats):
        for off, amp in ((0.0, 1.0), (30/bpm, 0.5)):          # beat + softer offbeat
            s = ks(440*2**((pitches[k % 6]-69)/12), 0.25) * amp; i = int((b+off)*SR); y[i:i+len(s)] += s[:len(y)-i]
    return y/np.abs(y).max()*0.8, beats
res = {}
for name, (y, truth) in {"click_120": clicks(120, 30), "riff_120": riff(120, 30, 0.5), "riff_97_offset": riff(97, 30, 0.37)}.items():
    tempo, frames = librosa.beat.beat_track(y=y, sr=SR, units="frames", hop_length=256)
    est = librosa.frames_to_time(frames, sr=SR, hop_length=256)
    inner = truth[(truth > est.min()-0.1) & (truth < est.max()+0.1)]
    errs = np.array([np.min(np.abs(est - t)) for t in inner]) if len(est) else np.array([np.inf])
    res[name] = {"true_bpm": round(60/np.diff(truth).mean(), 2), "est_bpm": float(np.round(np.atleast_1d(tempo)[0], 2)),
                 "n_true": int(len(truth)), "n_est": int(len(est)), "matched": int(len(inner)),
                 "max_err_ms": round(float(errs.max())*1000, 1), "median_err_ms": round(float(np.median(errs))*1000, 1),
                 "frac_within_20ms": round(float(np.mean(errs <= 0.020)), 3),
                 "first_est_beat_s": round(float(est[0]), 3) if len(est) else None, "first_true_beat_s": round(float(truth[0]), 3)}
json.dump(res, open(os.path.join(OUT, "result.json"), "w"), indent=1); print(json.dumps(res, indent=1))
