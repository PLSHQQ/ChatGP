from PIL import Image,ImageDraw,ImageFont
from build_landmarks import spec
import math
COLORS={'stone_bricks':'#90908c','mossy_stone_bricks':'#788470','smooth_sandstone':'#ead9aa','red_sandstone':'#bf673b','sandstone':'#e0c18c','smooth_red_sandstone':'#c87943','red_terracotta':'#ac5542','dark_oak_planks':'#48312a','deepslate_tiles':'#454852','smooth_quartz':'#ece9e1','quartz_block':'#e9e9df','chiseled_stone_bricks':'#a0a29b','yellow_stained_glass':'#eeb94f','blue_stained_glass':'#5299ca','pink_stained_glass':'#e68cbc','pink_terracotta':'#ae646e','gold_block':'#e5b72d','oak_planks':'#aa8051','spruce_planks':'#725239','stripped_acacia_log':'#a9673c','stripped_spruce_log':'#9d744f','stripped_dark_oak_log':'#6d4d39','stripped_oak_log':'#b38b51','spruce_log':'#6d563e','spruce_leaves':'#568454','snow_block':'#e8f2f5','white_wool':'#f1e9d8','light_gray_wool':'#a5a39a','orange_wool':'#eaa350','campfire':'#ef8734','barrel':'#845733','hay_block':'#c1a449','cobblestone':'#85837b','mossy_cobblestone':'#78866c','cobblestone_wall':'#85837b','lantern':'#edc255','amethyst_block':'#9d72be','stone':'#90918e','deepslate':'#686a70','coarse_dirt':'#907350','bricks':'#a96758','glass':'#bad7db','water':'#5aadd5','red_stained_glass':'#c95751','spruce_fence':'#785941','oak_fence':'#a18056','dark_oak_fence':'#483c36','iron_bars':'#a8b2ba','gravel':'#a19a91','polished_blackstone':'#3e4148','rail':'#9f957f','black_concrete':'#252a31','iron_block':'#bfc4c8','blackstone':'#42444c','red_nether_bricks':'#783941','smooth_stone':'#b3b0a7'}
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; title=ImageFont.truetype(fontpath,22); sm=ImageFont.truetype(fontpath,14)
canvas=Image.new('RGB',(1400,1230),'#e7e5df');draw=ImageDraw.Draw(canvas);draw.text((35,19),'PLCraft • STEEL BALL RUN | 12 оригинальных шаблонов',font=title,fill='#232d36');draw.text((36,52),'Изометрия блоков (не скриншоты клиента Minecraft)',font=sm,fill='#56616b')
def rgb(hex):return tuple(int(hex[i:i+2],16) for i in (1,3,5))
def shade(c,k):return tuple(min(255,int(v*k)) for v in c)
for i,(stage,name,b,desc) in enumerate(spec):
 x0=(i%3)*460+10;y0=(i//3)*285+82;draw.rounded_rectangle((x0,y0,x0+450,y0+275),radius=10,fill='#f8f6ee',outline='#c7c5be');draw.text((x0+14,y0+10),f'{stage}. {name.replace("_"," ")}',font=sm,fill='#202c33')
 blocks={p:m.split(':')[1] for p,m in b.blocks.items() if not m.endswith(':air')};S=min(260/(b.size[0]+b.size[2]),180/(b.size[1]+(b.size[0]+b.size[2])/2))*1.1
 def proj(x,y,z):return (x0+225+(x-z)*S-(b.size[0]-b.size[2])*S/2, y0+224+(x+z)*S/2-(b.size[0]+b.size[2])*S/4-y*S)
 for (x,y,z),m in sorted(blocks.items(), key=lambda q:(sum(q[0]),q[0][1])):
  c=rgb(COLORS.get(m,'#9b9f9b'))
  if (x,y+1,z) not in blocks:draw.polygon([proj(x,y+1,z),proj(x+1,y+1,z),proj(x+1,y+1,z+1),proj(x,y+1,z+1)],fill=shade(c,1.10))
  if (x+1,y,z) not in blocks:draw.polygon([proj(x+1,y,z),proj(x+1,y,z+1),proj(x+1,y+1,z+1),proj(x+1,y+1,z)],fill=shade(c,0.68))
  if (x,y,z+1) not in blocks:draw.polygon([proj(x,y,z+1),proj(x+1,y,z+1),proj(x+1,y+1,z+1),proj(x,y+1,z+1)],fill=shade(c,0.85))
 draw.text((x0+14,y0+252),f'{b.size[0]}×{b.size[1]}×{b.size[2]} • {len(b.blocks)} блоков',font=sm,fill='#55606a')
canvas.save('PLCraft_SBR_landmarks_preview.png')
