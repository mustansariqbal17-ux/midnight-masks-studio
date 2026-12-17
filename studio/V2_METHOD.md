# Lantern & Ink • Directing and engineering standard

Apply to every new animation in this project. Follow the latest owner brief. A named channel is a reference for storytelling, staging and craft. Develop original characters, scripts, voices, compositions, palettes, branding and assets. Never extract reference media into an output. The original creator’s production software is unknown.

## Historical implementation

Read studio/resources/last_ice_v2 for reusable source. Past renders and scene files were retired. Adapt paths to a new project and validate against new frames and audio.

| Files | Read for | Adaptation test |
|---|---|---|
| film.py, harbour.py | Mesh helpers, Seller.pose, root transforms, expressions, parented props, set dressing, shots and pose(t). | Produce a new cast, a new location and a distinct silhouette for every major action. |
| action.py | step, direction and animate_scenery coordinate gaze, feet, gloves, weight, grip targets, focus and the time of day. | Rebuild actions from the new verbs and real targets. Test with the camera locked. |
| look.py | Object material slots on shared meshes, surface noise, bumps, actor edge shading, directional sun, rim, fill, world gradient and focus. | Check faces, shadows and tactile surface differences under at least two lighting states. |
| constraints.py, jumps.py | Object-local distance and within-shot wrist displacement. | Derive contact shapes from the new props, check both gaps and penetration, and inspect the highest displacement frames. |
| voice.py, align.py, sound.py | Local voice, read.wav timing, word anchors, Kenney CC0 samples, original score and mix. | Replace every line, time cue and sound event. Preserve licenses. |
| bake.py, run.sh, validate_blend.sh | Scripted animation, editable keyframes, render and reopen checks. | Keyframe every animated channel including visibility, focus and material changes. Test the saved scene independently. |
| finish.py, verify.py, compare.py, review.py, side_by_side.py | Caption timing, optical grade, native decode, optical flow and review. | Replace all old shot names, dates, counts, paths, word exceptions, ending frames and comparison partners. |

**Do not run rebuild.sh in V2.** It replaces outputs. Inspect its order. V2 is a bespoke film. It assumes two sellers, 23 shots, 1,235 frames, exact cue times, named projects, fixed syllable corrections and specific props. Even the camera and glove logic use shot indices. Copy only reusable components to a fresh projects/<slug> directory. Use a new timeline with stable shot IDs. Resolve paths relative to the new project. Isolate output from old renders. Never inherit cached frames across geometry, camera, timing or lighting changes.

## What V2 changed and why

Review these moments muted. For each, explain the cause and the visible consequence before choosing the new episode’s equivalent.

- 0–2.29 s. Separate ice, hinged flaps, bound hem and hand targets replaced vague wrapping. The fruit moved out of the sweep. A glove releases one corner before lifting another. Inspect the front, side and overhead views for intersections.
- 2.29–4.48 s. The rival takes two planted steps, bends, lifts a fist and recoils in laughter on an open pier. The camera follows the feet and torso before closing on the expression. Use anticipation, contact, overshoot, recovery and a readable hold.
- 4.48–7.64 s. A dip precedes a flick. The token spins and follows a parabola into a keyed bounce with timed impacts. Preserve position and velocity across cuts. Give light and heavy objects different acceleration responses and settling times.
- 7.64–14.18 s. The overhead view follows two blocks lowered at different times, then cuts wide to the stall and harbor. Rails, hull trim, moving wake, birds, flag and shore layers supply scale. Introduce a new view when the audience needs new information.
- 14.18–24.60 s. The clock establishes elapsed time. The rival’s eyes lead the reaching hand. A puddle suggests an incorrect conclusion. Trace it back to its source and show the drop emerge. Distinguish foreground evidence from background detail through contrast and depth of field.
- 24.60–32.97 s. The slope motivates the roll. The wool push-in motivates a scale change into moving air pockets. The bell swings under warmer light. Use diagrams only when they answer a story question.
- 32.97–41.17 s. The rival reacts to the warm drink. The scarf opens clear of both cups. Hands follow curved paths to the chips, the glasses receive them in sequence, the token changes owner and the toast lands on a clink. Check the first and last frames of each grip. Avoid snapping between mutually exclusive poses.

V2 used real EEVEE lighting in place of Workbench studio light. Wood grain, fabric, metal, ice, water, bulbs, sky, depth of field and contact shadows distinguish materials and depth. The final pass moderated saturation, added short time transitions, aligned 75 caption cards, separated voice, effects and music, and mixed the ferry, footsteps, coin, bell and ice to physical events.

## Production loop for every new film

1. Choose one surprising action, one consequence, a mistaken explanation, a visible clue, a reversal and a final visual payoff. Write the ending first. Verify factual claims from reliable sources. Label invented stories as fiction. Use a brisk natural read and leave time for the reveal.
2. Make a beat sheet and asset register. Record for each shot its frame interval, words, purpose, actor, emotion, gaze, starting pose, verb, prop ID, owner before and after, target in local space, contact and release frames, lighting, camera start/end, transition, cue and continuity. Use half-open frame ranges and one master clock.
3. Record new narration locally, trim, align and manually verify words. Derive duration and frame count from the actual read. Render at 9:16, 30 fps, 540×960 for blocking, 1080×1920 for delivery unless directed otherwise. Build an animatic before polishing. Check it silent without captions and in fixed-camera action inserts.
4. Block the silhouette and line of action before adding detail. Plant support feet. Track pupils before head turns, then shoulders, hips and hands. Stage two-person reactions with different timing. Constrain reach from shoulders. If unreachable, step or lean. Control wrist orientation, fingers and ownership. During release retain velocity. Model collisions, supports and shadows. Keyed mechanics are acceptable when convincing. Label approximations honestly.
5. Give each location foreground, activity, distant landmarks, material variation and a coherent light direction. Use practical lights and shadows to reinforce the plot. Make the setting respond to events. Test for clipping around roofs, hands, faces and foreground objects. Use wide geography, inserts, reaction angles and purposeful changes of scale. Hold still during critical contact. Avoid a continuous zoom or identical camera presets.
6. Use natural caption groups, often one or two words, with a contrasting outline. Start around two-thirds height. Inspect actual glyph bounds on each active frame against eyes, hands, the reveal and platform controls. Recompose before relocating text. Preserve a clean silent cut. Build original or licensed sound layers, sync impacts within one frame, lower the score under speech and check the encoded audio. Aim near −14 to −16 LUFS with peak headroom.
7. Decode every exported frame. Check expected frame count, dimensions, fps, audio sync, black and repeated frames, flashes, continuity, camera clearance, planted-foot drift, reach, object overlap, release and subtitle readability. Inspect every cut and the six frames on either side of each important contact. Report the worst examples with frame numbers and images. Check the reopened blend against raw renders from each lighting state. Test deliberate failures such as missing prop, frozen arm, incorrect actor, broken grip, stale render and wrong camera. Fail builds on real errors and retain the reports. Never weaken thresholds, add meaningless motion or label untested checks as passed.
8. Compare with the local reference archive using the same analysis settings. Study QlDPMzGmYac for scale and a deadline, 7xS87iActkU for geographic changes, and Mz72MuPgnGY for conflict and consequence. Compare equivalent story beats as well as elapsed time. V2 median moving area reached 43.0% versus 30.8% in V1 and 36.6–48.7% in these references. Its camera-speed proxy reached 14.8 versus 6.1–6.5. Use calmer holds and stronger actor animation. Optical flow includes parallax. No percentage proves good acting. V2’s 585 glove checks use simplified bounds. Its cloth, droplets and ice pieces are keyed, and limbs can stretch. Improve these limitations.
9. Deliver master, silent cut, SRT, script, beat sheet, source scripts, editable packed blend, sound stems, licenses, storyboard, test logs, comparison and a verified source archive. Report unresolved defects, failed or skipped checks and actual spend. Keep publication separate. Never publish, buy assets, change security permissions or spend API credits without owner permission.

After each film, record a concise retrospective in its own project. Preserve reusable fixes with regression tests. Separate one-off creative choices from stable methods. Never claim an independent human review unless it happened.
