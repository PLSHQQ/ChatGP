"""Generate exact additive/fallback overlay from acquired live zz_jjall & W4 functions.
Storage enable gate defaults OFF. Existing jj_o owner assignment and st_pl remain.
The only native replacements are three exact summon routes. Existing recall immediately removes legacy stand ownership.
"""
from pathlib import Path
import json,re,zipfile,hashlib
R=Path(__file__).resolve().parents[1]
src=R.parent/'source'
base=src/'zz_jjall'/'data'/'jj'/'function'
out=R/'runtime'/'jojo_dp'
fn=out/'data'/'plc_newanim'/'function'
stand={706:('oh_lonesome_me',['summon','idle','slither','lash','object_transfer','snare','hurt','recall']),707:('in_a_silent_way',['summon','idle','walk','sound_trap','sound_release','guard','hurt','recall']),803:('speed_king',['summon','idle','walk','heat_touch','stored_heat','guard','hurt','recall'])}
m=json.loads((R/'manifest.json').read_text())
def write(p,s):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s.rstrip()+'\n')
def cmd(name, s):write(fn/(name+'.mcfunction'),s)
def dump(p,d):write(p,json.dumps(d,separators=(',',':')))
dump(out/'pack.mcmeta',{'pack':{'description':'PLCraft newanim JoJo 706 707 803 / default OFF / exact fallback','min_format':[94,1],'max_format':[94,1]}})
dump(out/'data'/'minecraft'/'tags'/'function'/'load.json',{'values':['plc_newanim:load']})
dump(out/'data'/'minecraft'/'tags'/'function'/'tick.json',{'values':['plc_newanim:tick']})
cmd('load','\n'.join('scoreboard objectives add '+x+' dummy' for x in ['pna_cfg','pna_state','pna_age','pna_frame','pna_aux','pna_x','pna_z','pna_oldx','pna_oldz','pna_move'])+'\nexecute unless score #enabled pna_cfg matches 0..1 run scoreboard players set #enabled pna_cfg 0\nscoreboard players set #two pna_aux 2')
# default OFF, operator enable after actual pack deployment and real client approval.
cmd('tick','''execute if score #enabled pna_cfg matches 1 as @e[type=minecraft:item_display,tag=plc_newanim_jo,tag=!jj_new,scores={jj_o=1..}] at @s run function plc_newanim:actor/tick
# disabling immediately deletes only new cosmetic models. Base behavior unchanged next summon.
execute unless score #enabled pna_cfg matches 1 run kill @e[type=minecraft:item_display,tag=plc_newanim_jo]''')
cmd('actor/tick','''execute if entity @s[tag=plc_newanim_recall] run return run function plc_newanim:actor/recall_tick
execute unless entity @s[tag=jj_stand] run return run kill @s
# Native jj_o score remains sole owner identity. Kill unloaded-owner orphan when encountered.
scoreboard players operation #owner pna_aux = @s jj_o
scoreboard players set #present pna_aux 0
execute as @a[tag=jj_st,distance=..8] if score @s jj_o = #owner pna_aux run scoreboard players set #present pna_aux 1
execute unless score #present pna_aux matches 1 run return run kill @s
# Position delta is visual-only and excludes y hover. Idle/walk can only change while not in a cast state.
execute store result score @s pna_x run data get entity @s Pos[0] 100
execute store result score @s pna_z run data get entity @s Pos[2] 100
scoreboard players operation #dx pna_aux = @s pna_x
scoreboard players operation #dz pna_aux = @s pna_z
scoreboard players operation #dx pna_aux -= @s pna_oldx
scoreboard players operation #dz pna_aux -= @s pna_oldz
scoreboard players set @s pna_move 0
execute if score #dx pna_aux matches ..-2 run scoreboard players set @s pna_move 1
execute if score #dx pna_aux matches 2.. run scoreboard players set @s pna_move 1
execute if score #dz pna_aux matches ..-2 run scoreboard players set @s pna_move 1
execute if score #dz pna_aux matches 2.. run scoreboard players set @s pna_move 1
scoreboard players operation @s pna_oldx = @s pna_x
scoreboard players operation @s pna_oldz = @s pna_z
execute if score @s pna_state matches 1 if score @s pna_move matches 1 run function plc_newanim:actor/move
execute if score @s pna_state matches 2 if score @s pna_move matches 0 run function plc_newanim:actor/idle
function plc_newanim:actor/frame
scoreboard players add @s pna_age 1''')
cmd('actor/move','scoreboard players set @s pna_state 2\nscoreboard players set @s pna_age 0')
cmd('actor/idle','scoreboard players set @s pna_state 1\nscoreboard players set @s pna_age 0')
cmd('actor/recall_begin','''tag @s remove jj_stand
tag @s add plc_newanim_recall
scoreboard players set @s pna_state 7
scoreboard players set @s pna_age 0''')
cmd('actor/recall_tick','''execute if score @s pna_age matches 12.. run return run kill @s
scoreboard players operation #owner pna_aux = @s jj_o
scoreboard players set #present pna_aux 0
execute as @a[distance=..8] if score @s jj_o = #owner pna_aux run scoreboard players set #present pna_aux 1
execute unless score #present pna_aux matches 1 run return run kill @s
function plc_newanim:actor/frame
scoreboard players add @s pna_age 1''')
cmd('actor/frame','''# Only one of the known stand tags is assigned in exact summon functions.
execute if entity @s[tag=pna_706] run function plc_newanim:frames/706
execute if entity @s[tag=pna_707] run function plc_newanim:frames/707
execute if entity @s[tag=pna_803] run function plc_newanim:frames/803''')
# 707/803 retain exact old floating labels. 706 W4 retained public rope marker tags.
fallback={}
z=zipfile.ZipFile(src/'PLCraft_JoJo_Visual_Forms_W4.zip')
fallback[706]=z.read('data/jj/function/sm/706.mcfunction').decode()
for i in [707,803]:fallback[i]=(base/'sm'/f'{i}.mcfunction').read_text()
# Actual model extents: compute sizes/vertical offsets from asset geometry. In 706 rope, base is compact; rig justified by geometry.
resource=zipfile.ZipFile(src.parent.parent/'PLCraft_PNG_20261231'/'sources'/'R11.1.zip')
for id,(slug,states) in stand.items():
 coords=[]
 for q in m['jojo_existing'][str(id)]['states']['idle']:
  ns,p=q['id'].split(':');d=json.loads(resource.read(f'assets/{ns}/models/pose/{p}.json'))
  for e in d['elements']:coords+= [e['from'],e['to']]
 low=[min(c[i] for c in coords) for i in range(3)]; high=[max(c[i] for c in coords) for i in range(3)]
 # Centered item displays use origin 8,8,8. Foot/lowest plane at native origin.
 # Larger elongated rope retains low placement. Humanoids about 1.8-2.0 blocks.
 scale=(.68 if id==706 else 1.82/max((high[1]-low[1])/16,.1))
 if id==706:scale=min(.90,1.10/max((high[0]-low[0])/16,(high[2]-low[2])/16,.1))
 tx=-((low[0]+high[0])/2-8)*scale/16;ty=-(low[1]-8)*scale/16;tz=-((low[2]+high[2])/2-8)*scale/16
 legacy=['jj_stand','jj_new','plc_newanim_jo',f'pna_{id}',f'plc_newstand_{id}']
 if id==706:legacy += ['plcv_w4','plcv_w4_rope','plcv_type_706','plcv_public']
 tag=','.join(json.dumps(t) for t in legacy)
 tagp=f'type=minecraft:item_display,tag=pna_{id},tag=plc_newanim_jo,tag=jj_new'
 first=f'plc_r11_rare_anim:{slug}/summon_00'
 transform=f'left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[{tx:.4f}f,{ty:.4f}f,{tz:.4f}f],scale:[{scale:.4f}f,{scale:.4f}f,{scale:.4f}f]'
 s=f'''summon minecraft:item_display ~ ~ ~ {{Tags:[{tag}],teleport_duration:3,width:4f,height:4f,view_range:0.65f,brightness:{{sky:15,block:15}},item_display:"fixed",item:{{id:"minecraft:paper",count:1,components:{{"minecraft:item_model":"{first}"}}}},transformation:{{{transform}}}}}
scoreboard players set @e[{tagp},distance=..0.1] pna_state 0
scoreboard players set @e[{tagp},distance=..0.1] pna_age 0
scoreboard players set @e[{tagp},distance=..0.1] pna_oldx 0
scoreboard players set @e[{tagp},distance=..0.1] pna_oldz 0'''
 # Native labels continue to be assigned and destroyed by the exact jj_o owner route.
 if id!=706:s+='\n'+'\n'.join(l.replace('Tags:[',f'Tags:["plc_newstand_{id}",',1) for l in fallback[id].splitlines() if l.startswith('summon minecraft:text_display'))
 cmd(f'summon/{id}',s)
 write(out/'data'/'jj'/'function'/'sm'/f'{id}.mcfunction',f'execute if score #enabled pna_cfg matches 1 run return run function plc_newanim:summon/{id}\n'+fallback[id].replace('Tags:[',f'Tags:["plc_newstand_{id}",'))
 # Exact frame durations, all 6–8 frames. Transient states go to idle. State 7 recall only in recall branch.
 lines=[]
 for sn,state in enumerate(states):
  n=len(m['jojo_existing'][str(id)]['states'][state])
  if sn in (1,2):lines.append(f'execute if score @s pna_state matches {sn} if score @s pna_age matches {2*n}.. run scoreboard players set @s pna_age 0')
  elif sn!=7:lines.append(f'execute if score @s pna_state matches {sn} if score @s pna_age matches {2*n}.. run function plc_newanim:actor/idle')
 lines+=['# Item model changes once per two ticks and only on a known frame.']
 for sn,state in enumerate(states):
  n=len(m['jojo_existing'][str(id)]['states'][state])
  for f in range(n):
   key=f'plc_r11_rare_anim:{slug}/{state}_{f:02}'
   lines.append(f'execute if score @s pna_state matches {sn} if score @s pna_age matches {f*2} run data modify entity @s item.components."minecraft:item_model" set value "{key}"')
 cmd(f'frames/{id}','\n'.join(lines))
 # Explicit cast state from already authorized Skript callback; no stand creation.
 for st in [3,4,5,6]:
  cmd(f'cast/{id}_{st}',f'execute unless entity @s[type=minecraft:item_display,tag=plc_newanim_jo,tag=pna_{id},tag=jj_stand] run return 0\nscoreboard players set @s pna_state {st}\nscoreboard players set @s pna_age 0')
 print(id,slug,'bounds',low,high,'scale',round(scale,4),'translation',round(tx,4),round(ty,4),round(tz,4))
# Exact native st_off, with visual-only transfer of just new stand item into recall animation.
# Never touch other entities. Native jj_st removal and kill of all remaining owned stands is unchanged.
st=(base/'st_off.mcfunction').read_text()
assert st.splitlines()==['scoreboard players operation #cur jj_o = @s jj_o','execute as @e[tag=jj_stand] if score @s jj_o = #cur jj_o run kill @s','tag @s remove jj_st']
write(out/'data'/'jj'/'function'/'st_off.mcfunction',st.splitlines()[0]+'\nexecute if score #enabled pna_cfg matches 1 if entity @s[tag=jj_st] at @s as @e[type=minecraft:item_display,tag=plc_newanim_jo,tag=jj_stand,distance=..8] if score @s jj_o = #cur jj_o run function plc_newanim:actor/recall_begin\n'+'\n'.join(st.splitlines()[1:]))
# Ability events use owner-gated callbacks. Stand code and matching model tags are explicit.
print('DP files',len(list(out.rglob('*mcfunction'))),'base exact fallback hashes', {i:hashlib.sha256(v.encode()).hexdigest() for i,v in fallback.items()})
