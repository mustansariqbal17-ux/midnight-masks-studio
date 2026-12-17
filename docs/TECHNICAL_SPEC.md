# Technical specification (included film)

## Picture

| Setting | Value |
|---|---|
| Aspect / delivery | 9:16; **1080×1920** |
| Preview | 540×960, EEVEE 8 samples |
| Frame rate | 30 fps exactly |
| Frames | 1,629; half-open master clock 0–1629 |
| Renderer | Blender **4.5.9 LTS**, EEVEE Next |
| Final samples | 10 (TAA render samples) |
| Color management | AgX look “Medium High Contrast”; exposure 0.15 in Blender + per-shot post grade |
| Cameras | One baked camera per shot; lens 22–50 mm; moving/hand-held simulation; DOF on |
| Sets | One Blender scene per beat, 12 scenes; procedural geometry/materials only |
| Codec | H.264 yuv420p, High profile, CRF 16, medium preset, fast-start |
| Frames delivered | 1080×1920 PNGs rendered per shot; final MP4 149 MB |
| Post | Per-shot grade, highlight bloom screen-blend, vignette, grain, 10-frame end fade |

## Timing

- Beat/shot boundaries: 0, 145, 260, 383, 501, 661, 830, 955, 1109, 1217, 1336, 1484, 1629.
- `timeline.json` is authoritative; captions and shot timings are frame integers at 30 fps.
- 11 designed single-frame cuts on narration beats; no hard cut occurs mid-word.
- Preview/final share the same 30 fps master clock; final render simply increases resolution/samples.

## Audio

| Layer | Detail |
|---|---|
| Narration | Local Piper `en_US-ljspeech-high`, 22.05 kHz source resampled to 48 kHz, length_scale 0.92 |
| Alignment | Local faster-whisper base.en; 139/144 words automatic, 5 interpolated |
| Voice RMS | ≈ −17 dBFS active |
| Music bed | ≈ −34.7 dBFS RMS → about 17.7 dB under active speech |
| SFX | Original procedural; peak ≈ −6.9 dBFS, cue sheet in `audio_build.py`; brass stamp impact global frame 1263 / 42.10 s |
| Ambience | Rain, HVAC/vault, flashback clock, sunrise breeze, bakery room tone |
| Master | Two-pass FFmpeg loudnorm target −14 LUFS, TP −2.5; final AAC decode ≈ −14.0 LUFS / −2.0 dBTP |
| Encode | AAC 192 kbps, 48 kHz stereo |

## Captions

- 57 cards; 1–3 words; 0.50–1.60 s; 95.8% speech-runtime coverage.
- Baloo 2 ExtraBold (OFL), white fill, dark navy stroke, slight pop at cue start.
- Per-shot y positions: default 70% height; macro document shots 7/9/10 at ~90%; sunrise 11 at ~92%.
- `master/captions.srt`; JSON source includes exact frame timings.

## QA gates (used, not weakened)

- Frame count expected == decoded frames.
- Resolution and fps exact.
- No black frames (`luma < 5` at proxy), no near-duplicate pairs (`luma diff < .015`).
- Per-shot active-pairs activity ≥ 85% (included film: 100%).
- Integrated loudness within ±1.2 LU of −14; true peak ≤ −1.5 dBTP.
- Caption cards non-overlapping, ≥ 10 frames, valid intervals.
- Mid-shot contact sheet, 11 cut windows (±4 frames) and 24-frame phone sheet generated and inspected.

## Performance reference (M4 / 16 GB)

- Blender 12-scene build: ~12 s.
- 540×960 preview render: ~10–15 min sequential.
- 1080×1920 final render: ~25–35 min with two parallel resumable groups (shot 1 rain/volumetrics is the slowest); raw frames ~3.4 GB.
- Post/encode: ~215 s; public smoke post at 1080 using existing frames: ~3 min.
- QA decode/contact sheets: under a minute.

All timings are environment-specific and not playback/audience claims.
