"""Assemble the verified local delivery package for Midnight Masks (no upload)."""
import hashlib, json, sys, zipfile
from pathlib import Path

P = Path(__file__).resolve().parents[1]
out = P / 'deliverables'; out.mkdir(exist_ok=True)


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


required = [
    'master/midnight_masks_bank_heist_v1.mp4', 'master/midnight_masks_bank_heist_v1_silent.mp4',
    'master/captions.srt', 'master/captions.json', 'master/qa/metrics.json', 'master/qa/phone.jpg', 'master/qa/shots_contact.jpg', 'master/qa/cuts_contact.jpg', 'master/qa/cue_audit.json', 'master/qa/audio_stems.jpg',
    'audio/mix.wav', 'audio/mix_master.wav', 'audio/stems/voice.wav', 'audio/stems/music.wav', 'audio/stems/sfx.wav', 'audio/stems/ambience.wav',
    'script.txt', 'story.json', 'timeline.json', 'beat_sheet.csv', 'bank_heist.blend',
    'PREVIEW_REVIEW.md', 'REFERENCE_COMPARISON.md', 'CREDITS.md', 'TITLES_AND_DESCRIPTION.md', 'RETROSPECTIVE.md', 'README.md', 'EPISODE.md', 'STORYBOARD.md',
    'src/voice_timeline.py', 'src/audio_build.py', 'src/bank_lib.py', 'src/setpieces.py', 'src/shots.py', 'src/build_film.py', 'src/render_film.py', 'src/post_film.py', 'src/qa_film.py', 'src/make_covers.py', 'src/finalize_docs.py',
    'licenses/OFL-Baloo2.txt', 'licenses/piper-en_US-ljspeech-high-MODEL_CARD.txt', 'licenses/piper-voices-README.txt',
]
missing = [x for x in required if not (P / x).is_file()]
if missing:
    print('MISSING', missing); sys.exit(2)
metrics = json.loads((P / 'master/qa/metrics.json').read_text())
if metrics.get('verdict') != 'PASS':
    print('QA_NOT_PASS', metrics.get('verdict')); sys.exit(3)
files = required + [str(p.relative_to(P)) for p in sorted((P / 'master/covers').glob('*.jpg'))]
manifest = {x: sha(P / x) for x in files}
(P / 'master/SHA256SUMS.txt').write_text(''.join(f'{h}  {n}\n' for n, h in manifest.items()))
zip_path = out / 'midnight-masks-city-bank-verified.zip'
with zipfile.ZipFile(zip_path, 'w') as z:
    for x in files:
        z.write(P / x, x, compress_type=zipfile.ZIP_STORED if x.endswith('.mp4') or x.endswith('.blend') else zipfile.ZIP_DEFLATED)
    z.write(P / 'master/SHA256SUMS.txt', 'master/SHA256SUMS.txt')
    z.writestr('DELIVERY_NOTE.txt', 'Midnight Masks — City Bank Heist. Original fiction. Local verified package; not published. Technical QA PASS is not human/artistic approval. See PREVIEW_REVIEW.md for limitations.\n')
print('PACKAGE', zip_path, round(zip_path.stat().st_size / 1e6, 1), 'MB', 'files', len(files))
print(json.dumps({'verdict': metrics['verdict'], 'frames': metrics['frames'], 'seconds': metrics['seconds'], 'lufs': metrics['audio'].get('integrated_lufs'), 'tp': metrics['audio'].get('true_peak_dbtp')}, indent=2))
