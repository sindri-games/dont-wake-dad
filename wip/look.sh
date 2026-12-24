# look.sh dir WxH "steps" [crop l,t,r,b] name1 name2 ... : play, then lay the named pictures side by side in $S/looks/dir.png
S=/tmp/claude-0/s/178921783746/scratchpad
dir=$1; size=$2; steps=$3; shift 3
mkdir -p $S/looks/$dir; rm -f $S/looks/$dir/*.png
cd /home/user/sindri-games/dont-wake-dad
timeout 100 /home/user/vardirhq/sindri-engine/target/release/sindri play run . --size $size --shots $S/looks/$dir --steps "$steps" 2>&1 | grep -v ' shot \| at (\|^  board' | tail -4 | cut -c1-400
python3 - $S/looks/$dir "$@" <<'P'
import sys
from PIL import Image
names=sys.argv[2:]; crop=None; per=99
if ',' in names[0]: crop=[int(v) for v in names.pop(0).split(',')]
if names[0].isdigit(): per=int(names.pop(0))
ims=[Image.open(f'{sys.argv[1]}/{n}.png').convert('RGB') for n in names]
if crop: ims=[i.crop(crop) for i in ims]
w,h=max(i.width for i in ims)+8,max(i.height for i in ims)+8
per=min(per,len(ims)); rows=(len(ims)+per-1)//per
out=Image.new('RGB',(w*per,h*rows),(90,0,90))
for k,i in enumerate(ims): out.paste(i,(k%per*w,k//per*h))
out.save(sys.argv[1]+'.png')
P
