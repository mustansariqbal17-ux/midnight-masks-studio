# SCRIPT AND STORYTELLING METHODOLOGY

**Evidence base:** faster-whisper transcripts of all 25 sampled E3 videos + 5 format samples; measured in `research/evidence/metrics_all.json` and `aggregates.json`; hooks and structure read directly from transcripts. The reference's stories/scripts are its IP and are **not** reproduced; quoted lines below are short factual examples used as evidence only.

---

## 1. Measured script statistics (E3, n=25)

| Metric | Median | Range |
|---|---|---|
| Words per video | 225 | 112–295 |
| Sentences (Whisper punctuation) | 14 | 9–23 |
| Words per sentence | 15.6 | 10.3–22.3 |
| Words per second (whole video) | 3.71 | 3.34–4.09 |
| Words per second (speech-active) | 3.74 | 3.36–4.11 |
| Pauses > 300 ms | 12 | 6–25 |
| Longest pause | 0.56 s | 0.44–1.08 |
| Speech-active share of runtime | 84.3% | 76.0–89.5% |
| "you see" per video | 1 | 0–2 |
| "you" per 100 words | 1.0 | 0.0–6.9 |
| Question marks | 1 | 0–4 |
| First-sentence length | 14 words | 8–31 |
| Tail after last word | 0.35 s | 0.09–0.75 |
| Duration | 60 s | 34–78 (sample) / 31–78 (catalog) |

**Interpretation:** a 60 s story short is a ~200–240-word monologue at 3.5–3.9 words/s with almost no silence. Rhythm comes from short clauses and punctuation, not pauses. Every sentence must be actable.

## 2. Idea selection (topic lanes observed in E3)
From the 35 catalog titles and 25 transcripts, the reference's stories cluster into:
1. **Money, gambling, betting, cons, lotteries** (tickets, cashiers, horse-race mirror, pachinko window, burglar, mine salting).
2. **Clever old technology / engineering oddities** (earthquake jar, railroad expansion gaps, storm oil, roller-coaster clothoid loop, grave bell, cannonball types, cart with drilled holes, mine salting).
3. **Psychology / perception / brain** (idea zone, time dilation, random numbers, pink prison cell, highway tree instinct).
4. **Weird rules / institutions / places** (job nobody wants in Japan, town button, samurai flying thunder, astronaut toilets, prisoner tunneling into a bank).

**Selection test (derived):** Is there a specific person or group doing a strange concrete thing? Is there a trick, mechanism or rule with a *why*? Is there a payoff/twist? If the title could be a school lesson ("The Science Behind…", "How X Actually Works"), the reference's own data shows weak performance. Prefer a story over an explainer.

## 3. Hook (first 1–3 seconds / first sentence)

### 3.1 Observed hook formulas (from sampled E3 hooks)
| Formula | Examples (short quotes, evidence only) | Share in sample |
|---|---|---|
| **Action + absurd detail** — a named actor does something concrete and odd | "He sawed gaps into a railroad every 39 feet." · "He put a bronze ball in a dragon's mouth, and told the emperor, if this ever falls out, run." · "He dug a tunnel under his prison cell, yet it didn't lead out to freedom." · "He loaded the shotgun with gold and fired it into the walls of a mine." | ~14/25 |
| **Paradox / snapback** | "It's impossible to get fired in Japan, but companies found something way worse." · "Gambling is illegal in Japan, yet there's a gambling hall on almost every street." · "He dug a tunnel under his prison cell, yet it didn't lead out to freedom." | ~4/25 |
| **You-address / hypothetical** | "If every car had a spike on the steering wheel, fewer people would die." · "If you plant a tree beside an empty road, cars will steer right into it." · "If you fall asleep holding two steel balls, you might wake up a genius." | ~4/25 |
| **Challenge / direct observation** | "You just watched two jackpot symbols land, and the third one stopped one-click short." · "How do painkillers know where the pain is?" | ~3/25 |

### 3.2 Triple-hook test (adopted from the kit's hook-writing doc, independently sensible)
Every opening sentence must deliver:
1. **Context immediately** — what this is about (audio + caption + picture all say it).
2. **The lean** — a stat, pain point, absurdity or promise that makes the viewer curious.
3. **The contrarian snapback** — a clause that turns the expectation ("…but companies found something way worse"; "…yet it didn't lead out to freedom"; "…and told the emperor, run.").

**Visual hook rule (observed in all inspected hooks):** frame 0 is already mid-action showing the hook literally; the camera is already moving fast; a second visual beat (reveal, impact, glow, follow-the-object) lands by 2.5 s. Never open on an establishing shot or slow push. Examples measured: VS1Z 0.0–1.2 s (courtier raising ball → whip to dragon mouth); 7dGW 0.0–2.6 s (pickaxe → hole → cutaway); fRiu 0.0–2.3 s (aerial highway → push to driver's face → whip away to city).

## 4. Story skeleton (what nearly every E3 script does)

1. **Hook** — first sentence, action + absurd detail or paradox (≈10–18 words, ~3–5 s).
2. **"You see," context / how it started** — one or two sentences; introduce the person, place and stakes. Often the first words are literally "You see,".
3. **Mockery / doubt (quoted line)** — a rival, boss, crowd or expert mocks the hero or states the conventional wisdom in a short quoted line (mouth-flap + reaction face). In the reference these lines are jokes (hyperbolic comparisons, sarcasm).
4. **Escalation with time markers** — "Weeks later…", "Then one night…", "By July…", "At 15 minutes…". Each beat = one clause = one new visual (often a new composition/set).
5. **"Wait, …?" beat** — the viewer's confusion voiced aloud ("Wait, what's a mirror going to do?"), usually mid-video, resetting attention.
6. **Twist / payoff** — the hero is proven right often with a dark or ironic turn; the biggest spectacle of the video lands here.
7. **Explanation with one everyday analogy** — a second "You see," (or "It's like…") explaining the mechanism; the analogy is shown as its own mini-set/cast (e.g., blowing on soup, catching a falling phone, an elevator button, a car on a hairpin turn).
8. **Final physical image** — a short, concrete, present-tense image that often calls back to the hook; the last word ends the video (tail 0.35 s). **No CTA, no "subscribe", no outro.**

### 4.1 Beat timing template for a 60 s / 225-word script
| Beat | Approx time | Words | Share |
|---|---|---|---|
| Hook | 0–4 s | 12–16 | 6% |
| Context ("You see…") | 4–12 s | 30–40 | 16% |
| Setup + mockery | 12–22 s | 35–45 | 18% |
| Escalation 1 | 22–32 s | 35–45 | 18% |
| "Wait…?" turn | 32–37 s | 18–24 | 9% |
| Twist / spectacle | 37–47 s | 35–45 | 18% |
| Explanation/analogy | 47–54 s | 22–28 | 11% |
| Final image | 54–60 s | 10–14 | 5% |

## 5. Language style (observed)
- **Present tense** for the story ("He grabs", "He sits", "A hand slides over cash").
- **Second person "you"** where it puts the viewer inside the scene; median only 1 per 100 words, but some videos use 4–7 (the explainer-flavoured ones — low performers used more "you": 3.0 vs 1.15 per 100 words).
- **Specific numbers** everywhere ("39 feet", "82 holes", "30 cm", "a million dollars", "10 years") — numbers make it real and are spoken/visualised.
- **Short declarative sentences** (median 15.6 words) mixed with fragments for rhythm ("Not the lock. The hinges.").
- **One joke every ~10 s** in top videos: hyperbolic comparisons, absurd literal visual gags, sarcastic quoted lines.
- **Quoted dialogue** used sparingly (one or two lines) to create character voices, mouth flaps and reactions.
- **Rule of "actable":** every clause must contain a verb a character can perform or a thing the camera can show. Abstract sentences ("the economy was unstable") must be rewritten as physical images ("the price of bread doubled overnight").

## 6. Converting abstract concepts into physical visuals
| Concept | Physical device observed/derived |
|---|---|
| A mechanism/rule | show it working inside a cutaway set: gears, levers, clocks, rulers, flow arrows |
| A statistic/amount | visual metaphor: piles, crowds, stacks, money rain, huge sign with number |
| A law/abstract constraint | a labelled physical prop (a box, a door plate, a rulebook, an alarm lever) |
| Time passage | clocks, calendars, day/night lighting shift, seasons in the same frame |
| Cause and effect | chain reaction in one continuous camera move (action A → object B hits C → result) |
| "It's like…" analogy | a miniature analogy set with its own cast performing the comparison literally |
| A paradox | two contrasting physical states side by side in one frame or matched action |
| An internal state (fear, doubt) | reaction face, sweat drop, shrink/backing away, held prop tremble, shadow stretch |

## 7. Script-to-animation planning method (for original stories supplied by the user)
1. **Intake:** original story or topic from the user + research/fact-verification notes + copyright check (own words only).
2. **Title pass:** generate 3 title candidates using the hit patterns ("The [specific object] That [did something impossible]", "Why [perfect thing] Doesn't Work", "The [job/place/rule] Nobody [expected]", "Why [group] [did odd thing]", "The [X] That Breaks [a law/rule]"); run the school-lesson test; pick the most concrete and impossible-sounding.
3. **Draft script** to 170–240 words in present tense; mark sentence types (hook, context, quote, escalation, wait, twist, analogy, final image).
4. **Actability pass:** rewrite every clause as `[WHO] does [VISIBLE VERB] with [OBJECT]`; reject/abstract sentences.
5. **Beat sheet:** table of `beat | words | target time (cumulative words / 3.7) | shot idea | camera move | set | cast | FX | SFX`.
6. **Word budget check:** count words; target duration = words/3.7 (+0.35 s tail). Trim or expand to hit 45–65 s.
7. **Voice generation** (see VOICE_PRODUCTION.md) → silence-trim → word timestamps.
8. **Shot list generation** from word timestamps: align each beat/clause to actual word times; every clause gets action + camera + expression; every ~1.5–2.2 s a new composition.
9. **Cast + set list:** 2–5 principals, extra types, 3–6 sets, 1 analogy set, hero props, 2–6 signs.
10. **Storyboard/animatic:** 1–2 panels per shot with the matching caption word; check hook frames 0–3 s and final 3 s first.
11. **Production** per PRODUCTION_ARCHITECTURE.md; **QA** per QUALITY_ASSURANCE.md.

## 8. Original example outline (for the PoC; not based on any reference story)
**Title candidates:** "The Keeper Who Lit a Damp Match" / "Why Lighthouse Keepers Used One Match" / "The Keeper Who Burned a Lens With a Wet Match".
**Hook (≈13 words):** "The keeper's last match was soaking wet, and a ship was heading for the rocks."
**Context:** "You see, the storm had knocked out the harbour lamp, and the only spare match had fallen in a bucket."
**Escalation:** he tries to strike it three times; each failure is a beat (close-up of damp match, frustrated brow, ticking clock, ship's lantern approaching).
**Wait beat:** "Wait — how do you light a match without fire?"
**Twist/payoff:** he angles the fresnel lens to focus the distant lightning glow (or lamp flicker) onto the match's phosphorus tip — a bright point ignites, the lamp blazes, the ship turns away.
**Analogy:** "It's like burning a leaf with a magnifying glass."
**Final image:** the lamp beam sweeps over the sea, the ship safe, the wet match struck at last with a spark; cut on the word.

## 9. Narrative QA checklist
- [ ] Hook delivers context + lean + snapback in the first sentence; frame 0 shows it happening; second visual beat by 2.5 s.
- [ ] One clear protagonist/actor, one problem, one trick/twist, one payoff.
- [ ] At least one quoted line and one "You see" explanation; everyday analogy shown physically.
- [ ] Every clause actable; numbers concrete; present tense; 170–240 words; 3.4–3.9 words/s.
- [ ] A new visual/composition every ≤2.2 s; escalation beats clearly distinct.
- [ ] Ending is the biggest spectacle + reaction/ironic sign; tail ≤0.5 s; no CTA.
- [ ] Originality: no copied sentences, characters, names or gags from the reference or other creators.

---

## 10. Audit addendum: CTA frequency, looping, "You see" placement (2026-12-15)
Evidence: `research/evidence/script_addendum.json` (`analysis/audit_addenda.py`) over the 25 E3 transcripts.
- **CTA frequency:** strict CTA phrase regex (subscribe, smash that, hit the bell, comment below, in the comments, follow me/us, share this, link in bio/description, check out my channel, notification): **0 phrases in 25 videos → 0% of videos carry a CTA**. (Loose single-word counts like "like" (16) and "bell" (4) are ordinary narration: "like a mirror", "grave bell".)
- **"You see":** present in **21/25** videos; first occurrence position median **0.14** of the transcript (range 0.04–0.90) → usually very early as the context hinge, sometimes at the explanation turn.
- **Looping:** mean |first frame − last frame| on 0–255 scale: median **71.9** (range 28.1–93.3) → the first and last pictures are clearly different; **the channel does not build seamless frame-loops**; instead the last line verbally calls back to the hook.
- **Exclamation marks:** median 0 per transcript — delivery energy comes from pitch movement and pacing, not exclamation-heavy writing.
- **Script tools:** `src/tools/script_lint.py` operationalises the rules (word budget, duration band, hook length, CTA ban, title tests, quoted-line/numbers/abstract-word advisories; profiles `standard` 45–65 s and `poc` 15–30 s).

## 11. Audit addendum — checklist terms (2026-12-15)
- **Conflict:** introduced in the hook or first escalation as a rival, a rule, an obstacle or a ticking clock; the **opening visual action** is frame 0 already mid-action showing the hook literally.
- **Curiosity gaps / suspense:** the hook poses a question the viewer cannot answer; the "Wait…?" beat voices confusion and resets it; **escalation** with time markers and two or three rising complications builds suspense.
- **Emotional progression:** curiosity → doubt/mockery → tension → surprise → satisfaction/payoff. **Humor placement:** roughly one joke per 10 s, typically in mockery lines or hyperbolic comparisons.
- **Explanation methods:** physical — cutaway/mechanism tour, hero demonstration, labelled metaphor props, analogy set, camera dive.
- **Payoff, twist, ending structure:** twist/payoff at ~70–80% of the runtime; ending = final physical image + reaction/ironic sign, cut ~0.3 s after the last word. **Looping:** verbal callback, not a frame-loop (audit: first-vs-last frame diff median 71.9/255). **CTA frequency:** 0 (audit: 0 CTA phrases in 25 videos, `research/evidence/script_addendum.json`).
