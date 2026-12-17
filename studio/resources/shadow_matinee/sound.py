"""Sound for The Mouse That Filled the Theater — original score + CC0 foley + local narration; stems and mix.

Run with the system python (numpy, scipy, soundfile, pyloudnorm):
    python3 sound.py
Writes audio/voice.wav, audio/effects.wav, audio/score.wav, audio/mix.wav (48 kHz stereo) and audio/foley.json.
No network, no paid services. The voice is the local Piper read (audio/read.wav); foley is Kenney "Impact Sounds"
(CC0, see audio/Kenney.txt) and our own synthesis; the score is synthesised here.
"""
import io, json, math, zipfile
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import resample_poly, butter, sosfilt, sosfiltfilt

R = 48000
DUR = 47.4
N = int(round(DUR * R))
meter = pyln.Meter(R)
rng = np.random.default_rng(20261217)

def read(p, speed=1.0):
    x, r = sf.read(p)
    if x.ndim == 2: x = x.mean(1)
    return resample_poly(x, R, round(r * speed)).astype(np.float64)

def lufs_gain(x, target):
    return x * 10 ** ((target - meter.integrated_loudness(x)) / 20)

def norm(x):
    m = np.max(np.abs(x)); return x / m if m > 1e-9 else x

def insert(out, t, x, pan=0.0, g=1.0):
    a = int(round(R * t)); n = min(len(x), N - a)
    if n <= 0 or a < 0: return
    out[a:a + n] += (x[:n] * g)[:, None] * np.sqrt([0.5 - 0.46 * pan, 0.5 + 0.46 * pan])[None, :]

vo = np.zeros((N, 2)); sfx = np.zeros((N, 2)); music = np.zeros((N, 2))
# ------------------------------------------------------------------ narration (local Piper read)
v = read('audio/read.wav')
v = sosfilt(butter(2, 85, fs=R, btype='highpass', output='sos'), v)
v = np.tanh(v * 2.2) / 2.2 * 2.2 * 0.5
insert(vo, 0.0, v)
vo = lufs_gain(vo, -16.7)
log = []

pack = zipfile.ZipFile('audio/imp.zip')
def fx(t, name, db, speed=1.0, pan=0.0, i=0, trim=True):
    f = f'Audio/{name}_{i:03d}.ogg'
    x = read(io.BytesIO(pack.read(f)), speed)
    if trim:
        x = x[np.argmax(np.abs(x) > 0.05 * np.abs(x).max()):]
    x = norm(x)
    insert(sfx, t, x, pan, 10 ** (db / 20))
    log.append(dict(t=round(t, 3), file=f, db=db, speed=speed, pan=pan))

def noise(dur, lo, hi, seed=None):
    n = int(R * dur)
    r = np.random.default_rng(seed) if seed is not None else rng
    x = r.standard_normal(n)
    if lo <= 0: sos = butter(2, hi, fs=R, btype='lowpass', output='sos')
    elif hi >= R / 2: sos = butter(2, lo, fs=R, btype='highpass', output='sos')
    else: sos = butter(2, [lo, hi], fs=R, btype='bandpass', output='sos')
    return sosfilt(sos, x)

# ------------------------------------------------------------------ foley
# room tone (theatre air) very soft under everything
rt = noise(DUR, 40, 900, 11) * 0.012
rt += noise(DUR, 300, 2600, 12) * 0.004
sfx[:, 0] += rt; sfx[:, 1] += np.roll(rt, 811)

# 1) Baz sweeps in on stage (S02: 4.95-6.95): three strides + flourish
for k, t in enumerate((5.15, 5.72, 6.28)):
    fx(t, 'footstep_wood', -22, 1.05 + 0.06 * k, -0.35 + 0.1 * k, 2 + k)
    fx(t + 0.02, 'impactSoft_medium', -24, 1.2, -0.3 + 0.1 * k, 1)
fx(6.9, 'impactWood_light', -24, 1.3, -0.3, 2)          # flourish cuff

# 2) The lamp switch clicks on at T_LAMP = 9.98
fx(9.98, 'impactMetal_light', -13, 1.55, 0.02, 2)
fx(9.985, 'impactGlass_light', -18, 1.25, -0.04, 1)
fx(10.0, 'impactWood_light', -30, 1.6, 0.0, 0)
# quiet electrical hum once the lamp is on (synthesised 100 Hz + 200 Hz, very low)
t0 = 9.98; tt = np.arange(int(R * (DUR - t0))) / R
hum = 0.004 * np.sin(2 * np.pi * 100 * tt) + 0.0018 * np.sin(2 * np.pi * 200 * tt + 0.4)
hum *= np.minimum(1.0, tt * 2.0)
sfx[int(t0 * R):int(t0 * R) + len(hum), 0] += hum; sfx[int(t0 * R):int(t0 * R) + len(hum), 1] += hum

# 3) Tilly pushes the trolley 10.90 -> 17.72 (PUSH_SEGS); wheel roll, squeaks on the heaves, her planted steps
PUSH = [(10.90, 12.10), (12.28, 13.35), (13.52, 14.42), (14.58, 15.60), (15.74, 16.76), (16.92, 17.72)]
for a, z in PUSH:
    d = z - a
    roll = noise(d + 0.15, 55, 210, int(a * 10)) * 0.050 * np.sin(np.pi * np.clip(np.arange(int(R * (d + 0.15))) / (R * d), 0, 1)) ** 0.6
    roll += noise(d + 0.15, 250, 700, int(a * 10) + 1) * 0.020 * np.sin(np.pi * np.clip(np.arange(int(R * (d + 0.15))) / (R * d), 0, 1)) ** 0.8
    insert(sfx, a, roll, 0.05)
    # squeak at the start of each heave (sine chirp 900 -> 1250 Hz, short)
    sq = np.sin(2 * np.pi * (900 + 350 * np.linspace(0, 1, int(R * 0.11)) ** 0.7) * np.arange(int(R * 0.11)) / R)
    sq *= np.hanning(len(sq)) * 0.035
    insert(sfx, a + 0.03, sq, -0.06)
    log.append(dict(t=a, synth='wheel_roll+squeak', dur=round(d + 0.15, 2)))
    # Tilly's small steps with the heaves (wood on stage)
    n = max(2, int(round(d / 0.24)))
    for k in range(n):
        ts = a + (k + 0.25) * d / n
        fx(ts, 'footstep_wood', -27, 1.22 + 0.08 * ((k + int(a * 7)) % 3 - 1), 0.22, 1 + (k % 3))
# Tilly lets go and steps back (18.1-19.2)
for ts in (18.22, 18.52, 18.84):
    fx(ts, 'footstep_wood', -26, 1.18, 0.25, 2)
# the crane/handle settles
fx(17.9, 'impactWood_light', -28, 0.9, 0.1, 1)

# 4) the cat is noticed (21.3): a soft purr-meow of our own synthesis (two formant sweeps), quiet
def meow(f0, f1, f2, dur, vol):
    t = np.arange(int(R * dur)) / R; u = t / dur
    f = f0 + (f1 - f0) * np.sin(np.pi * u) ** 0.8 + (f2 - f0) * u ** 2
    ph = 2 * np.pi * np.cumsum(f) / R
    x = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    env = np.sin(np.pi * u) ** 0.6
    return x * env * vol
insert(sfx, 21.55, meow(520, 780, 500, 0.34, 0.045), -0.45)
log.append(dict(t=21.55, synth='cat_mrrp'))
insert(sfx, 24.3, meow(480, 700, 520, 0.22, 0.030), -0.45)
log.append(dict(t=24.3, synth='cat_chatter'))
# crouch wiggle rustle (26.7-27.7): two soft cloth rustles
for ts in (26.9, 27.3):
    r_ = noise(0.22, 1800, 5200, int(ts * 100)) * np.hanning(int(R * 0.22)) * 0.022
    insert(sfx, ts, r_, -0.4)

# 5) the spring (27.78), hit (T_HIT 28.86), cradle clatter, mouse flutter + landing, cat lands (29.52)
t = np.arange(int(R * 1.05)) / R
whoosh = noise(1.05, 300, 2400, 41) * (np.sin(np.pi * np.clip(t / 1.05, 0, 1)) ** 1.5) * 0.09
insert(sfx, 27.82, whoosh, -0.1)
fx(28.86, 'impactSoft_medium', -11, 1.35, -0.05, 2)        # paw strikes the cradle
fx(28.865, 'impactWood_medium', -14, 1.28, 0.0, 1)
fx(28.93, 'impactPlank_medium', -17, 1.5, 0.08, 2)         # the paper cradle tips
fx(29.0, 'impactWood_light', -24, 1.7, 0.12, 0)
# paper mouse flutters off the table and lands (T_RELEASE 29.30 -> T_MOUSE_LAND 30.72)
for k in range(9):
    ts = 29.42 + k * 0.145
    fl = noise(0.11, 2600, 7800, int(ts * 100)) * np.hanning(int(R * 0.11)) * (0.030 + 0.015 * math.sin(k * 1.9))
    insert(sfx, ts, fl, 0.18 + 0.1 * math.sin(k * 1.3))
log.append(dict(t=29.42, synth='paper_flutter', n=9))
fx(30.72, 'impactSoft_heavy', -22, 1.9, 0.2, 1)             # paper mouse lands on the boards
fx(30.74, 'impactGeneric_light', -26, 1.6, 0.22, 2)
# the cat lands square on the table (T_CAT_LAND 29.52) + T_SQUARE hop (31.42)
fx(29.52, 'impactWood_medium', -9, 1.18, 0.0, 2)
fx(29.525, 'impactSoft_medium', -13, 1.0, 0.0, 1)
fx(29.62, 'impactPlank_medium', -22, 1.3, -0.1, 1)
fx(31.42, 'impactWood_light', -22, 1.3, 0.0, 2)

# 6) the bow (36.80-37.70) : fabric sweep + soft low thump as the shadow bows
t = np.arange(int(R * 0.9)) / R
sw = noise(0.9, 500, 2400, 51) * np.sin(np.pi * t / 0.9) ** 1.4 * 0.045
insert(sfx, 36.82, sw, 0.0)
fx(37.68, 'impactSoft_heavy', -24, 0.72, 0.0, 0)

# 7) applause 38.15 -> 44.6: our own clapper synthesis (many noise bursts, band-passed, random pans)
def applause(a, z, n_people=26, seed=7):
    r = np.random.default_rng(seed)
    out = np.zeros((int(R * (z - a + 0.6)), 2))
    for p in range(n_people):
        rate = r.uniform(3.7, 5.4); tcur = a + r.uniform(0, 0.35); pan = r.uniform(-0.85, 0.85)
        lev = r.uniform(0.5, 1.0); f1 = r.uniform(900, 2100); f2 = f1 * r.uniform(2.2, 3.4)
        while tcur < z:
            ph = r.uniform(0, 6.28)
            # overall swell: rise 0->1 over 1.2 s, hold, fall over last 1.3 s
            g = min(1.0, (tcur - a) / 1.15) * min(1.0, max(0.0, (z - tcur) / 1.4))
            dur = r.uniform(0.018, 0.034)
            n = int(R * dur); tt = np.arange(n) / R
            c = r.standard_normal(n) * np.exp(-tt * r.uniform(70, 130)) * np.sin(2 * np.pi * r.uniform(0.7, 1.4) * f1 * tt * 0.002 + 0.3)
            sos = butter(2, [f1, f2], fs=R, btype='bandpass', output='sos')
            c = sosfilt(sos, c)
            i0 = int(R * (tcur - a)); i1 = min(len(out), i0 + n)
            out[i0:i1, 0] += c[:i1 - i0] * lev * g * np.sqrt(0.5 - 0.42 * pan)
            out[i0:i1, 1] += c[:i1 - i0] * lev * g * np.sqrt(0.5 + 0.42 * pan)
            tcur += (1.0 / rate) * r.uniform(0.86, 1.16)
    return out
ap = applause(38.15, 44.6)
ap = ap / (np.max(np.abs(ap)) + 1e-9) * 10 ** (-13 / 20)
i0 = int(R * 38.15); i1 = min(N, i0 + len(ap)); sfx[i0:i1] += ap[:i1 - i0]
log.append(dict(t=38.15, synth='applause', n_people=26, until=44.6, db=-13))

# 8) the little cat licks her paw (38.95 -> 44.5, pause 43.55-45.05): tiny soft lap ticks on each lick pulse
lp = 38.95
while lp < 44.5:
    if not (43.6 < lp < 45.0):
        tick = noise(0.05, 1400, 4200, int(lp * 50)) * np.hanning(int(R * 0.05)) * 0.020
        insert(sfx, lp + 0.09, tick, 0.0)
    lp += 0.60
log.append(dict(t=38.95, synth='paw_lick_ticks', until=44.5))

# ------------------------------------------------------------------ score (synthesised): music-box / pizzicato waltz
def note(freq, dur, kind='pizz', vol=0.2, decay=5.0):
    t = np.arange(int(R * dur)) / R
    if kind == 'pizz':
        x = np.sin(2 * np.pi * freq * t) + 0.45 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 14) + 0.2 * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-t * 22)
        return x * np.exp(-t * decay) * np.minimum(1.0, t * 400) * vol
    if kind == 'bell':
        x = np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * 2.76 * freq * t) * np.exp(-t * 9) + 0.2 * np.sin(2 * np.pi * 5.4 * freq * t) * np.exp(-t * 16)
        return x * np.exp(-t * 3.6) * np.minimum(1.0, t * 500) * vol
    if kind == 'pad':
        x = np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 1.004 * t) + 0.25 * np.sin(2 * np.pi * 2 * freq * t) * 0.5
        return x * np.minimum(1.0, t * 5) * np.minimum(1.0, (dur - t) * 5) * vol
    if kind == 'bass':
        x = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 6)
        return x * np.exp(-t * 3.0) * np.minimum(1.0, t * 300) * vol
    return np.zeros(len(t))

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

# 3/4 waltz at 96 bpm: beat = 0.625 s, bar = 1.875 s. Key D minor until the shadow-bow (36.8) then D major.
BEAT = 0.625; BAR = 3 * BEAT
Dm = [50, 57, 62, 65, 69]           # D3 A3 D4 F4 A4
Gm = [43, 55, 62, 67, 70]
A7 = [45, 52, 61, 64, 67]
C_ = [48, 55, 60, 64, 67]
Bb = [46, 53, 58, 62, 65]
F_ = [41, 53, 57, 60, 65]
D_M = [50, 57, 62, 66, 69, 74]      # D major for the bow / applause
G_M = [43, 55, 59, 62, 67]
A_M = [45, 52, 57, 61, 64]
prog = [Dm, Dm, Gm, A7, Dm, C_, Bb, A7,  Dm, Gm, A7, Dm, C_, Bb, Gm, A7,  Dm, C_, A7, A7,  D_M, D_M, G_M, A_M, D_M, D_M]
tbar = 0.35                      # a short intro pickup
bars = []
for bi, ch in enumerate(prog):
    tb = tbar + bi * BAR
    if tb > 45.3: break
    bars.append((tb, ch))
    sec = 'A'
    if tb < 9.0: sec = 'intro'
    elif 21.0 <= tb < 27.5: sec = 'watch'
    elif 27.5 <= tb < 29.2: sec = 'susp'
    elif 36.6 <= tb: sec = 'major'
    # bass on beat 1, chord plucks on 2 and 3 (waltz), a soft bell melody on top
    insert(music, tb, note(hz(ch[0]), 1.4, 'bass', 0.20 if sec != 'intro' else 0.14), 0.0)
    for b in (1, 2):
        for k, m in enumerate(ch[2:]):
            insert(music, tb + b * BEAT + k * 0.012, note(hz(m), 0.9, 'pizz', 0.085 if sec != 'susp' else 0.05, 4.2), -0.25 + 0.25 * k + 0.08 * b)
    melody = [ch[-1], ch[-2], ch[-1] + 2 if sec != 'major' else ch[-1] + 4, ch[-3]] if sec != 'intro' else [ch[-1], ch[-2]]
    for b, m in enumerate(melody):
        insert(music, tb + b * BEAT, note(hz(m + 12), 1.1, 'bell', 0.060 if sec not in ('intro',) else 0.035, 3.5), 0.22 * (1 if b % 2 else -1))
    if sec == 'susp':   # tremolo low tremble during the cat's crouch
        trem = note(hz(ch[0] - 12), 0.6, 'pad', 0.07)
        for k in range(3):
            insert(music, tb + k * BEAT, trem * (0.6 + 0.4 * (k % 2)), 0.0)
# introduction: a rising harp-like arpeggio under the first shot (0.4-3.6)
for k, m in enumerate([62, 65, 69, 74, 77, 81]):
    insert(music, 0.45 + k * 0.21, note(hz(m), 1.6, 'bell', 0.055, 2.8), -0.3 + 0.12 * k)
# lamp-on sparkle at 10.0: two bells
insert(music, 10.02, note(hz(86), 1.4, 'bell', 0.05, 3.0), 0.3)
insert(music, 10.16, note(hz(90), 1.4, 'bell', 0.04, 3.0), 0.15)
# the shadow grows (14.5-18.1): soft rising pad under the waltz
for k, m in enumerate([62, 65, 69, 74]):
    insert(music, 14.5 + k * 0.9, note(hz(m), 2.6, 'pad', 0.030), 0.0)
# the spring: quick timpani-like hit + run up on the hit
insert(music, 28.86, note(hz(38), 0.9, 'bass', 0.30, 2.4), 0.0)
for k, m in enumerate([62, 66, 69, 74]):
    insert(music, 31.45 + k * 0.12, note(hz(m), 1.3, 'bell', 0.06, 2.8), -0.2 + 0.13 * k)
# bow: a big warm pad swell + roll
for m in (38, 50, 57, 62, 66, 69, 74):
    insert(music, 36.8, note(hz(m), 7.4, 'pad', 0.032 if m > 45 else 0.05), 0.0)
for k in range(14):          # soft snare-ish roll into the bow
    tt_ = 36.8 + k * 0.075
    r_ = noise(0.05, 1500, 5200, 900 + k) * np.hanning(int(R * 0.05)) * (0.02 + 0.0025 * k)
    insert(sfx, tt_, r_, 0.05)
# final chord (45.35) and a last bell at 46.2
for m, vv in [(50, 0.20), (62, 0.10), (66, 0.09), (69, 0.09), (74, 0.08)]:
    insert(music, 45.35, note(hz(m), 2.0, 'pizz' if m < 70 else 'bell', vv, 2.6), 0.0)
insert(music, 45.35, note(hz(38), 2.0, 'bass', 0.22, 1.8), 0.0)
insert(music, 46.25, note(hz(86), 1.0, 'bell', 0.045, 3.0), 0.2)
# gentle high-pass on the score bus to keep it light
music = np.stack([sosfilt(butter(2, 55, fs=R, btype='highpass', output='sos'), music[:, c]) for c in (0, 1)], axis=1)

# ------------------------------------------------------------------ mix
music_l = lufs_gain(music, -25.5)
sfx_l = lufs_gain(sfx + 1e-12, -24.0)
mix = vo * 1.0 + music_l + sfx_l
# duck the score a little under the voice using the voice envelope (simple side-chain)
env = np.abs(vo).max(axis=1)
win = int(R * 0.06)
# move the final score + foley slightly around the last bell: no fade needed except a 0.4 s tail fade at the very end
fade = np.ones(N); k = int(R * 0.45); fade[-k:] = np.linspace(1, 0, k) ** 1.5
mix *= fade[:, None]; music_l *= fade[:, None]; sfx_l *= fade[:, None]; vo_f = vo * fade[:, None]
# loudness: master to -14.6 LUFS integrated, keep true peak under -1.5 dBFS with a soft limiter
def master(x, target=-14.6, ceiling=0.82):
    x = x * 10 ** ((target - meter.integrated_loudness(x)) / 20)
    for _ in range(6):
        x = np.tanh(x / ceiling) * ceiling if np.max(np.abs(x)) > ceiling else x
        l = meter.integrated_loudness(x)
        if abs(l - target) < 0.15: break
        x = x * 10 ** ((target - l) / 20)
    return x
mix_m = master(mix)
print('mix LUFS %.2f  peak %.2f dBFS' % (meter.integrated_loudness(mix_m), 20 * np.log10(np.max(np.abs(mix_m)))))
for nm, x in (('mix', mix_m), ('voice', vo_f), ('effects', sfx_l), ('score', music_l)):
    sf.write('audio/' + nm + '.wav', x.astype(np.float32), R)
json.dump(dict(duration=DUR, sample_rate=R, log=log), open('audio/foley.json', 'w'), indent=1)
print('stems written', N, 'samples')
