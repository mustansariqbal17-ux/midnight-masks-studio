"""Original procedural score, ambience and Foley for Midnight Masks (own work, no samples/network).
Builds 48 kHz stereo stems against the master 30 fps timeline, aligns hits to picture, and mixes.
"""
import json, math, os, re, wave, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly

P = Path(__file__).resolve().parents[1]
TL = json.loads((P / 'timeline.json').read_text())
FPS = 30; SR = 48000; N = int(round(TL['frames'] * SR / FPS))
SH = {r['shot']: r for r in TL['shots']}
rng = np.random.default_rng(1214)


def sec(frame): return frame / FPS
def n_of(t): return max(0, min(N, int(round(t * SR))))
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
def db(x): return 10 ** (x / 20)


def filt(x, low=None, high=None, order=2):
    if low and high:
        sos = butter(order, [low / (SR / 2), high / (SR / 2)], btype='bandpass', output='sos')
    elif low:
        sos = butter(order, low / (SR / 2), btype='highpass', output='sos')
    elif high:
        sos = butter(order, high / (SR / 2), btype='lowpass', output='sos')
    else: return x
    return sosfilt(sos, x)


def stereo():
    return np.zeros((N, 2), dtype=np.float32)


def put(buf, frame, sig, gain=1.0, pan=0.0):
    """Mix a mono or stereo signal into buf at a frame (pan -1..1 constant power)."""
    a = n_of(sec(frame)); b = min(N, a + len(sig))
    if b <= a: return
    s = sig[:b - a].astype(np.float32) * gain
    if s.ndim == 1:
        ang = (pan + 1) * math.pi / 4; buf[a:b, 0] += s * math.cos(ang); buf[a:b, 1] += s * math.sin(ang)
    else:
        buf[a:b] += s


def adsr(n, a=0.01, d=0.1, s=0.6, r=0.2, sr=SR):
    length = n / sr; aa = max(1, int(a * sr)); dd = max(1, int(d * sr)); rr = max(1, int(r * sr))
    env = np.full(n, s, np.float32); env[:min(n, aa)] = np.linspace(0, 1, min(n, aa));
    if aa + dd <= n: env[aa:aa + dd] = np.linspace(1, s, dd)
    env[-min(n, rr):] *= np.linspace(1, 0, min(n, rr))
    return env


# ---------------- instruments ----------------
def bass_note(freq, dur, bright=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    f = freq * (1 + .035 * np.exp(-t * 28))      # plucky pitch scoop
    osc = np.sin(2 * np.pi * f * t) + .38 * np.sin(4 * np.pi * f * t) + .18 * np.sin(6 * np.pi * f * t + .4)
    env = (1 - np.exp(-t * 240)) * np.exp(-t * (2.4 + 2.0 * (1 - bright)))
    body = np.tanh(osc * 1.2) * env
    return body.astype(np.float32) * .34


def rhodes(freqs, dur, soft=.85):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in freqs:
        for h, a, dec in [(1, .55, 1.35), (2, .24, 2.2), (3, .11, 3.1), (4.0, .055, 4.4), (6.01, .028, 6.5)]:
            s += a * np.sin(2 * np.pi * f * h * t + .02 * h) * np.exp(-t * dec)
    trem = 1 + .09 * np.sin(2 * np.pi * 5.8 * t + .2)
    env = (1 - np.exp(-t * 90)) * np.exp(-t * .32)
    return (s * env * trem * .085 * soft).astype(np.float32)


def string_pluck(freq, dur=.34):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum((1 / h) * np.sin(2 * np.pi * freq * h * t) * np.exp(-t * (6 + 2.2 * h)) for h in range(1, 7))
    return (s * .24).astype(np.float32)


def brass_stab(freqs, dur=.52, bright=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in freqs:
        for h in range(1, 9):
            s += np.sin(2 * np.pi * f * h * t + .15 * h) / h * np.exp(-t * (2.2 + .45 * h))
    env = (1 - np.exp(-t * 90)) * np.exp(-t * 3.2)
    s = np.tanh(s * 1.4) * env * .14 * bright
    return s.astype(np.float32)


def kick(amp=1.0):
    n = int(.22 * SR); t = np.arange(n) / SR
    f = 46 + 70 * np.exp(-t * 32); ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t * 20) + .1 * np.exp(-t * 180) * rng.standard_normal(n)
    return (s * .42 * amp).astype(np.float32)


def hat(open_=False):
    n = int((.13 if open_ else .045) * SR); t = np.arange(n) / SR
    s = filt(rng.standard_normal(n), low=6500, order=3) * np.exp(-t * (28 if not open_ else 15))
    return (s * .11).astype(np.float32)


def rimshot():
    n = int(.07 * SR); t = np.arange(n) / SR
    s = filt(rng.standard_normal(n), low=1500, high=3600) * np.exp(-t * 70) + .4 * np.sin(2 * np.pi * 920 * t) * np.exp(-t * 55)
    return (s * .16).astype(np.float32)


def bell_tone(freq, dur=.9, amp=.12):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for h, a, d in [(1, 1.0, 3.0), (2.76, .5, 4.6), (5.4, .26, 6.5), (8.93, .12, 9.5)]:
        s += a * np.sin(2 * np.pi * freq * h * t) * np.exp(-t * d)
    return (s * amp * (1 - np.exp(-t * 500))).astype(np.float32)


def chime(freq=1568.0, dur=1.3, amp=.14):
    return bell_tone(freq, dur, amp)


def pad_tone(freqs, dur, amp=.06):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in freqs:
        s += np.sin(2 * np.pi * f * t + .7 * np.sin(2 * np.pi * .21 * t)) + .22 * np.sin(2 * np.pi * 2 * f * t)
    env = np.minimum(1, t / 1.2) * np.minimum(1, (dur - t) / 1.2)
    return (s * env * amp / max(1, len(freqs)) ** .5).astype(np.float32)


# ---- music ----
def build_music():
    buf = stereo()
    beat = 60.0 / 96.0; bar = 4 * beat; e8 = beat / 2
    chords = {
        'Dm': (38, [50, 53, 57, 60]), 'Bb': (34, [46, 50, 53, 57]), 'Gm': (31, [43, 46, 50, 53]),
        'A7': (33, [45, 49, 52, 55]), 'F': (41, [48, 53, 57, 60]), 'C': (36, [43, 48, 52, 55]),
    }
    prog = ['Dm', 'Dm', 'Bb', 'A7', 'Dm', 'Gm', 'Dm', 'Bb', 'Gm', 'A7', 'Dm', 'Bb', 'A7', 'Gm', 'Gm', 'A7', 'Dm', 'A7', 'F', 'Bb', 'C', 'F']
    # opening hook stab + sub boom
    put(buf, 0, brass_stab([midi(m) for m in [38, 50, 57, 62]], .9, 1.15), 0.95, 0.0)
    put(buf, 0, bass_note(midi(26), 1.3, 0.9), 1.0, 0.0)
    for b, ch in enumerate(prog):
        t0 = b * bar
        if t0 >= N / SR: break
        root, notes = chords[ch]; day = b >= 18; flash = b in (13, 14, 15, 16)
        f_root = midi(root); f_fifth = midi(root + 7); f_oct = midi(root + 12)
        # bass pattern
        if day:
            offs = [0, e8, 2 * e8, 3 * e8, 4 * e8, 5 * e8, 6 * e8, 7 * e8]
            fs = [f_root, f_fifth, f_root, f_oct * .5, f_root, f_fifth, f_root, f_fifth]
            amps = [.95, .68, .8, .55, .9, .68, .8, .62]
        else:
            offs = [0, 1.5 * e8, 3 * e8, 4 * e8, 5.5 * e8, 7 * e8]
            fs = [f_root, f_root, f_fifth, f_root, f_oct * .5, f_fifth]
            amps = [1.0, .55, .86, .92, .52, .72]
        for off, ff, aa in zip(offs, fs, amps):
            put(buf, (t0 + off) * FPS, bass_note(ff, .42 if not day else .30, .35 if not day else .7), aa * (0.72 if flash else 1.0), 0.0)
        # kick & percussion
        if day:
            for kbe in (0, 1, 2, 3): put(buf, (t0 + kbe * beat) * FPS, kick(.72), 1, 0.0)
            for k in range(8): put(buf, (t0 + k * e8) * FPS, hat(k % 2 == 1), .55, .35 * (-1) ** k)
            for k in (1, 3, 5, 7): put(buf, (t0 + k * e8 + .03) * FPS, rimshot(), .35, .25 * (-1) ** k)
        else:
            put(buf, (t0 + 0) * FPS, kick(.78 if b not in (0, 13, 16) else 1.0), 1, 0.0)
            put(buf, (t0 + 2.0 * beat) * FPS, kick(.55), 1, 0.0)
            if b not in (0, 13, 16):
                put(buf, (t0 + 1.5 * beat) * FPS, kick(.36), 1, 0.0)
            for k in range(8):
                if (k + (1 if b % 2 else 0)) % 2 == 0 or flash: continue
                put(buf, (t0 + k * e8 + .018 * ((k % 3) - 1)) * FPS, hat(False), .62 if not flash else .4, .3 * (-1) ** k)
            for k in (1, 5): put(buf, (t0 + k * e8 + .025) * FPS, rimshot(), .75 if not flash else .5, .18)
        # electric piano chords
        for cb in ([0, 1.5, 2.5] if not day else [0, 1.5, 2.5, 3.5]):
            dur = 1.1 if not day else .65
            gain = .62 if not flash else .45
            put(buf, (t0 + cb * beat) * FPS, rhodes([midi(m) for m in notes], dur, .85), gain, .08 * (-1) ** int(cb * 2))
        # pizzicato strings answering in offbeats (night spy color)
        if not day and b not in (13, 16):
            for k, m in [(1, notes[2] + 12), (3.5, notes[1] + 12), (5, notes[3] + 12), (6.5, notes[2] + 12)]:
                put(buf, (t0 + k * e8) * FPS, string_pluck(midi(m), .3), .55 if not flash else .35, .32 if int(k) % 2 == 0 else -.32)
        # flashback: dark tremolo string pad + low brass swell
        if flash:
            put(buf, t0 * FPS, pad_tone([midi(m) for m in (notes[0] - 12, notes[1], notes[2])], bar + .3, .085), 1.0, 0.0)
            if b in (13, 16): put(buf, t0 * FPS, brass_stab([midi(m) for m in (notes[0], notes[1], notes[3])], 1.1, .85), .9, 0.0)
        # daylight theme: ukulele/guitar strums + glockenspiel melody
        if day:
            for cb in (0, 1.0, 2.0, 2.5, 3.0):
                for j, m in enumerate(notes):
                    put(buf, (t0 + cb * beat + j * .012) * FPS, string_pluck(midi(m + 12), .22), .48, -.28 + .18 * j)
            melody = {18: [69, 72, 77, 81, 79, 77, 76, 72], 19: [74, 77, 82, 84, 82, 79, 77, 74], 20: [72, 76, 79, 84, 82, 79, 76, 72], 21: [72, 77, 81, 84, 81, 79, 77, 72]}[b]
            for k, m in enumerate(melody):
                put(buf, (t0 + k * e8) * FPS, bell_tone(midi(m + 12), .55, .085), .85, .35 * (-1) ** k)
            # hand-clap style soft snaps on 1 and 3
            for k in (2, 6): put(buf, (t0 + k * e8) * FPS, hat(True), .35, .15)
    # bookend accents at key story turns
    for shot, mnotes, g in [('vault_door', [50, 57, 62, 65], .52), ('box7', [65, 69, 72, 77], .48), ('stamp', [45, 52, 57, 61], .62), ('sunrise', [53, 57, 60, 65, 69], .55)]:
        r = SH[shot]; put(buf, r['line_start'], brass_stab([midi(m) for m in mnotes], .75, .95), g, 0.0)
        put(buf, r['line_start'] + 3, chime(midi(mnotes[-1] + 12), 1.1, .08), 1.0, .2)
    # final bell answer
    end_frame = SH['bakery']['end'] - 22
    for k, m in enumerate([77, 81, 84, 89]): put(buf, end_frame + k * 5, chime(midi(m), 1.4, .10), 1.0, -.3 + .2 * k)
    return buf


# ---------------- foley / sfx ----------------
def noise_burst(dur, lo=None, hi=None, decay=12, attack=.01, amp=.2):
    n = int(dur * SR); t = np.arange(n) / SR
    s = filt(rng.standard_normal(n), low=lo, high=hi, order=2)
    env = np.minimum(1, t / max(1e-4, attack)) * np.exp(-t * decay)
    return (s * env * amp / (np.std(s) + 1e-6) * .3).astype(np.float32)


def sfx_thud(f0=105, f1=46, dur=.32, amp=.5, noise_amt=.35):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 24); ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t * 13) + noise_amt * filt(rng.standard_normal(n), high=420) * np.exp(-t * 28)
    return (s * amp * (1 - np.exp(-t * 350))).astype(np.float32)


def sfx_tap(amp=.22):
    n = int(.11 * SR); t = np.arange(n) / SR
    s = filt(rng.standard_normal(n), low=220, high=2400) * np.exp(-t * 85) + .5 * np.sin(2 * np.pi * 170 * t) * np.exp(-t * 55)
    return (s * amp * 1.6).astype(np.float32)


def sfx_step(heavy=False, amp=.14, pan=0.0):
    n = int(.16 * SR); t = np.arange(n) / SR
    s = filt(rng.standard_normal(n), low=90, high=1200 if not heavy else 700) * np.exp(-t * 55) + .5 * np.sin(2 * np.pi * (82 if heavy else 105) * t) * np.exp(-t * 40)
    return (s * amp * 1.6).astype(np.float32)


def sfx_clang(freq=280, dur=.7, amp=.2, metal=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for r, a, d in [(1, 1.0, 7), (1.61, .6, 10), (2.37, .5, 13), (3.14, .38, 18), (4.51, .22, 24), (6.1, .15, 31)]:
        s += a * np.sin(2 * np.pi * freq * r * t + rng.uniform(0, 6)) * np.exp(-t * d * metal)
    s += .8 * filt(rng.standard_normal(n), low=800, high=5000) * np.exp(-t * 60)
    return (s * amp * .42).astype(np.float32)


def sfx_creak(dur=1.6, amp=.12, low=85, high=210):
    n = int(dur * SR); t = np.arange(n) / SR
    # stick-slip style pulse train with wandering pitch
    f = low + (high - low) * (t / dur) ** .8 + 18 * np.sin(2 * np.pi * 1.7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    raw = np.sign(np.sin(ph)) * np.sin(ph) ** 2 + .35 * filt(rng.standard_normal(n), low=300, high=1600)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** .6 * (.75 + .25 * np.sin(2 * np.pi * 9 * t) ** 2)
    s = filt(raw, low=140, high=2400) * env
    return (s * amp * .26).astype(np.float32)


def sfx_whoosh(dur=.9, amp=.14, f_lo=220, f_hi=3200):
    n = int(dur * SR); t = np.arange(n) / SR
    a = filt(rng.standard_normal(n), low=f_lo, high=f_lo * 2.4)
    b = filt(rng.standard_normal(n), low=f_hi * .5, high=f_hi)
    mixc = (t / dur) ** 1.5
    s = a * (1 - mixc) + b * mixc
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6
    return (s * env * amp * .9).astype(np.float32)


def sfx_paper(dur=.5, amp=.08, crisp=.75):
    n = int(dur * SR); t = np.arange(n) / SR
    s = filt(rng.standard_normal(n), low=1800, high=7000)
    mod = .5 + .5 * np.sin(2 * np.pi * (11 + 9 * crisp) * t + 2 * np.sin(2 * np.pi * 2.1 * t)) * np.sin(2 * np.pi * 3.3 * t + 1)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** .7
    return (s * mod * env * amp).astype(np.float32)


def sfx_scratch(dur=1.4, amp=.07):
    n = int(dur * SR); t = np.arange(n) / SR
    s = filt(rng.standard_normal(n), low=2200, high=5200)
    mod = np.clip(np.sin(2 * np.pi * 27 * t + 4 * np.sin(2 * np.pi * 3 * t)), 0, 1) ** 3
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** .3 * (.4 + .6 * mod)
    return (s * env * amp).astype(np.float32)


def sfx_ding(freq=1760, amp=.18, dur=1.0):
    a = bell_tone(freq, dur, amp * .9)
    b = noise_burst(.03, lo=2500, hi=6000, decay=90, amp=.3) * .12
    a[:len(b)] += b
    return a


def sfx_stamp(amp=.6):
    dur = 1.25; n = int(dur * SR); t = np.arange(n) / SR
    thud = sfx_thud(130, 44, .5, 1.0, .6)
    clang = np.zeros(n)
    for r, a, d in [(1, 1.0, 5.5), (1.52, .55, 8), (2.18, .35, 11), (3.06, .22, 15), (4.05, .12, 22)]:
        clang += a * np.sin(2 * np.pi * 196 * r * t + .12 * r) * np.exp(-t * d)
    s = np.zeros(n); s[:len(thud)] += thud[:min(len(thud), n)] * 1.1
    s += clang * .30 + filt(rng.standard_normal(n), low=1200, high=5500) * np.exp(-t * 80) * .22
    s += filt(rng.standard_normal(n), low=180, high=1800) * np.exp(-t * 5.5) * .08   # room tail
    return (s * amp * .7).astype(np.float32)


def sfx_servo(dur=.8, amp=.06):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 420 + 180 * t / dur + 15 * np.sin(2 * np.pi * 25 * t)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * .35 + filt(rng.standard_normal(n), low=900, high=2200) * .5
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** .5
    return (s * env * amp).astype(np.float32)


def sfx_bird(dur=.55, base=2600, amp=.09):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    # two or three little upward/downward whistles
    for k in range(3):
        t0 = k * dur / 3.2 + .02; ln = dur / 4.5
        i0 = int(t0 * SR); m = min(n - i0, int(ln * SR))
        if m <= 0: continue
        tt = np.arange(m) / SR
        f = base * (1 + .15 * k) * (1 + .22 * np.sin(np.pi * tt / ln) * (1 if k % 2 == 0 else -1)) + 180 * tt / ln
        s[i0:i0 + m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / ln) ** 1.3
    return (s * amp).astype(np.float32)


def sfx_jingle(amp=.12, seed=0):
    r = np.random.default_rng(seed); n = int(.7 * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for k in range(5):
        st = int(r.uniform(0, .16) * SR); ln = n - st
        tt = np.arange(ln) / SR; f = r.uniform(1700, 3200)
        s[st:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * r.uniform(8, 15)) * r.uniform(.3, .7)
    return (s * amp).astype(np.float32)


def sfx_neon(dur=.45, amp=.08):
    n = int(dur * SR); t = np.arange(n) / SR
    buzz = np.sign(np.sin(2 * np.pi * 118 * t)) * .25 + filt(rng.standard_normal(n), low=1800, high=4600) * .7
    gate = (np.sin(2 * np.pi * 13 * t) > -.2).astype(np.float32)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** .4
    return (buzz * gate * env * amp).astype(np.float32)


def sfx_register(amp=.18):
    a = sfx_ding(1568, amp, .7); b = sfx_ding(2093, amp * .65, .55)
    out = np.zeros(max(len(a), len(b)) + int(.09 * SR), dtype=np.float32); out[:len(a)] += a
    off = int(.085 * SR); out[off:off + len(b)] += b
    return out


def build_sfx_and_ambience():
    sx = stereo(); amb = stereo()
    def S(shot, local, sig, gain=1.0, pan=0.0):
        put(sx, SH[shot]['start'] + local, sig, gain, pan)
    # ---- SFX SHOT 1: hook accent, rain boots on fire escape
    S('skyline', 2, sfx_thud(95, 34, .7, .55, .55), 1.0, 0.0)
    for k, (fr, p) in enumerate([(18, .35), (40, -.2), (62, .3), (84, -.1), (106, .25), (128, -.2)]):
        S('skyline', fr, sfx_clang(210 + 30 * (k % 3), .42, .11, 1.3), .8, p); S('skyline', fr + 1, sfx_step(False, .07), .7, p)
    # ---- SHOT 2: brisk footsteps on marble; CCTV servo
    for k, fr in enumerate([14, 25, 36, 47, 58, 69, 80, 91, 102, 111]):
        S('approach', fr, sfx_step(False, .085 if k % 2 == 0 else .07), .85, [-.15, .12, -.28, .22][k % 4])
    S('approach', 44, sfx_servo(.85, .045), 1.0, -.45); S('approach', 50, sfx_servo(.8, .04), 1.0, .48)
    # ---- SHOT 3: vault hinge, lock clunk, crew steps
    S('vault_door', 12, sfx_creak(2.0, .16, 70, 165), 1.0, -.25); S('vault_door', 40, sfx_creak(.8, .09, 135, 225), 1.0, -.35)
    S('vault_door', 63, sfx_clang(105, .9, .32, .8), 1.0, -.2); S('vault_door', 64, sfx_thud(80, 36, .6, .42, .2), .9, 0.0)
    S('vault_door', 64, chime(midi(77), 1.2, .07), .75, .25)
    for k, fr in enumerate([28, 44, 58, 74, 88, 102, 114]): S('vault_door', fr, sfx_step(True, .075), .8, [.45, .3, .15, .05, .0, -.05, .1][k])
    # ---- SHOT 4: vault floor steps, warm shimmer at the deposit wall
    for k, fr in enumerate([4, 18, 32, 46, 60, 74, 88, 102]): S('vault_cash', fr, sfx_step(False, .07), .8, [-.35, -.15, .05, .2, .3, .38, .42, .3][k])
    S('vault_cash', 86, chime(midi(84), 1.0, .055), 1.0, .35)
    # ---- SHOT 5: bill flutter, glove tap, head-shake beat, footsteps away
    for k, fr in enumerate([28, 38, 54, 108, 124]): S('cash_skip', fr, sfx_paper(.35, .075, .8), .9, -.55 if fr < 80 else .2)
    S('cash_skip', 62, sfx_tap(.24), 1.0, -.25); S('cash_skip', 64, sfx_step(False, .07), 1.0, -.2)
    for k, fr in enumerate([26, 44, 100, 110, 122, 134, 146]): S('cash_skip', fr, sfx_step(False, .072), .8, [-.6, -.55, -.05, .15, .28, .38, .42][k])
    S('cash_skip', 96, chime(midi(81), .8, .05), 1.0, .3)
    # ---- SHOT 6: box latch, hinge, golden reveal, sliding paper
    S('box7', 30, sfx_tap(.20), 1.0, .1); S('box7', 34, sfx_paper(.55, .06), .9, .0); S('box7', 48, sfx_clang(540, .28, .10, 2.0), .8, .1)
    S('box7', 64, chime(midi(86), 1.3, .10), 1.0, .05); S('box7', 110, sfx_paper(.6, .075, .65), 1.0, .05)
    S('box7', 138, chime(midi(81), 1.4, .085), 1.0, -.05); S('box7', 148, sfx_paper(.35, .05), .8, .05)
    # ---- SHOT 7: wait sting, paper sway
    S('deed', 14, chime(midi(74), 1.6, .08), .85, 0.0); S('deed', 76, sfx_paper(.45, .055, .7), .8, .0)
    S('deed', 108, chime(midi(81), 1.1, .05), .8, .1)
    # ---- SHOT 8: pen scratch, page tap, hidden box thud, dark swell
    S('flashback', 8, sfx_scratch(1.55, .095), 1.0, -.25); S('flashback', 59, sfx_tap(.22), .9, -.15)
    S('flashback', 66, sfx_paper(.42, .06), .9, .15); S('flashback', 100, sfx_thud(84, 31, .8, .28, .4), .8, 0.0)
    S('flashback', 132, sfx_clang(480, .25, .085, 2.2), .8, .35); S('flashback', 136, chime(midi(79), 1.2, .065), .9, .38)
    for k in range(5): S('flashback', 8 + k * 29, sfx_step(False, .045), .7, [-.5, .45, -.35, .5, -.4][k])
    # ---- SHOT 9: paper breath, frosty seal glint
    S('forged_mark', 36, sfx_paper(.55, .07, .6), .9, 0.0); S('forged_mark', 62, chime(midi(90), 1.4, .075), 1.0, .1)
    S('forged_mark', 88, chime(midi(81), 1.6, .065), .9, .0); S('forged_mark', 94, sfx_thud(78, 35, .4, .16, .2), .7, 0.0)
    # ---- SHOT 10: descent whoosh, heavy brass stamp, glow chime, exit steps
    S('stamp', 28, sfx_whoosh(.52, .075, 260, 2600), .85, .18)
    S('stamp', 46, sfx_stamp(.66), 1.0, 0.0); S('stamp', 46, sfx_paper(.45, .09, .5), .8, 0.0)
    S('stamp', 49, chime(midi(88), 1.8, .12), 1.0, 0.0); S('stamp', 56, sfx_paper(.30, .05), .8, .05); S('stamp', 64, sfx_clang(190, .4, .10, 1.0), .8, .2)
    for k, fr in enumerate([84, 96, 108, 117]): S('stamp', fr, sfx_step(True, .055), .8, [.35, .42, .5, .55][k])
    S('stamp', 100, sfx_paper(.42, .065, .8), .9, -.25)
    # ---- SHOT 11: pull-back whoosh, birds, record bells, paper flutter
    S('sunrise', 22, sfx_whoosh(1.9, .11, 280, 3200), .85, 0.0)
    for k, (fr, pan, base) in enumerate([(34, -.45, 2500), (52, .35, 2900), (68, -.3, 3250), (88, .5, 2700), (104, -.5, 3100), (122, .2, 2550), (134, -.2, 2850)]):
        S('sunrise', fr, sfx_bird(.52, base, .075), .85, pan)
    S('sunrise', 56, chime(midi(86), 1.6, .10), 1.0, .08); S('sunrise', 84, chime(midi(81), 1.3, .07), .9, -.15); S('sunrise', 122, chime(midi(89), 1.9, .11), 1.0, .12)
    S('sunrise', 46, sfx_paper(.4, .06), .8, .0); S('sunrise', 104, sfx_paper(.42, .05), .8, .0)
    # ---- SHOT 12: door chimes, brisk steps, neon-on zap, register ding, café shine
    S('bakery', 4, sfx_jingle(.13, 1), 1.0, -.2); S('bakery', 30, sfx_jingle(.09, 2), .9, -.1)
    for k, (fr, pan) in enumerate([(12, -.1), (24, .1), (46, -.15), (60, .15), (76, -.05), (88, .2), (100, .0)]):
        S('bakery', fr, sfx_step(False, .065 if k % 2 else .075), .85, pan)
    S('bakery', 70, sfx_neon(.55, .085), .9, -.45); S('bakery', 76, sfx_neon(.22, .065), .8, -.45)
    S('bakery', 84, sfx_register(.17), 1.0, -.2); S('bakery', 92, chime(midi(84), 1.2, .07), .85, .25); S('bakery', 118, sfx_jingle(.08, 3), .9, -.2)
    # ---- AMBIENCE per location ----
    def add_amb(a, b, sig, gain=1.0, pan=0.0, fade=.25):
        a0 = max(0, a); b0 = min(N, b); ln = b0 - a0
        if ln <= 0: return
        s = sig[:ln].copy(); f = min(int(fade * SR), ln // 2)
        if f > 0: s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
        ang = (pan + 1) * math.pi / 4; amb[a0:b0, 0] += s * gain * math.cos(ang); amb[a0:b0, 1] += s * gain * math.sin(ang)
    def noise_loop(dur, lo=None, hi=None, mod=None):
        n = int(dur * SR); t = np.arange(n) / SR
        x = filt(rng.standard_normal(n), low=lo, high=hi, order=2)
        x /= (np.std(x) + 1e-6)
        if mod: x *= mod(t)
        return x.astype(np.float32)
    # rain + night city (shot 1)
    t0 = 0; dur = sec(SH['skyline']['end']) + .4; n = int(dur * SR); t = np.arange(n) / SR
    rainL = noise_loop(dur, 1400, 6500, lambda tt: .32 + .10 * np.sin(2 * np.pi * .33 * tt) + .05 * np.sin(2 * np.pi * 1.1 * tt))
    rainR = noise_loop(dur, 1600, 7500, lambda tt: .30 + .10 * np.sin(2 * np.pi * .29 * tt + 1.2))
    add_amb(0, int(dur * SR), rainL, .24, -.65); add_amb(0, int(dur * SR), rainR, .24, .65)
    add_amb(0, int(dur * SR), noise_loop(dur, 45, 160, lambda tt: .28 + .08 * np.sin(2 * np.pi * .11 * tt)), .37, 0.0, .5)
    add_amb(0, int(dur * SR), noise_loop(dur, 450, 900, lambda tt: .16 + .05 * np.sin(2 * np.pi * .2 * tt + 1)), .25, .15)
    # lobby hush + HVAC
    r = SH['approach']; a = n_of(sec(r['start'])); b = n_of(sec(r['end'])); dur = (b - a) / SR
    hum = noise_loop(dur, 35, 170, lambda tt: .8 + .12 * np.sin(2 * np.pi * .17 * tt)); add_amb(a, b, hum, .34, 0.0)
    air = noise_loop(dur, 250, 1300, lambda tt: .25 + .08 * np.sin(2 * np.pi * .09 * tt + .8)); add_amb(a, b, air, .20, -.3); add_amb(a, b, noise_loop(dur, 300, 1400), .16, .3)
    # vault HVAC + distant electrical hum through shots 3-10
    a = n_of(sec(SH['vault_door']['start'])); b = n_of(sec(SH['stamp']['end'])); dur = (b - a) / SR
    add_amb(a, b, noise_loop(dur, 30, 120, lambda tt: .85 + .1 * np.sin(2 * np.pi * .12 * tt)), .36, 0.0)
    add_amb(a, b, noise_loop(dur, 300, 900, lambda tt: .3 + .1 * np.sin(2 * np.pi * .07 * tt)), .15, .35)
    # flashback: clock ticks + warm room
    r = SH['flashback']; a = n_of(sec(r['start'])); b = n_of(sec(r['end'])); dur = (b - a) / SR
    add_amb(a, b, noise_loop(dur, 60, 400, lambda tt: .85 + .1 * np.sin(2 * np.pi * .2 * tt)), .18, 0.0, .4)
    for k in range(int(dur / .5)):
        s = sfx_tap(.025) if k % 2 == 0 else noise_burst(.04, 800, 2400, 120, .003, .06)
        put(amb, r['start'] + k * 15, s, .65, -.35 if k % 2 == 0 else -.25)
    # sunrise breeze
    r = SH['sunrise']; a = n_of(sec(r['start'])); b = n_of(sec(r['end'])); dur = (b - a) / SR
    add_amb(a, b, noise_loop(dur, 220, 1400, lambda tt: .22 + .10 * np.sin(2 * np.pi * .16 * tt)), .20, -.4, .5); add_amb(a, b, noise_loop(dur, 300, 1700, lambda tt: .2 + .08 * np.sin(2 * np.pi * .14 * tt)), .18, .4, .5)
    add_amb(a, b, noise_loop(dur, 45, 180, lambda tt: .38 + .08 * np.sin(2 * np.pi * .2 * tt)), .25, 0.0, .4)
    # bakery room tone: soft café air + kettle hiss
    r = SH['bakery']; a = n_of(sec(r['start'])); b = N; dur = (b - a) / SR
    add_amb(a, b, noise_loop(dur, 100, 900, lambda tt: .3 + .09 * np.sin(2 * np.pi * .23 * tt)), .22, -.3, .4); add_amb(a, b, noise_loop(dur, 200, 1600, lambda tt: .25 + .08 * np.sin(2 * np.pi * .19 * tt)), .20, .35, .4)
    add_amb(a, b, noise_loop(dur, 2500, 6500, lambda tt: .07 + .035 * np.sin(2 * np.pi * .31 * tt)), .14, .45, .5)
    return sx, amb, r


def wav_write(path, x):
    x = np.clip(x, -0.98, 0.98); d = (x * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1 if d.ndim == 1 else d.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())


def read_wav(path):
    with wave.open(str(path), 'rb') as w:
        assert w.getframerate() == SR and w.getsampwidth() == 2 and w.getnchannels() == 1
        x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32767.0
    return x


def main():
    (P / 'audio/stems').mkdir(parents=True, exist_ok=True)
    voice = read_wav(P / 'audio/narration.wav')
    if len(voice) < N: voice = np.pad(voice, (0, N - len(voice)))
    voice = voice[:N]
    # gentle speech polish: remove rumble, add tiny presence lift, compress peaks mildly
    v = filt(voice, low=75, order=2)
    v = v + .18 * filt(v, low=1800, high=5200, order=1)
    peak = max(1e-6, np.max(np.abs(v))); v = v / peak * .86
    v_active = v[np.abs(v) > .02]; v_rms = float(np.sqrt(np.mean(v_active ** 2)))
    print('voice_rms_active', round(v_rms, 4), flush=True)
    music = build_music(); sx, amb, _ = build_sfx_and_ambience()
    # stem loudness staging relative to speech
    m_rms = float(np.sqrt(np.mean(music ** 2))); m_target = v_rms * db(-17.5); music *= m_target / max(1e-7, m_rms)
    a_rms = float(np.sqrt(np.mean(amb ** 2))); a_target = v_rms * db(-20.0); amb *= a_target / max(1e-7, a_rms)
    s_peak0 = float(np.max(np.abs(sx))); s_peak_target = v_rms * 3.2; sx *= s_peak_target / max(1e-7, s_peak0)
    # duck music slightly while narration is active
    env = np.abs(v); win = int(.08 * SR); env = np.convolve(env, np.ones(win) / win, mode='same'); env = np.clip(env / (v_rms * 2.5), 0, 1)
    duck = 1 - .18 * env
    music_d = music * duck[:, None]
    V = np.stack([v, v], axis=1).astype(np.float32)
    mix = V + music_d + amb * .9 + sx
    peakm = float(np.max(np.abs(mix))); print('premaster_peak', round(peakm, 3), flush=True)
    if peakm > .95:
        # soft-knee clip with scale safety
        mix = np.tanh(mix * 1.05 / max(1.0, peakm * .96)) * .93
    wav_write(P / 'audio/stems/voice.wav', np.clip(V, -0.97, 0.97)); wav_write(P / 'audio/stems/music.wav', np.clip(music_d, -0.97, 0.97))
    wav_write(P / 'audio/stems/sfx.wav', np.clip(sx, -0.97, 0.97)); wav_write(P / 'audio/stems/ambience.wav', np.clip(amb * .9, -0.97, 0.97))
    wav_write(P / 'audio/mix.wav', mix)
    # captions cleanup and SRT for the silent cut / accessibility
    caps = []
    for c in TL['captions']:
        txt = re.sub(r'[,.;:]', '', c['text']).strip(); txt = re.sub(r'\s+', ' ', txt)
        caps.append({'start': c['start'], 'end': c['end'], 'text': txt, 'line': c['line']})
    (P / 'master/captions.json').write_text(json.dumps(caps, indent=2))
    def stamp(fr):
        ms = round(fr * 1000 / FPS); return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'
    (P / 'master/captions.srt').write_text('\n'.join(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}\n" for i, c in enumerate(caps, 1)))
    def rms_db(x): return float(round(20 * np.log10(float(np.sqrt(np.mean(x ** 2))) + 1e-9), 2))
    report = {'seconds': float(N / SR), 'voice_active_rms_dbfs': float(round(20 * np.log10(float(v_rms)), 2)), 'music_rms_dbfs': rms_db(music_d), 'sfx_rms_dbfs': rms_db(sx), 'sfx_peak_dbfs': float(round(20 * np.log10(float(np.max(np.abs(sx))) + 1e-9), 2)), 'ambience_rms_dbfs': rms_db(amb * .9), 'premaster_peak_dbfs': float(round(20 * np.log10(float(peakm)), 2)), 'bed_gap_music_db': float(round(20 * np.log10(float(v_rms)) - rms_db(music_d), 2)), 'caption_cards': len(caps)}
    (P / 'audio/mix_report.json').write_text(json.dumps(report, indent=2)); print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
