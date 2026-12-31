#!/usr/bin/env python3
"""Additive item-model visual library, 1.21.11. All atlas and cube sources are editable.
Visual effects are PLCraft art adaptation; they do not cast or modify abilities.
"""
from pathlib import Path
import math,json,hashlib,collections,zipfile
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'overlay'; NS='plcraft_newanim'; A=OUT/'assets'/NS
HEROES=['ex_hazenoki','ex_charles','ex_kirara']
# Cel-shaded material tiles, no noise or AI blur. Existing icon palette is the art baseline.
COLORS={
'ex_hazenoki':{'ink':'29242c','hair':'d9cd90','hairhi':'fff4c2','hairshade':'a49763','skin':'dca17a','skinshade':'a76552','shirt':'4b452e','shirtshade':'2e2f26','seam':'b6a477','pant':'46484a','pantshade':'30323b','boots':'252629','bootrim':'747477','accent':'df8138','eye':'c56b45','white':'fff4e1','gold':'ffc064','hot':'fc6340','core':'fff3b1','cool':'54e4cf','coolhi':'cbfff2','panel':'a8cbc0'},
'ex_charles':{'ink':'242a40','hair':'92b8ce','hairhi':'d3e4eb','hairshade':'537d99','skin':'dca997','skinshade':'b67870','shirt':'eee8df','shirtshade':'b1beca','seam':'344052','pant':'525c73','pantshade':'343b50','boots':'262d43','bootrim':'798599','accent':'6c79c4','eye':'575680','white':'f9f8ef','gold':'dabc79','hot':'7b8cdc','core':'ecfaff','cool':'7193e6','coolhi':'d4e5ff','panel':'b9c9e6'},
'ex_kirara':{'ink':'222238','hair':'39364d','hairhi':'31adbf','hairshade':'27263a','skin':'e4aaa1','skinshade':'b97c84','shirt':'eee6e4','shirtshade':'bfaebd','seam':'942952','pant':'57334c','pantshade':'3b2b42','boots':'292b45','bootrim':'766683','accent':'bd568a','eye':'7263ac','white':'fff3f2','gold':'f6c55e','hot':'c868c2','core':'ffeaad','cool':'67d9e8','coolhi':'c6f7f5','panel':'b5a6f1'}
}
SWATCHES=['ink','hair','hairhi','hairshade','skin','skinshade','shirt','shirtshade','seam','pant','pantshade','boots','bootrim','accent','eye','white','gold','hot','core','cool','coolhi','panel','face','back']
def c(hex):return tuple(bytes.fromhex(hex))
def lerp(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def atlas(hero):
 p=COLORS[hero]; image=Image.new('RGBA',(128,128),(0,0,0,0)); d=ImageDraw.Draw(image)
 for i,k in enumerate(SWATCHES):
  x=16*(i%8);y=16*(i//8)
  if k not in ('face','back'):
   col=c(p[k]); d.rectangle((x,y,x+15,y+15),fill=col+(255,))
   # Large light/shadow planes only, edge tiles sampled away from pixel boundaries.
   if k not in ('ink','white','core','coolhi'):
    sh=lerp(col,(18,18,28),.18); hi=lerp(col,(255,255,255),.17)
    d.polygon([(x,y+11),(x+15,y+8),(x+15,y+15),(x,y+15)],fill=sh+(255,))
    d.rectangle((x,y,x+15,y+1),fill=hi+(255,))
  elif k=='face':
   sk=c(p['skin'])+(255,); sha=c(p['skinshade'])+(255,); ink=c(p['ink'])+(255,); wh=c(p['white'])+(255,); eye=c(p['eye'])+(255,)
   d.rectangle((x,y,x+15,y+15),fill=sk)
   d.rectangle((x,y,x+15,y+2),fill=sha)
   d.rectangle((x,y+13,x+15,y+15),fill=sha)
   d.rectangle((x+1,y+5,x+6,y+5), fill=ink); d.rectangle((x+9,y+5,x+14,y+5),fill=ink)
   for xx in (x+2,x+10):
    d.rectangle((xx,y+7,xx+4,y+9),fill=wh); d.rectangle((xx+1,y+7,xx+2,y+9),fill=eye); d.point((xx+2,y+8),fill=ink)
   d.rectangle((x+7,y+9,x+8,y+10),fill=sha)
   d.rectangle((x+5,y+12,x+10,y+12),fill=ink)
   if hero=='ex_kirara':
    d.point((x+4,y+11),fill=c(p['accent'])+(255,));d.point((x+10,y+11),fill=c(p['accent'])+(255,));d.point((x+7,y+12),fill=(234,235,255,255))
  else:
   d.rectangle((x,y,x+15,y+15),fill=c(p['shirtshade'])+(255,));d.rectangle((x+7,y+2,x+8,y+12),fill=c(p['seam'])+(255,))
 out=A/'textures'/'entity'/f'{hero}.png';out.parent.mkdir(parents=True,exist_ok=True);image.save(out)
 return image
def uv(k):
 i=SWATCHES.index(k);x=2*(i%8);y=2*(i//8); return [x+.0625,y+.0625,x+1.9375,y+1.9375]
def rot(p,a):
 x,y,z=p; r=math.radians(a);return x,y*math.cos(r)-z*math.sin(r),y*math.sin(r)+z*math.cos(r)
def box(b,mat,faces=None,ang=None,pivot=None):
 f=list(map(float,b[:3]));t=list(map(float,b[3:])); mid=[(x+y)/2 for x,y in zip(f,t)]
 if ang is not None and pivot is not None:
  delta=rot([mid[i]-pivot[i] for i in range(3)],ang);mid=[pivot[i]+delta[i] for i in range(3)];half=[(t[i]-f[i])/2 for i in range(3)]
  f=[mid[i]-half[i] for i in range(3)];t=[mid[i]+half[i] for i in range(3)]
 e={'from':[round(x,4) for x in f],'to':[round(x,4) for x in t],'shade':True,'faces':{}}
 for side in ['north','south','west','east','up','down']:
  k=(faces or {}).get(side,mat); e['faces'][side]={'texture':'#atlas','uv':uv(k)}
 if ang is not None and abs(ang)>1e-5:e['rotation']={'origin':[round(x,4) for x in mid],'x':round(ang,3),'y':0,'z':0,'rescale':False}
 return e
def cube(center,sz,mat, ang=None,pivot=None):
 return box(tuple(center[i]-sz[i]/2 for i in range(3))+tuple(center[i]+sz[i]/2 for i in range(3)),mat,ang=ang,pivot=pivot)
def yrot(e, ang):
 # rotation pivots around model center for props with orthographic front.
 if abs(ang)<1e-6:return e
 e['rotation']={'origin':[8,8,8],'x':0,'y':round(ang,3),'z':0,'rescale':False};return e
def rod(a,b,width,mat):
 # axis-aligned segments drawn as voxel braces; exact visible points.
 dx,dy,dz=[b[i]-a[i] for i in range(3)];length=math.sqrt(dx*dx+dy*dy+dz*dz)
 if length<.001:return cube(a,(width,width,width),mat)
 n=max(1,math.ceil(length/max(width*0.88,.18)))
 return [cube(tuple(a[j]+(b[j]-a[j])*i/n for j in range(3)),(width,width,width),mat) for i in range(n+1)]
def figure(hero,state,t):
 # Hero model is a stylized optional figurine/cinematic asset; it is NOT used to replace a player's skin.
 s=math.sin(t*math.tau)
 x=8; y= .15*s if state=='idle' else 0
 torso=0; aL=aR=lL=lR=0
 if state in ('summon','recall'):
  q=t if state=='summon' else (1-t); y= -2*(1-q)**2;aL=20*(1-q);aR=-15*(1-q)
 elif state=='walk':
  aL=s*26;aR=-aL;lL=-aL;lR=aL;y=.12*abs(s)
 elif state=='attack':
  aR=10-85*math.sin(math.pi*t);aL=18*math.sin(math.pi*t);torso=-7*math.sin(math.pi*t)
 elif state=='heavy':
  aL=aR=18-110*math.sin(math.pi*t);torso=-14*math.sin(math.pi*t);lL= -7;lR=6
 elif state=='ability':
  aL=-38*math.sin(math.pi*t);aR=-69*math.sin(math.pi*t);torso=-6*math.sin(math.pi*t)
 elif state=='hurt':
  torso=12*math.sin(math.pi*t);aL=25*math.sin(math.pi*t);aR=-22*math.sin(math.pi*t);y=-.3*math.sin(math.pi*t)
 elems=[]
 def add(v,m,face=None,angle=None,pivot=None):
  v=list(v);v[1]+=y;v[4]+=y
  if pivot:pivot=list(pivot);pivot[1]+=y
  elems.append(box(v,m,face,angle,pivot))
 width=4.8 if hero=='ex_kirara' else (5.8 if hero=='ex_hazenoki' else 5.2)
 hx0,hx1=x-width/2,x+width/2
 # shoes and articulated legs
 for xx,ang in [(6.6,lL),(9.4,lR)]:
  pv=[xx,10.6,8]
  add((xx-1.1,.1,5.9,xx+1.1,1.8,9.25),'boots',{'up':'bootrim'},ang,pv)
  add((xx-1.10,1.8,6.65,xx+1.1,6.1,9.2),'pant',{'west':'pantshade','east':'pantshade'},ang,pv)
  add((xx-1.18,6.1,6.55,xx+1.18,10.7,9.3),'pant',{'south':'pantshade'},ang,pv)
 # hips and torso, layer at waist, different garment silhouettes.
 add((hx0+.25,10,6.15,hx1-.25,12.25,9.9),'pant',{'north':'seam'},torso,[8,11,8])
 add((hx0,12.1,5.85,hx1,19.1,10.15),'shirt',{'south':'back','west':'shirtshade','east':'shirtshade'},torso,[8,11,8])
 if hero=='ex_hazenoki':
  add((hx0+.1,12.4,5.65,7.45,18.95,6.05),'shirtshade',angle=torso,pivot=[8,11,8])
  add((8.55,12.4,5.65,hx1-.1,18.95,6.05),'shirtshade',angle=torso,pivot=[8,11,8])
  add((7.46,15,5.52,8.54,18.9,5.86),'skin')
  add((hx0+.3,12.2,5.49,hx1-.3,12.74,5.82),'seam')
 elif hero=='ex_charles':
  add((6.4,18.3,5.58,7.85,19.45,6.1),'seam');add((8.15,18.3,5.58,9.6,19.45,6.1),'seam')
  add((7.68,13,5.65,8.31,18.3,6.0),'seam')
 else:
  add((hx0,12.1,5.58,hx1,13.7,6.02),'accent')
  add((7.05,14.05,5.5,8.95,14.6,5.88),'seam')
  add((hx0+.12,17.4,5.6,hx0+.75,19.0,6.02),'accent');add((hx1-.75,17.4,5.6,hx1-.12,19,6.02),'accent')
 # arms, shoulder cuff/hand
 for xx,ang in ((hx0-1.03,aL),(hx1+1.03,aR)):
  pivot=[xx,18.7,8]
  add((xx-1,15.2,6.55,xx+1,19.55,9.42),'shirt' if hero=='ex_charles' else ('accent' if hero=='ex_kirara' else 'skin'),angle=ang,pivot=pivot)
  add((xx-.94,12.1,6.65,xx+.94,15.3,9.35),'skin',{'south':'skinshade'},ang,pivot)
  add((xx-.84,10.3,6.7,xx+.84,12.2,9.24),'skin',{'west':'skinshade'},ang,pivot)
  if hero=='ex_kirara':add((xx-.96,12.1,6.55,xx+.96,12.65,9.45),'seam',angle=ang,pivot=pivot)
 # neck/head profile, face atlas used only on the north/front plane
 add((7,18.95,6.9,9,20.55,9.1),'skinshade')
 if hero=='ex_kirara':add((6.95,19.2,6.8,9.05,19.8,9.2),'ink')
 add((5.95,20.2,5.6,10.05,24.83,10.2),'skin',{'north':'face','south':'skinshade','east':'skinshade','west':'skinshade'})
 add((5.6,21.5,6.65,6,23.2,8.17),'skin');add((10,21.5,6.65,10.38,23.2,8.17),'skin')
 add((5.66,24.25,5.4,10.34,25.9,10.6),'hair',{'up':'hairhi','south':'hairshade'})
 add((5.6,22.0,9.75,10.4,25.12,10.8),'hairshade')
 if hero=='ex_hazenoki':
  for j,dx in enumerate([-1.85,-.95,.1,.95,1.85]):
   add((8+dx-.44,25.15,5.65+(.12*(j%2)),8+dx+.44,26.8-(.35*abs(dx)),7.75),'hair',{'up':'hairhi'},[-15,-8,0,8,14][j],[8+dx,25.15,6.7])
  add((6.06,23.82,5.4,9.94,24.4,6.1),'hairhi')
 elif hero=='ex_charles':
  for j in range(5):
   xx=6.0+j*.92
   add((xx,23.95+j*.12,5.16,xx+.92,25.4+j*.20,7.18),'hair' if j%2==0 else 'hairhi',{'south':'hairshade'},-22,[xx+.45,25.2,6.3])
  add((9.6,22.85,5.35,10.4,24.6,7.15),'hairshade')
  # mini G-warstaff in the figure's right hand, attached to animated arm
  xx=hx1+1.03;pivot=[xx,18.7,8]
  add((xx-.32,3.8,5.95,xx+.32,15.9,6.6),'ink',angle=aR,pivot=pivot)
  add((xx-.68,15.0,5.6,xx+.68,16.3,6.9),'gold',angle=aR,pivot=pivot)
  add((xx-.52,16.3,5.78,xx+.52,17.9,6.72),'white',angle=aR,pivot=pivot)
  add((xx-.18,17.2,5.68,xx+.18,18.8,6.82),'ink',angle=aR,pivot=pivot)
 else:
  add((5.45,21.3,5.72,6.15,25.25,9.35),'hairshade')
  add((9.9,21.1,5.6,10.65,25.4,9.6),'hair')
  add((7.65,23.9,5.2,10.05,25.52,6.4),'hair')
  add((5.78,23.25,5.12,7.38,25.49,6.35),'hairhi',angle=-15,pivot=[6.5,24.9,5.9])
  add((7.45,19.0,10.0,9.82,23.15,11.58),'hairshade')
  add((8.1,23.25,10.7,10.2,24.6,11.6),'accent')
  add((5.55,21.4,5.97,5.85,21.9,6.26),'gold')
  add((10.18,21.4,5.97,10.48,21.9,6.26),'gold')
 return elems
def star(center, size,mat='gold'):
 x,y,z=center; rr=size/2
 e=[cube(center,(rr*.72,rr*.72,.45),mat),
 cube((x,y+rr*.63,z),(rr*.30,rr*1.1,.42),mat),cube((x,y-rr*.63,z),(rr*.30,rr*1.1,.42),mat),
 cube((x+rr*.63,y,z),(rr*1.1,rr*.30,.42),mat),cube((x-rr*.63,y,z),(rr*1.1,rr*.30,.42),mat)]
 return e
def ring(center,r,width,mat,plane='xz',n=16,phase=0):
 e=[]
 for i in range(n):
  a=i/n*math.tau+phase;v=(r*math.cos(a),r*math.sin(a))
  p=(center[0]+v[0],center[1],center[2]+v[1]) if plane=='xz' else (center[0]+v[0],center[1]+v[1],center[2])
  e.append(cube(p,(width,width,width),mat))
 return e
def effect(h,a,t):
 # each frame has different geometry; each effect is a distinct 3D prop.
 e=[]; env=math.sin(math.pi*max(.001,min(.999,t)))
 if h=='ex_hazenoki':
  if a=='r':
   # small stylized eye-orb then explosion petals; no realistic gore.
   s=(1.15+.18*env) if t<.24 else .85*(1-t)
   cen=(8,8,8)
   if t<.55:
    e+= [cube(cen,(3*s,3*s,3*s),'white'),cube(cen,(4*s,2*s,2*s),'white'),cube(cen,(2*s,4*s,2*s),'white'),cube((8,8,8-1.65*s),(2*s,2*s,.5*s),'eye'),cube((8,8,8-1.98*s),(.8*s,.8*s,.22*s),'ink')]
   q=max(.1,6*env)
   e+=ring(cen,q,.55+.25*env,'hot','xy',16,t*.45)
   e+=ring(cen,q*.78,.54,'gold','xz',12,-t*.7)
   for i in range(8):
    z=t*.55+i*math.tau/8;r=(2.0+5*t)*env;p=(8+r*math.cos(z),8+r*math.sin(z),8+(i%3-1)*env);e.append(cube(p,(.55,.55,.55),'core' if i%2 else 'hot'))
  else:
   # RCT paired revolving teal healing cross loops; literal health effects remain server-side.
   q=2.1+3.1*env
   e+=ring((8,7.0,8),q,.52,'cool','xz',18,t)
   e+=ring((8,10.5,8),q*.72,.48,'coolhi','xz',14,-t)
   e+=star((8,9.1,6.5),2+env*2,'coolhi')
   for k in range(4):e+=star((8+q*math.cos(k*math.pi/2+t),8+env*2,8+q*math.sin(k*math.pi/2+t)),1.0+env,'cool')
 elif h=='ex_charles':
  if a=='r':
   # Oversized nib spear and angular ink marks. Distinct from standard particle trail.
   offset= -3+6*env; z=8+offset
   e+=[box((7.5,1.0,z-.5,8.5,11.4,z+.5),'ink'),box((7.0,9,z-.85,9,10,z+.85),'gold'),box((7.05,10,z-.7,8.95,13.5,z+.7),'white'),box((7.7,12.9,z-.4,8.3,15.5,z+.4),'white'),box((7.8,10.95,z-.8,8.2,13,z-.52),'ink')]
   for i in range(4):
    x=4.8+i*2.15; yy=3.0+i*2.6
    e.append(cube((x,yy,7-offset*.2),(.55+.35*env,.8+env,.55),'accent'))
   e+=ring((8,12.5,z),1.25+3*env,.42,'cool','xz',12,t)
  else:
   # Ink picture panel edge with eye-shaped prediction sigil and timeline divisions.
   r=1+env*5
   for x in (-1,1):
    e.append(box((8+x*r-.24,8-r*.72,7.8,8+x*r+.24,8+r*.72,8.2),'white'))
   for y in (-1,1):
    e.append(box((8-r,8+y*r*.72-.24,7.8,8+r,8+y*r*.72+.24,8.2),'white'))
   for i in range(5):
    q=(i-2)/2; y=8+math.sqrt(max(0,1-q*q))*r*.32
    e.append(cube((8+q*r*.77,y,7.65),(.75,.35,.3),'ink'))
    e.append(cube((8+q*r*.77,16-y,7.65),(.75,.35,.3),'accent'))
   e.append(cube((8+r*.3*math.sin(t*math.tau),8,7.75),(r*.34,r*.34,.5),'core'))
   e.append(box((8-r*.77,8-r*.48,7.7,8-r*.77+2*r*t,8-r*.41,8.0),'cool'))
 else:
  # Five Southern-Cross marks; separate phases and colors.
  q=(2.2+3.6*env)
  pos=[(8,8+q,8),(8-q*.71,8,8),(8+q*.71,8,8),(8,8-q,8),(8+q*.45,8-q*.45,8)]
  if a=='r':
   for i,p in enumerate(pos):e+=star(p,1.35+env*.9,'gold' if i==0 else ('cool' if i%2 else 'hot'))
   for i,j in [(0,3),(1,2),(2,4)]:
    e+=rod(pos[i],pos[j],.25,'panel')
   e+=ring((8,8,8),q*.84,.32,'cool','xz',14,t*1.4)
  else:
   # Repulsion / blocking mark pulses outward in perpendicular planes.
   e+=ring((8,8,8),q,.58,'hot','xy',20,t*.35)
   e+=ring((8,8,8),q*.84,.44,'cool','xz',16,-t*.4)
   for i,p in enumerate(pos):e+=star(p,1.24+env*1.4,'core' if i==0 else 'panel')
   e.append(cube((8,8,8),(.55+env*1.25,.55+env*1.25,.55+env*1.25),'coolhi'))
 return e
def save(hero,p,el,figure=False):
 path=f'jjk/{hero}/{p}'
 model=A/'models'/f'{path}.json';item=A/'items'/f'{path}.json'
 model.parent.mkdir(parents=True,exist_ok=True);item.parent.mkdir(parents=True,exist_ok=True)
 d={'ambientocclusion':False,'gui_light':'front','textures':{'atlas':f'{NS}:entity/{hero}','particle':'#atlas'},'elements':el,
 'display':{'gui':{'rotation':[16,151,0],'scale':[.49,.49,.49] if figure else [.84,.84,.84],'translation':[0,-3.3,0] if figure else [0,0,0]},'fixed':{'rotation':[0,0,0],'scale':[1,1,1]}}}
 model.write_text(json.dumps(d,separators=(',',':'))+'\n')
 item.write_text(json.dumps({'model':{'type':'minecraft:model','model':f'{NS}:{path}'}},separators=(',',':'))+'\n')
 return f'{NS}:{path}',len(el)
def main():
 manifest={'schema':'PLCraft.newanim.v1','minecraft':'1.21.11','namespace':NS,'art':'PLCraft adaptation, additive-only','heroes':{},'jojo_existing':{}}
 for h in HEROES:
  atlas(h); rec={'figure':{},'r':[],'g':[]}
  for state,n in [('summon',6),('idle',6),('walk',8),('attack',8),('heavy',8),('ability',8),('hurt',5),('recall',6)]:
   rec['figure'][state]=[]
   for i in range(n):
    t=i/(n if state in ('idle','walk') else n-1);res=save(h,f'figure/{state}_{i:02}',figure(h,state,t),True)
    rec['figure'][state].append({'id':res[0],'cuboids':res[1]})
  for action in ['r','g']:
   for i in range(10):
    res=save(h,f'{action}_{i:02}',effect(h,action,i/9))
    rec[action].append({'id':res[0],'cuboids':res[1]})
  manifest['heroes'][h]=rec
 z=zipfile.ZipFile(ROOT.parents[1]/'PLCraft_PNG_20261231'/'sources'/'R11.1.zip')
 for id,h in [(706,'oh_lonesome_me'),(707,'in_a_silent_way'),(803,'speed_king')]:
  data={}
  for n in z.namelist():
   if n.startswith(f'assets/plc_r11_rare_anim/items/{h}/') and n.endswith('.json'):
    p=n.rsplit('/',1)[1][:-5]; state,i=p.rsplit('_',1)
    j=json.loads(z.read(n)); m=j['model']['model'];ns,path=m.split(':');mp=f'assets/{ns}/models/{path}.json'
    assert mp in z.namelist(),mp
    mj=json.loads(z.read(mp))
    for k,t in mj.get('textures',{}).items():
     if not t.startswith('#'):
      ns1,path1=t.split(':');assert f'assets/{ns1}/textures/{path1}.png' in z.namelist(),t
    data.setdefault(state,[]).append({'id':f'plc_r11_rare_anim:{h}/{p}','cuboids':len(mj.get('elements',[]))})
  manifest['jojo_existing'][str(id)]={'stand':h,'states':data,'source':'R11.1 exact; item model + geometry + texture present'}
 manifest['sha256']={str(p.relative_to(OUT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.rglob('*')) if p.is_file()}
 (ROOT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 print('PASS assets',len(manifest['sha256']),'JJK figures',sum(sum(len(v) for v in h['figure'].values()) for h in manifest['heroes'].values()),'JJK FX',sum(len(h['r'])+len(h['g']) for h in manifest['heroes'].values()),'existing JoJo validated',sum(sum(len(v) for v in h['states'].values()) for h in manifest['jojo_existing'].values()))
if __name__=='__main__':main()
