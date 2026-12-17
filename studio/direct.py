"""One-brief supported graphic films. Claude Code outputs inert JSON only."""
import argparse,json,os,re,subprocess,tempfile,shutil,time,sys,hashlib
from pathlib import Path
from produce import validate,make,here,require
from engine.block import block
schema="""Choose cartoon direction. Reply only JSON with these keys, selecting one option per field. set: court/park/dusk/kitchen/workshop. item: ball/melon/star/planet. ending: catch/bonk/escape. side: left/right. shirt: red/teal/violet/blue. Choose integer frame timings release 25-50, bounce 60-80, finish 98-120. All actions are toss, floor bounce, then ending. If incompatible return {"unsupported":true}."""
def ask(brief,fix=''):
    bridge=Path.home()/'Library/Application Support/Claude-3p/commandcode-bridge/config.json'
    b=json.loads(bridge.read_text())
    model=next(m for m in b['models'] if m.get('display_name')=='DeepSeek V4.1 Flash 1214' and m.get('effort')=='max' and m.get('upstream')=='deepseek/deepseek-v4.1-flash')
    require(model['ladder'] and all(e=='max' for e in model['ladder']),'Max-only model routing required')
    env={k:os.environ[k] for k in ('PATH','HOME','LANG','TMPDIR','USER') if k in os.environ}
    env.update(ANTHROPIC_BASE_URL='http://127.0.0.1:'+str(int(b['port'])),ANTHROPIC_API_KEY=b['authToken'],CLAUDE_CODE_EFFORT_LEVEL='max',CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1',NO_PROXY='127.0.0.1,localhost')
    cmd=['claude','--bare','-p','--tools','','--no-session-persistence','--model',model['id'],'--effort','max','--system-prompt',schema]
    with tempfile.TemporaryDirectory() as td:
        proc=subprocess.run(cmd,input='Brief: '+brief+fix,env=env,cwd=td,text=True,capture_output=True,timeout=155)
    if proc.returncode:
        raise RuntimeError('Claude Code did not return a scene. Verify local Max gateway availability or use QUICK.md.')
    output=proc.stdout.strip()
    if len(output)>2000:raise ValueError('compact JSON only')
    return json.loads(output[output.index('{'):output.rindex('}')+1])
def main():
    a=argparse.ArgumentParser();a.add_argument('slug');a.add_argument('brief');a.add_argument('--preview',action='store_true')
    args=a.parse_args()
    require(re.fullmatch('[a-z0-9][a-z0-9_-]{0,60}',args.slug),'use a simple slug')
    folder=here.parent/'projects'/args.slug
    require(not folder.is_symlink(),'do not use symlink folders')
    folder.mkdir(exist_ok=True)
    source=folder/'scene.json';brief=folder/'brief.txt'
    require(not any((folder/k).is_symlink() for k in ['brief.txt','scene.json','direction.json']),'invalid project links')
    if brief.exists():require(brief.read_text()==args.brief,'choose a new slug for a new brief')
    else:
        require(not list(folder.iterdir()),'use a fresh project directory')
        brief.write_text(args.brief)
    if not source.exists():
        start=time.monotonic();fix=''
        for attempt in range(2):
            try:
                plan=ask(args.brief,fix)
                require(isinstance(plan,dict),'return a direction object')
                if plan.get('unsupported'):raise SystemExit('Use studio/QUICK.md or studio/SHORTS_MASTER.md for a different action.')
                d=block(plan)
                (folder/'direction.json').write_text(json.dumps(plan,indent=2))
                require(d['frames']==150 and not d.get('lines'),'expected silent 150-frame scene')
                validate(d);break
            except (ValueError,KeyError,TypeError,IndexError) as ex:
                if attempt:raise
                fix='\nCorrect this schema issue: '+str(ex)[:100]
        print('Scene ready in',round(time.monotonic()-start,1),'seconds',flush=True)
        source.write_text(json.dumps(d,indent=2))
    make(source)
    if not args.preview:make(source,True)
if __name__=='__main__':
    try:main()
    except subprocess.TimeoutExpired:
        raise SystemExit('No model result after 155 s. Keep Max, use QUICK.md and write the scene in small tracks.')

