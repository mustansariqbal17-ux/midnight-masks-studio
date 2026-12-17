"""Finish Midnight Masks: per-shot grade, bloom, vignette, grain, caption typography,
loudness-mastered audio and final H.264/AAC export from decoded Blender PNG frames.
"""
import argparse, json, math, os, re, subprocess, sys, time, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

P = Path(__file__).resolve().parents[1]
TL = json.loads((P / 'timeline.json').read_text())
CAPS = json.loads((P / 'master/captions.json').read_text())
FONT_PATH = P.parents[1] / 'studio/resources/Baloo2-ExtraBold.ttf'
if not FONT_PATH.exists(): FONT_PATH = Path('/System/Library/Fonts/Supplemental/Arial Bold.ttf')
FPS = 30; TOTAL = TL['frames']
SHOTS = TL['shots']; IDX = {r['shot']: r for r in SHOTS}
SFOLLOW = np.zeros(TOTAL, dtype=np.int32)
for r in SHOTS: SFOLLOW[r['start']:r['end']] = r['index']


def shot_at(f):
    i = int(SFOLLOW[min(TOTAL - 1, max(0, f))]); return SHOTS[i - 1]


# per-shot finishing look (original colour decisions, tuned from the decoded preview)
LOOK = {
    1: dict(exp=1.05, contrast=1.08, sat=1.08, tint=(1.02, 1.00, 0.98), bloom=.42, vig=.26, grain=.010),
    2: dict(exp=1.04, contrast=1.09, sat=1.08, tint=(1.02, 1.00, 0.98), bloom=.32, vig=.24, grain=.010),
    3: dict(exp=1.07, contrast=1.10, sat=1.07, tint=(1.01, 1.00, 0.99), bloom=.42, vig=.28, grain=.011),
    4: dict(exp=1.09, contrast=1.10, sat=1.08, tint=(1.02, 1.00, 0.98), bloom=.38, vig=.25, grain=.010),
    5: dict(exp=1.09, contrast=1.10, sat=1.08, tint=(1.02, 1.00, 0.98), bloom=.36, vig=.24, grain=.010),
    6: dict(exp=1.04, contrast=1.09, sat=1.07, tint=(1.02, 1.00, 0.98), bloom=.38, vig=.25, grain=.010),
    7: dict(exp=1.03, contrast=1.07, sat=1.05, tint=(1.02, 1.00, 0.97), bloom=.34, vig=.25, grain=.010),
    8: dict(exp=1.06, contrast=1.08, sat=.82, tint=(1.06, 1.00, 0.90), bloom=.34, vig=.36, grain=.015, sepia=.38),
    9: dict(exp=1.04, contrast=1.09, sat=1.04, tint=(1.02, 1.00, 0.97), bloom=.32, vig=.26, grain=.010),
    10: dict(exp=1.04, contrast=1.09, sat=1.05, tint=(1.02, 1.00, 0.97), bloom=.36, vig=.26, grain=.010),
    11: dict(exp=1.07, contrast=1.08, sat=1.10, tint=(1.03, 1.00, 0.96), bloom=.34, vig=.20, grain=.009),
    12: dict(exp=1.02, contrast=1.08, sat=1.10, tint=(1.02, 1.00, 0.98), bloom=.30, vig=.20, grain=.009),
}
# where each caption block sits (fraction of height) - documents & deed close-ups moved clear of key text
CAP_Y = {7: .905, 9: .905, 10: .900, 11: .920}


def master_audio(src, dst):
    src, dst = str(src), str(dst)
    cmd = ['ffmpeg', '-hide_banner', '-i', src, '-af', 'loudnorm=I=-14:TP=-2.5:LRA=8:print_format=json', '-f', 'null', '-']
    log = subprocess.run(cmd, capture_output=True, text=True, check=True).stderr
    js = json.loads(log[log.rindex('{'):log.rindex('}') + 1])
    flt = ('loudnorm=I=-14:TP=-2.5:LRA=8:linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:'
           'measured_thresh={input_thresh}:offset={target_offset}:print_format=summary').format(**js)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-af', flt, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', dst], check=True)
    return js


class Finisher:
    def __init__(self, renders, width, height):
        self.renders, self.W, self.H = Path(renders), width, height
        self.f = width / 1080.0
        self.y, self.x = np.mgrid[0:height, 0:width].astype(np.float32)
        r2 = ((self.x - width / 2) / (width / 2)) ** 2 + ((self.y - height / 2) / (height / 2)) ** 2
        self.vig = np.clip(r2 / 2.0, 0, 1)
        self.cap_cache = {}
        self.extra_cache = {}
        self.fade_out = 10
        self._tag = None

    def raw_frame(self, f):
        r = shot_at(f); local = f - r['start']; idx = r['index']
        p = self.renders / f'shot_{idx:02d}' / f'f_{local:04d}.png'
        if not p.exists(): raise FileNotFoundError(p)
        im = Image.open(p).convert('RGB')
        if im.size != (self.W, self.H): im = im.resize((self.W, self.H), Image.Resampling.LANCZOS)
        return im, r, local

    def grade(self, im, idx, local, r):
        lk = LOOK.get(idx, LOOK[2]); a = np.asarray(im, dtype=np.float32) / 255.0
        a *= lk['exp']
        lum = a @ np.array([.2126, .7152, .0722], dtype=np.float32)
        # gentle filmic S-curve + contrast around mid-grey
        a = (a - .5) * lk['contrast'] + .5
        a += .045 * (a * (1 - np.clip(a, 0, 1)) * (2 * np.clip(a, 0, 1) - 1))
        lum = a @ np.array([.2126, .7152, .0722], dtype=np.float32)
        a = lum[..., None] + (a - lum[..., None]) * lk['sat']
        a *= np.array(lk['tint'], dtype=np.float32)
        if lk.get('sepia', 0) > 0:
            lum = a @ np.array([.2126, .7152, .0722], dtype=np.float32)
            sep = lum[..., None] * np.array([1.16, .92, .66], dtype=np.float32) + np.array([.045, .022, .0], dtype=np.float32)
            a = a * (1 - lk['sepia']) + sep * lk['sepia']
        np.clip(a, 0, 1, out=a)
        # highlight bloom (quarter-resolution Gaussian, screen blend)
        hl = a @ np.array([.2126, .7152, .0722], dtype=np.float32)
        mask = np.clip((hl - .70) / .30, 0, 1) ** 1.5
        bright = np.clip(a * mask[..., None], 0, 1)
        b = Image.fromarray((bright * 255).astype(np.uint8))
        b = b.resize((max(1, self.W // 8), max(1, self.H // 8)), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(radius=max(1.2, 5.5 * self.f)))
        b = b.resize((self.W, self.H), Image.Resampling.BILINEAR)
        bl = np.asarray(b, dtype=np.float32) / 255.0
        a = 1 - (1 - a) * (1 - np.clip(bl * lk['bloom'] * 1.15, 0, 1))
        # vignette
        v = 1 - lk['vig'] * self.vig[..., None] ** 1.1
        a *= v
        # fine film grain, deterministic per frame, slightly coarser than pixel noise
        rng = np.random.default_rng(7000 + int(local) + idx * 1000)
        g = rng.standard_normal((max(1, self.H // 2), max(1, self.W // 2))).astype(np.float32)
        g = np.asarray(Image.fromarray(g, mode='F').resize((self.W, self.H), Image.Resampling.BILINEAR), dtype=np.float32)
        a += (g * lk['grain'])[..., None]
        # end fade
        if r['index'] == 12:
            n = r['frames'] - local
            if n <= self.fade_out: a *= max(0.0, n / self.fade_out) ** 1.15
        np.clip(a, 0, 1, out=a)
        return Image.fromarray((a * 255 + 0.5).astype(np.uint8))

    def caption(self, f):
        cap = None
        for c in CAPS:
            if c['start'] <= f < c['end']: cap = c; break
        if not cap: return None
        r = SHOTS[cap['line'] - 1]; yfrac = CAP_Y.get(r['index'], .70); y = int(self.H * yfrac)
        key = ('cap', cap['text'], r['index'])
        if key not in self.cap_cache:
            sz = int(98 * self.f)
            maxw = int(self.W * .84)
            font = ImageFont.truetype(str(FONT_PATH), sz)
            while font.getlength(cap['text']) > maxw and sz > 26 * self.f:
                sz -= max(1, int(2 * self.f)); font = ImageFont.truetype(str(FONT_PATH), sz)
            pad = int(sz * .35); lh = sz + pad * 2
            layer = Image.new('RGBA', (self.W, lh), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
            sw = max(3, int(round(10 * self.f)))
            d.text((self.W // 2 + 2 * self.f, lh // 2 + 3 * self.f), cap['text'], font=font, anchor='mm', fill=(0, 0, 0, 150), stroke_width=sw, stroke_fill=(0, 0, 0, 150))
            d.text((self.W // 2, lh // 2), cap['text'], font=font, anchor='mm', fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=(9, 13, 22, 245))
            variants = [layer]
            for sc in (0.86, 1.03):
                small = layer.resize((max(1, int(self.W * sc)), max(1, int(lh * sc))), Image.Resampling.LANCZOS)
                variants.append(small)
            self.cap_cache[key] = (variants, lh)
        variants, lh = self.cap_cache[key]; age = f - cap['start']
        if age == 0: layer = variants[1]; ox, oy = (self.W - layer.width) // 2, (lh - layer.height) // 2
        elif age == 1: layer = variants[0]; ox, oy = (self.W - layer.width) // 2, (lh - layer.height) // 2
        else: layer = variants[0]; ox, oy = 0, 0
        return layer, (ox, y - lh // 2 + oy)

    def flashback_tag(self, f, r, local):
        if r['index'] != 8 or not (8 <= local <= r['frames'] - 5): return None
        if self._tag is None:
            sz = int(34 * self.f); font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', sz)
            txt = 'B E F O R E   T H E   H E I S T'; pad = int(20 * self.f); lh = sz + pad * 2
            layer = Image.new('RGBA', (self.W, lh), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
            d.text((self.W // 2, lh // 2), txt, font=font, anchor='mm', fill=(255, 231, 190, 235), stroke_width=max(2, int(4 * self.f)), stroke_fill=(30, 16, 8, 220))
            for sx in (-1, 1):
                x1 = self.W // 2 + sx * int(self.W * .30); x2 = self.W // 2 + sx * int(self.W * .44)
                d.line([(x1, lh // 2), (x2, lh // 2)], fill=(255, 224, 174, 190), width=max(1, int(2 * self.f)))
            self._tag = (layer, lh)
        layer, lh = self._tag; ramp = min(1.0, (local - 8) / 8, (r['frames'] - 5 - local) / 8)
        if ramp < 1.0:
            al = layer.getchannel('A').point(lambda p: int(p * max(0, ramp))); layer = layer.copy(); layer.putalpha(al)
        return layer, (0, int(self.H * .085) - lh // 2)

    def frame(self, f):
        im, r, local = self.raw_frame(f)
        g = self.grade(im, r['index'], local, r).convert('RGBA')
        for item in (self.flashback_tag(f, r, local), self.caption(f)):
            if item is None: continue
            layer, dest = item
            if layer is not None: g.alpha_composite(layer, dest=dest)
        return g.convert('RGB')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--renders', default=str(P / 'renders'))
    ap.add_argument('--out', default=str(P / 'master/midnight_masks_bank_heist_v1.mp4'))
    ap.add_argument('--width', type=int, default=1080); ap.add_argument('--height', type=int, default=1920)
    ap.add_argument('--audio', default=str(P / 'audio/mix.wav'))
    ap.add_argument('--master-audio', default=str(P / 'audio/mix_master.wav'))
    ap.add_argument('--skip-master-audio', action='store_true', help='reuse an existing mastered WAV instead of refreshing it from mix.wav')
    ap.add_argument('--silent-out', default='')
    ap.add_argument('--crf', type=int, default=17); ap.add_argument('--preset', default='medium')
    args = ap.parse_args(); out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    if not args.skip_master_audio:
        master_audio(args.audio, args.master_audio)
    elif not os.path.exists(args.master_audio):
        raise SystemExit(f'missing mastered audio: {args.master_audio}')
    F = Finisher(args.renders, args.width, args.height)
    logp = P / 'logs' / f'encode_{out.stem}.log'; logp.parent.mkdir(exist_ok=True)
    cmd = ['ffmpeg', '-y', '-hide_banner', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{args.width}x{args.height}', '-r', str(FPS), '-i', '-',
           '-i', args.master_audio, '-c:v', 'libx264', '-preset', args.preset, '-crf', str(args.crf), '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level', '4.2',
           '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-t', f'{TOTAL/FPS:.6f}', '-movflags', '+faststart', str(out)]
    with open(logp, 'w') as logf:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=logf, stderr=logf)
        for f in range(TOTAL):
            img = F.frame(f)
            proc.stdin.write(img.tobytes())
            if f % 60 == 0 or f == TOTAL - 1:
                print(f'POST {out.name} frame {f+1}/{TOTAL} elapsed={time.time()-t0:.0f}s', flush=True)
        proc.stdin.close(); rc = proc.wait()
    if rc: raise SystemExit(f'ffmpeg failed rc={rc}; see {logp}')
    if args.silent_out:
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(out), '-an', '-c:v', 'copy', '-movflags', '+faststart', args.silent_out], check=True)
    print('POST_DONE', out, round(time.time() - t0, 1), 'seconds', flush=True)


if __name__ == '__main__':
    main()
