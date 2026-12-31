#!/usr/bin/env python3
"""Hand-authored in-game sprite geometry, per phase. No downloaded textures."""
from PIL import Image, ImageDraw
from pathlib import Path
import math, json, hashlib, re
ROOT=Path(__file__).parent
PACK=ROOT/'overlay'
KEYS={
  'rope_bind': ('jojo', '706','Taut rope tether', '#efbe69','#82502a','#fff2c7'),
  'rope_glide': ('jojo','706','Rope glide', '#e4a857','#773e22','#fff2c7'),
  'rope_release': ('jojo','706','Rope release',' #efbe69'.strip(),'#80512f','#fff2c7'),
  'sound_record': ('jojo','707','Stored sound glyph', '#d2baef','#554478','#fff2dd'),
  'sound_mark': ('jojo','707','Sound mark', '#dbb2f3','#604478','#faecff'),
  'sound_release': ('jojo','707','Triggered sound shock', '#dec7f5','#5a3e83','#fff0ff'),
  'heat_touch': ('jojo','803','Transferred heat',' #ea8b55'.strip(),'#7f2938','#ffe6ab'),
  'heat_charge': ('jojo','803','Heat buildup', '#ffa146','#9a372d','#fff3b1'),
  'heat_release': ('jojo','803','Released stored heat', '#ef734c','#702039','#ffe3aa'),
  'hazenoki_r': ('jjk','ex_hazenoki','Exploding flesh projectile/impact','#ff9b68','#a6383c','#fff0c1'),
  'hazenoki_g': ('jjk','ex_hazenoki','Reverse cursed technique','#a3e5b3','#345e68','#efffe9'),
  'charles_r': ('jjk','ex_charles','G Warstaff strike','#b6dded','#59467f','#eff8ff'),
  'charles_g': ('jjk','ex_charles','Future panel','#bdb8f9','#604a97','#fdf8ff'),
  'kirara_r': ('jjk','ex_kirara','Southern Cross mark','#cab7fa','#55418f','#f4e3ff'),
  'kirara_g': ('jjk','ex_kirara','Love Rendezvous constellation','#88e0f6','#523980','#f7e9ff'),
}
def star(d,x,y,r,c,outline=None,spikes=4):
    pts=[]
    for i in range(spikes*2):
        a=-math.pi/2+i*math.pi/spikes
        R=r if i%2==0 else r*.31
        pts.append((round(x+math.cos(a)*R),round(y+math.sin(a)*R)))
    d.polygon(pts,fill=c,outline=outline)
def arcs(d,box,angles,color,w=2):
    for a,b in angles: d.arc(box,start=a,end=b,fill=color,width=w)
def line(d,pts,shadow,base,hi,width=5):
    d.line(pts,fill=shadow,width=width+2,joint='curve')
    d.line(pts,fill=base,width=width,joint='curve')
    d.line([(x-1,y-1) for x,y in pts],fill=hi,width=1,joint='curve')
def poly(d,pts,shadow,base,hi):
    d.polygon(pts,fill=base,outline=shadow,width=2)
    d.line([pts[0],pts[1],pts[2]],fill=hi,width=2)
def circles(d,phase,base,shadow,hi):
    R=16+phase*5
    b=(31-R,31-R,31+R,31+R)
    arcs(d,b,[(0,61),(77,168),(186,248),(263,346)],shadow,5)
    arcs(d,b,[(0,61),(77,168),(186,248),(263,346)],base,3)
    arcs(d,(32-R,32-R,32+R,32+R),[(6,49),(85,154),(192,240),(270,336)],hi,1)
def render(key,phase):
    _,_,_,base,shadow,hi=KEYS[key]
    im=Image.new('RGBA',(64,64),(0,0,0,0));d=ImageDraw.Draw(im)
    if key=='rope_bind':
        # Two lashing loops wrapping a central point, not generic aura.
        ys=[13,9,6]; y=ys[phase]
        P=[(8,51),(14,37),(43,18),(51,y),(42,5+phase*2),(10,22),(11,34),(23,38),(46,31),(54,42),(37,53),(22,49)]
        line(d,P,shadow,base,hi,4); star(d,46,15,4,hi)
    elif key=='rope_glide':
        # Zigzag ribbon with forward chevron and braided strands.
        P=[(6,53),(16,44),(15,30-phase*4),(35,35-phase*3),(29,19),(53,8)]
        line(d,P,shadow,base,hi,5)
        for t in [(27,47),(43,35),(53,20)]:
            x,y=t; d.line([(x-7,y+6),(x,y),(x-4,y)],fill=hi,width=2)
    elif key=='rope_release':
        for s in (-1,1):
            P=[(32+s*(4+phase*3),32),(32+s*13,23+s*phase),(32+s*20,24+s*phase),(32+s*27,15+s*phase)]
            line(d,P,shadow,base,hi,4)
        star(d,32,31,9+phase*3,hi,shadow)
        for x,y in ((23,17),(39,45),(12,42),(53,25)): d.line([(x,y),(x+3,y-3)],fill=base,width=2)
    elif key=='sound_record':
        # Engraved repeating waveform between panel brackets.
        circles(d,phase,base,shadow,hi)
        line(d,[(12,33),(19,33),(24,17+phase*3),(30,45-phase*2),(36,24),(41,38),(45,32),(51,32)],shadow,base,hi,3)
        for s in (-1,1): d.rectangle((31+s*23-1,24,31+s*23+1,39),fill=hi)
    elif key=='sound_mark':
        # Embossed onomatopoeic glyph: stylized sound blocks.
        pts=[(9,8),(55,8),(48,49),(25,49),(15,57)]
        poly(d,pts,shadow,base,hi)
        d.polygon([(15,15),(48,15),(42,42),(22,42)],fill=(34,27,48,210))
        line(d,[(19,34),(19,21),(32,21),(32,35)],shadow,base,hi,3)
        line(d,[(36,22),(37,38),(43,38)],shadow,base,hi,3)
        star(d,48,47,5+phase*2,hi,shadow)
    elif key=='sound_release':
        # Concentric pressure-wave wedges leaving the mark.
        for r in (11,19+phase*2,27+phase):
            b=(31-r,31-r,31+r,31+r)
            arcs(d,b,[(30,145),(210,325)],shadow,4)
            arcs(d,b,[(30,145),(210,325)],base,2)
        for x,y in ((18,14),(46,49),(10,37),(54,24)): star(d,x,y,3+phase,hi)
        line(d,[(25,35),(31,20),(31,33),(39,28),(33,44)],shadow,hi,base,3)
    elif key=='heat_touch':
        # Palm-shaped red heat stamp with heated fingertips.
        P=[(18,50),(16,33),(10,24),(14,20),(22,27),(22,12),(27,11),(28,25),(31,7),(36,8),(36,24),(39,10),(44,12),(43,29),(47,18),(51,22),(48,39),(43,50)]
        poly(d,P,shadow,base,hi)
        d.ellipse((25,29,39,43),fill=shadow,outline=hi,width=2)
        star(d,33,36,6+phase*2,hi,shadow)
    elif key=='heat_charge':
        # Heat circles and arcs.
        for r in (8,16+phase*2,24+phase):
            arcs(d,(31-r,31-r,31+r,31+r),[(9,78),(105,165),(191,252),(282,343)],shadow,4)
            arcs(d,(31-r,31-r,31+r,31+r),[(9,78),(105,165),(191,252),(282,343)],base,2)
        star(d,31,31,12+phase*2,hi,shadow,6)
    elif key=='heat_release':
        for a in range(0,360,45):
            t=math.radians(a);r=16+phase*4
            p=[(31,31),(round(31+math.cos(t-.23)*r*.63),round(31+math.sin(t-.23)*r*.63)),(round(31+math.cos(t)*r),round(31+math.sin(t)*r)),(round(31+math.cos(t+.18)*r*.65),round(31+math.sin(t+.18)*r*.65))]
            d.polygon(p,fill=base,outline=shadow)
        star(d,31,31,15-phase*2,hi,shadow,7)
    elif key=='hazenoki_r':
        # Flesh fragment with radial blasts; no gore.
        for a in range(0,360,60):
            t=math.radians(a+phase*10);r=17+phase*3
            star(d,round(31+math.cos(t)*r),round(31+math.sin(t)*r),5,base,shadow)
        star(d,31,31,18+phase*2,base,shadow,8)
        d.ellipse((23,18,42,38),fill='#f4ddcb',outline=shadow,width=3)
        d.polygon([(23,28),(29,43),(34,31),(40,42),(42,26)],fill='#f4ddcb',outline=shadow)
        star(d,33,27,6,hi)
    elif key=='hazenoki_g':
        # Clean repair flow: curved cursed energy, cross restoring center.
        circles(d,phase,base,shadow,hi)
        p=[(27,12),(37,12),(37,26),(51,26),(51,37),(37,37),(37,51),(27,51),(27,37),(13,37),(13,26),(27,26)]
        poly(d,p,shadow,base,hi);star(d,32,31,5,hi)
    elif key=='charles_r':
        # G-warstaff writing nib with kinetic ink trails.
        line(d,[(7,54),(35,26)],shadow,base,hi,5)
        P=[(33,30),(38,13),(55,7),(49,24),(32,35)]
        poly(d,P,shadow,base,hi);d.line([(34,29),(48,15)],fill=shadow,width=2)
        for i in range(3): d.line([(9+i*6,34-i*3),(26+i*7,18-i*3-phase)],fill=hi,width=2)
    elif key=='charles_g':
        # Future manga panel; second panel offset to signal predicted motion.
        X=phase*2
        for x,y in [(15-X,12-X),(27+X,23+X)]:
            d.rectangle((x,y,x+25,y+27),fill=(34,29,54,180),outline=shadow,width=3)
            d.rectangle((x+1,y+1,x+24,y+26),outline=base,width=1)
            star(d,x+14,y+13,5,hi,shadow)
            d.line([(x+3,y+22),(x+8,y+18),(x+14,y+23),(x+20,y+18)],fill=base,width=1)
    elif key in ('kirara_r','kirara_g'):
        # Five actual Southern Cross positions, linked in the cast's symbolic route.
        pts=[(31,11),(18,27),(40,31),(28,51),(49,17)]
        route=[pts[0],pts[4],pts[2],pts[3],pts[1],pts[0]] if key.endswith('g') else [pts[0],pts[1],pts[2],pts[3]]
        if key.endswith('g'): circles(d,phase,base,shadow,hi)
        d.line(route,fill=shadow,width=4,joint='curve')
        d.line(route,fill=base,width=2,joint='curve')
        for i,(x,y) in enumerate(pts):
            star(d,x,y,8 if i==phase else 5,hi if i==phase else base,shadow)
    # Fade only the outer fringe, no noisy glow. Distinct content remains legible.
    if phase==2:
        alpha=im.getchannel('A'); alpha=alpha.point(lambda x:int(x*.78)); im.putalpha(alpha)
    return im

def wjson(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n')
def main():
    rows=[]; sheet=Image.new('RGBA',(3*72, len(KEYS)*72),(20,23,30,255)); sd=ImageDraw.Draw(sheet)
    for i,(key,(family,owner,meaning,*palette)) in enumerate(KEYS.items()):
        for p in range(3):
            rel=f'effect/{key}/f{p}'
            tex=PACK/'assets/plcnewfx/textures/item'/f'{rel}.png';tex.parent.mkdir(parents=True,exist_ok=True)
            sprite=render(key,p);sprite.save(tex)
            model=PACK/'assets/plcnewfx/models/item'/f'{rel}.json'
            item=PACK/'assets/plcnewfx/items'/f'{rel}.json'
            wjson(model,{'parent':'minecraft:item/generated','textures':{'layer0':f'plcnewfx:item/{rel}'}})
            wjson(item,{'model':{'type':'minecraft:model','model':f'plcnewfx:item/{rel}'}})
            rows.append({'key':key,'family':family,'legacy_id':owner,'meaning':meaning,'phase':p,'model_id':f'plcnewfx:{rel}','paths':[str(x.relative_to(PACK)) for x in (item,model,tex)]})
            sheet.alpha_composite(sprite,(p*72+4,i*72+4))
    sheet.resize((sheet.width*2,sheet.height*2),Image.Resampling.NEAREST).save(ROOT/'contact_sheet.png')
    wjson(ROOT/'asset_manifest.json',rows)
if __name__=='__main__':main()
