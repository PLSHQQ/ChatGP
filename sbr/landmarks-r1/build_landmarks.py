#!/usr/bin/env python3
"""Original Minecraft landmark templates for staging. No production edits or commands."""
import struct,gzip,json,hashlib,math
from pathlib import Path
D=Path('PLCraft_SBR_LANDMARKS_R1'); P=D/'data/plcsbr/structure';P.mkdir(parents=True,exist_ok=True)
I=lambda x:struct.pack('>i',x)
H=lambda x:struct.pack('>H',x)
def st(x): b=x.encode('utf-8');return H(len(b))+b
def tag(t,k,v):return bytes([t])+st(k)+v
def string(k,v):return tag(8,k,st(v))
def integer(k,v):return tag(3,k,I(v))
def li(k,t,vals):return tag(9,k,bytes([t])+I(len(vals))+b''.join(vals))
def cmp(v):return b''.join(v)+b'\0'
class Build:
 def __init__(self,x,y,z):self.size=(x,y,z);self.blocks={}
 def set(self,x,y,z,b):
  assert all(0<=a<d for a,d in zip((x,y,z),self.size)),((x,y,z),self.size)
  self.blocks[x,y,z]='minecraft:'+b
 def fill(self,x1,y1,z1,x2,y2,z2,b):
  for x in range(x1,x2+1):
   for y in range(y1,y2+1):
    for z in range(z1,z2+1):self.set(x,y,z,b)
 def hollow(self,x1,y1,z1,x2,y2,z2,b):
  for x in range(x1,x2+1):
   for y in range(y1,y2+1):
    for z in range(z1,z2+1):
     if x in (x1,x2) or z in (z1,z2) or y in (y1,y2):self.set(x,y,z,b)
 def air(self,x1,y1,z1,x2,y2,z2):self.fill(x1,y1,z1,x2,y2,z2,'air')
 def roof(self,x1,y,z1,x2,z2,b):
  for x in range(x1,x2+1):self.fill(x,y+min(x-x1,x2-x)//2,z1,x,y+min(x-x1,x2-x)//2,z2,b)
 def pillar(self,x,z,height,b,y=1):self.fill(x,y,z,x,y+height-1,z,b)
 def write(self,name):
  pal=sorted(set(self.blocks.values()));idx={b:i for i,b in enumerate(pal)}
  palette=[cmp([string('Name',b)]) for b in pal]
  blocks=[cmp([li('pos',3,[I(x),I(y),I(z)]),integer('state',idx[b])]) for (x,y,z),b in sorted(self.blocks.items(),key=lambda q:(q[0][1],q[0][2],q[0][0]))]
  raw=bytes([10])+st('')+cmp([integer('DataVersion',4671),li('size',3,[I(x) for x in self.size]),li('palette',10,palette),li('blocks',10,blocks),li('entities',10,[])])
  file=P/(name+'.nbt');file.write_bytes(gzip.compress(raw,mtime=0));assert gzip.decompress(file.read_bytes())==raw
  return {'template':'plcsbr:'+name,'dimensions':list(self.size),'voxel_count':len(self.blocks),'states':len(pal),'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}

def church(final=False):
 b=Build(23,22 if final else 18,27);b.fill(3,0,2,19,0,24,'stone_bricks');b.hollow(5,1,6,17,8,22,'smooth_sandstone' if not final else 'stone_bricks');b.air(6,2,7,16,7,21);b.air(10,1,6,12,4,6)
 b.roof(4,9,5,18,23,'dark_oak_planks' if not final else 'deepslate_tiles');
 for z in (9,14,19):
  for x in (5,17):b.fill(x,4,z,x,6,z,'yellow_stained_glass' if not final else 'blue_stained_glass');b.set(x,7,z,'chiseled_stone_bricks')
 for x in (8,14):b.pillar(x,6,8,'smooth_quartz');b.pillar(x,21,5,'smooth_quartz')
 b.hollow(8,1,2,14,15 if final else 12,5,'stone_bricks');b.air(9,1,3,13,5,4);b.air(10,1,2,12,4,5)
 y=16 if final else 13;b.fill(7,y,1,15,y,6,'deepslate_tiles');b.fill(9,y+1,3,13,y+1,4,'deepslate_tiles');b.fill(11,y+2,3,11,y+3,3,'gold_block');b.fill(10,y+3,3,12,y+3,3,'gold_block')
 for z in (10,13,16,19):
  b.fill(7,1,z,9,1,z,'oak_planks');b.fill(13,1,z,15,1,z,'oak_planks')
 b.fill(10,1,20,12,2,21,'quartz_block');b.set(11,3,20,'lantern')
 for x in (3,19):b.pillar(x,3,3,'cobblestone_wall');b.set(x,4,3,'lantern')
 return b

def trinity():
 b=Build(29,32,31);b.fill(3,0,2,25,0,28,'stone_bricks');b.hollow(6,1,7,22,10,26,'polished_deepslate');b.air(7,2,8,21,9,25);b.air(13,1,7,15,5,7)
 b.roof(5,11,6,23,27,'deepslate_tiles')
 for z in (10,15,20,25):
  for x in (4,24):b.pillar(x,z,7,'stone_bricks');b.set(x,8,z,'chiseled_stone_bricks')
 for z in (10,15,20):
  for x in (6,22):b.fill(x,4,z,x,8,z+1,'blue_stained_glass');b.set(x,9,z,'purple_stained_glass')
 b.hollow(10,1,2,18,19,7,'stone_bricks');b.air(11,2,3,17,18,6);b.air(13,1,2,15,5,3)
 for x in (10,18):
  for z in (2,7):b.pillar(x,z,20,'chiseled_stone_bricks')
 for x,z in [(10,2),(18,2),(10,7),(18,7)]:b.pillar(x,z,3,'deepslate_tiles',21)
 for y in range(20,29):
  r=max(0,4-(y-20)//2);b.fill(14-r,y,4-r,14+r,y,4+r,'deepslate_tiles')
 b.fill(14,29,4,14,31,4,'gold_block');b.fill(13,30,4,15,30,4,'gold_block')
 for x in range(12,17):
  for y in range(8,13):
   if (x-14)**2+(y-10)**2<=5:b.set(x,y,2,'purple_stained_glass' if (x+y)%2 else 'blue_stained_glass')
 for z in (10,14,18,22):
  b.fill(9,1,z,12,1,z,'dark_oak_planks');b.fill(16,1,z,19,1,z,'dark_oak_planks')
 b.fill(12,1,24,16,2,25,'quartz_block');b.set(14,3,24,'lantern')
 return b

def desert_camp():
 b=Build(21,12,21);b.fill(2,0,2,18,0,18,'red_sandstone')
 for i,(x,z) in enumerate([(4,5),(13,5),(7,13)]):
  for xx in range(x,x+5):
   y=2+2-min(abs(xx-(x+2)),2);b.fill(xx,y,z,xx,y,z+4,'white_wool' if i<2 else 'orange_wool')
  for xx in (x,x+4):
   for zz in (z,z+4):b.pillar(xx,zz,2,'stripped_acacia_log')
  b.fill(x+1,1,z+1,x+3,1,z+3,'light_gray_wool')
 b.set(10,1,10,'campfire');
 for x,z in [(8,10),(10,8),(12,10),(10,12)]:b.set(x,1,z,'smooth_red_sandstone')
 for x,z in [(1,5),(2,6),(18,13),(19,14),(18,15)]:b.pillar(x,z,3,'red_sandstone')
 b.fill(2,1,11,3,1,12,'barrel');b.fill(16,1,11,17,1,12,'hay_block');return b

def palm():
 b=Build(25,14,25)
 for x in range(25):
  for z in range(25):
   d=math.hypot(x-12,z-12)
   if d<=11.7:b.set(x,0,z,'red_sandstone' if d>9 else 'sandstone')
   if 8<d<11.2:b.set(x,1,z,'red_terracotta')
 for x,z,h in [(6,6,7),(9,4,8),(13,4,9),(16,6,7),(19,9,5)]:
  b.fill(x-1,1,z-1,x+1,h,z+1,'red_sandstone');b.fill(x, h+1,z,x,h+1,z,'smooth_red_sandstone')
 b.fill(8,1,9,15,2,16,'smooth_sandstone');b.fill(10,3,11,13,3,14,'pink_terracotta');b.set(12,4,13,'amethyst_block');b.set(12,5,13,'pink_stained_glass');return b

def mountains():
 b=Build(25,17,25);b.fill(2,0,2,22,0,22,'stone');
 for cx,cz,h in [(5,7,11),(19,7,13),(6,19,8),(19,19,10)]:
  for y in range(1,h+1):
   r=max(1,4-y//3)
   for x in range(cx-r,cx+r+1):
    for z in range(cz-r,cz+r+1):
     if abs(x-cx)+abs(z-cz)<=r*1.5:b.set(x,y,z,'deepslate' if y<h-2 else 'snow_block')
 b.hollow(9,1,10,15,5,15,'spruce_planks');b.air(11,1,10,13,3,10);b.roof(8,6,9,16,16,'spruce_planks');b.fill(11,1,12,13,1,13,'white_wool');b.set(12,2,15,'lantern');return b

def cabin():
 b=Build(20,14,19);b.fill(2,0,2,17,0,16,'coarse_dirt');b.hollow(4,1,4,15,7,14,'oak_planks');b.air(5,2,5,14,6,13);b.air(9,1,4,10,3,4);b.roof(3,8,3,16,15,'dark_oak_planks')
 for x in (4,15):
  for z in (4,14):b.pillar(x,z,7,'stripped_spruce_log')
 for x in (6,13):b.fill(x,3,4,x+1,4,4,'glass')
 b.fill(5,1,10,7,2,12,'spruce_planks');b.fill(12,1,10,14,1,12,'barrel');b.fill(3,8,12,4,11,13,'bricks');b.set(4,12,12,'campfire');
 for x,z in [(1,2),(18,4),(1,16),(18,16)]:b.pillar(x,z,4,'oak_fence');b.set(x,5,z,'lantern')
 return b

def prairie_bridge():
 b=Build(31,11,19);b.fill(0,0,6,30,0,12,'spruce_planks');b.fill(0,1,7,30,1,11,'oak_planks')
 for x in range(0,31,5):
  for z in (5,13):b.pillar(x,z,6,'stripped_dark_oak_log');b.set(x,7,z,'lantern')
 for x in range(31):
  for z in (6,12):b.set(x,2,z,'dark_oak_fence')
 for x in (4,15,26):
  b.fill(x,5,5,x,5,13,'dark_oak_planks');b.fill(x,4,6,x,4,12,'dark_oak_planks')
 return b

def sugar_tree():
 b=Build(27,24,27);b.fill(4,0,4,22,0,22,'snow_block')
 b.fill(12,1,12,14,16,14,'stripped_spruce_log');
 for dx,dz in [(1,0),(-1,0),(0,1),(0,-1)]:
  for k in range(1,7):b.fill(13+dx*k,12+k//2,13+dz*k,13+dx*k,13+k//2,13+dz*k,'spruce_log')
 for x in range(27):
  for z in range(27):
   for y in range(13,23):
    if ((x-13)/11)**2+((z-13)/11)**2+((y-17)/5.5)**2<1 and (x*37+z*13+y)%8!=0:b.set(x,y,z,'spruce_leaves')
 for x,z in [(7,13),(19,13),(13,7),(13,19),(10,10),(16,16)]:
  b.set(x,14,z,'red_stained_glass');b.set(x,13,z,'gold_block')
 for x,z in [(7,7),(19,7),(7,19),(19,19)]:b.pillar(x,z,2,'spruce_fence');b.set(x,3,z,'lantern')
 return b

def gettysburg():
 b=Build(25,13,22);b.fill(2,0,2,22,0,19,'stone_bricks');b.hollow(4,1,4,18,7,17,'mossy_stone_bricks');b.air(5,2,5,17,6,16);b.air(10,1,4,12,4,4);b.air(17,4,12,18,7,16);b.air(4,5,6,5,7,8)
 for x in range(3,20):
  for z in range(3,19):
   if (x+2*z)%7>2:b.set(x,8+min(x-3,19-x)//3,z,'dark_oak_planks')
 for x,z in [(7,7),(8,12),(15,14),(16,6)]:b.fill(x,1,z,x+1,1,z+1,'cobblestone');b.set(x,2,z,'mossy_cobblestone')
 b.fill(20,1,6,23,1,9,'stone_bricks');b.fill(21,2,7,22,2,8,'water');b.pillar(20,6,4,'oak_fence');b.pillar(23,9,4,'oak_fence');b.fill(20,5,6,23,5,9,'spruce_planks');return b

def train():
 b=Build(39,12,13);b.fill(0,0,4,38,0,8,'gravel')
 for x in range(39):
  if x%3==0:b.fill(x,1,4,x,1,8,'dark_oak_planks')
  b.set(x,2,5,'rail');b.set(x,2,7,'rail')
 for base,length in [(2,9),(13,10),(25,11)]:
  b.fill(base,3,3,base+length-1,3,9,'polished_blackstone');b.hollow(base,4,3,base+length-1,7,9,'dark_oak_planks');b.air(base+1,5,4,base+length-2,6,8);b.roof(base,8,3,base+length-1,9,'deepslate_tiles')
  for x in range(base+2,base+length-1,3):
   for z in (3,9):b.fill(x,5,z,x+1,6,z,'glass')
  for x in (base+1,base+length-2):
   for z in (3,9):b.set(x,2,z,'black_concrete');b.set(x,3,z,'iron_block')
 b.fill(3,8,5,5,10,7,'blackstone');b.set(4,11,6,'campfire');return b

def port():
 b=Build(28,12,23);b.fill(2,0,2,25,0,20,'stone_bricks')
 b.fill(4,1,5,15,1,20,'spruce_planks');b.fill(3,1,20,24,1,22,'spruce_planks')
 for x,z in [(4,5),(15,5),(4,12),(15,12),(4,19),(15,19),(24,20)]:b.pillar(x,z,3,'stripped_spruce_log');b.set(x,4,z,'lantern')
 b.hollow(17,1,3,24,6,14,'oak_planks');b.air(18,2,4,23,5,13);b.air(17,1,7,17,3,9);b.roof(16,7,2,25,15,'red_nether_bricks')
 b.fill(7,1,10,12,1,17,'dark_oak_planks');b.hollow(7,2,10,12,3,17,'spruce_planks');b.fill(8,4,12,11,4,15,'white_wool');b.pillar(9,13,6,'stripped_oak_log',3);b.fill(9,7,13,9,9,16,'white_wool');return b

def city():
 b=Build(31,20,27);b.fill(1,0,1,29,0,25,'stone_bricks');b.fill(13,1,1,17,1,25,'smooth_stone')
 for x1,z1,x2,z2,h in [(2,3,10,11,10),(2,14,11,23,13),(20,3,28,12,15),(20,15,28,23,11)]:
  b.hollow(x1,1,z1,x2,h,z2,'bricks');b.air(x1+1,2,z1+1,x2-1,h-1,z2-1);b.fill(x1,h+1,z1,x2,h+1,z2,'stone_bricks');
  for y in range(3,h,3):
   for z in range(z1+2,z2,3):
    for x in (x1,x2):b.set(x,y,z,'glass');b.set(x,min(y+1,h),z,'glass')
  b.air((x1+x2)//2,1,z1,(x1+x2)//2+1,3,z1)
 for z in (3,9,15,21):b.pillar(12,z,3,'iron_bars');b.set(12,4,z,'lantern');b.pillar(18,z,3,'iron_bars');b.set(18,4,z,'lantern')
 return b

spec=[(1,'san_diego_church',church(), 'Finish: Santa Maria Novella; original architecture adapted.'),(2,'red_canyon_camp',desert_camp(),'Red Canyon camp; Zombie Horse visual area, no fake horse award.'),(2,'devils_palm',palm(),'Devil’s Palm and Left Arm visual area; no free permanent unlock.'),(3,'rocky_mountain_refuge',mountains(),'Rocky Mountains village refuge, Scary Monsters region.'),(4,'ringo_cabin',cabin(),'Ringo’s cabin: Mandom story encounter.'),(5,'mississippi_bridge',prairie_bridge(),'River crossing option, original Minecraft bridge not canon literal.'),(5,'chicago_blocks',city(),'Chicago historic-inspired street facade, adapted.'),(6,'sugar_mountain',sugar_tree(),'Snowy tree, truthful trade story.'),(7,'gettysburg_ruin',gettysburg(),'Civil War ruin and water well.'),(8,'valentine_train',train(),'Decorative train and golden-spin encounter stage.'),(8,'union_beach_port',port(),'Ferry port, next stage launch.'),(9,'trinity_church',trinity(),'Trinity Church finish, original stylized architecture.')]
manifest=[]
for stage,name,b,desc in spec:
 a=b.write(name);a.update(stage=stage,description=desc,status='PLCRAFT-ADAPTATION: unplaced template');manifest.append(a)
(D/'pack.mcmeta').write_text(json.dumps({'pack':{'description':'PLCraft SBR staging landmark templates','min_format':[94,1],'max_format':[94,1]}},indent=2))
(D/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print('PASS',len(manifest),'templates,',sum(x['voxel_count'] for x in manifest),'blocks; format DataVersion 4671')
for m in manifest:print(m['stage'],m['template'],m['dimensions'],m['voxel_count'])
