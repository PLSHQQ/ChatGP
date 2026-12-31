#!/usr/bin/env python3
import argparse,collections,hashlib,json,re,zipfile
from pathlib import Path
from validate_pack import packfiles,Check
ROOT=Path('PLCraft_NEW');SRC=ROOT/'source';BASE=Path('PLCraft_PNG_20261231/sources/R11.1.zip')
IDS=(706,707,803);HERO=('ex_hazenoki','ex_charles','ex_kirara')

def sha(x):return hashlib.sha256(x).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',default=str(ROOT/'qa/routes_report.json'));p.add_argument('--pack',help='exact candidate complete zip; no fallback');p.add_argument('--overlay',action='append',default=[str(ROOT/x/'overlay') for x in ('icons','fx','animation') if (ROOT/x/'overlay').is_dir()]);args=p.parse_args()
 pack,_=packfiles(args.pack or BASE); changed=[]
 for x in ([] if args.pack else args.overlay):
  d,_=packfiles(x); changed.extend(d);pack.update(d)
 b=Check(pack); rows=[];missing=[]
 def verify(model):
  ns,pa=model.split(':',1);p=f'assets/{ns}/items/{pa}.json'
  if p not in pack:missing.append(model);return None
  b.walk(p);return {'path':p,'sha256':sha(pack[p]),'overlaid':p in changed}
 for i in IDS:
  path=SRC/f'zz_jjall/data/jj/function/m/{i}.mcfunction'
  if i==803 and (SRC/'zzzz_plcraft_jojo_speedking.zip').exists():
   path=SRC/'zzzz_plcraft_jojo_speedking.zip'; z=zipfile.ZipFile(path);s=z.read(f'data/jj/function/m/{i}.mcfunction').decode()
  else:s=path.read_text()
  gives=[]
  for line in s.splitlines():
   if not line.startswith('give @s minecraft:warped_fungus_on_a_stick['):continue
   model=re.search(r'minecraft:item_model="([^"\n]+)"',line).group(1)
   action=re.search(r'\ba:"([^"\n]+)"',line).group(1)
   name=re.search(r'item_name=\{text:"([^"\n]+)"',line).group(1)
   cd=re.search(r'use_cooldown=\{seconds:(\d+),cooldown_group:"([^"\n]+)"\}',line)
   sid_match=re.search(r'\bsid:(\d+)',line)
   row={'id':i,'item_model':model,'action':action,'name':name,'cooldown_seconds':int(cd[1]),'cooldown_group':cd[2],'sid':int(sid_match[1]) if sid_match else None,'native_jj_1b': 'custom_data={jj:1b' in line,'item_model_asset':verify(model)}
   gives.append(row)
  rows.append({'id':i,'source':str(path),'native_kit_sha256':sha(s.encode()),'items':gives,'exact_kit':len(gives)==4 and len(set(x['item_model'] for x in gives))==4 and all(x['native_jj_1b'] for x in gives) and len([x for x in gives if x['sid']==i and x['action']=='stand'])==1})
 heroes=[]
 for h in HERO:
  heroes.append({'id':h,'portrait':verify(f'anime:hero/{h}'),'r':verify(f'anime:skill/{h}/r'),'g':verify(f'anime:skill/{h}/g')})
 output={'jojo':rows,'jjk':heroes,'asset_paths_checked':len(b.visited),'errors':sorted(b.errors),'missing_item_model':missing,'limitations':'Verifies exact native kit source tuple and asset dependencies (item_model); does not claim live pack priority or native UI/client/runtime behavior.'}
 Path(args.out).write_text(json.dumps(output,ensure_ascii=False,indent=2));print('kits',sum(x['exact_kit'] for x in rows),'/3; exact item defs',sum(len(x['items']) for x in rows),'+9 JJK; closure',len(b.visited),'missing',missing,'errors',len(b.errors));return bool(missing or b.errors or not all(x['exact_kit'] for x in rows))
if __name__=='__main__':raise SystemExit(main())
