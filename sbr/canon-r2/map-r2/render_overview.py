from pathlib import Path
import zipfile,gzip,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
file=Path(__file__).resolve().with_name('build_terrain.py')
env={'__file__':str(file),'__name__':'render_setup'}
exec(compile(file.read_text().split('with zipfile.ZipFile(BASE) as base:')[0],str(file),'exec'),env)
root=env['ROOT'];places=json.loads((root/'map-r2/placements.json').read_text())
fonts='/usr/share/fonts/truetype/dejavu/'
font=lambda n,b=False:ImageFont.truetype(fonts+('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'),n)
title=font(39,True);body=font(19);caption=font(15);num=font(16,True)
im=Image.new('RGB',(1740,1170),'#101923');d=ImageDraw.Draw(im)
d.text((25,19),'STEEL BALL RUN — PLCraft R2',font=title,fill='#f3d084')
d.text((27,67),'Данные реальных девяти трасс • голубой: основной маршрут • золото: альтернативный • метки: новые места',font=body,fill='#e1eaf2')
names=['Сан-Диего','Аризона','Скалистые горы','Канзас-Сити','Чикаго','Мэкино-Сити','Филадельфия','Юнион-Бич','Нью-Йорк']
label={'san_diego_church':'Санта-Мария','red_canyon_camp':'Лагерь','devils_palm':'Ладонь Дьявола','rocky_mountain_refuge':'Укрытие','ringo_cabin':'Дом Ринго','mississippi_bridge':'Мост','chicago_blocks':'Чикаго','sugar_mountain':'Sugar Mountain','gettysburg_ruin':'Геттисберг','valentine_train':'Поезд','union_beach_port':'Порт','trinity_church':'Тринити-черч'}
def rgb(s):
 key=s.split(':')[-1].split('[')[0]
 if 'leaves' in key or 'moss' in key:return (54,93,54)
 if 'grass' in key:return (82,119,70)
 if 'water' in key:return (41,115,156)
 if 'snow' in key or 'ice' in key:return (179,206,215)
 if 'red_sand' in key or 'terracotta' in key:return (161,95,64)
 if 'sand' in key:return (190,164,100)
 if 'wood' in key or 'log' in key or 'planks' in key:return (119,89,58)
 if 'dirt' in key:return (133,101,75)
 if 'stone' in key or 'andesite' in key:return (112,116,120)
 if 'deepslate' in key:return (64,70,79)
 if 'concrete' in key:return (151,157,168)
 if 'brick' in key:return (142,99,89)
 if 'gold' in key or 'yellow' in key:return (201,172,74)
 return (115,126,132)
with zipfile.ZipFile(root/'map-r2/PLCraftFrontier-1.1.1-CanonTerrain-R2.jar') as z:
 routes=env['parse_routes'](z.read('routes.txt'))
 for st in range(1,10):
  X,Y,Z,p,b,zones,runs,v=env['read_map'](gzip.decompress(z.read(f'terrain/{st}.frt.gz')),st)
  top=np.max(np.where(v>0,np.arange(Y,dtype=np.int16)[:,None,None],-1),axis=0)[:Z,:X]
  ids=np.take_along_axis(v[:,:Z,:X],np.maximum(top,0)[None,:,:],0)[0]
  palette=np.array([rgb(s) for s in p])
  a=palette[ids].astype(float)
  shade=np.clip(.77+(top-15)*.012,.68,1.20)
  a=np.uint8(np.clip(a*shade[:,:,None],0,255))
  panelx=20+(st-1)%3*575;panely=108+(st-1)//3*345
  d.rounded_rectangle((panelx,panely,panelx+555,panely+326),radius=16,fill='#1b2835',outline='#314252')
  d.text((panelx+14,panely+10),f'{st:02}  {names[st-1]}',font=body,fill='#f3d084')
  scale=min(525/X,245/Z);w,h=round(X*scale),round(Z*scale)
  ix=panelx+(555-w)//2;iy=panely+40+(245-h)//2
  tile=Image.fromarray(a).resize((w,h),Image.Resampling.NEAREST);im.paste(tile,(ix,iy))
  for k,color in [('route_main','#80e8ff'),('route_alt','#ffce58')]:
   pts=[(ix+x*scale,iy+zz*scale) for x,y,zz in routes[st][k]]
   d.line(pts,fill='#14202a',width=5);d.line(pts,fill=color,width=2)
  for n,e in enumerate([e for e in places if e['stage']==st],1):
   x,y,zz=e['origin'];ww,hh,dd=e['dimensions'];box=(ix+x*scale,iy+zz*scale,ix+(x+ww)*scale,iy+(zz+dd)*scale)
   d.rectangle(box,outline='#ff6c6c',width=3)
   cx,cz=(box[0]+box[2])/2,(box[1]+box[3])/2
   d.ellipse((cx-11,cz-11,cx+11,cz+11),fill='#bb343e',outline='white',width=1)
   d.text((cx,cz),str(n),font=num,fill='white',anchor='mm')
  legends='   '.join(f"{n} {label[e['name']]}" for n,e in enumerate([e for e in places if e['stage']==st],1))
  d.text((panelx+14,panely+296),legends,font=caption,fill='#ffb7ad')
d.text((27,1141),'Предпросмотр геометрии из FRT, не скриншот Minecraft. Новые здания вынесены за защищённые коридоры трасс.',font=caption,fill='#aab9c7')
im.save(root/'map-r2/PLCraft_SBR_R2_map_overview.png',optimize=True)
print('overview saved')
