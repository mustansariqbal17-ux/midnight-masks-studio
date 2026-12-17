# CAPTIONS AND TYPOGRAPHY

**Evidence:** white-pixel row profiling on 25 E3 videos shows the caption block centred at **y = 1296 px of 1920** (median; range 1236–1344), i.e. ≈ 67.5% of frame height, with block heights 36–408 px depending on ascenders/descenders (median 264). 10 fps strips of VS1Z_Q-Klt8 0.0–5.4 s and fRiuArwaa5E 0.0–5.0 s show: 1–2 words per card ("He", "put a", "bronze", "ball in", "a dragon's", "mouth", "and", "told", "the emperor,", "if", "this ever", "falls", "out,", "run." / "If", "every", "car had", "a spike", "on the", "steering", "wheel,", "fewer", "people", "would", "die.", "You", "see,", "this", "city", "has", "the worst", "drivers,"), white heavy rounded sans with a thick black outline and soft shadow, no background box, no colour highlighting; text changes exactly on the spoken word. (EV-11, EV-35.)
The kit's `tools/captions.py` encodes a consistent look: Lilita One 104 px, white fill, 9 px black outline, 3 px shadow, `\pos(540,1250)` on 1080×1920, pop from 88%→100% in 70 ms, each word held until the next starts with gaps <0.4 s bridged.

---

## 1. Original caption specification ("Lantern Captions")
| Property | Value | Notes |
|---|---|---|
| Canvas | 1080×1920, 30 fps | captions composited after 3D render/grade, never blurred or tinted |
| Font | original licensed heavy rounded display sans (e.g., a Google Font with SIL OFL such as **Baloo 2 ExtraBold**, **Fredoka Bold**, or **Titan One**; auditions required — do **not** use the reference's font file) | weight 700–800; round terminals; high x-height |
| Size | 96–106 px (design 100 px) for 1–2 words; auto-shrink to 84 px if a single word is wider than 900 px | cap height ≈ 70 px |
| Colour | fill `#FFFFFF` (paper white); outline `#1B1512`; shadow `rgba(0,0,0,0.35)` | no gradient, no stroke colour variants except a single accent word option (≤1 per video) |
| Outline | 8–10 px (ScaledBorderAndShadow), round joins | survives phone-screen compression |
| Shadow | offset (0, 4 px), blur 6 px, opacity 0.35 | soft depth |
| Position | centred horizontally (`x=540`), baseline anchor `\an2` at `y≈1280` (block centre 1250–1310) | measured reference centre 1296 ± 50; above Shorts UI/bottom safe zone and below the main face zone |
| Words per card | 1–2 (bridge short phrases like "put a", "this ever", "car had", "the worst") | never 3+ except fixed idioms |
| Line breaks | never; one line only | |
| Timing | card start = word start; end = next word start if gap < 400 ms else word end + 100 ms | no flicker; holds on long pauses are allowed for ≤600 ms then hide |
| Entrance | scale 88% → 100% in 70 ms ease-out, 1 frame settle overshoot ≤104% | pop, no slide, no rotation |
| Exit | hard swap on next word; optional 2-frame 100%→96% shrink only on sentence ends | no fade-outs |
| Emphasis | optional +4% scale on emphasised word (from script sidecar) | rarely |
| Punctuation | show trailing commas/periods as spoken ("emperor,", "die.") or strip consistently — pick one and apply across channel | reference strips show commas/periods retained |
| Capitalisation | sentence case as written; numbers in digits ("39", "$1,000") | |
| Safe zones | horizontal 5–10% margins; top 8% free; bottom 12% (Shorts title/UI) free; never overlap a face's eyes or key prop in the focal area | |
| Numbers/units | keep digits and symbols exactly as script-sidecar; font must have tabular figures | |
| Emoji | none | |

**Contrast rule:** white fill + black outline guarantees ≥4.5:1 against any background; QA samples the worst frame (busiest background) for legibility.

## 2. Caption engine (implementation)
- **Input:** `words.json` (word, start, end, confidence), optional `emphasis.json`, `fixes.json` (homophone corrections e.g. boughs→bows), style preset JSON.
- **Grouping algorithm:**
  1. Clean tokens; merge hyphenated/split words flagged by fixes.
  2. Greedy grouping: accumulate words into a card while (a) total characters ≤ 16 and ≤2 words, (b) the next word starts within 0.25 s of current card's end, (c) the current word isn't sentence-ending punctuation, (d) adding the next word doesn't exceed 900 px width.
  3. Card start = first word start; card end = next card start if (next start − last word end) < 0.40 s else last word end + 0.10 s.
  4. Never leave a card on screen > 1.2 s; if a pause is longer, end at word end + 0.15 s and return for the next word.
- **Rendering:** generate ASS (`PlayResX 1080, PlayResY 1920`, style `W`, `\an2\pos(540,1280)`, `\fscx88\fscy88\t(0,70,\fscx100\fscy100)`) for ffmpeg/libass burn-in, OR render PNG overlays in the compositor for pixel-exact control (preferred if using canvas/three.js pipeline to keep captions after DOF/bloom). For reference, kit ASS line:
  `Dialogue: 0,0:00:00.00,0:00:00.33,W,,0,0,0,,{\pos(540,1250)\fscx88\fscy88\t(0,70,\fscx100\fscy100)}He`
- **Punctuation-aware width:** measure with the actual font via PIL/canvas `measureText`; auto-shrink ≤84 px for long single words ("extraordinary").
- **Sync check:** compare caption card change frames against Whisper word starts; all within ±1 frame by construction.
- **Read-back QA:** dump the card list as plain text and compare with the script; correct Whisper homophones in `fixes.json` before rendering. Automated diff: every script word must appear exactly once in caption cards.

## 3. Typography elsewhere (in-world)
Captions are not the only type: the reference carries jokes and facts as **in-world signage** (EV-12: "CAREER DEVELOPMENT ROOM", "LAW" alarm box, "STORM OIL", "WINNER NINE", "BETS OPEN", "REEL BIG CASH", "KYLE", "KEN", "SAFETY FIRST", "YOU LOSE / NOT A WINNER"). Original system:
- 2–6 in-world signs/labels per video, each carrying a fact or joke.
- Font families: display serif/slab for period signs and plaques; bold condensed sans for modern/technical labels; hand-lettered chalk for boards. All from licensed/OFL fonts.
- Auto-fit text to its board (shrink to fit, wrap on words, padding ≥8%), slight aging/wear texture, consistent perspective with the set.
- Readable at phone size: sign text height ≥ 4% of frame height when it is meant to be read.
- **Never generative-garbled**: render signage as geometry/canvas textures with real fonts.

## 4. Mobile readability checks
- Test captions on a 360-wide downscale of the final frame: legible, no merging letters, outline intact.
- Check the worst-case frame (bright busy background; dark night scene) with a contrast sampler under the caption bounding box: luminance difference ≥ 4.5:1 effective.
- Ensure captions do not cover the character's mouth/eyes, or the hero prop's label, in the middle frame of each shot.
- Ensure bottom 12% and right-side Shorts UI buttons area are free of meaningful text.
- Confirm no caption extends beyond 10% side margins.

## 5. Caption QA checklist
- [ ] 1–2 words per card, single line, sentence case, punctuation consistent.
- [ ] Position centre y 1250–1310/1920; within horizontal centre ±5 px.
- [ ] White fill, black outline 8–10 px, soft shadow; no box; sharp after encode.
- [ ] Card starts on word onset (±1 frame); no gap flicker; no card >1.2 s.
- [ ] All narration words shown exactly once; no Whisper homophones left; read-back passed.
- [ ] Pop animation present (88→100% in ~70 ms) or a deliberate static style chosen per channel.
- [ ] Never blurred/tinted by grade; legible on busiest frame and at 360 px width.
- [ ] In-world signs 2–6 per video, spelled correctly, legible, auto-fitted.
- [ ] Captions absent from first frame? (Reference shows captions from frame 0 on the first word.) Ensure first word appears at 0.00–0.05 s.

---

## 6. Audit addendum: independent OCR verification of burned captions (2026-12-15)
Tool: Apple Vision OCR via `ocrmac` 0.x (`analysis/ocr_caption_check.py`) on 1-fps frames of 7 sampled videos; text boxes selected inside the caption band (y 56–86% from top, central x) and compared with the faster-whisper narration words active at that timestamp (fuzzy token match, difflib ratio ≥ 0.8). Evidence: `research/evidence/ocr_caption_check.json`.

| Video | Frames sampled | Frames with caption text | Matching a narration word | Match % | OCR box centre y (from top) |
|---|---|---|---|---|---|
| VS1Z_Q-Klt8 | 65 | 55 | 54 | 98.2% | 0.708 |
| 7dGWuCeZ8Ic | 55 | 39 | 35 | 89.7% | 0.708 |
| fRiuArwaa5E | 60 | 48 | 45 | 93.8% | 0.708 |
| 0m6G8pDtzNs | 61 | 43 | 40 | 93.0% | 0.708 |
| eQR3pgMiUF0 | 45 | 41 | 41 | 100% | 0.706 |
| CJwgTrfrHL0 | 31 | 26 | 22 | 84.6% | 0.708 |
| aD73kaL_PtY | 59 | 46 | 45 | 97.8% | 0.708 |
| **Total** | **376** | **298** | **282** | **94.6%** | **0.708** |

OCR strings are word-level phrases ("bronze", "a dragon's", "told" on VS1Z at t = 0, 1, 2 s), confirming directly that the burned captions are the spoken words, 1–2 words per card. OCR box centre (70.8% from top ≈ 1359 px) includes outline/shadow/ascenders and sits ~60 px below the white-pixel row-profile centre (1296 px = 67.5%, EV-11); both agree the caption line sits around 67–70% of frame height. Missed matches are the expected 1-fps sampling between word cards and ASR homophones.

## 7. Audit addendum — checklist terminology (2026-12-15)
- **Caption placement:** block centre x = 540, y = 1280 (reference white-pixel centre 1296/1920 = 67.5%); **caption duration** — card starts on the word onset and holds until the next word starts (bridging gaps < 0.4 s) or word end + 0.1 s, max 1.2 s; **line spacing** single line only; **text placement** above the bottom UI zone.
- **Entrance / exit / scale animation:** entrance pop scale 88% → 100% in 70 ms; exit hard swap (optional 2-frame 96% shrink on sentence ends); no slide or rotation.
- **Interaction with YouTube interface elements:** bottom 12% (title/description/UI) and the right-side action-button column are kept free of captions and key text; safe zones 10% sides, 8% top, 12% bottom.
- **Mobile readability:** 360-px-wide downscale test + contrast sampling on the busiest frame (≥ 4.5:1 effective with outline).
