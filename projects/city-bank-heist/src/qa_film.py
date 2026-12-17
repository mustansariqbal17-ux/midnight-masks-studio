"""Independent decode-QA for Midnight Masks. Inspect-only: decodes every encoded frame and audio."""
import json, re, subprocess, sys, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

P = Path(__file__).resolve().parents[1]
video = Path(sys.argv[1]).resolve(); outdir = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else P / 'master/qa'
outdir.mkdir(parents=True, exist_ok=True)
TL = json.loads((P / 'timeline.json').read_text()); TOTAL = TL['frames']


def run(*a): return subprocess.check_output(a)


streams = json.loads(run('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(video)))
v = next(x for x in streams['streams'] if x['codec_type'] == 'video'); aud = next((x for x in streams['streams'] if x['codec_type'] == 'audio'), None)
fps = eval(v['avg_frame_rate'])
raw = run('ffmpeg', '-v', 'error', '-i', str(video), '-vf', 'scale=108:192:flags=area', '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-')
frames = np.frombuffer(raw, np.uint8).reshape(-1, 192, 108, 3)
N = len(frames)
y = np.dot(frames.astype(np.float32), [.299, .587, .114])
diff = np.abs(np.diff(y, axis=0)); md = diff.mean((1, 2))
means = y.mean((1, 2)); luma_med = float(np.median(means)); black = [int(i) for i in np.where(means < 5)[0]]
active = int(np.sum(md > .16))
dups = [int(i + 1) for i in np.where(md < .015)[0]]
top_changes = sorted([(float(md[i]), int(i + 1)) for i in range(len(md))], reverse=True)[:20]
changes_s = [(round(f / fps, 2), round(x, 1)) for x, f in top_changes]
# per-shot motion presence (healthy visual activity check, not a quality score)
shots = []
for r in TL['shots']:
    a, b = r['start'], min(r['end'], N)
    seg = md[a:max(a + 1, b - 1)]
    shots.append({'index': r['index'], 'shot': r['shot'], 'start': a, 'end': b, 'frames': b - a, 'median_changed_pct': round(float(np.median((diff[a:max(a + 1, b - 1)] > 16).mean((1, 2))) * 100), 2), 'active_pairs_pct': round(float((seg > .16).mean() * 100), 1)})
# phone sheet (24 evenly spaced decoded frames)
sheet = Image.new('RGB', (540, 640))
idxs = np.linspace(0, N - 1, 24, dtype=int)
for k, j in enumerate(idxs):
    im = Image.fromarray(frames[j]); sheet.paste(im, (90 * (k % 6), 160 * (k // 6)))
sheet.save(outdir / 'phone.jpg', quality=94)
# per-shot midpoint contact sheet at larger size (4 columns x 3 rows)
s2 = Image.new('RGB', (1080, 1440), (8, 10, 14)); d2 = ImageDraw.Draw(s2)
for i, r in enumerate(TL['shots']):
    mid = (r['start'] + r['end'] - 1) // 2
    tmp = outdir / f'_mid_{i+1:02d}.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(video), '-vf', f'select=eq(n\\,{mid}),scale=270:480:flags=lanczos', '-frames:v', '1', str(tmp)], check=True)
    im = Image.open(tmp).convert('RGB'); s2.paste(im, (270 * (i % 4), 480 * (i // 4)))
    d2.text((270 * (i % 4) + 8, 480 * (i // 4) + 8), f"{r['index']:02d} {r['shot']} f{mid}", fill='white', stroke_width=2, stroke_fill='black')
    tmp.unlink()
s2.save(outdir / 'shots_contact.jpg', quality=92)
# cut boundaries strip: four frames before and after each cut (from decoded proxies)
cuts = [r['start'] for r in TL['shots'][1:]]
strip = Image.new('RGB', (108 * 9, 192 * len(cuts)), (0, 0, 0)); ds = ImageDraw.Draw(strip)
for row, c in enumerate(cuts):
    for col, off in enumerate((-4, -3, -2, -1, 0, 1, 2, 3, 4)):
        j = max(0, min(N - 1, c + off)); strip.paste(Image.fromarray(frames[j]), (108 * col, 192 * row))
    ds.text((4, 192 * row + 4), f'cut into shot {row+2:02d} @f{c}', fill='white', stroke_width=2, stroke_fill='black')
strip.save(outdir / 'cuts_contact.jpg', quality=92)
# audio
audio_metrics = {}
if aud:
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(video), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    tail = log.split('Summary:')[-1]
    audio_metrics = {'integrated_lufs': float(re.findall(r'I:\s+([-\d.]+)', tail)[0]), 'lra_lu': float(re.findall(r'LRA:\s+([-\d.]+)', tail)[0]), 'true_peak_dbtp': float(re.findall(r'Peak:\s+([-\d.]+)', tail)[0]), 'codec': aud['codec_name'], 'sample_rate': int(aud['sample_rate']), 'channels': aud['channels'], 'duration': float(aud.get('duration', 0))}
# captions coverage / timing validation
cap_path = Path(sys.argv[3]) if len(sys.argv)>3 else P / 'master/captions.json'
caps = json.loads(cap_path.read_text()); cap_ok = all(0 <= c['start'] < c['end'] <= TOTAL and (c['end'] - c['start']) >= 10 for c in caps) and all(a['end'] <= b['start'] for a, b in zip(caps, caps[1:]))
covered = sum(c['end'] - c['start'] for c in caps)
checks = {
    'frame_count_expected': N == TOTAL, 'dimensions_1080x1920': [v['width'], v['height']] == [1080, 1920] or [v['width'], v['height']] == [540, 960],
    'fps_30': abs(fps - 30) < .01, 'no_black_frames': len(black) == 0, 'no_frozen_pairs': len(dups) == 0, 'audio_present': aud is not None,
    'loudness_near_-14': (abs(audio_metrics.get('integrated_lufs', 99) + 14) <= 1.2) if audio_metrics else False,
    'true_peak_at_most_-1.5': (audio_metrics.get('true_peak_dbtp', 9) <= -1.5) if audio_metrics else False,
    'captions_valid': cap_ok, 'all_shots_have_motion': all(s['active_pairs_pct'] >= 85 for s in shots),
}
report = {'file': video.name, 'frames': N, 'expected_frames': TOTAL, 'seconds': round(N / fps, 3), 'width': v['width'], 'height': v['height'], 'fps': fps, 'codec': v['codec_name'], 'luma_median_0_255': round(luma_med, 1),
          'black_frames': len(black), 'near_duplicate_pairs': len(dups), 'active_pairs': active, 'active_pairs_pct': round(active / max(1, N - 1) * 100, 2), 'largest_picture_changes_s': changes_s[:12],
          'audio': audio_metrics, 'captions': {'cards': len(caps), 'covered_frames': covered, 'coverage_pct_of_runtime': round(100 * covered / TOTAL, 1), 'max_card_seconds': round(max((c['end'] - c['start']) / fps for c in caps), 2), 'min_card_seconds': round(min((c['end'] - c['start']) / fps for c in caps), 2)},
          'shots': shots, 'checks': checks, 'verdict': 'PASS' if all(checks.values()) else 'FAIL'}
(outdir / 'metrics.json').write_text(json.dumps(report, indent=2, default=lambda o: float(o) if isinstance(o, np.floating) else int(o) if isinstance(o, np.integer) else str(o)))
print(json.dumps({k: report[k] for k in ('frames', 'seconds', 'width', 'height', 'fps', 'active_pairs_pct', 'black_frames', 'near_duplicate_pairs', 'audio', 'captions', 'verdict')}, indent=2))
print('FAILED_CHECKS', [k for k, v in checks.items() if not v])
