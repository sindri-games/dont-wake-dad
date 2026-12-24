"""Tries rounds for one night: rounds.py DAY 'mom=[..] dad=[..]' ... (each in its own copy of the game)."""
import re, subprocess, sys, shutil, os, pathlib
S=pathlib.Path('/tmp/claude-0/s/178921783746/scratchpad'); game=pathlib.Path('/home/user/sindri-games/dont-wake-dad')
day=sys.argv[1]
for k, spec in enumerate(sys.argv[2:]):
    to=S/'try'
    if to.exists(): shutil.rmtree(to)
    shutil.copytree(game, to, ignore=shutil.ignore_patterns('.git','dist','target'))
    p=to/'tools/nights.py'; s=p.read_text()
    at=s.index(f'Night({day},'); end=s.index('\n    Night(', at+5) if '\n    Night(' in s[at+5:] else len(s)
    block=s[at:end]
    for who, stops, first in re.findall(r'(\w+)=(\[[\d, ]+\])(?:@(\d+))?', spec):
        block, n = re.subn(rf'"{who}": \(\[[\d, ]+\], (\d+)\)', lambda m: f'"{who}": ({stops}, {first or m[1]})', block)
        assert n==1,(who,n)
    p.write_text(s[:at]+block+s[end:])
    r=subprocess.run(['python3','tools/scene.py'],cwd=to,capture_output=True,text=True)
    print('---',spec,flush=True)
    if r.returncode: print(r.stderr.strip().splitlines()[-1]); continue
    env=dict(os.environ, WHERE='1', GAME=str(to))
    out=subprocess.run(['/home/user/vardirhq/sindri-engine/target/release/nights','4',day],cwd=to/'tests/runtime',capture_output=True,text=True,env=env).stdout.splitlines()
    print('\n'.join(l[:104] for l in out[2:5]))
