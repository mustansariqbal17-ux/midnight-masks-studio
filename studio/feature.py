from pathlib import Path
import direct,sys,json,re,subprocess,tempfile,hashlib
from produce import here,require
direct.schema="""Direct an original 45-55 second animated coastal mystery short from the topic. Return only {"beats":[["shot","mood","English narrator sentence"], ...]} with 12 beats of 10-12 spoken words each. Start with an immediate unexplained signal or danger. Hook on first image, clue, rising physical danger, failed attempt, ingenious action, emotional visible payoff explaining the hook. No generic moral. Match each line to a different shot from its neighbors. Available shots: tower (white lighthouse sweeping light), flash (distant boat flashing lamp), storm (boat near sharp reef), keeper (young woman yellow coat at window), switch (keeper pulls brass lever), lens (keeper cranks gear to restart light), dark (unlit lighthouse), sailor (man in red steering fishing boat), beam (steady lighthouse beam over rocks), harbor (safe fishing boat by town), dawn (sunrise boat), relief (keeper smiles). Mood fear, wonder, resolve or joy. No other people, props, settings or actions. No dialogue. Fiction."""
def main():
    title=sys.argv[1].strip()
    slug=re.sub('[^a-z0-9]+','-',title.lower()).strip('-')[:65]
    require(slug,'need title')
    p=here.parent/'projects'/slug
    require(not p.is_symlink(),'invalid project')
    p.mkdir(exist_ok=True)
    story=p/'story.json'
    if not story.exists():
        for i in range(3):
            try:
                d=direct.ask(title)
                rows=d['beats']
                require(11<=len(rows)<=13 and all(s in 'tower flash storm keeper switch lens dark sailor beam harbor dawn relief'.split() and m in 'fear wonder resolve joy'.split() and 5<=len(l.split())<=19 for s,m,l in rows),'invalid shots')
                require(len(set(x[0] for x in rows))>=7,'need variety')
                story.write_text(json.dumps(dict(title=title,beats=rows),indent=2))
                break
            except (ValueError,KeyError,TypeError):
                if i==2:raise
    d=json.loads(story.read_text())
    require(d['title']==title,'slug collision')
    from coast import make
    sources=[story,here/'coast.py',here/'engine/finish.py',here/'dialogue.py',here/'produce.py',here/'engine/art.py',here/'compare_coast.py']
    digest=hashlib.sha256(b''.join(x.read_bytes() for x in sources)).hexdigest()
    receipt=p/'qa/build.json'
    if receipt.is_file() and '--rebuild' not in sys.argv[2:]:
        saved=json.loads(receipt.read_text())
        if saved['inputs']==digest and all((p/name).is_file() and hashlib.sha256((p/name).read_bytes()).hexdigest()==value for name,value in saved['files'].items()):
            print(p/'master.mp4')
            return
    with tempfile.TemporaryDirectory(dir=p) as tmp:
        work=Path(tmp)
        make(work,d['beats'])
        subprocess.run([sys.executable,str(here/'compare_coast.py'),str(work)],check=True)
        files={str(x.relative_to(work)):hashlib.sha256(x.read_bytes()).hexdigest() for x in work.rglob('*') if x.is_file()}
        (p/'qa').mkdir(exist_ok=True)
        for name in files:(work/name).replace(p/name)
        receipt.write_text(json.dumps(dict(inputs=digest,files=files),indent=2))
    print(p/'master.mp4')
if __name__=='__main__':main()
