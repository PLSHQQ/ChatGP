#!/usr/bin/env python3
"""Patch only actual PLCraft Frontier terrain resources on a copy. Preserve byte-exact routes, code and biome grids."""
import gzip, struct, zipfile, json, hashlib, math, runpy, os, copy
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'production/PLCraftFrontier-1.1.1-PLCraftUnified.jar'
OUT=ROOT/'map-r2/PLCraftFrontier-1.1.1-CanonTerrain-R2.jar'
SHA='1932873641e9af9f4895ae9a31304a17cba489b65a1d017803675e47f4905e32'
assert hashlib.sha256(BASE.read_bytes()).hexdigest()==SHA
os.chdir(ROOT/'map-r2')
spec=runpy.run_path(str(ROOT/'landmarks/build_landmarks.py'))['spec']
# anchor means the existing route checkpoint closest to the canon-inspired feature.
anchors={'san_diego_church':'finish','red_canyon_camp':'rest1','devils_palm':'relic','rocky_mountain_refuge':'rest1','ringo_cabin':'cp1','mississippi_bridge':'cp2','chicago_blocks':'finish','sugar_mountain':'rest1','gettysburg_ruin':'cp2','valentine_train':'cp2','union_beach_port':'finish','trinity_church':'finish'}
H=lambda n:struct.pack('>H',n)
I=lambda n:struct.pack('>I',n)
def string(s):
 d=s.encode();return H(len(d))+d
def read_map(raw,st):
 assert raw[:5]==b'FRT1'+bytes([st]); X,Y,Z=struct.unpack_from('>HHH',raw,5);i=11
 def pal():
  nonlocal i
  count=raw[i];i+=1;out=[]
  for _ in range(count):
   n=struct.unpack_from('>H',raw,i)[0];i+=2;out.append(raw[i:i+n].decode());i+=n
  return out
 p=pal(); b=pal();n=((X+3)//4)*((Y+3)//4)*((Z+3)//4);zones=raw[i:i+n];i+=n
 assert all(k<len(b) for k in zones) and p[0]=='minecraft:air'
 CX,CZ=(X+15)//16,(Z+15)//16
 v=np.zeros((Y,CZ*16,CX*16),dtype=np.uint8); runs=[]
 for cz in range(CZ):
  for cx in range(CX):
   size=struct.unpack_from('>I',raw,i)[0];i+=4;r=raw[i:i+size];i+=size;runs.append(r)
   assert len(r)%4==0
   for y,xz,length,block in zip(r[::4],r[1::4],r[2::4],r[3::4]):
    x=(xz&15)+cx*16;z=(xz>>4)+cz*16
    assert 0<block<len(p) and 0<length<=16-(xz&15) and y<Y
    v[y,z,x:x+length]=block
 assert i==len(raw)
 return (X,Y,Z,p,b,zones,runs,v)
def encode(d,st,original):
 X,Y,Z,p,b,zones,runs,v=d;CX,CZ=(X+15)//16,(Z+15)//16
 assert len(p)<128
 out=bytearray(b'FRT1'+bytes([st])+struct.pack('>HHH',X,Y,Z)+bytes([len(p)]))
 for s in p:out.extend(string(s))
 out.extend(bytes([len(b)]))
 for s in b:out.extend(string(s))
 out.extend(zones)
 changed=0
 for cz in range(CZ):
  for cx in range(CX):
   pz,px=cz*16,cx*16;chunk=v[:,pz:pz+16,px:px+16]
   if np.array_equal(chunk,original[:,pz:pz+16,px:px+16]):r=runs[cz*CX+cx]
   else:
    changed+=1; r=bytearray()
    for y,z,x in zip(*np.nonzero(np.any(chunk,axis=2)[:,:,None])):
     line=chunk[y,z];x=0
     while x<16:
      value=int(line[x]);end=x+1
      while end<16 and line[end]==value:end+=1
      if value:r.extend((int(y),int(z)*16+x,end-x,value))
      x=end
   out.extend(I(len(r)));out.extend(r)
 return bytes(out),changed
def parse_routes(raw):
 s=None;d={}
 for line in raw.decode().splitlines():
  k,*rest=line.split()
  if k=='stage':s=int(rest[0]);d[s]={};continue
  d[s][k]=[tuple(map(int,j.split(','))) for j in rest]
 return d
def corridor(routes,X,Z):
 m=np.zeros((Z,X),dtype=bool)
 for k,ls in routes.items():
  for x,y,z in ls:m[z,x]=True
  if k.startswith('route_'):
   for a,b in zip(ls,ls[1:]):
    n=math.ceil(math.hypot(b[0]-a[0],b[2]-a[2])*2)
    for q in range(n+1):
     t=q/max(n,1);m[round(a[2]+(b[2]-a[2])*t),round(a[0]+(b[0]-a[0])*t)]=True
 return distance_transform_edt(~m)
def find_site(top,topids,valid,buffer,r,w,h,d,anchor,occupied,Y,mask):
 ax,ay,az=anchor;Z,X=top.shape
 best=None
 # permit 4 blocks of foundation relief only, all columns natural ground; keep every template outside original 9-block riding corridor.
 for zz in range(max(2,az-135),min(Z-d-2,az+135),2):
  for xx in range(max(2,ax-135),min(X-w-2,ax+135),2):
   dist=math.hypot(xx+w/2-ax,zz+d/2-az)
   if not 14<=dist<=115:continue
   sl=np.s_[zz:zz+d,xx:xx+w]
   if occupied[sl].any() or buffer[sl].min()<9:continue
   region=top[sl][mask];lo=int(region.min());hi=int(region.max());base=hi+1
   if lo<2 or hi-lo>8 or base+h>Y:continue
   if not valid[topids[sl][mask]].all():continue
   score=dist+8*(hi-lo)+.4*abs(base-ay)
   if best is None or score<best[0]:best=(score,xx,base,zz,lo,hi,float(buffer[sl].min()))
 return best
def apply(stage,data,templates,routes):
 X,Y,Z,p,b,zones,runs,v=data;original=v.copy()
 vegetation=np.array([('_leaves' in k or '_log[' in k) and 'stripped' not in k for k in p],dtype=bool)
 top=np.max(np.where((v>0)&(~vegetation[v]),np.arange(Y,dtype=np.int16)[:,None,None],-1),axis=0)[:Z,:X]
 topids=np.take_along_axis(v[:,:Z,:X],np.maximum(top,0)[None,:,:],axis=0)[0]
 valid=np.array([any(s.split(':',1)[1].split('[')[0]==name for name in ('sand','red_sand','sandstone','red_sandstone','smooth_sandstone','smooth_red_sandstone','stone','andesite','diorite','granite','gravel','packed_mud','calcite','polished_andesite','tuff','dirt','grass_block','coarse_dirt','podzol','snow_block','snow','terracotta','orange_terracotta','red_terracotta','yellow_terracotta','brown_terracotta','white_terracotta','cobblestone','mossy_cobblestone','deepslate','stone_bricks','smooth_stone','light_gray_concrete','white_concrete','packed_ice','blue_ice','ice')) for s in p],dtype=bool)
 dist=corridor(routes,X,Z);occupied=np.zeros((Z,X),bool);placements=[]
 for st,name,build,desc in templates:
  w,h,d=build.size;anchor=routes[anchors[name]][0]
  mask=np.zeros((d,w),bool)
  for (bx,by,bz),mat in build.blocks.items():
   if mat!='minecraft:air':mask[bz,bx]=True
  site=find_site(top,topids,valid,dist,routes,w,h,d,anchor,occupied,Y,mask)
  if site is None:raise RuntimeError('No safe original-terrain site: '+name)
  _,x,y,z,lo,hi,margin=site;foot=np.s_[z:z+d,x:x+w];occupied[foot]=True
  # Clear only naturally generated foliage inside the verified off-route footprint; never touch structures or route.
  view=v[:,z:z+d,x:x+w]
  removable=vegetation[np.minimum(view,len(vegetation)-1)] & (view<len(vegetation))
  # existing templates do not overlap; ids added later cannot be vegetation.
  removed=int(np.count_nonzero(removable))
  view[removable]=0
  def id(s):
   if s not in p:p.append(s)
   return p.index(s)
  # only add on previously air or cleared natural foliage; no digging or replacing old structures; foundation under template base blocks
  for (bx,by,bz),mat in build.blocks.items():
   if mat=='minecraft:air':continue
   xx,yy,zz=x+bx,y+by,z+bz
   assert v[yy,zz,xx]==0,(name,xx,yy,zz)
   if by==0:
    surface=int(top[zz,xx]);foundation=int(topids[zz,xx])
    assert all(v[surface+1:yy,zz,xx]==0)
    v[surface+1:yy,zz,xx]=foundation
   v[yy,zz,xx]=id(mat)
  representative=next((bx,by,bz,mat) for (bx,by,bz),mat in build.blocks.items() if by>2 and mat!='minecraft:air')
  bx,by,bz,mat=representative
  placements.append(dict(stage=stage,name=name,anchor=anchors[name],origin=[x,y,z],world_origin=[x+1024*(stage-1),64+y,z],dimensions=[w,h,d],minimum_route_clearance=round(margin,2),ground_relief=hi-lo,natural_vegetation_removed=removed,representative=[x+1024*(stage-1)+bx,64+y+by,z+bz,mat],description=desc))
 assert np.array_equal(v[:,:Z,:X][:,dist<9],original[:,:Z,:X][:,dist<9]),'route buffer modified'
 assert not np.any((original!=0)&(v!=original)&(~vegetation[original])),'original non-vegetation blocks modified'
 encoded,changed=encode(data,stage,original)
 decoded=read_map(encoded,stage)
 assert np.array_equal(decoded[-1],v) and decoded[5]==zones
 return encoded,placements,changed,int(np.count_nonzero(v!=original))
with zipfile.ZipFile(BASE) as base:
 routes=parse_routes(base.read('routes.txt'));patch={};manifest=[]
 for stage in range(1,10):
  name=f'terrain/{stage}.frt.gz';data=read_map(gzip.decompress(base.read(name)),stage)
  encoded,placements,chunks,blocks=apply(stage,data,[t for t in spec if t[0]==stage],routes[stage])
  patch[name]=gzip.compress(encoded,mtime=0,compresslevel=9)
  manifest.extend(placements)
  print('Stage',stage,'landmarks',len(placements),'changed chunks',chunks,'added blocks',blocks,flush=True)
  for v in placements:print(v['name'],v['origin'],v['minimum_route_clearance'],flush=True)
 with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as target:
  for info in base.infolist():target.writestr(copy.copy(info),patch.get(info.filename) if info.filename in patch else base.read(info.filename))
 with zipfile.ZipFile(OUT) as target:
  assert target.testzip() is None
  changes=[i for i in base.namelist() if base.read(i)!=target.read(i)]
  assert set(changes)==set(patch),changes
 (ROOT/'map-r2/placements.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
 print('PASS',len(manifest),'landmarks; 9 terrain resources only; original code/routes/trials/resources unchanged; SHA256',hashlib.sha256(OUT.read_bytes()).hexdigest())
