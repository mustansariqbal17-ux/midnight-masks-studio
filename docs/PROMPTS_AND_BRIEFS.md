# Prompts, director schema & production briefs

This file preserves the creative/engineering brief and the exact class of prompt used for the included film. It contains no secrets, account details or private reference material.

## The owner’s brief (paraphrased for public reproducibility)

> Make a city-bank-robbery video. Make it ultra-realistic and the same quality as Ricks Clips. Do not use other AI models.

The first part was translated into an original 9:16 cinematic heist story with a twist. “Same quality” was interpreted as craft targets: a fast in-action hook, a specific trick, dense 3D sets, filmic light, moving camera, readable props, Foley and a final callback — **not** copying the reference channel’s story, characters, wording, footage, voice, music or assets. “Do not use other AI models” was enforced: only the configured local **DeepSeek V4.1 Flash 1214 Max** generated creative text; all visuals/audio used local procedural tools.

A later owner request was to publish the complete setup publicly so an agent can install it and rebuild or make a new film. That is this repository.

## Included film — successful director schema

The first, longer request timed out after 155 s. The compact retry that returned the included 12 beats/144 words used this system schema (model/effort forced by the local bridge; no fallback):

```text
Return ONLY JSON {"title":"5-10 word hook title","beats":[["shot","mood","line"],...]}.
Write 12 beats, each line 11-14 spoken English words.
Original 50-second heist short: masked crew cracks City Bank's vault at midnight but ignores the cash.
They want one yellow deed from safe-deposit box seven: the bank president forged a signature to seize the
hero's family bakery and hid the original in his own vault. They leave every dollar, take the deed, stamp it
with the bank's own seal; by sunrise the bank is the family bakery. Hook first. Include "You see," once and a
"Wait" question at the reveal. Present tense, concrete, clever, no stage directions.
Shots, 11+ distinct, no adjacent repeats: skyline approach lobby guard vault_door vault_cash cash_skip box7
deed drone flashback forged_mark stamp sunrise bakery.
Mood: tense sly wonder resolve joy.
```

Brief sent with it (not a hidden prompt):

```text
City bank robbery. Ultra-cinematic realistic 3D short. Crew ignores the cash to steal back a forged deed.
```

The exact returned object is [`../projects/city-bank-heist/story.json`](../projects/city-bank-heist/story.json). Do not regenerate it for an exact rebuild; the narration/timeline in the repo is the approved take.

## New film — supported generic director schema

`scripts/deepseek_story.py` uses a broader version for a new subject:

```text
You direct an original vertical animated Short. Return ONLY JSON
{"title":"...","logline":"...","beats":[["shot","mood","English narrator line"],...]}.
Write 12 beats, each line 11-14 spoken words, 140-175 words total.
Build an immediate visual hook, one fair clue, a reversal, a physical mechanism and a final image that
calls back to the opening. No greetings, CTA, titles copied from anyone, or reference-channel characters.
All content must be original. Use present tense and concrete, actable clauses.
mood must be one of: tense, sly, wonder, resolve, joy.
Shot IDs must be short strings chosen by you for this brief; keep each shot different from its neighbours
and make the list producible as 12 moving 3D scenes. This is fiction; if a factual premise is claimed,
say so in the logline. No legal/medical advice.
```

Call:

```bash
.venv/bin/python scripts/deepseek_story.py --brief "OWNER'S BRIEF" --out projects/<slug>/story.json
```

The helper uses `studio/direct.py`, which selects only the bridge model displayed as **DeepSeek V4.1 Flash 1214** with **effort max** and upstream `deepseek/deepseek-v4.1-flash`. It stops on failure; never substitute another provider/model.

## Midnight Masks story/visual brief that was used

- **Audience/format:** phone-first vertical viewers, English, ~40–55 s, 30 fps, 9:16, narrated, captioned.
- **Genre:** original heist crime-fiction, no real bank/person/law; nobody is hurt.
- **Hook:** four masked robots/crew at an open City Bank vault, ignoring mountains of cash.
- **Trick:** the crew wants one original deed in safe-deposit box 7, hidden there after a forged foreclosure.
- **Mechanism:** the bank's own seal/vault stamp makes the true deed official; they leave every dollar behind.
- **Pivot:** “Wait, is that the original deed the bank president swore was lost?”
- **Payoff:** by sunrise, City Bank is Mara's Bakery; the round vault door becomes the walk-in freezer.
- **Look:** night rain, gold/teal neon, marble lobby, brass deposit boxes, teal seal, sepia flashback, peach sunrise, cream bakery; AgX filmic CGI.
- **Sound:** dry synthetic narration, 96 BPM noir/spy score → F-major bakery theme; rain, metal, paper, stamp, neon, register, birds.

## Prompt safety/privacy

- Do not include API keys, auth tokens, private reference transcripts, personal data or account details in prompts.
- Do not ask a model to imitate a living person's voice or copy a creator's copyrighted script/characters.
- The director output is treated as a draft; it is validated, staged, and reviewed locally. The final film is fiction; any factual claim would need sourcing before publication.
