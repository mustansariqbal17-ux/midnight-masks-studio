"""Create or check a production evidence log without overwriting existing work."""
import argparse
import re
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('action', choices=['init','check'])
parser.add_argument('folder', type=Path)
args = parser.parse_args()
manual = Path(__file__).with_name('SHORTS_MASTER.md').read_text()
steps = re.findall(r'^([0-9]+\. [^.]+)\.', manual, re.M)
if len(steps) != 19:
    raise SystemExit('Review manual numbering before proceeding')
log = args.folder / 'EPISODE.md'
if args.action == 'init':
    args.folder.mkdir(parents=True, exist_ok=True)
    with log.open('x') as out:
        print('# Episode evidence —',args.folder.name,file=out)
        print('Add a file path and finding or a specific exclusion reason after each dash. Mark [x] when verified.\n',file=out)
        for step in steps:
            print('- [ ] '+step+' — ',file=out)
else:
    lines = log.read_text().splitlines()
    missing = []
    seen = set()
    for step in steps:
        prefix = '- [x] '+step+' — '
        entries = [line[len(prefix):].strip() for line in lines if line.startswith(prefix)]
        if len(entries)!=1 or len(entries[0])<12 or entries[0] in seen:
            missing.append(step)
        else:
            seen.add(entries[0])
    # Confirm evidence paths for full episodes, not one-off diagnostics.
    import csv
    reference=args.folder/'REFERENCE_COMPARISON.md'
    if not reference.is_file():
        missing.append(reference.name)
    else:
        body=reference.read_text()
        with Path(__file__).with_name('archive').joinpath('library.csv').open() as source:
            matched={r['id'] for r in csv.DictReader(source) if r['id'] in body}
        if len(matched)<3:
            missing.append('three distinct archive IDs in '+reference.name)
    preview=args.folder/'PREVIEW_REVIEW.md'
    if not preview.is_file() or not preview.read_text().strip():
        missing.append(preview.name)
    if missing:
        raise SystemExit('Incomplete or repeated evidence for '+', '.join(missing))
    print('19 entries documented. Media quality and evidence still require review.')
