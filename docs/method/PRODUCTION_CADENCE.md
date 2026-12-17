# Phase 7 — Production Cadence & Publishing Playbook

**Started 2026-12-16. Status: cadence system + release package built; publishing NOT authorised and NOT performed.**
`pipeline.json` keeps `publishing_authorized: false`. This playbook turns the Phase 1–6 pipeline into a repeatable,
gated weekly cadence of original narrated story shorts. Nothing here uploads, schedules or shares content by itself;
publishing is a manual action by the channel owner, allowed only after an approval is recorded (see §1).

Related: `IMPLEMENTATION_ROADMAP.md` (Phase 7: 3–5 original videos/week, QA gate, own analytics tracked privately,
never publish without user approval), `QUALITY_ASSURANCE.md`, `ASSET_LICENSE_REGISTRY.md`,
`THUMBNAIL_AND_PACKAGING.md`, `RETENTION_TECHNIQUES.md`, `CLAUDE.md`, `src/blender/README.md`,
`projects/_cadence/` (board, logs), `src/tools/release_package.py`, `src/tools/cadence_status.py`.

---

## 1. Authorisation gate (hard rule)
1. Only the channel owner can authorise publishing. Authorisation must be explicit and recorded in
   `projects/_cadence/approval_log.md` with **date, who, channel, project + version, master SHA-256 and scope**
   (e.g. "upload as private", "schedule 2026-12-20 18:00"). Verbal/unrecorded approval is not enough.
2. The pipeline has **no upload code**: `release_package.py` and `cadence_status.py` only read/write local files.
   Do not add network calls or browser automation that post to the platform.
3. After an authorised manual upload, record the result in `projects/_cadence/published_log.csv` (date, platform,
   channel, project, version, url/video id, master sha256, authorised_by, authorisation_ref).
4. Never use private-account access, bots, purchased engagement or another channel's data. Own-channel analytics
   must be copied manually by the owner from their own YouTube Studio (see §5).

## 2. Cadence target and capacity (model from measured 2026-12-16 data)
- **Target:** 3–5 original videos/week (roadmap) at 1080×1920, 30 fps, 45–65 s story shorts (PoC 22.67 s is the
  validation format). One new track, new cast/voice take per video; ≥85 manual scorecard; automated QA PASS.
- **Measured machine cost per EEVEE episode on Apple M4 (8 GPU cores, 2 Blender chunks):**

| Step | Measured (PoC rev 3) | Notes |
|---|---|---|
| Voice + prosody contour + take selection + tighten + align + captions | ≈ 1–2 min (selected take ≈ 25 s voice pipeline; retries add ~15–25 s each) | `build_poc` **with `--reuse-voice-take` skips re-roll** |
| Cue engine + synth bed/SFX + mix/master | ≈ 10–20 s | procedural own-work |
| Preview render 540×960 @ 8 TAA (680 frames) + QA | 372 s + QA ≈ 10 s | look-dev gate |
| **Final render 1080×1920 @ 16 TAA (680 frames, 750 raw renders incl. dissolves)** | **2230 s ≈ 37 min** | **Bottleneck**; 0.30 frames/s wall with 2 chunks |
| Post (grade, bloom, captions) + encode + final QA | 33 s + ~25 s + ~12 s | ffmpeg H.264/AAC |
| Release package + cadence board | < 10 s | `release_package.py`, `cadence_status.py` |

- **Planning figures:** ~40–45 min machine time for a 22 s episode (the 45–60 s format is ≈ 2–2.5× frames →
  ~80–100 min final render). 3–5 episodes/week = ~4–8 GPU-hours/week → render **one or two overnight batches**;
  previews are cheap (6 min) so all look-dev happens before the overnight final.
- **Levers if the week is tight:** lower final TAA samples 16→12 (≈ −20 % render time, re-run QA; the QA analysis
  itself always downscales, colour/motion metrics stay comparable); reuse a set family/cast types across a story
  arc only if the story allows (no duplicate track per video — music must be new); 2.5D compositor fallback
  (`--renderer compositor`, ~9 fps at 1080p on 9 workers → ~1.5 min for 22 s) is available for draft passes only.
- **Weekly rhythm (3-video week, single operator + LLM/agent assistance):**

| Day | Focus | Output / gate |
|---|---|---|
| Mon | **Story day** — pick 3 ideas from `research/CONTENT_BACKLOG.json`; write script + 3 title candidates; originality/title search; `script_lint` PASS (standard profile) | Scripts + briefs (`EPISODE_BRIEF_TEMPLATE.md`), G1 |
| Tue | **Audio day** — 3 voices (one take each; human/licensed or Piper+prosody), tight/align/captions/cues/mix via `build_poc --skip-render` | `words.json`, `cards.json`, `cues.json`, stems, G2 |
| Wed | **Look-dev day** — sets/cast additions; EEVEE stills (`render_eevee --still ...`); fix previews; after preview QA PASS start overnight final renders (queue `build_poc --reuse-voice-take` per episode or `render_eevee`) | Preview QA PASS, G3; finals queued |
| Thu | **QA + package day** — final QA gate, 24-category manual scorecard ≥85, licence gate, `release_package.py`, `cadence_status.py`; fix-and-rebuild as needed | G4–G7 signed off; release candidates ready |
| Fri | **Publish day (only with recorded authorisation)** — manual upload/schedule, copy `captions.srt` if platform captions wanted, verify playback, fill `published_log.csv`; post 48 h/7 d own-Studio metrics | G8–G10 |
| Mon (next) | **Review** — read own-Studio metrics in `analytics_tracker.csv`; note which hook/title/topic worked; adjust next week's three ideas (craft stays constant) | Weekly review note |

## 3. Episode state machine and gates
`idea` → `script` → `in_production` → `qa_pass` → `release_candidate_not_published` → `published`
(`cadence_status.py` derives the stage from files; `idea/script` come from the backlog JSON).

| Gate | Check | Tool / file | Fail action |
|---|---|---|---|
| **G1 Originality + script** | premise/title not near any existing video (search); `script_lint` PASS (required checks); title lint PASS | `src/tools/script_lint.py`, backlog policy | rewrite idea/title |
| **G2 Voice + licence** | voice is licensed/human (registry row, licence file); captions 100 % read-back; prosody span in reference band if Piper+contour is used | `voice_gen.py`, `captions.py`, `assets_registry.py` | re-take / fix captions |
| **G3 Preview** | preview QA gate PASS (required checks); contact sheet reviewed; camera clearance | `build_poc.py --preview-only` → `qa/preview/report.md` | fix in owning module; re-preview |
| **G4 Final QA** | final QA gate PASS on 1080×1920 master; advisory fails understood | `qa/final/report.md`, `build_report.json` | rebuild (never overwrite a previous version) |
| **G5 Manual scorecard** | 24 categories, weighted ≥85, all ≥65, no critical failures (CF-1…CF-12) | `qa/manual_scorecard.md` | fix lowest categories |
| **G6 Licence gate** | every shipped/manifest file registered & commercial-use OK | `assets_registry.py check --manifest projects/<slug>/assets_manifest.json --json-out projects/<slug>/qa/licence_gate_report.json` | replace/register asset |
| **G7 Release package** | `release_manifest.json` checks all true, checksums verified, package zip hash recorded | `src/tools/release_package.py --project projects/<slug>` | rebuild package |
| **G8 Authorisation** | approval recorded in `projects/_cadence/approval_log.md` | manual | wait |
| **G9 Manual upload** | channel owner uploads, checks playback, sets visibility | manual (Studio) | fix & re-upload as new version |
| **G10 Log + learn** | row in `published_log.csv`; own-Studio metrics in `analytics_tracker.csv` after 48 h / 7 d | `cadence_status.py` | — |

## 4. Commands (from repo root, `.venv/bin/python`)
```bash
# 1) new episode: copy the brief template, write the script, lint it (standard profile = 45–65 s)
.venv/bin/python src/tools/script_lint.py research/poc/poc_script.txt --title "The Keeper Who Lit a Match Without Fire" --json-out projects/poc_lighthouse/work/script_lint.json
# 2) build the PoC end-to-end (EEVEE preview + final + QA + mix); --reuse-voice-take keeps the validated voice take
.venv/bin/python src/tools/build_poc.py
.venv/bin/python src/tools/build_poc.py --reuse-voice-take --eevee-chunks 2 --eevee-samples 16
# 3) licence gate
.venv/bin/python src/tools/assets_registry.py check --manifest projects/poc_lighthouse/assets_manifest.json --json-out projects/poc_lighthouse/qa/licence_gate_report.json
# 4) release-candidate package (never uploads) + zip
.venv/bin/python src/tools/release_package.py --project projects/poc_lighthouse --force
# 5) cadence board (joins backlog, builds, QA, releases, manual publish log)
.venv/bin/python src/tools/cadence_status.py
# 6) tests
.venv/bin/python -m pytest src/tests -q
```
Look-dev before a full render: `src/blender/render_eevee.py --frames … --cards … --out … --w 540 --h 960 --samples 8 --still 15,150,490,650`.

## 5. Private own-channel analytics loop (only after publishing your own videos)
- **Source:** the channel owner's own YouTube Studio / YouTube Analytics (owner-authorised only). Never enter
  reference-channel, purchased or scraped data; never access another account.
- **Record:** one row per video per snapshot (48 h, 7 d, 28 d) in `projects/_cadence/analytics_tracker.csv`:
  views, likes, comments, shares, subs gained, avg view %, avg view duration, swipe-away vs typical, traffic
  (Shorts feed %, Browse %), plus a short note. Week-level summary goes in the weekly review note.
- **Weekly questions (craft constant, topic/title tested):** which hook opening (Why/The/He/How) got the best
  2-second hold in *our own* data; which titles got clicks (CTR only visible in own Studio); which topic families
  held viewers to the twist; where the drop-off sits relative to our structural beats (hook, "You see", tries,
  "Wait…?", mechanism, twist, final image). Update the backlog priorities, not the measured style thresholds.
- **Never** claim retention/CTR/revenue for the reference channel: that remains unobservable (EV-46, `UNKNOWN_AND_UNVERIFIED_FINDINGS.md` §6); all retention notes in research are style estimates.
- **KPI dashboard (own channel):** leading = G1–G7 first-pass rate, mean scorecard, licence-gate pass 100 %,
  approval→publish turnaround; lagging = own views/retention (from own Studio only).

## 6. Risk register for ongoing production
| Risk | Likelihood | Mitigation |
|---|---|---|
| Final render time blocks the week | medium | overnight batches; 12-sample fallback; preview-first; limited shadow-casting lights |
| Synthetic voice fatigue / flatness | medium | prosody contour + take selection; budget a human or premium licensed voice for flagship episodes (`voice_gen.py --engine file`); never clone a real voice |
| Environment detail below high-end 3D | medium | EEVEE sets already at 86/100; reuse library + one detail pass per new set; hero-prop macro shots |
| Object/character contact looks approximate | medium | add interaction props/IK poses in briefs; manual scorecard category 3 tracked |
| Platform policy / disclosure | low–med | truthful synthetic-voice/AI disclosure; no misleading thumbnails/titles; no engagement bait (packaging policy) |
| Copyright/originality slip | low–med | G1 originality search; backlog policy; reference material never used as assets; licence gate |
| Asset licence gap | low | every asset registered before use; licence gate blocks release; OFL attribution kept in description |
| Storage growth (~3–6 GB/project with raw frames) | medium | archive `work/eevee/raw_*` after release; keep master, stems, release zip, provenance |
| Publishing without approval | low (rule) | approval log required; tools have no upload code; `publishing_authorized` remains false until the owner changes it explicitly |

## 7. What Phase 7 has delivered so far (2026-12-16) and what remains
**Done (no publishing):**
- This playbook + gates G1–G10 + weekly rhythm/capacity model.
- `research/CONTENT_BACKLOG.json` — 11 original episode ideas (EP-001 PoC is the release candidate; EP-002…011 are
  original ideas with hook, logline, mechanism, twist, hero object, sets, cast count) + `research/EPISODE_BRIEF_TEMPLATE.md`.
- `src/tools/release_package.py` — builds a hashed, zipped release-candidate package (video, stems, SRT/ASS, cue
  sheet, QA, provenance/licence manifest, metadata with title lint + description + credits, 9:16/16:9 thumbnail
  candidates, manual publish checklist, CHECKSUMS.sha256, release_manifest.json). It never uploads.
- `src/tools/cadence_status.py` + `projects/_cadence/` — cadence board, `published_log.csv`,
  `analytics_tracker.csv` and `approval_log.md` templates.
- PoC release candidate package: `projects/poc_lighthouse/release/` (+ `projects/poc_lighthouse/poc_lighthouse_release_v1.zip`).
- Tests: `src/tests/test_release_package.py` (SRT/cue conversion, package build + checksum integrity, no-upload
  guarantee, cadence board stages).

**Not done / pending the owner:**
- Publishing or scheduling any video (needs explicit recorded authorisation + the owner's own channel login).
- Creating/connecting a channel, uploading captions to a platform, or any external account action.
- Real own-channel analytics (only exist after publishing).
