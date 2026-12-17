"""Local narration, word alignment, captions and master timeline for City Bank Heist.
Uses only the studio's bundled Piper voice and local faster-whisper; no network calls.
"""
from pathlib import Path
import argparse, json, math, os, re, sys, time, wave
import numpy as np
from scipy.signal import resample_poly
from piper_tts import PiperVoice, SynthesisConfig
from difflib import SequenceMatcher

R = Path(__file__).resolve().parents[3]
P = Path(__file__).resolve().parents[1]
FPS = 30
SR = 48000
LENGTH_SCALE = 0.92
LEAD = 10
TAIL = 30
GAPS = [7, 6, 6, 6, 8, 8, 8, 7, 7, 7, 9, 0]
PRE_CUT = 5


def wav_write(path, samples, rate=SR):
    x = np.clip(samples, -1, 1)
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes((x * 32767).astype('<i2').tobytes())


def norm_word(w):
    return re.sub('[^a-z0-9]', '', w.lower())


def find_piper_model():
    cands = []
    if os.environ.get('PIPER_MODEL'): cands.append(Path(os.environ['PIPER_MODEL']).expanduser())
    cands += [R / 'models/piper/en_US-ljspeech-high/en_US-ljspeech-high.onnx',
              R / 'assets/voice/piper/en_US-ljspeech-high/en_US-ljspeech-high.onnx']
    for c in cands:
        if c.is_file(): return c
    raise SystemExit('Piper voice model not found. Run ./install.sh from the repo root, or set PIPER_MODEL=/path/to/en_US-ljspeech-high.onnx')


def load_whisper():
    from faster_whisper import WhisperModel
    cands = []
    if os.environ.get('WHISPER_MODEL'): cands.append(Path(os.environ['WHISPER_MODEL']).expanduser())
    cands += [R / 'models/whisper-base.en', R / 'models/models--Systran--faster-whisper-base.en/snapshots']
    for c in cands:
        if not c.is_dir(): continue
        if c.name == 'snapshots':
            snaps = [x for x in c.iterdir() if x.is_dir()]
            if snaps: return WhisperModel(str(snaps[0]), device='cpu', compute_type='int8', cpu_threads=4, local_files_only=True)
        elif any(c.iterdir()):
            return WhisperModel(str(c), device='cpu', compute_type='int8', cpu_threads=4, local_files_only=True)
    root = R / 'models/whisper'; root.mkdir(parents=True, exist_ok=True)
    print('Whisper base.en not found locally; downloading once into', root, flush=True)
    return WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=4, download_root=str(root))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reuse', action='store_true', help='reuse the existing narration.wav and timeline.json when present (exact rebuild)')
    args = ap.parse_args()
    if args.reuse and (P / 'timeline.json').is_file() and (P / 'audio/narration.wav').is_file():
        print('Reusing existing narration.wav and timeline.json (omit --reuse or delete them to regenerate).', flush=True); return
    story = json.loads((P / 'story.json').read_text())
    beats = story['beats']
    (P / 'audio' / 'lines').mkdir(parents=True, exist_ok=True)
    model_path = find_piper_model()
    voice = PiperVoice.load(str(model_path))
    lines = []
    for i, (shot, mood, line) in enumerate(beats):
        chunks = list(voice.synthesize(line, SynthesisConfig(length_scale=LENGTH_SCALE, noise_scale=0.45, noise_w_scale=0.55)))
        a = np.concatenate([c.audio_float_array for c in chunks]).astype(np.float32)
        active = np.flatnonzero(np.abs(a) > 0.010)
        a = a[max(0, active[0] - 320): min(len(a), active[-1] + 520)]
        a = resample_poly(a, SR, voice.config.sample_rate).astype(np.float32)
        a *= 0.72 / max(0.01, float(np.abs(a).max()))
        # 3 ms edge fades prevent splice clicks.
        n = 144
        a[:n] *= np.linspace(0, 1, n, dtype=np.float32)
        a[-n:] *= np.linspace(1, 0, n, dtype=np.float32)
        lines.append(a)
        wav_write(P / 'audio/lines' / f'{i+1:02d}_{shot}.wav', a)

    # Assemble absolute master clock at 30 fps.
    cursor = LEAD
    rows = []
    for i, ((shot, mood, line), a) in enumerate(zip(beats, lines)):
        lf = math.ceil(len(a) / 1600)
        ls = cursor
        le = ls + lf
        rows.append(dict(index=i + 1, shot=shot, mood=mood, line=line, line_start=ls, line_end=le, line_frames=lf))
        cursor = le + GAPS[i]
    total = cursor + TAIL
    for i, row in enumerate(rows):
        row['start'] = 0 if i == 0 else max(0, row['line_start'] - PRE_CUT)
    for i, row in enumerate(rows):
        row['end'] = rows[i + 1]['start'] if i + 1 < len(rows) else total
        row['frames'] = row['end'] - row['start']
    stem = np.zeros(total * 1600, dtype=np.float32)
    for row, a in zip(rows, lines):
        s = row['line_start'] * 1600
        stem[s:s + len(a)] += a
    wav_write(P / 'audio/narration.wav', stem)

    # Local word timestamps for caption timing.
    wm = load_whisper()
    segs, _ = wm.transcribe(resample_poly(stem, 1, 3).astype(np.float32), language='en', beam_size=1,
                            word_timestamps=True, condition_on_previous_text=False)
    asr = [w for seg in segs for w in seg.words]
    script_words = []
    for row in rows:
        for w in row['line'].split():
            script_words.append((row['index'], w))
    orig = [norm_word(w) for _, w in script_words]
    heard = [norm_word(w.word) for w in asr]
    match = SequenceMatcher(None, orig, heard, autojunk=False)
    mapped = {}
    for i, j, size in match.get_matching_blocks():
        for k in range(size):
            mapped[i + k] = int(round(asr[j + k].start * FPS))
    # Fill gaps inside each line from matched anchors or linear syllable weights.
    byline = {}
    for idx, (ln, _) in enumerate(script_words):
        byline.setdefault(ln, []).append(idx)
    word_frames = {}
    for ln, idxs in byline.items():
        row = rows[ln - 1]
        known = [(k, mapped[idx]) for k, idx in enumerate(idxs) if idx in mapped]
        for k, idx in enumerate(idxs):
            w = script_words[idx][1]
            if idx in mapped:
                word_frames[idx] = mapped[idx]
            elif known:
                lo = max([(kk, ff) for kk, ff in known if kk < k], default=None)
                hi = min([(kk, ff) for kk, ff in known if kk > k], default=None)
                if lo and hi:
                    t = (k - lo[0]) / (hi[0] - lo[0])
                    word_frames[idx] = int(round(lo[1] + t * (hi[1] - lo[1])))
                elif lo:
                    word_frames[idx] = lo[1] + max(2, round((k - lo[0]) * 0.38 * (row['line_end'] - lo[1]) / max(1, len(idxs) - lo[0])))
                else:
                    word_frames[idx] = hi[1] - round((hi[0] - k) * 0.38 * (hi[1] - row['line_start']) / max(1, hi[0] + 1))
            else:
                span = max(1, row['line_end'] - row['line_start'])
                word_frames[idx] = row['line_start'] + round(span * k / len(idxs))
        # enforce ordered starts within the line
        for k in range(1, len(idxs)):
            word_frames[idxs[k]] = max(word_frames[idxs[k]], word_frames[idxs[k - 1]] + 2)
        for k in range(len(idxs)):
            word_frames[idxs[k]] = min(word_frames[idxs[k]], row['line_end'] - 1)
    # Clean card text: uppercase, strip trailing commas/periods, keep ? and !.
    def card_text(words):
        t = ' '.join(w for _, w in words).upper()
        t = re.sub(r'[,.;:]+$', '', t)
        return t
    cards = []
    cursor_word = 0
    for row in rows:
        ws = [(cursor_word + k, w) for k, w in enumerate(row['line'].split())]
        cursor_word += len(ws)
        groups = []
        cur = []
        for item in ws:
            test = cur + [item]
            raw = ' '.join(w for _, w in test)
            has_break = bool(re.search(r'[,.;:?!]$', cur[-1][1])) if cur else False
            break_ok = len(cur) >= 2 or len(raw) >= 11
            too_long = len(raw) > 22
            too_many = len(test) > 3
            if cur and ((has_break and break_ok) or too_long or too_many):
                groups.append(cur); cur = [item]
            else:
                cur = test
        if cur: groups.append(cur)
        line_cards = []
        for g in groups:
            st = max(row['start'] if not line_cards else row['line_start'], word_frames[g[0][0]] - 2)
            line_cards.append({'text': card_text(g), 'start': st, 'line': row['index'], 'nwords': len(g)})
        for j, c in enumerate(line_cards):
            c['end'] = line_cards[j + 1]['start'] if j + 1 < len(line_cards) else min(total, row['line_end'] + 2)
        # Minimum readable hold: borrow time from the preceding gap or neighbour where available.
        floor = row['start'] if row['index'] == 1 else max(row['line_start'] - 4, row['start'])
        for j, c in enumerate(line_cards):
            if c['end'] - c['start'] < 10:
                need = 10 - (c['end'] - c['start'])
                prev_end = line_cards[j - 1]['end'] if j > 0 else floor
                can = max(0, c['start'] - prev_end - 6)
                take = min(need, can)
                c['start'] -= take
                need -= take
                if need:
                    nxt = line_cards[j + 1]['start'] if j + 1 < len(line_cards) else c['end']
                    room = max(0, nxt - c['end'] - 6) if j + 1 < len(line_cards) else 0
                    c['end'] += min(need, room)
        cards.extend(line_cards)
    for a, b in zip(cards, cards[1:]):
        if a['end'] > b['start']: a['end'] = max(a['start'] + 6, b['start'])
    aligned_words = []
    for idx, (ln, w) in enumerate(script_words):
        aligned_words.append({'text': w, 'frame': word_frames[idx], 'line': ln})
    for row in rows:
        row['words'] = [w for w in aligned_words if w['line'] == row['index']]
    timeline = {
        'title': story['title'], 'fps': FPS, 'frames': total, 'seconds': round(total / FPS, 3),
        'voice': 'local Piper en_US-ljspeech-high', 'length_scale': LENGTH_SCALE,
        'alignment': {'matched_words': len(mapped), 'script_words': len(orig)},
        'shots': rows, 'captions': cards, 'words': aligned_words,
    }
    (P / 'timeline.json').write_text(json.dumps(timeline, indent=2))
    print(json.dumps({k: timeline[k] for k in ('frames','seconds','alignment')}))
    for r in rows:
        print(f"{r['index']:02d} {r['shot']:<12} shot[{r['start']:4d},{r['end']:4d}) {r['frames']/FPS:4.2f}s line[{r['line_start']:4d},{r['line_end']:4d}) {r['line'][:64]}")
    print('captions', len(cards), 'first', [(c['start'], c['end'], c['text']) for c in cards[:7]])


if __name__ == '__main__':
    main()
