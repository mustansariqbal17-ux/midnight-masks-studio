"""Run a fresh local Claude Code session restricted to the studio race command and file reads."""
from pathlib import Path
from produce import here,require
import sys,os,json,subprocess
bridge=Path.home()/'Library/Application Support/Claude-3p/commandcode-bridge/config.json'
b=json.loads(bridge.read_text())
model=next(m for m in b['models'] if m.get('display_name')=='DeepSeek V4.1 Flash 1214' and m.get('effort')=='max' and m.get('upstream')=='deepseek/deepseek-v4.1-flash')
require(model['ladder'] and all(e=='max' for e in model['ladder']),'Max-only model routing required')
env={k:os.environ[k] for k in ('PATH','HOME','LANG','TMPDIR','USER') if k in os.environ}
env.update(ANTHROPIC_BASE_URL='http://127.0.0.1:'+str(int(b['port'])),ANTHROPIC_API_KEY=b['authToken'],CLAUDE_CODE_EFFORT_LEVEL='max',CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1',NO_PROXY='127.0.0.1,localhost')
cmd=['claude','--bare','-p','--no-session-persistence','--model',model['id'],'--effort','max','--system-prompt',(here/'RACE.md').read_text(),'--tools','Bash,Read','--allowedTools','Bash(./studio/race:*)','Read','--output-format','json']
proc=subprocess.run(cmd,input=sys.argv[1],env=env,cwd=here.parent,text=True,capture_output=True,timeout=850)
res=json.loads(proc.stdout)
print(res.get('num_turns'),res.get('result','')[:1000])
