from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,json,zipfile,hashlib,io
root=Path(__file__).parent
overlay=root/'overlay'
base=zipfile.ZipFile(root.parent.parent/'PLCraft_PNG_20261231/sources/R11.1.zip')
INK='#20212c'; DARK='#303344'; WHITE='#fff1db'
def art():
 im=Image.new('RGBA',(64,64),(0,0,0,0));return im,ImageDraw.Draw(im)
def poly(d,pts,fill,outline=INK,w=2):
 d.polygon(pts,fill=fill)
 if outline:d.line(list(pts)+[pts[0]],fill=outline,width=w,joint='curve')
def ln(d,pts,c,w=2):d.line(pts,fill=c,width=w,joint='curve')
def rect(d,b,fill,outline=None,w=1):d.rectangle(b,fill=fill,outline=outline,width=w)
def ell(d,b,fill,outline=INK,w=2):d.ellipse(b,fill=fill,outline=outline,width=w)
def arc(d,b,a,beta,c,w=3):d.arc(b,a,beta,fill=c,width=w)
def diamond(d,x,y,r,c,outline=INK):poly(d,[(x,y-r),(x+r,y),(x,y+r),(x-r,y)],c,outline,1)
def star(d,x,y,r,c,outline=INK):
 pts=[(x+math.sin(i*math.pi/5)* (r if i%2==0 else r*.43),y-math.cos(i*math.pi/5)*(r if i%2==0 else r*.43)) for i in range(10)]
 poly(d,pts,c,outline,2)
def sparkle(d,x,y,r,c):
 poly(d,[(x,y-r),(x+2,y-2),(x+r,y),(x+2,y+2),(x,y+r),(x-2,y+2),(x-r,y),(x-2,y-2)],c,None)
def save(im,path):
 p=overlay/path;p.parent.mkdir(parents=True,exist_ok=True);im.save(p,optimize=True)
def write_json(path,obj):
 p=overlay/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')
def portrait_hazenoki():
 im,d=art();skin='#e2ac89';sh='#b47563';hi='#f6d2ac';blond='#e8ddae';shadow='#a29e76'
 # broad shoulders, high dark tank
 poly(d,[(3,63),(7,49),(19,44),(23,38),(43,38),(49,47),(57,50),(61,63)],skin)
 poly(d,[(4,63),(8,52),(16,47),(19,63)],'#28303c');poly(d,[(46,63),(46,46),(55,50),(60,63)],'#28303c')
 poly(d,[(22,44),(31,48),(42,44),(45,63),(19,63)],'#32383b')
 # ears, neck, head jaw
 poly(d,[(20,37),(18,28),(14,27),(13,34),(17,39),(22,38)],sh)
 poly(d,[(45,28),(50,27),(51,33),(47,39),(43,38)],sh)
 poly(d,[(22,17),(39,16),(46,25),(45,38),(39,47),(31,50),(24,45),(19,36),(18,24)],skin)
 poly(d,[(39,17),(46,25),(45,38),(39,47),(31,50),(34,43),(40,34),(40,25)],sh,None)
 poly(d,[(20,22),(25,19),(31,19),(30,28),(21,31)],hi,None)
 # spiked slick short pale hair
 poly(d,[(12,29),(11,18),(14,10),(19,13),(22,4),(27,12),(32,2),(36,10),(42,3),(44,12),(50,7),(48,17),(53,18),(48,29),(44,21),(40,24),(36,18),(31,23),(24,19),(20,27),(17,24)],blond)
 poly(d,[(12,23),(14,15),(19,16),(20,22),(24,17),(29,21),(34,15),(38,21),(43,17),(47,24),(48,29),(44,21),(40,24),(36,18),(31,23),(24,19),(20,27),(17,24)],shadow,None)
 ln(d,[(22,11),(26,16),(32,11)],'#faf5d8',2);ln(d,[(39,10),(42,15),(46,12)],'#faf5d8',2)
 # narrow eyes, brows and a tight grin
 poly(d,[(20,28),(24,26),(30,28),(28,31),(23,31)],INK,None)
 poly(d,[(35,27),(41,26),(45,29),(41,31),(36,31)],INK,None)
 rect(d,(24,29,26,30),'#e6b66e');rect(d,(39,29,41,30),'#e6b66e')
 ln(d,[(19,25),(27,25),(30,27)],'#785849',2);ln(d,[(35,26),(43,24)],'#785849',2)
 ln(d,[(32,31),(30,36),(33,37)],'#955d50',2)
 poly(d,[(24,40),(31,39),(39,40),(37,44),(27,44)],INK,None)
 ln(d,[(27,41),(36,41)],WHITE,2)
 ln(d,[(24,45),(30,47),(36,45)],'#9b6757',1)
 return im
def portrait_charles():
 im,d=art();skin='#efc5ab';sh='#b2828d';hair='#a7c7d7';dark='#587894'
 poly(d,[(1,63),(8,51),(20,45),(25,38),(40,38),(46,46),(57,52),(63,63)],'#252b3e')
 poly(d,[(22,46),(32,51),(42,46),(47,63),(17,63)],'#354158')
 poly(d,[(7,55),(18,48),(23,50),(14,63),(1,63)],'#41485f',None)
 poly(d,[(44,47),(54,50),(62,62),(50,63)],'#191e31',None)
 # neck face
 poly(d,[(23,38),(42,37),(42,49),(34,52),(24,47)],skin)
 poly(d,[(17,20),(26,12),(40,12),(49,23),(44,41),(36,49),(27,46),(20,36)],skin)
 poly(d,[(40,15),(47,19),(49,23),(44,41),(36,49),(32,44),(39,36),(42,27)],sh,None)
 # swept up asymmetric hair, long bangs
 poly(d,[(13,32),(11,16),(17,18),(13,8),(22,12),(25,4),(30,10),(37,2),(40,10),(47,5),(46,13),(55,7),(52,21),(45,26),(44,17),(39,21),(37,30),(32,24),(31,16),(25,26),(22,21),(20,32)],hair)
 poly(d,[(13,25),(12,17),(20,20),(25,12),(29,16),(27,25),(22,20),(20,32),(16,28)],dark,None)
 poly(d,[(35,17),(41,10),(43,19),(39,24),(37,29),(32,24)],dark,None)
 ln(d,[(21,13),(25,9),(30,13)],'#e1f3f6',2);ln(d,[(40,7),(39,14),(45,12)],'#e1f3f6',2)
 # pronounced eyes & manga look 
 poly(d,[(22,28),(30,27),(31,30),(28,33),(23,32)],INK,None)
 poly(d,[(36,28),(44,27),(44,30),(40,33),(36,32)],INK,None)
 rect(d,(25,29,28,30),'#eff2f2');rect(d,(38,29,41,30),'#eff2f2');rect(d,(27,29,28,31),'#43556a');rect(d,(40,29,41,31),'#43556a')
 ln(d,[(21,26),(27,24),(31,26)],'#526c94',2);ln(d,[(35,26),(41,24),(45,25)],'#526c94',2)
 ln(d,[(31,31),(30,36),(33,36)],'#a06e76',2)
 ln(d,[(27,41),(33,42),(39,40)],'#624b62',2)
 # high shirt collar
 poly(d,[(22,44),(42,44),(43,51),(32,54),(21,51)],'#c4a78a')
 poly(d,[(23,46),(40,46),(40,49),(32,51),(23,49)],'#e4c8a9',None)
 ln(d,[(10,55),(32,61),(53,55)],'#c4a78a',4)
 return im
def portrait_kirara():
 im,d=art();skin='#edbbab';sh='#b1848f';hair='#26293d';teal='#379aab'
 # sharp asymmetrical bob silhouette
 poly(d,[(13,56),(10,22),(13,9),(20,4),(25,11),(39,10),(44,4),(51,8),(53,17),(55,37),(51,58),(42,52),(20,53)],hair)
 poly(d,[(4,63),(10,54),(21,49),(23,41),(41,41),(43,49),(55,55),(60,63)],skin)
 poly(d,[(4,63),(10,54),(19,51),(21,63)],'#dd9fa9')
 poly(d,[(45,51),(55,55),(60,63),(44,63)],'#dd9fa9')
 poly(d,[(18,20),(26,13),(40,13),(48,23),(47,34),(40,45),(32,49),(25,44),(19,37)],skin)
 poly(d,[(41,17),(47,24),(47,34),(40,45),(32,49),(35,40),(40,34),(42,25)],sh,None)
 # distinct teal front strands with bangs
 poly(d,[(12,24),(15,14),(20,9),(27,8),(29,17),(27,29),(21,33),(19,49),(15,45)],teal)
 poly(d,[(20,11),(25,10),(27,18),(24,26),(20,31),(19,24)],'#83c9c6',None)
 poly(d,[(26,8),(39,6),(49,13),(53,24),(49,38),(43,27),(41,20),(34,25),(31,19),(29,29),(25,27)],hair)
 poly(d,[(40,10),(49,15),(50,22),(45,20)],'#4a4b64',None)
 # narrow femme eyes and piercings
 poly(d,[(20,27),(25,25),(30,28),(28,33),(23,33)],INK,None)
 poly(d,[(35,28),(41,25),(45,28),(42,33),(36,32)],INK,None)
 rect(d,(23,28,28,31),'#765087');rect(d,(37,28,42,31),'#765087');sparkle(d,26,29,3,'#f8dd95');sparkle(d,40,29,3,'#f8dd95')
 ln(d,[(20,26),(25,24),(29,26)],'#3b2b4d',2);ln(d,[(35,26),(41,24),(44,26)],'#3b2b4d',2)
 ln(d,[(32,31),(30,35),(33,36)],'#a46c7e',1)
 poly(d,[(27,40),(31,39),(35,40),(38,39),(34,43),(29,43)],'#985774',None)
 for x,y in [(28,39),(35,39),(21,35),(43,35),(20,40),(44,40)]:ell(d,(x,y,x+2,y+2),'#f3dbb3',None)
 poly(d,[(22,47),(32,50),(42,47),(42,54),(32,57),(22,54)],'#2b263c')
 star(d,32,53,4,'#e8c369',None)
 return im
def rope_line(d,pts,w=8):
 ln(d,pts,INK,w+3);ln(d,pts,'#936344',w);ln(d,pts,'#d7ad70',max(w-3,1));ln(d,[(x-1,y-1) for x,y in pts],'#ffdd9e',max(w//3,1))
def rope_coil(d,box=(9,6,56,52),start=40,end=405):
 for c,w in [(INK,12),('#96643e',9),('#d4a36a',6),('#ffdf9a',2)]:
  arc(d,box,start,end,c,w)
def portrait_lasso():
 im,d=art()
 rope_coil(d,(9,8,56,51),0,360)
 # lasso tied crossover and hanging knot
 rope_line(d,[(20,46),(12,51),(17,55),(28,53),(41,59),(58,54)],8)
 rope_line(d,[(17,46),(23,50),(23,57),(10,58),(4,53)],8)
 for x,y in [(10,21),(11,35),(19,10),(35,8),(47,14),(55,29),(49,43),(33,51)]:
  ln(d,[(x-1,y-3),(x+3,y+1)],'#936344',2)
 sparkle(d,44,9,5,'#fff0c1')
 return im
def portrait_silent():
 im,d=art();gold='#d4a748';light='#ffe2a1';ochre='#a16f45';turq='#71abb0';deep='#285167'
 # war bonnet radiating silhouette, alternating feather tips
 for i in range(9):
  x=8+i*6;y=2+int(abs(i-4)**1.5)
  tip=(x, y);start=(28+(i-4)*3,25)
  pts=[(x-4,y+5),tip,(x+4,y+4),(start[0]+5,start[1]),(start[0]-5,start[1])]
  poly(d,pts,'#fff0c8',INK,1)
  poly(d,[tip,(x+4,y+4),(x+1,y+7),(x-3,y+6)],'#44465b',None)
  ln(d,[(x,y+8),(start[0],start[1])],'#cab77d',1)
 # side feathers
 for x in [9,51]:
  poly(d,[(x-3,19),(x+5,16),(x+6,30),(x+1,36),(x-4,29)],light)
  ln(d,[(x-1,21),(x+1,31)],'#554b59',2)
 poly(d,[(3,63),(7,49),(19,44),(24,39),(40,39),(45,45),(57,49),(61,63)],gold)
 poly(d,[(4,62),(7,51),(18,46),(24,62)],ochre,None);poly(d,[(42,46),(55,49),(60,63),(48,63)],ochre,None)
 # mask, geometric turquoise bands and open eye holes
 poly(d,[(18,20),(23,16),(41,16),(46,21),(44,36),(38,45),(26,45),(19,36)],deep)
 poly(d,[(19,22),(25,19),(39,19),(45,22),(44,28),(20,28)],gold)
 diamond(d,32,20,7,'#7858b6')
 rect(d,(22,28,29,32),'#202434');rect(d,(35,28,42,32),'#202434')
 rect(d,(24,29,27,30),'#9de2d1');rect(d,(37,29,40,30),'#9de2d1')
 ln(d,[(21,34),(30,34),(32,32),(34,34),(43,34)],turq,3)
 poly(d,[(23,37),(41,37),(37,43),(27,43)],'#dceee0')
 for x in [27,31,35,39]:ln(d,[(x,37),(x,42)],deep,1)
 # 2 prominent rose motifs
 for x in (24,40):
  for y in (50,59):
   ell(d,(x-4,y-4,x+4,y+4),'#b85c50',ochre,1);spiral=[(x+2,y),(x,y-2),(x-2,y),(x,y+2),(x+1,y+1)]
   ln(d,spiral,'#f3c78c',2)
 return im
def portrait_speed():
 im,d=art();orange='#e0935e';ochre='#a3533f';gold='#ebba65';red='#b54342';beige='#dfcbb1'
 poly(d,[(4,63),(7,53),(18,46),(23,41),(40,41),(46,47),(56,53),(60,63)],orange)
 # near skeletal neck bands and bandage
 poly(d,[(23,42),(42,42),(42,49),(39,54),(26,54),(22,50)],beige)
 for y in [45,49]:ln(d,[(24,y),(40,y+1)],'#9d7966',2)
 # head horns
 poly(d,[(19,30),(12,28),(5,20),(5,11),(12,16),(17,23),(23,23)],orange)
 poly(d,[(45,23),(50,23),(54,16),(60,11),(60,20),(52,28),(44,31)],orange)
 poly(d,[(16,23),(23,16),(41,16),(48,24),(45,38),(39,46),(25,46),(19,40)],orange)
 poly(d,[(41,17),(48,25),(45,38),(39,46),(34,46),(38,36),(41,29)],ochre,None)
 # bucket hat saffron spikes, side strings
 poly(d,[(19,26),(17,12),(20,7),(25,11),(29,5),(34,10),(41,6),(44,13),(47,10),(48,25)],red)
 poly(d,[(16,21),(23,18),(40,18),(49,22),(47,26),(17,26)],gold)
 for x in [20,29,38,46]:diamond(d,x,22,3,'#fce5a4')
 for x in (16,20,44,48):ln(d,[(x,26),(x-1 if x<32 else x+1,36)],beige,1)
 ell(d,(19,27,31,37),'#472d42');ell(d,(34,27,46,37),'#472d42')
 ell(d,(22,29,29,34),'#a84554',None);ell(d,(37,29,44,34),'#a84554',None)
 sparkle(d,25,31,3,'#f0ca83');sparkle(d,40,31,3,'#f0ca83')
 poly(d,[(26,38),(37,38),(40,42),(36,45),(27,45),(24,42)],INK,None)
 rect(d,(27,39,36,43),'#fff1c8')
 for x in [29,33,36]:ln(d,[(x,39),(x,43)],ochre,1)
 for x,y in [(11,56),(16,60),(20,53),(47,53),(52,59),(35,58)]:ell(d,(x,y,x+2,y+2),ochre,None)
 return im
PORTRAITS={
'ex_hazenoki':portrait_hazenoki,'ex_charles':portrait_charles,'ex_kirara':portrait_kirara,
'guide_706_oh_lonesome_me':portrait_lasso,'guide_707_in_a_silent_way':portrait_silent,'guide_803_speed_king':portrait_speed}
for key,fn in PORTRAITS.items():
 im=fn(); family='jojo' if key.startswith('guide') else 'jjk'
 for size in (16,32):
  save(im.resize((size,size),Image.Resampling.NEAREST),f'assets/plcweekend_icons/textures/review/{family}/portrait/{key}/{size}.png')
  # file aliases already exist; include their exact JSON (not edit original model contracts)
  for typ,tail in [('items',''),('models','item/')]:
   p=f'assets/plcweekend_icons/{typ}/{tail}review/{family}/portrait/{key}/{size}.json'
   if p not in base.namelist():raise ValueError(p)
   data=base.read(p);q=overlay/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data)
 if family=='jjk':
  p=f'assets/anime/items/hero/{key}.json';q=overlay/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(base.read(p))
def burst(d,x,y,r,inner,colors):
 pts=[]
 for i in range(20):
  a=i*math.pi/10;r2=r if i%2==0 else inner
  pts.append((x+math.cos(a)*r2,y+math.sin(a)*r2))
 poly(d,pts,colors[0],INK,3)
 pts2=[(x+(a-x)*.72,y+(b-y)*.72) for a,b in pts]
 poly(d,pts2,colors[1],None)
def tooth(d,c='#eef0e9'):
 poly(d,[(16,23),(24,17),(33,20),(41,17),(49,24),(46,39),(40,53),(35,50),(32,39),(29,38),(25,51),(19,49),(15,36)],c,INK,3)
 poly(d,[(33,20),(41,17),(49,24),(46,39),(40,53),(35,50),(33,39),(41,31),(42,23)],'#aabbd0',None)
 poly(d,[(20,23),(25,20),(33,23),(31,28),(22,28)],'#ffffff',None)
def tooth_bomb():
 im,d=art();burst(d,32,33,30,16,['#e85a29','#ffcf59'])
 tooth(d)
 for x,y in [(10,12),(55,18),(9,51),(53,53)]:sparkle(d,x,y,4,'#fff0ad')
 return im
def tooth_heal():
 im,d=art()
 arc(d,(6,11,57,51),200,355,'#132f27',9);arc(d,(6,11,57,51),200,355,'#2fbf88',5)
 poly(d,[(49,8),(60,14),(48,23),(49,16)],'#a1f2bd',INK,2)
 tooth(d,'#d7f0db')
 arc(d,(4,22,55,59),20,178,INK,8);arc(d,(4,22,55,59),20,178,'#32c18c',5)
 for x,y,s in [(8,13,6),(52,38,5),(11,50,5)]:
  rect(d,(x-1,y-s,x+1,y+s),'#9efaad',INK);rect(d,(x-s,y-1,x+s,y+1),'#9efaad',None)
 return im
def pen_icon():
 im,d=art()
 # ink wake and pen G nib
 arc(d,(4,12,53,60),22,235,'#2b1d49',11);arc(d,(4,12,53,60),22,235,'#8156b2',6)
 poly(d,[(12,53),(22,28),(38,32),(35,48),(12,57)],'#dfb950',INK,3)
 poly(d,[(12,53),(23,29),(30,31),(28,43)],'#fff0a3',None)
 ln(d,[(15,51),(31,35)],'#97608a',2)
 ell(d,(28,32,33,37),INK,None)
 poly(d,[(24,28),(44,6),(51,3),(58,11),(54,20),(35,39)],'#4c3a78',INK,3)
 poly(d,[(44,9),(48,7),(51,10),(32,31),(28,28)],'#a88ed0',None)
 poly(d,[(24,29),(29,24),(40,33),(35,39)],'#e5b968')
 for x,y in [(12,35),(5,47),(42,53),(51,38)]:diamond(d,x,y,3,'#a581dc')
 return im
def future_panel():
 im,d=art()
 # manga panel turning: three panels, one future cyan focus
 poly(d,[(5,14),(29,11),(57,17),(58,48),(35,53),(4,49)],'#ac9bbf',INK,3)
 poly(d,[(10,17),(29,15),(30,48),(9,45)],'#fff5e0')
 poly(d,[(33,15),(54,19),(53,44),(33,49)],'#fff2d6')
 poly(d,[(14,21),(25,20),(25,31),(14,30)],'#a4aabc',INK,1)
 poly(d,[(13,34),(25,35),(25,43),(12,41)],'#7e78a0',INK,1)
 poly(d,[(37,22),(49,22),(49,39),(34,43),(36,32)],'#56b9cf',INK,1)
 poly(d,[(37,35),(41,27),(44,24),(45,32),(49,34),(45,37),(39,40)],'#283454',None)
 sparkle(d,48,13,10,'#c7fcff');sparkle(d,52,10,5,'#59e2ef')
 return im
def southern_cross():
 im,d=art()
 # starfield diamond stroke + five named positions, no lettering
 poly(d,[(32,5),(57,32),(33,58),(8,32)],'#392650',INK,3)
 poly(d,[(32,12),(49,32),(33,50),(15,32)],'#574083',None)
 ln(d,[(31,12),(33,49)],'#a18ee4',2);ln(d,[(17,31),(47,29)],'#a18ee4',2);ln(d,[(34,29),(43,40)],'#a18ee4',2)
 for x,y,s in [(31,12,8),(33,49,9),(17,31,6),(47,29,6),(43,40,4)]:
  sparkle(d,x,y,s,'#fef5ff')
  diamond(d,x,y,2,'#dc9fff',None)
 return im
def equal_star():
 im,d=art()
 arc(d,(4,18,60,55),185,325,'#64396d',8);arc(d,(4,18,60,55),185,325,'#f0a2dd',4)
 arc(d,(4,8,60,45),12,145,'#64396d',8);arc(d,(4,8,60,45),12,145,'#f0a2dd',4)
 for x in (19,45):
  star(d,x,31,16,'#e36fc7')
  star(d,x,31,9,'#ffe7ba',None)
 poly(d,[(28,30),(36,30),(36,27),(42,32),(36,37),(36,34),(28,34)],'#fff1d2',INK,1)
 return im
def lasso_cast():
 im,d=art()
 rope_line(d,[(8,58),(16,47),(26,38),(35,32),(44,39)],7)
 rope_coil(d,(14,8,56,40),0,360)
 for x,y in [(54,7),(42,3),(8,20)]:sparkle(d,x,y,5,'#fff0b0')
 return im
def rope_slide():
 im,d=art()
 rope_line(d,[(7,52),(19,42),(29,34),(43,21),(57,10)],9)
 # movable silhouette three segments distinct
 for x,y in [(18,40),(30,30),(41,20)]:
  poly(d,[(x-5,y-7),(x+3,y-10),(x+8,y-5),(x+4,y+2),(x-3,y+3)],'#dceadf',INK,2)
 poly(d,[(32,11),(54,3),(53,20),(48,16),(40,26),(35,21),(44,10)],'#90d8bd',INK,2)
 return im
def rope_release():
 im,d=art()
 rope_line(d,[(3,43),(15,34),(24,29),(18,20),(9,24)],8)
 rope_line(d,[(34,35),(42,44),(55,33),(57,18)],8)
 burst(d,31,30,14,6,['#b89ada','#fff3b7'])
 for pts in [[(19,54),(11,57),(17,47)],[(48,10),(53,4),(43,6)]]:poly(d,pts,'#e6af6b',INK,1)
 return im
def sound_record():
 im,d=art()
 # tablet recording pulse stylized sound and four signal arcs
 poly(d,[(11,17),(45,10),(52,18),(49,47),(18,55),(11,48)],'#c0a266',INK,3)
 poly(d,[(17,21),(42,15),(45,43),(20,48)],'#344764',INK,2)
 ln(d,[(20,36),(24,36),(27,27),(30,41),(34,25),(37,35),(43,35)],'#a8f4ea',3)
 for w,c in [(5,INK),(2,'#99e3ee')]:
  arc(d,(29,1,62,34),275,80,c,w)
 diamond(d,53,48,6,'#ffe2a4')
 return im
def sound_mark():
 im,d=art()
 # hanging crystalline audio sigil
 poly(d,[(32,6),(51,18),(55,40),(33,57),(10,40),(13,19)],'#377083',INK,3)
 poly(d,[(32,12),(45,21),(48,37),(32,49),(17,37),(20,22)],'#99c9c4',None)
 # faceted dark central waveform
 poly(d,[(19,29),(26,24),(29,31),(34,16),(39,31),(45,27),(47,33),(37,42),(32,30),(29,43)],'#2b3553')
 ln(d,[(14,20),(9,13),(17,8)],'#d1f6e5',3)
 ln(d,[(49,45),(55,52),(47,59)],'#d1f6e5',3)
 return im
def sound_release():
 im,d=art()
 burst(d,38,30,25,12,['#4a7c91','#92e1d7'])
 poly(d,[(5,44),(13,38),(9,25),(20,31),(27,19),(28,31),(40,12),(37,28),(58,16),(45,35),(58,40),(40,40),(40,53),(28,43),(17,57),(16,45)],'#eeeaba',INK,2)
 poly(d,[(7,44),(21,37),(35,34),(48,29),(41,40),(28,39),(18,50)],'#a0cbcb',None)
 return im
def heat_touch():
 im,d=art()
 # index hand pointing to singular glowing spot
 poly(d,[(7,55),(15,42),(18,31),(18,23),(25,19),(30,24),(34,17),(48,9),(54,12),(52,19),(36,31),(46,30),(49,37),(43,44),(28,50),(21,61)],'#df9560',INK,3)
 poly(d,[(8,55),(14,43),(28,38),(43,32),(49,37),(43,44),(28,50),(21,61)],'#a85842',None)
 for c,r in [('#962a45',11),('#e35f39',8),('#ffcb5c',5)]:
  ell(d,(54-r,15-r,54+r,15+r),None,c,2)
 sparkle(d,54,15,4,'#fff3c9')
 return im
def heat_store():
 im,d=art()
 poly(d,[(32,4),(54,20),(54,43),(32,59),(10,43),(10,20)],'#4f303b',INK,3)
 poly(d,[(32,10),(48,23),(48,40),(32,51),(16,40),(16,23)],'#87413e')
 # contact point / stored heat cells
 for r,c in [(15,'#cb6244'),(10,'#ee9353'),(5,'#ffe392')]:
  ell(d,(32-r,32-r,32+r,32+r),None,c,4)
 rect(d,(29,29,35,35),'#fff4cd')
 for x,y in [(32,9),(49,21),(49,43),(32,55),(15,43),(15,21)]:diamond(d,x,y,3,'#e8c285')
 return im
def heat_release():
 im,d=art()
 # radial emission of a localized heat source   
 for r,c in [(27,'#642c40'),(20,'#b84b41'),(13,'#ed9354')]:
  arc(d,(31-r,31-r,31+r,31+r),195,340,c,5)
  arc(d,(31-r,31-r,31+r,31+r),15,160,c,5)
 burst(d,32,32,23,9,['#ea663d','#ffd571'])
 ell(d,(26,26,38,38),'#fff5cd',None)
 for x,y,size in [(10,10,4),(53,52,4),(54,11,4),(9,54,4)]:sparkle(d,x,y,size,'#ffe4a0')
 return im
def summon_lasso():
 im=portrait_lasso();d=ImageDraw.Draw(im)
 # accent on bottom around summoning coil only
 arc(d,(3,37,61,62),2,178,'#67bda7',2)
 sparkle(d,53,8,7,'#aefbea')
 return im
def summon_silent():
 im=portrait_silent();d=ImageDraw.Draw(im)
 arc(d,(3,38,61,60),0,180,'#8bd4d2',3)
 sparkle(d,58,14,5,'#dafbef')
 return im
def summon_heat():
 im=portrait_speed();d=ImageDraw.Draw(im)
 arc(d,(3,39,61,62),0,180,'#efaa5e',3)
 sparkle(d,58,14,5,'#ffe5aa')
 return im
SKILLS={
'ex_hazenoki/r':tooth_bomb,'ex_hazenoki/g':tooth_heal,'ex_charles/r':pen_icon,'ex_charles/g':future_panel,'ex_kirara/r':southern_cross,'ex_kirara/g':equal_star}
for key,fn in SKILLS.items():
 save(fn(),f'assets/anime/textures/item/skill/{key}.png')
 for typ,tail in [('items',''),('models','item/')]:
  p=f'assets/anime/{typ}/{tail}skill/{key}.json'
  q=overlay/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(base.read(p))
JOJO_SKILLS={
 '706':{'cast':lasso_cast,'slide':rope_slide,'release':rope_release,'summon':summon_lasso},
 '707':{'record':sound_record,'mark':sound_mark,'release':sound_release,'summon':summon_silent},
 '803':{'touch':heat_touch,'store':heat_store,'release':heat_release,'summon':summon_heat}}
for sid, skills in JOJO_SKILLS.items():
 for key,fn in skills.items():
  # stable new model aliases dedicated to item icons (never stand body model, never animation asset)
  prefix=f'review/jojo/ability/{sid}/{key}'
  save(fn(),f'assets/plcweekend_icons/textures/{prefix}.png')
  write_json(f'assets/plcweekend_icons/models/item/{prefix}.json',{'parent':'minecraft:item/generated','textures':{'layer0':f'plcweekend_icons:{prefix}'}})
  write_json(f'assets/plcweekend_icons/items/{prefix}.json',{'model':{'type':'minecraft:model','model':f'plcweekend_icons:item/{prefix}'}})
# Existing live-item contracts; model path is immutable. Values are source-backed.
LEGACY_BINDINGS={
 'anime:ability/jj/stand_c2b397851':('706','summon'),
 'anime:ability/jj/stand_83dde56e6':('707','summon'),
 'anime:ability/jj/stand_0b504980c':('803','summon'),
 'anime:ability/jj/burn_54bca57d2':('803','touch'),
 'anime:ability/jj/blast_b0aac5e2b':('803','store'),
 'anime:ability/jj/wave_429798a55':('803','release')}
binding_file=root/'exact_jojo_bindings.json'
if binding_file.exists():LEGACY_BINDINGS.update({k:tuple(v) for k,v in json.loads(binding_file.read_text()).items()})
for alias,(sid,key) in LEGACY_BINDINGS.items():
 ns,ident=alias.split(':')
 entry=f'assets/{ns}/items/{ident}.json'
 modelid=json.loads(base.read(entry))['model']['model']
 mns,mident=modelid.split(':')
 model=f'assets/{mns}/models/{mident}.json'
 content=json.loads(base.read(model))
 assert content['parent']=='minecraft:item/generated' and 'elements' not in content,(entry,model)
 texid=content['textures']['layer0'];tns,tident=texid.split(':')
 tex=f'assets/{tns}/textures/{tident}.png'
 assert tex in base.namelist(),tex
 # retain exact prior resolution (no new references)
 im=JOJO_SKILLS[sid][key]().resize(Image.open(io.BytesIO(base.read(tex))).size,Image.Resampling.NEAREST)
 save(im,tex)
 for p in (entry,model):
  dest=overlay/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(base.read(p))
