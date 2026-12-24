"""Somebody in some poses, from all sides: figure.py who out.png "Pose[:mood]" ... [--yaw a,b,c] [--size WxH] [--near]"""
import json, math, pathlib, subprocess, sys, tempfile
sys.path.insert(0,'/home/user/sindri-games/dont-wake-dad/tools')
import family, scene, glb
from poses import pose
from scene import entity, light, model, JOINTS
from PIL import Image
args=[a for a in sys.argv[1:] if not a.startswith('--')]; opt=dict(a[2:].split('=',1) if '=' in a else (a[2:],'1') for a in sys.argv[1:] if a.startswith('--'))
who,out,*poses_=args
yaws=[float(v) for v in opt.get('yaw','-60,-90,180,30').split(',')]
def q(rx,ry,rz):  # as `turned` in person.decay
    h=math.pi/360; sx,cx,sy,cy,sz,cz=math.sin(rx*h),math.cos(rx*h),math.sin(ry*h),math.cos(ry*h),math.sin(rz*h),math.cos(rz*h)
    return [sx*cy*cz-cx*sy*sz, cx*sy*cz+sx*cy*sz, cx*cy*sz-sx*sy*cz, cx*cy*cz+sx*sy*sz]
def tipped(z): h=math.radians(z)/2; return [0,0,math.sin(h),math.cos(h)]
def swung(x,z):
    a,b=math.radians(x)/2,math.radians(z)/2; return [math.sin(a)*math.cos(b),math.sin(a)*math.sin(b),math.cos(a)*math.sin(b),math.cos(a)*math.cos(b)]
def bowed(y,z):
    a,b=math.radians(y)/2,math.radians(z)/2; return [-math.sin(a)*math.sin(b),math.sin(a)*math.cos(b),math.cos(a)*math.sin(b),math.cos(a)*math.cos(b)]
made=family.models(); S=pathlib.Path(tempfile.mkdtemp()); (S/'assets/models').mkdir(parents=True); (S/'assets/shaders').mkdir()
tris=0
for name,toy in made.items():
    if name.startswith(who+'-'):
        toy.write(S/'assets/models'/f'{name}.glb', family.PAINT, name, None); n=sum(len(i)//3 for _,_,_,i in toy.groups.values()); print(name,n,end='  ')
print()
cells=[]; near='near' in opt
for spec in poses_:
    name,_,mood=spec.partition(':'); p=pose(name); hip=JOINTS[who]['hip']
    for yaw in yaws:
        es=[e for e in scene.person(who,(0,0,0))]
        for e in es:
            i=e['id'][len(who)+1:] if e['id']!=who else ''; t=e['transform_3d']
            if i=='': t['rotation']=q(0,yaw,0); e['components']={}
            elif i=='hips':
                h=hip*(1+p['lift']/100)
                if p['lift']<-60: h+=(0.19-h)*min(1,(-p['lift']-60)/40)
                t['position']=[0,h,0]; t['rotation']=tipped(p['roll']-p['hips'])
            elif i=='body': t['rotation']=bowed(p['twist'],-p['body'])
            elif i.startswith('head'): t['rotation']=bowed(p['turn'],-p['head']); e.pop('disabled',None); (e.__setitem__('disabled',True) if i[4:]!=(('-'+mood) if mood else '') else None)
            elif i=='arm-r': t['rotation']=swung(-p['aro'],p['ar'])
            elif i=='arm-l': t['rotation']=swung(p['alo'],p['al'])
            elif i=='hand-r': t['rotation']=tipped(p['are'])
            elif i=='hand-l': t['rotation']=tipped(p['ale'])
            elif i=='thigh-r': t['rotation']=swung(-p['tro'],p['tr'])
            elif i=='thigh-l': t['rotation']=swung(p['tlo'],p['tl'])
            elif i=='foot-r': t['rotation']=tipped(-p['kr'])
            elif i=='foot-l': t['rotation']=tipped(-p['kl'])
        extra=getattr(scene,'extras',lambda w:[])(who)
        es+=[e for e in extra if e['id'].startswith(who)]
        for e in es: e['components'].pop('sindri.script',None)
        es+=[{"id":"environment","name":"environment","components":{"sindri.environment":{"background":[0.05,0.06,0.16,1],"ambient_color":[0.8,0.85,1],"ambient_intensity":0.7,"ambient_occlusion":{"enabled":True,"strength":0.6},"shadows":{"enabled":True,"distance":9.0,"map_size":2048,"bias":0.0015}}}},
             entity("sun",light("directional",[1,0.95,0.9],1.5),(0,5,0),(-42,40,0)),
             entity("camera",{"sindri.camera":{"projection":"perspective","vertical_fov_degrees":30,"near":2.0,"far":30}},*(((0,2.0,2.3),(-12,0,0)) if near else ((0,3.7,5.4),(-25.5,0,0))))]
        (S/'assets/f.scene').write_text(json.dumps({"format_version":10,"metadata":{"name":"f"},"entities":es}))
        (S/'sindri.toml').write_text('format_version = 1\n\n[project]\nname = "f"\nmain_scene = "assets/f.scene"\n')
        r=subprocess.run(['/home/user/vardirhq/sindri-engine/target/release/sindri','render','capture',str(S),'--size',opt.get('size','420x560'),'--out',str(S/'o.png')],capture_output=True,text=True)
        if r.returncode: print(r.stdout[-600:],r.stderr[-900:]); sys.exit(1)
        cells.append(Image.open(S/'o.png').convert('RGB'))
w,h=cells[0].size; per=len(yaws)
sheet=Image.new('RGB',(w*per,h*len(poses_)))
for i,c in enumerate(cells): sheet.paste(c,(i%per*w,i//per*h))
sheet.save(out)
