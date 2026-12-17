from pathlib import Path
import direct,sys,json,re,subprocess,tempfile,hashlib
from produce import here,require
direct.schema="""Write an original gripping narrated sports short. Output only JSON {"beats":[["shot","mood","line"], ...]}. 12 or 13 shots. Each line 11-13 spoken English words, no labels. Choose a compelling hook, conflict and ending. Select shots from this animation library, maintaining physical continuity: start (red and blue runners crouch), sprint, chase, jump (both clear first hurdle), trip (blue falls over second), down (blue on track), turn (red looks back), reach (red grasps blue hand), lift (red helps blue up), walk (both holding hands), finish (cross together), podium (both celebrate on track). A flash-forward or a flashback is possible. Choose mood fear, resolve, wonder or joy for each. Give runners names, personal stakes, a surprise emotional payoff. Only these two competitors, no other visible props. No dialogue or generic moral.""" 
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
                require(11<=len(rows)<=13 and all(s in 'start sprint chase jump trip down turn reach lift walk finish podium'.split() and m in 'fear wonder resolve joy'.split() and 5<=len(l.split())<=19 for s,m,l in rows),'invalid shots')
                require(len(set(x[0] for x in rows))>=9,'need variety')
                story.write_text(json.dumps(dict(title=title,beats=rows),indent=2))
                break
            except (ValueError,KeyError,TypeError):
                if i==2:raise
    d=json.loads(story.read_text())
    require(d['title']==title,'slug collision')
    from coast import make
    from athletics import draw
    sources=[story,here/'stage.py',here/'athletics.py',here/'race_audio.py',here/'coast.py',here/'engine/finish.py',here/'dialogue.py',here/'produce.py',here/'engine/art.py',here/'compare_coast.py']
    digest=hashlib.sha256(b''.join(x.read_bytes() for x in sources)).hexdigest()
    receipt=p/'qa/build.json'
    if receipt.is_file() and '--rebuild' not in sys.argv[2:]:
        saved=json.loads(receipt.read_text())
        if saved['inputs']==digest and all((p/name).is_file() and hashlib.sha256((p/name).read_bytes()).hexdigest()==value for name,value in saved['files'].items()):
            print(p/'master.mp4')
            return
    with tempfile.TemporaryDirectory(dir=p) as tmp:
        work=Path(tmp)
        make(work,d['beats'],draw,True)
        subprocess.run([sys.executable,str(here/'compare_coast.py'),str(work)],check=True)
        files={str(x.relative_to(work)):hashlib.sha256(x.read_bytes()).hexdigest() for x in work.rglob('*') if x.is_file()}
        (p/'qa').mkdir(exist_ok=True)
        for name in files:(work/name).replace(p/name)
        receipt.write_text(json.dumps(dict(inputs=digest,files=files),indent=2))
    print(p/'master.mp4')
if __name__=='__main__':main()
