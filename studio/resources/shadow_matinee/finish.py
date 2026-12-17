"""Finish pass for The Mouse That Filled the Theater: captions (cards JSON + SRT), optical grade, encode.

Run with the project venv:   ../../.venv/bin/python finish.py            (needs frames/%04d.png from film.py)
Outputs:
  deliverables/The Mouse That Filled the Theater.mp4   graded, captioned, with the mix
  deliverables/Silent.mp4                               graded, no captions, no audio (the silent cut)
  The Mouse That Filled the Theater.srt, captions.json
  deliverables/storyboard.jpg                           contact sheet decoded from the encoded master
"""
import json, subprocess, os, sys
import numpy as np, cv2
from PIL import Image, ImageFont, ImageDraw
from pathlib import Path

HERE = Path(__file__).resolve().parent; os.chdir(HERE)
W, H, FPS = 1080, 1920, 30
cv2.setNumThreads(2)
FONT = str(HERE / 'Baloo2-ExtraBold.ttf')

# ------------------------------------------------------------------ captions from the aligned narration
lines = json.load(open('lines.json'))
toks = json.load(open('aligned.json'))
toks = toks[:sum(len(l.split()) for _, _, l in lines)]            # whisper left two spurious trailing tokens
assert [w.lower().strip('.,?!') for w in sum((l.split() for _, _, l in lines), [])] == [w.lower().strip('.,?!') for _, _, w in toks], 'alignment does not match script'
cards = []; count = 0
FUNC = set('a an the of to in on at and or but nor her his its their my your our no than that as with for by from over into toward onto about so if when while is are was were be been it she he they them we you i'.split())
def split_card(ws, ts, start, end):
    """Balanced caption cards: dynamic programming over phrase length with penalties for breaking after a function word."""
    n = len(ws); INF = 1e9; best = [INF] * (n + 1); prev = [0] * (n + 1); best[0] = 0
    for j in range(1, n + 1):
        for i in range(max(0, j - 5), j):
            txt = ' '.join(ws[i:j]); L = len(txt)
            if L > 26: continue
            c = (L - 17) ** 2
            if j < n:
                if ws[j - 1].lower().strip('.,?!') in FUNC: c += 160
                if ws[j - 1].endswith((',', ';', ':', '?', '!', '.')): c -= 40
                if ws[j].lower().strip('.,?!') in ('mouse',) and ws[j - 1].lower() in ('paper',): c += 60
            if j - i == 1 and L <= 3: c += 30
            if best[i] + c < best[j]: best[j] = best[i] + c; prev[j] = i
    out = []; j = n
    while j > 0:
        i = prev[j]; out.append((i, j)); j = i
    return out[::-1]
for start, end, l in lines:
    ws = l.split(); seq = toks[count:count + len(ws)]; count += len(ws)
    ts = [max(start, min(end - 0.14, w[0])) for w in seq]; ts[0] = start
    for (i, j) in split_card(ws, ts, start, end):
        cards.append([round(ts[i], 3), round(ts[j] if j < len(ws) else end, 3), ' '.join(ws[i:j])])
# every card must be readable: at least 0.28 s on screen and strictly sequential (whisper compresses some word ranges)
for i in range(len(cards)):
    if cards[i][1] - cards[i][0] < 0.28: cards[i][1] = round(cards[i][0] + 0.28, 3)
    if i and cards[i][0] < cards[i - 1][1]: cards[i][0] = cards[i - 1][1]
    if cards[i][1] - cards[i][0] < 0.28: cards[i][1] = round(cards[i][0] + 0.28, 3)
assert all(z - a >= 0.28 and z > a for a, z, w in cards)
json.dump(cards, open('captions.json', 'w'), indent=1)

def stamp(t):
    n = round(t * 1000); return '00:00:%02d,%03d' % (n // 1000, n % 1000)
open('The Mouse That Filled the Theater.srt', 'w').write(''.join(f'{i + 1}\n{stamp(a)} --> {stamp(z)}\n{w}\n\n' for i, (a, z, w) in enumerate(cards)))
print('caption cards:', len(cards))

font = ImageFont.truetype(FONT, 86)
CAP_Y = 1372            # sits on the dark floor / audience band, clear of faces and the shadow screen
def render_caption(text):
    d = Image.new('RGBA', (1020, 190)); ctx = ImageDraw.Draw(d)
    ctx.text((510, 108), text, font=font, fill=(12, 10, 22, 170), stroke_width=12, stroke_fill=(10, 9, 20, 165), anchor='mm')
    ctx.text((510, 100), text, font=font, fill=(255, 244, 222, 255), stroke_width=9, stroke_fill=(26, 14, 30, 255), anchor='mm')
    bb = d.getbbox(); return cv2.cvtColor(np.array(d.crop(bb)), cv2.COLOR_RGBA2BGRA)
cache = {w: render_caption(w) for _, _, w in cards}

def overlay(im, t):
    for a, z, w in cards:
        if a <= t < z:
            k = min(1.0, (t - a) / 0.09)
            sc = 0.86 + 0.14 * k
            fg = cv2.resize(cache[w], None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
            h, l = fg.shape[:2]; x = (W - l) // 2; y = CAP_Y - h // 2
            roi = im[y:y + h, x:x + l]; alpha = fg[:, :, 3:] / 255.0
            roi[:] = (roi * (1 - alpha) + fg[:, :, :3] * alpha).astype(np.uint8)
            break

# ------------------------------------------------------------------ optical grade (finish only; the render itself is untouched)
yy, xx = np.ogrid[-1:1:H * 1j, -1:1:W * 1j]
r2 = xx * xx + yy * yy
shade = (1.0 - np.clip((r2 - 0.25) * 0.085, 0, 0.20)).astype('float32')
def grade(img):
    out = cv2.addWeighted(img, 0.70, cv2.GaussianBlur(img, (0, 0), 0.8), 0.30, 0)       # gentle bloom-free softness
    out = cv2.multiply(out, shade, dtype=cv2.CV_8U)                                        # soft vignette toward the wings
    gray = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY)
    out = cv2.addWeighted(out, 0.90, cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), 0.10, 0)     # ease chroma slightly
    return out

def stream(path, audio):
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-framerate', str(FPS), '-i', '-']
    if audio: cmd += ['-i', 'audio/mix.wav', '-c:a', 'aac', '-b:a', '224k', '-ar', '48000', '-shortest']
    return subprocess.Popen(cmd + ['-c:v', 'libx264', '-threads', '3', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path], stdin=subprocess.PIPE)

if __name__ == '__main__':
    frames = sorted(HERE.glob('frames/[0-9][0-9][0-9][0-9].png'))
    n = len(frames)
    assert n > 0, 'no rendered frames in frames/'
    print('frames', n)
    (HERE / 'deliverables').mkdir(exist_ok=True)
    master = stream('deliverables/The Mouse That Filled the Theater.mp4', True)
    silent = stream('deliverables/Silent.mp4', False)
    for f in range(n):
        img = cv2.imread(str(HERE / 'frames' / ('%04d.png' % f)))
        assert img is not None and img.shape[:2] == (H, W), f
        g = grade(img)
        silent.stdin.write(g.tobytes())
        c = g.copy(); overlay(c, f / FPS)
        master.stdin.write(c.tobytes())
        if f % 150 == 0: print('encoded', f, flush=True)
    for proc in (master, silent):
        proc.stdin.close(); assert proc.wait() == 0
    print('encoded master + silent')
    # storyboard sheet from the encoded master
    import tempfile
    idx = [60, 190, 280, 380, 490, 590, 665, 745, 830, 880, 1010, 1170, 1320, 1390]
    sheet = Image.new('RGB', (len(idx) * 240, 427), (8, 8, 16))
    for i, k in enumerate(idx):
        k = min(k, n - 1)
        p = f'/tmp/_sb_{k}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'deliverables/The Mouse That Filled the Theater.mp4', '-vf', f'select=eq(n\\,{k})', '-vframes', '1', '-q:v', '2', p], check=True)
        im = Image.open(p).resize((240, 427)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 66, 18), fill=(0, 0, 0)); d.text((3, 3), f'{k / FPS:.1f}s', fill=(255, 220, 120))
        sheet.paste(im, (i * 240, 0))
    sheet.save('deliverables/storyboard.jpg', quality=90)
    print('storyboard written')
