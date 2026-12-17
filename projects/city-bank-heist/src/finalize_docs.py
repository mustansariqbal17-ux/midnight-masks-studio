"""Inject decoded final QA numbers into README/EPISODE after qa_film has run."""
from pathlib import Path
import json
P = Path(__file__).resolve().parents[1]
q = json.loads((P / 'master/qa/metrics.json').read_text()); a = q['audio']; c = q['captions']
snap = f"""- **Final decoded QA: {q['verdict']}** — `{q['frames']}` frames decoded / expected `{q['expected_frames']}`, `{q['seconds']}` s, {q['width']}×{q['height']}, {q['fps']} fps, {q['codec']}; {q['black_frames']} black frames; {q['near_duplicate_pairs']} near-duplicate pairs; {q['active_pairs_pct']} % active transition pairs; median proxy luma {q['luma_median_0_255']}/255.
- **Audio in final encode:** {a.get('integrated_lufs')} LUFS integrated, LRA {a.get('lra_lu')} LU, true peak {a.get('true_peak_dbtp')} dBTP, {a.get('codec')} {a.get('sample_rate')} Hz {a.get('channels')} ch.
- **Captions:** {c['cards']} cards, {c['coverage_pct_of_runtime']} % runtime coverage, {c['min_card_seconds']}–{c['max_card_seconds']} s per card, timing and ordering valid = {q['checks']['captions_valid']}.
- **Per-shot proxy motion:** """ + '; '.join(f"{s['index']:02d} {s['shot']} {s['median_changed_pct']}% med / {s['active_pairs_pct']}% active" for s in q['shots']) + f""".
- **Largest decoded picture changes (s, mean luma delta proxy):** {q['largest_picture_changes_s'][:12]} — these include the designed cuts plus the stamp/box reveals.
- **Failed checks:** {[k for k, v in q['checks'].items() if not v]}.
- **Evidence files:** `master/qa/metrics.json`, `master/qa/phone.jpg`, `master/qa/shots_contact.jpg`, `master/qa/cuts_contact.jpg`, `master/qa/cue_audit.json`. QA is an automated file/technical gate plus still-frame review — not an independent human artistic sign-off.
"""
r = P / 'README.md'; s = r.read_text()
if '<!--FINAL_QA-->' in s: s = s.replace('<!--FINAL_QA-->', snap)
else:
    i = s.find('## Verification snapshot'); j = s.find('## Licences & disclosure')
    if i >= 0 and j > i: s = s[:i] + '## Verification snapshot\n\n' + snap + '\n' + s[j:]
(P / 'master/qa/README_SNAPSHOT.md').write_text(snap)
r.write_text(s)
print('docs finalized', q['verdict'], q['frames'], a.get('integrated_lufs'), a.get('true_peak_dbtp'))
