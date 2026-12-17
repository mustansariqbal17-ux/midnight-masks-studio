"""Decode-and-check both deliverables; write verification.json (hashes + stream facts + cut detection).

Run with the project venv:  ../../.venv/bin/python verify.py
"""
import json, subprocess, hashlib, os, sys
import numpy as np, cv2
from pathlib import Path
HERE = Path(__file__).resolve().parent; os.chdir(HERE)
cv2.setNumThreads(2)

SHOT_CUTS = [4.86, 7.98, 10.66, 14.50, 18.10, 21.10, 23.30, 26.30, 28.86, 31.20, 36.10, 41.80]   # from film.py SHOTS
EXPECT = dict(w=1080, h=1920, fps=30.0, frames=1422, dur=47.4)

def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', str(path)], capture_output=True, text=True).stdout
    j = json.loads(out); v = [s for s in j['streams'] if s['codec_type'] == 'video'][0]; a = [s for s in j['streams'] if s['codec_type'] == 'audio']
    return dict(codec=v['codec_name'], w=int(v['width']), h=int(v['height']), fps=eval(v['r_frame_rate']) if '/' in v['r_frame_rate'] else float(v['r_frame_rate']),
                nb_frames=int(v.get('nb_frames', 0)), duration=float(j['format']['duration']), pix_fmt=v.get('pix_fmt'),
                audio=(dict(codec=a[0]['codec_name'], sample_rate=int(a[0]['sample_rate']), channels=a[0]['channels'], duration=float(a[0].get('duration', j['format']['duration']))) if a else None))

def decode_check(path):
    cap = cv2.VideoCapture(str(path)); n = 0; means = []; diffs = []; last = None; dups = 0; cuts = []; runs = []; run = 0
    while True:
        ok, im = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(im, (135, 240), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
        means.append(float(g.mean()))
        if last is not None:
            d = float(np.abs(g - last).mean()); diffs.append(d)
            if d < 0.02: dups += 1
            # a true freeze is a run of nearly identical frames; single low-diff frames are just very slow shots at this scale
            if d < 0.006:
                run += 1
                if run == 4: runs.append(n - 3)
            else:
                run = 0
            if d > 12.0: cuts.append(n)
        last = g; n += 1
    cap.release()
    return dict(decoded_frames=n, mean_luma_min=round(min(means), 2), mean_luma_max=round(max(means), 2), mean_luma_avg=round(float(np.mean(means)), 2),
                black_frames=int(sum(1 for m in means if m < 4.0)), near_duplicate_frames=dups, freeze_runs=runs,
                diff_min=round(min(diffs), 4) if diffs else None, diff_avg=round(float(np.mean(diffs)), 4) if diffs else None,
                cut_candidates=[int(c) for c in cuts], cut_times=[round(c / 30.0, 2) for c in cuts])

out = dict(generated_by='verify.py', expected=EXPECT, files={})
for key, path in (('master', 'deliverables/The Mouse That Filled the Theater.mp4'), ('silent', 'deliverables/Silent.mp4')):
    p = probe(path); d = decode_check(path)
    d['decoded_matches_nb_frames'] = (d['decoded_frames'] == p['nb_frames'])
    out['files'][key] = dict(path=path, sha256=sha(path), bytes=os.path.getsize(path), probe=p, decode=d)
ref_frames = [int(round(t * 30)) for t in SHOT_CUTS]
found = out['files']['silent']['decode']['cut_candidates']
out['cut_alignment'] = dict(expected_cut_frames=ref_frames, detected_in_silent=found, matched=[f for f in ref_frames if any(abs(f - c) <= 1 for c in found)], missing=[f for f in ref_frames if not any(abs(f - c) <= 1 for c in found)])
art = ['deliverables/storyboard.jpg', 'deliverables/The Mouse That Filled the Theater.blend', 'audio/mix.wav', 'audio/voice.wav', 'audio/effects.wav', 'audio/score.wav', 'proof/Proof.mp4', 'captions.json', 'The Mouse That Filled the Theater.srt', 'aligned.json', 'lines.json', 'V2_AUDIT.md', 'READINESS.md', 'SCRIPT_AND_BEATS.md', 'ASSETS.md']
out['artifacts_sha256'] = {a: (sha(a) if os.path.exists(a) else None) for a in art}
ok = True
for key in ('master', 'silent'):
    f = out['files'][key]
    checks = [f['probe']['w'] == EXPECT['w'], f['probe']['h'] == EXPECT['h'], abs(f['probe']['fps'] - EXPECT['fps']) < 0.01, f['decode']['decoded_frames'] == EXPECT['frames'],
              abs(f['probe']['duration'] - EXPECT['dur']) < 0.05, f['decode']['decoded_matches_nb_frames'], f['decode']['black_frames'] == 0, f['decode']['freeze_runs'] == []]
    f['checks_pass'] = bool(all(checks)); f['checks'] = checks; ok = ok and f['checks_pass']
    if key == 'master': ok = ok and (f['probe']['audio'] is not None and abs(f['probe']['audio']['duration'] - EXPECT['dur']) < 0.1)
    if key == 'silent': ok = ok and (f['probe']['audio'] is None)
out['overall'] = 'PASS' if ok else 'FAIL'
json.dump(out, open('verification.json', 'w'), indent=1)
for key in ('master', 'silent'):
    f = out['files'][key]; print(key, f['probe']['nb_frames'], 'frames', f['decode']['decoded_frames'], 'decoded', f['probe']['duration'], 's', 'audio', bool(f['probe']['audio']), 'checks', f['checks_pass'], 'sha', f['sha256'][:16])
print('cuts expected', ref_frames); print('cuts detected', found)
print('cut match', out['cut_alignment']['matched']); print('missing', out['cut_alignment']['missing']); print('OVERALL', out['overall'])
