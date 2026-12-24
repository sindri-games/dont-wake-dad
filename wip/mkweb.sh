set -e
S=/tmp/claude-0/s/178921783746/scratchpad; P=/home/user/vardirhq/engine-752/crates/sindri-player/pkg
rm -rf $S/web; /tmp/sindri-export-752 /home/user/sindri-games/dont-wake-dad $S/web --build-id preview | tail -1
mkdir -p $S/web/pkg/webgl
cp ${P}-raw/sindri_player.js ${P}-raw/sindri_player_bg.wasm $S/web/pkg/; cp $P/webgl/sindri_player.js $P/webgl/sindri_player_bg.wasm $S/web/pkg/webgl/
python3 - $S/web/index.html <<'P'
import sys,re
p=sys.argv[1]; s=open(p).read()
s,n=re.subn(r'\s*<base href="[^"]*">','',s); assert n==1
t="<title>Don't Wake Dad</title>"; assert t in s, re.search('<title>.*',s)
s=s.replace(t,t+'\n  <meta name="claude:search" content="A 3D stealth game set in the last nights before Christmas. Open a door of the advent calendar, pick one of three children, tiptoe through a dark cartoon house, shake the presents and get back to bed without waking Dad, being seen by Mom and her torch, being heard by the rabbit baby monitors, meeting Grandma on the sofa, annoying the robot vacuum cleaner or being caught out when the lights come back on after a power cut. Played with one thumb on a phone or with a keyboard. Also known as a sneaking game, an advent calendar game or a hide and seek game.">')
open(p,'w').write(s)
P
