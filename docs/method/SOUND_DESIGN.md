# SOUND DESIGN AND MUSIC

**Evidence (independent measurement of 25 E3 samples; Demucs `htdemucs` 2-stem separation on CPU):** full-mix integrated loudness −14.1 LUFS (range −16.1…−14.0), true peak −2.1 dBFS (−3.5…−1.3), loudness range 2.2 LU (− note YouTube normalisation); voice stem −17.3 LUFS; music+SFX bed −34.3 LUFS; **bed-under-voice 16.6 dB** (13.7–20.6); bed silent only 3.9% of frames; SFX/accent hits median 55 per video, **9.5 per 10 s** (3.0–16.8), peaks **−10.7 dB** relative to voice (−15.5…−6.0); **37.5%** of composition events have a hit within 0.25 s; onset-tempo of the bed median **117.5 BPM** (103–129); bed spectral centroid median 1433 Hz; stereo side/mid ratio −26.0 dB (near-mono, voice-centred). The kit's study (Nov 2026) reported ~19.8 dB bed-under-voice, 7.7 hits/10 s at −12 dB, −14 LUFS — same conclusions, slightly different stem settings. (EV-18, EV-19, EV-20.)

---

## 1. Mix architecture (original spec)
Three stems → one bus:
```
VOICE  ──► HPF 80 Hz ─► comp 3:1 (3–6 dB GR) ─► de-ess ─► ≈ −17 LUFS ─┐
MUSIC  ──► loop/cue edits ─► duck sidechain under voice −5..−7 dB ──► ≈ −33..−35 LUFS ─┤─► MIX −14 LUFS / −2 dBTP
SFX    ──► per-cue gain ─► (optional light room) ──────────────────────► peaks ≈ −11 dB rel. voice ─┘
```
- **Voice** sits clearly on top, centred, mono-compatible.
- **Music bed** is a continuous quiet carpet; target −16 to −19 dB below the voice in the delivered mix; present ≥85–90% of the runtime; mood shift at the twist (second cue or a marked section change).
- **SFX/accent events** crest around −10 to −12 dB relative to the voice, never masking consonants; one accent roughly every 0.9–1.1 s on average (7–10 per 10 s), denser in action beats (12–16), sparser in ominous ones (3–5).
- **Master:** integrated −14 LUFS (ITU-R BS.1770 / EBU R128), true peak ≤ −1 to −2 dBTP, loudness range 1.5–3.5 LU. (Note: YouTube normalises playback; still master consistently so your loudness is stable across uploads.)

## 2. Music direction
- **Character:** light, playful, acoustic/percussive; mid-bright spectral centroid (≈ 1.0–2.0 kHz); 100–130 BPM; major/ modal with a minor turn at the twist.
- **Palette by topic:** heist/mystery → pizzicato strings, clarinet, ticking percussion; money/fortune → swing, brushed drums, upright bass, vibraphone; engineering/mechanism → staccato marimba, glockenspiel, woodblock, mechanical ticks; psychology/perception → airy pads, kalimba, soft arpeggios; historical/adventure → ukulele/plucked strings, hand percussion, low brass swells; danger/twist → low pulse, tremolo strings, timpani hit.
- **Structure:** A section (0–40% runtime) curious/playful; B section (40–75%) rising with added percussion/strings on escalation; twist hit at 70–80%; C section (last 10–20%) brighter/final cadence; final hit on the last image.
- **Every video a new track or a new original cue** (kit rule; verify licensing per track). Do not reuse a previous video's bed; log track → source → licence in ASSET_LICENSE_REGISTRY.md.
- **Editing:** loop/cut on bar boundaries aligned to beats; cross-fade 0.3–0.8 s between cues; duck under voice with a sidechain compressor (threshold −24 dB, ratio 3:1, attack 10–20 ms, release 150–300 ms) or a static conservative gain if the track is already even.

## 3. SFX library and cue types
| Category | Sounds | Typical placement | Gain rel voice |
|---|---|---|---|
| Whoosh / swish | short (0.15–0.3 s), long (0.4–0.7 s), whip, pass-by | start 2–6 frames before a fast camera move lands; peak at landing | −10…−14 dB |
| Chimes / reveals | glock, kalimba, celesta, bell ding, sparkle arpeggio, "ding!" | reveal/glow words (hero prop, idea, winner) | −9…−12 dB |
| Impact / foley | thud, punch, wood knock, metal clank, coin clink, stone thud, door slam, glass crack | on contact frame from physics events | −8…−12 dB |
| Cartoon foley | squeak, boing, pop, bloing, slide-down whistle, record scratch, twang | comedy beats, shock faces, hat pops | −10…−14 dB |
| Material foley | footstep (stone/wood/grass), cloth rustle, paper flutter, match strike, pickaxe/metal scrape, water pour, splash | synced to gesture/contact | −12…−16 dB |
| Mechanical | clock tick/tock, gear ratchet, lever clunk, telegraph ticks, steam hiss, bell toll, signal horn | mechanism sets, cutaways | −12…−16 dB |
| Ambient beds | rain loop, storm wind, sea waves, harbour gulls, crowd murmur, hearth crackle, ship creak | whole scene, low, always on in that set | −18…−24 dB |
| Transition accents | riser (0.3–0.6 s), reverse swell, sub drop, sparkle run | into reveals, cutaway dives, twist | −10…−14 dB |
| Comedic punctuation | trombone "wah-wah", sad violin, crickets | after jokes/mockery, sparingly (1–3 per video) | −12…−16 dB |

**Cue density targets (per 10 s):** quiet/ominous 3–5; normal dialogue/explanation 7–10; action/escalation 11–16. Across a whole video 7–10 average. One in three composition changes gets a hit (not all — avoid whoosh fatigue). Every accent should also be an audio "punctuation" at sentence ends, reveals, twist hits and the final image.

## 4. Audio-event timeline (structure)
```
{
 "video_id": "...", "fps": 30,
 "music": [{"cue":"bed_A","file":"music/xxx.mp3","in":0.0,"out":23.4,"gain_db":-17.5,"loop":true},
           {"cue":"bed_B","file":"music/yyy.mp3","in":23.4,"out":60.2,"gain_db":-16.5,"fade":0.5}],
 "ducking": {"mode":"sidechain","threshold_db":-24,"ratio":3,"attack_ms":15,"release_ms":200},
 "sfx": [{"id":"s012","file":"sfx/whoosh_short_03.wav","frame":148,"time":4.933,"gain_db":-12,"pan":0.0,"ref":"T2-03"},
         {"id":"s013","file":"sfx/glint_02.wav","frame":162,"time":5.4,"gain_db":-11,"pan":0.1,"ref":"word:bronze"}],
 "ambience": [{"file":"amb/rain_loop.wav","in":0.0,"out":60.2,"gain_db":-21}],
 "master": {"target_lufs":-14,"true_peak_dbtp":-2,"lra_max":3.5}
}
```
The timeline is generated from the shot list: each shot contributes whoosh on fast moves, foley on physics events, chime on reveals, ambient per set. `ref` links the sound to the transition id, word or event for traceability.

## 5. Mixing and mastering procedure
1. Build stems in the DAW or ffmpeg filtergraph: voice (mono→centre), music (ducked), sfx bus, ambience bus.
2. Level set: voice −17 LUFS; bed −33 to −35 LUFS (16–18 dB under); SFX peaks −10 to −12 dB rel. voice active RMS; ambience −20 to −24 dB.
3. EQ: voice HPF 80 Hz; gentle presence +1–2 dB at 3–5 kHz if dull; music HPF 60–80 Hz (keep sub-bass out of the way of voice), reduce 1–4 kHz by 2–3 dB on the bed while the voice is present (multiband duck optional).
4. Compression: voice 3:1; bus glue 1.5–2:1 slow; limiter on master ceiling −2 dBTP.
5. Loudness normalize to −14 LUFS integrated (two-pass `loudnorm` or `loudnorm=I=-14:TP=-2:LRA=7` + true-peak limiter).
6. Render final audio AAC 48 kHz stereo 256–320 kb/s; verify with `ffmpeg -af ebur128=peak=true`.
7. Save stems + cue sheet + license log with the project.

## 6. Audio QA checklist
- [ ] Program −14 ±0.5 LUFS, true peak ≤ −2 dBTP, LRA 1.5–3.5 LU.
- [ ] Voice stem ≈ −17 LUFS; bed 14–20 dB under voice; bed not silent >15% of runtime.
- [ ] SFX 7–10 hits/10 s average; peaks between −15 and −6 dB rel voice; no hit louder than voice.
- [ ] ~1/3 of composition changes carry an accent; all impacts/footsteps have foley; whooshes on fast moves.
- [ ] No clipped words; no audible splice clicks; no looping seam.
- [ ] Music changes or lifts at the twist; ends on the final image; fade/tail ≤0.5 s after last word.
- [ ] Ambience matches the set (rain on storm sets, clock in clock rooms); no room-tone drop at transitions.
- [ ] Stereo: voice centred; side/mid ratio ≤ −20 dB; mono fold-down sounds identical.
- [ ] Every music/SFX/ambience file logged in ASSET_LICENSE_REGISTRY.md with licence and source.

## 7. Tools
Demucs (analysis only), ffmpeg (`loudnorm`, `ebur128`, `sidechaincompress`, `amix`, `afade`), Audacity/Reaper (if manual mixing), or a scripted Python/ffmpeg mixer driven by the timeline JSON. Sound sources: only original/commissioned recordings or properly licensed libraries (see ASSET_LICENSE_REGISTRY.md); never reuse the reference's audio.

---

## 8. Audit addendum: audio-event timeline samples & chance baseline on hit alignment (2026-12-15)
Evidence: `research/evidence/audio_event_timeline_VS1Z_Q-Klt8.json`, `..._7dGWuCeZ8Ic.json`, `..._fRiuArwaa5E.json` (`analysis/audit_addenda.py`). Each hit (10 ms RMS detector on the Demucs no_vocals stem) is linked to the nearest composition event and the nearest word onset.

| Video | Hits | Events | Hits within 0.25 s of an event | Chance level | Hits within 0.25 s of a word onset | Chance level |
|---|---|---|---|---|---|---|
| VS1Z_Q-Klt8 (36.3M) | 68 | 31 | 25.0% | 21.3% | 100% | 83.9% |
| 7dGWuCeZ8Ic | 38 | 25 | 23.7% | 20.3% | 97.4% | 86.2% |
| fRiuArwaa5E | 34 | 37 | 20.6% | 26.5% | 94.1% | 84.7% |

**Interpretation (corrects an over-claim in EV-19 / earlier text):** the "37.5% of composition events have a hit within 0.25 s" statistic equals its chance expectation at the measured hit rate (37.9%) and **cannot establish event-locking**. Similarly the near-100% word proximity is close to the 84–86% chance level produced by 220+ word onsets per minute. Genuine synchronisation is evidenced *qualitatively* by specific whooshes on fast moves, foley on impact/grab frames and chimes on reveals (kit cue tables and frame-by-frame listening notes), not by these aggregate proximity rates. Keep the design rules (whoosh on fast moves, foley on contacts, chimes on reveals, ~7–10 accents/10 s, peaks −10…−12 dB rel voice) and do not quote 37.5% as proof of sync.

**Sample event rows (VS1Z, first hits):** 0.06 s (start, nearest word "He" 0.00 s) · 0.75 s (word "ball" 0.66 s, event 0.83 s) · 1.77 s (word "mouth" 1.80 s, event 2.23 s) · 2.11 s (word "and" 2.34 s, event 2.23 s) · 4.91 s (word "run" 4.66 s, event 5.43 s).

## 9. Audit addendum — checklist terminology (2026-12-15)
- **Music genre & instrument types:** light, playful, mid-bright acoustic — ukulele/plucked strings, pizzicato, marimba/glockenspiel, brushed drums, upright bass, light jazz/funk; measured tempo 117.5 BPM, spectral centroid 1433 Hz; **emotional characteristics** curious/playful with a lift or turn at the twist.
- **Music transitions & volume relative to narration:** one continuous cue or two sections; music volume 14–20 dB under the voice (target 16.6 dB); ducking per §5; about 5% of frames are bed-silent in the reference (median 3.9%).
- **SFX frequency, footsteps, object interaction sounds, impact sounds, camera whooshes, reveal sounds, comedic effects, environmental audio:** §3 table; measured 9.5 hits per 10 s (55 hits/video median), peaks −10.7 dB relative to voice.
- **Ambient sound & environmental audio:** rain/sea/wind/crowd/hearth loops per set state, −18…−24 dB.
- **Compression, stereo positioning, loudness normalization, true peak levels, final mastering:** voice 3:1 compression, bus glue 1.5–2:1; stereo voice centre, side/mid ≤ −20 dB; loudness normalization −14 LUFS; true peak ≤ −2 dBTP; final mastering chain §5.
