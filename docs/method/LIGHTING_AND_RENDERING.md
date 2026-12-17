# LIGHTING, MATERIALS AND RENDERING

**Evidence:** delivered frames show soft directional key light with warm highlights and cool fill (VS1Z_Q-Klt8 t=3.0: candle-lit hall, red/gold drapes, soft contact shadows; 7dGWuCeZ8Ic 4.2–6.0 s: brass vault with specular glints and glow; R-mWVMM-LAs t=13.0: flat illustrated tent with dark inked contours, no physical GI; e9NoHjAXYIY t=7.0 and fRiuArwaa5E t=9.0: photographic-looking plates with heavy bloom, vignette and chromatic softness; 7xS87iActkU t=5.0: motion-blurred painterly canyon). Measured E3: brightness 0.57 (0.33–0.72), saturation 0.45 (0.28–0.65), contrast 0.19 (0.15–0.24), colourfulness 63.3 (39.2–90.0), warmth +0.03 with SD 0.13, strong DOF proxy (sharpness top/mid ≈ 0.01–0.05), flashes median 0 (0–4). Whether the creator uses Blender, three.js, another engine or generative plates is **unknown**. (EV-14, EV-15, EV-25, EV-33.)

---

## 1. Original rendering architecture ("Lantern & Ink")
- **2D character cards** (canvas/vector, alpha, unlit) composited into a **3D world** rendered with toon shading, ink outlines, DOF, bloom and grade. Only characters are 2D; all props, signs, particles, smoke, coins, drops, stars and UI-like world text are real 3D geometry with ink treatment (kit rule 22b; consistent with reference frames where only characters read as flat cutouts).
- **Two viable runtimes (recommended first: Blender EEVEE; see TOOL_COMPARISON.md):**
  - **A. Browser planner + Blender EEVEE final** (kit's "PC render" model): three.js/story.js exports per-frame `frames.json` + card WebPs + textures; Blender builds sets from Python parts, places emission-alpha cards billboarded to camera, renders frames with EEVEE, mixes moving dissolves, ffmpeg post (glow, captions, audio). GPU ~1 s/frame at 1080×1920 on a mid-range desktop.
  - **B. All-three.js (WebGL)** render in headless Chromium with ink/DOF/grade post shader chain captured frame-by-frame. No Blender dependency; somewhat lower ceiling for GI-like AO and complex geometry, higher iteration speed and deterministic previews.
- **Blender Cycles** is not recommended for this style (noise/denoise cost 10–50× for a toon look); **Workbench** is only useful for blocking previews.

## 2. Lighting rig per scene
| Light | Role | Typical settings |
|---|---|---|
| Hemisphere/ambient | fill with sky colour vs ground bounce | top warm `#FFF4E0`/cool `#BFD8FF`, bottom bounce `#6B5A45`, intensity 0.6–1.0 |
| Key (sun) | directional warm key, soft shadows | colour `#FFE2B0`–`#FFD089`, energy 2–4, angle 15–35° above horizon, shadow softness 0.4–0.8 |
| Practicals | candles, lamps, hearth, lantern, lens | point lights 40–120 W eq., warm 2200–3000 K, flicker ±15% at 8–14 Hz, only key lights cast shadows on 6 GB GPUs |
| Fill | cool opposite fill or bounce card | `#9DB7FF` at 0.3–0.6× key from opposite side |
| Rim | edge separation from background | back/side `#FFE8C8` 1.0–1.5, optional |
| Emission/glow | lamp filament, lens beam, gold highlights, screens | emission 2–5, bloom threshold ~1.0, strength 0.15–0.35 |
| Fog/haze | atmospheric depth | exp/linear fog 3–8% per 10 m in interiors; 10–25% density at 30–80 m exteriors; colour = sky horizon |

**Per-shot light object:** `{ambient, key:{dir, color, energy, shadow}, fill, rim, practicals:[{pos,color,energy,flicker}], fog, sky:{top,horizon,sunDir,clouds}, exposure, grade}`. Light changes with story beat/time of day (kit: golden key + violet shadows for drama, moon-blue for explanation, warm stage, cold cell, fire orange; reference shows night camp with firelight, moonlit trench, dawn battlefield, sunset highway).

### 2.1 Lighting presets
| Preset | Mood | Key | Fill/Ambient | Practicals | Fog | Grade |
|---|---|---|---|---|---|---|
| `day_warm` | bright adventure | 3200K `#FFE0B0`, energy 3.2, 35° | hemi 0.9 warm/cool | none | 5% | +sat 1.05, gamma 1.0 |
| `golden_hour` | triumph / ending | 2800K `#FFB46A`, low 15°, 3.6 | violet fill 0.5 | warm rim | 12% warm | lift warm, glow 0.30 |
| `interior_lantern` | cozy / mystery | 2700K practicals + soft key 2.0 | hemi 0.55 warm | 3–6 flames | 8% | contrast 1.05 |
| `storm_night` | danger | moon 8000K `#9FBBFF`, 1.6 | deep blue hemi 0.5 `#24364B` | lanterns only | 18% blue-grey | saturated blue, brightness 0.38–0.45 |
| `fire_glow` | chaos / warmth | orange 1800K from hearth/fire 4.0 + flicker | near-black bg | fire emitter | 15% | warm highlights, cool shadows |
| `explain_cool` | "You see" clarity | neutral 5000K 2.6 | even fill 0.9 | accent emissives | 4% | neutral, brightness 0.62 |
| `dawn_clear` | resolution | 4000K soft 2.8 | pastel hemi | none | 14% pink-gold | lift, low contrast |
| `cell_flat` | institutional | flat 4500K 2.2 | hemi 1.0 | fluorescent/emissive panels | 2% | neutral high-key |

Rule: **faces are never lit by the scene** (cards unlit). The world takes the grade; characters keep paper-white faces with fixed shade, optionally paper-glow screen blend 0.35–0.40.

## 3. Materials (toon / stylised PBR-lite)
| Material | Shader | Roughness | Notes |
|---|---|---|---|
| Stone/masonry | ramp toon + procedural mottling texture | 0.8 | triplanar or UV; AO darkening in mortar |
| Wood planks | toon + grain texture (stretched noise + plank lines) | 0.65 | bevelled edges catch rim |
| Brass/gold | toon with spec band (2-step) + emission glint | 0.25 | rim light + glint sprites |
| Fabric (drapes, banners) | toon + weave texture, faint sheen | 0.75 | cloth spring-bones for movement |
| Paper/posters/signs | toon unlitish + canvas texture with typography | 0.9 | slightly aged; auto-fit text |
| Glass (windows, lens, bottles) | alpha-blend fresnel + emission glints | 0.05 | reflections via cubemap or screen-space fake |
| Water | custom shader: normal waves, fresnel, foam line, glints | 0.1 | animated |
| Character cards | emission (unlit) + alpha, transparent BSDF mix | — | never receive shadows; fixed palette |
| Emissive (flame, filament, beam, gold glint) | emission 2–5 | — | bloom source |
| Smoke/dust/steam | layered outlined 3D puffs or alpha sprites with emission-neutral shading | — | sized up over life, fade alpha |

Windows: thin outline via inverted hull (dark where hull faces away, invisible where facing camera; kit `a_lib.py`) or normal/depth-edge shader (kit three.js `ink` pass). Outline width 1.5–2.5 px at 1080-wide for midground, thinner with distance, colour fog-blended.

## 4. Post-processing chain (order matters)
1. **Render** colour pass (linear/HalfFloat, 4× MSAA or TAA) + normal/depth pass.
2. **Ink outline** pass (screen-space edge from normal/depth with world-scaled width; characters excluded — their outline is baked into the card).
3. **Depth of field** (bokeh disc from focus distance; strength per shot).
4. **Bloom/glow** (bright-pass threshold ~1.0, multi-scale blur, screen add 0.15–0.35).
5. **Atmospheric fog** (in render or post depth fog).
6. **Colour grade:** lift/gamma/gain or LUT toward preset; saturation 1.0–1.1; keep brightness 0.55–0.65; vignette 0.08–0.18 if desired (observed in fRiu/e9No plates).
7. **Motion blur** on fast moves only (0.5 shutter or post).
8. **Composite character cards** — either in the 3D render (as emission alpha billboards) or after DOF so cards stay crisp and un-tinted; apply paper-glow screen blend (0.35–0.40) before captions.
9. **Captions** (ASS burn-in or canvas overlay), sharp, no motion blur, never tinted/graded.
10. **Encode** H.264 High yuv420p 1080×1920 30 fps CRF 16–18 (or ProRes master → H.264) + AAC 48 kHz stereo 256–320 kb/s; loudness −14 LUFS, TP −2 dBTP.

Kit ffmpeg glow recipe (verified in repo): `format=gbrp,split[a][b];[b]curves=all='0/0 0.5/0 1/1',gblur=sigma=20[g];[a][g]blend=all_mode=screen:all_opacity=0.4`.

## 5. Engine comparison summary
| Criterion | Blender EEVEE | three.js / WebGL | Blender Cycles | After Effects / Animate | Generative video |
|---|---|---|---|---|---|
| Look ceiling | high (GI-like AO, volumetrics, DOF) | medium-high | highest | medium (2D/2.5D) | variable, unstable |
| Render speed 1080×1920@30 | ~1 s/frame GPU (10–30 min per 60 s video) | real-time 10–30 fps headless GPU | 10–60 s/frame | fast 2D | minutes per clip, stochastic |
| Controllability / determinism | high | highest | high | high | low |
| Cost | free (Blender) | free | free | subscription | API costs |
| Best for | final look | fast iteration, previews, full pipeline | not needed | 2D motion graphics | not recommended for the core |
| Risks | shadow buffer limits on 6 GB GPU | tuning DOF/bloom in shaders | time/noise | subscription, weak 3D | garbled text, inconsistency, licensing |

**Recommendation:** browser planner + Blender EEVEE (or all-three.js if no GPU/Blender is available), with cards composited unlit and ffmpeg post. Deliver at 1080×1920 30 fps.

## 6. Lighting & rendering QA
- [ ] Brightness 0.55–0.65 (night 0.35–0.45), saturation 0.40–0.50, contrast 0.17–0.22, colourfulness 55–80.
- [ ] Faces paper-white in every shot; zero grade bleed onto cards.
- [ ] Key/fill/rim present; shadows soft; AO visible in corners; no blown highlights beyond bloom sources.
- [ ] DOF focal plane on the acting subject; captions crisp.
- [ ] Outline stable across motion; no shimmer/aliasing on thin geometry at 50% scale.
- [ ] No flicker (temporal brightness jitter) except intentional flame; no banding in gradients (dither).
- [ ] Bloom not washing out faces or captions.
- [ ] Every scene preset matches story beat; transitions between time-of-day hidden by a move.
- [ ] Final encode 1080×1920 30 fps, yuv420p, bt709 tags; audio −14 LUFS / −2 dBTP.

---

## 7. Audit addendum: delivered-stream timing & colour facts (2026-12-15)
- **Constant frame rate verified:** ffprobe PTS deltas on 4 delivered streams are perfectly uniform (VS1Z 1,945 × 33.333 ms; 7dGW 1,659 × 33.333 ms; ODJs 444 × 33.333 ms; OLs 2,239 × 33.367 ms = 29.97 fps; std 0.000 ms). Evidence: `research/evidence/frame_timing.json`. Delivey is 30 fps CFR; original export fps remains unknown.
- **Colour tagging:** delivered streams are AV1 Main L4 yuv420p 608×1080; probe JSON carries no bt709 transfer/primaries tags beyond defaults — our export targets H.264 High yuv420p with explicit bt709 tags, 1080×1920, 30 fps.
- **Pacing:** deceleration is not measurable directly, but acceleration p95 ≈ 250 px/s² at 1080 with a gentle median of 18 px/s² (see CAMERA_AND_CINEMATOGRAPHY §8) matches "fast ease-out arrival, slow drift" and argues against linear constant-speed moves.

## 8. Audit addendum — checklist terms (2026-12-15)
- **Colour temperature:** specified per preset in kelvin (1800 K fire / 2700 K lantern / 2800–3200 K warm key / 5000 K explain / 8000 K moon).
- **Ambient occlusion (AO):** toon ramp + contact darkening in corners; screen-space/depth AO where the renderer supports it.
- **Anti-aliasing:** MSAA 4× or TAA in engine; character cards and captions supersampled ≥1.5×.
- **Emotional context:** lighting preset is chosen by emotional beat (golden key + violet shadows = drama; moon-blue = explanation; cold fluorescent cell = institutional; fire orange = chaos; warm lantern = intimacy) and by time of day; changes are hidden behind moves.
- **Reflections, emission, glow, bloom, depth of field, atmospheric scattering, fog, colour grading, motion blur and compositing passes:** §4 post chain; no claim about the creator's engine (EV-14, EV-33, U-01).
