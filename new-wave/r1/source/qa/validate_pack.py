#!/usr/bin/env python3
"""Dependency-aware Minecraft Java 1.21.11 resource-pack QA. Checks selected scope + every overlay touched resource; never validates visual/client execution."""
import argparse, collections, hashlib, io, json, math, posixpath, re, sys, zipfile
from pathlib import Path
from PIL import Image

TARGETS = ('hazenoki','charles','kirara','oh_lonesome_me','in_a_silent_way','speed_king','stand_c2b397851','stand_83dde56e6','stand_0b504980c')
ID = re.compile(r'^([a-z0-9_.-]+):([a-z0-9_./-]+)$')
ASSET = re.compile(r'^(?:bettermodel_modern/)?assets/([a-z0-9_.-]+)/([a-z0-9_./-]+)$')

def sha(b): return hashlib.sha256(b).hexdigest()
def packfiles(path):
    p=Path(path)
    if p.is_file():
        with zipfile.ZipFile(p) as z:
            marks=collections.Counter(z.namelist()); dup=[k for k,v in marks.items() if v>1]
            return {n:z.read(n) for n in z.namelist() if not n.endswith('/')}, dup
    return {f.relative_to(p).as_posix():f.read_bytes() for f in p.rglob('*') if f.is_file() and (f.relative_to(p).as_posix().startswith(('assets/','bettermodel_modern/')) or f.name=='pack.mcmeta')}, []

def location(s):
    s=s if ':' in s else 'minecraft:'+s
    return ID.fullmatch(s)

class Check:
    def __init__(self, data):
        self.data=data; self.errors=set(); self.warnings=set();self.visited=set();self.stats=collections.Counter();self.json={}
    def err(self, kind, path, detail): self.errors.add((kind,path,detail))
    def warn(self, kind,path, detail):self.warnings.add((kind,path,detail))
    def ref(self, typ, val, path, chain):
        if not isinstance(val,str):self.err('bad_ref',path,repr(val));return
        if val.startswith('#'):return
        m=location(val)
        if not m or '..' in m[2].split('/') or m[2].startswith('/'):
            self.err('bad_resource_location',path,val); return
        ns,p=m.groups(); ext='.png' if typ=='textures' else '.json'
        asset=f'assets/{ns}/{typ}/{p}{ext}'
        prefix='bettermodel_modern/'
        # 75.0 applies overlay; overlay takes precedence for identical resource paths.
        if prefix+asset in self.data: asset=prefix+asset
        elif asset not in self.data:
            if ns=='minecraft':self.stats['vanilla_unresolved_by_design']+=1;return
            self.err('missing_'+typ,path,val);return
        if asset in chain:
            self.err('cycle',path,val);return
        self.walk(asset,chain)
    def load(self,p):
        if p in self.json:return self.json[p]
        try: d=json.loads(self.data[p]);self.json[p]=d;return d
        except Exception as e:self.err('invalid_json',p,str(e));return None
    def walk(self,path,chain=()):
        if path in self.visited:return
        self.visited.add(path); self.stats['visited']+=1
        chain=chain+(path,)
        b=self.data[path]
        if path.endswith('.png'):
            self.stats['png']+=1
            try:
                with Image.open(io.BytesIO(b)) as im:
                    assert im.format=='PNG';im.verify()
                with Image.open(io.BytesIO(b)) as im:
                    w,h=im.size
                    if not (w>0 and h>0):self.err('invalid_size',path,f'{w}x{h}')
                    if w>2048 or h>2048:self.warn('large_png',path,f'{w}x{h}')
                    if 'A' in im.getbands() and not im.getchannel('A').getbbox():self.err('invisible_png',path,'all transparent')
            except Exception as e:self.err('invalid_png',path,str(e))
            return
        if not path.endswith('.json'): return
        self.stats['json']+=1
        d=self.load(path)
        if not isinstance(d,dict):return
        normalized=path.removeprefix('bettermodel_modern/')
        parts=normalized.split('/')
        if len(parts)<4 or parts[0]!='assets':return
        kind=parts[2]
        if kind=='items':
            self.stats['item_definition']+=1
            m=d.get('model')
            if not isinstance(m,dict):self.err('missing_item_model',path,'model not object');return
            def itemnode(x):
                if isinstance(x,dict):
                    if x.get('type') in ('minecraft:model','model'):
                        if not isinstance(x.get('model'),str):self.err('missing_item_model_reference',path,'type model missing model string')
                        else:self.ref('models',x['model'],path,chain)
                    for v in x.values():itemnode(v)
                elif isinstance(x,list):
                    for v in x:itemnode(v)
            itemnode(m)
        elif kind=='models':
            self.stats['model']+=1
            if 'parent' in d:self.ref('models',d['parent'],path,chain)
            tex=d.get('textures',{})
            if not isinstance(tex,dict):self.err('invalid_textures',path,'not object');tex={}
            for k,v in tex.items():self.ref('textures',v,path,chain)
            elements=d.get('elements',[])
            if not isinstance(elements,list):self.err('invalid_elements',path,'not array');return
            if elements:self.stats['cuboid_models']+=1;self.stats['elements']+=len(elements)
            for i,e in enumerate(elements):
                if not isinstance(e,dict):self.err('invalid_element',path,str(i));continue
                f=e.get('from');t=e.get('to')
                if not all(isinstance(v,list) and len(v)==3 and all(type(n) in (float,int) and math.isfinite(n) for n in v) for v in (f,t)):
                    self.err('invalid_cuboid',path,str(i));continue
                if any(a>b for a,b in zip(f,t)):self.err('inverted_cuboid',path,str(i))
                if any(n<-16 or n>32 for n in f+t):self.err('outside_mc_element_bounds',path,str(i))
                faces=e.get('faces',{})
                if not isinstance(faces,dict):self.err('invalid_faces',path,str(i));continue
                for face,x in faces.items():
                    if face not in ('north','south','east','west','up','down') or not isinstance(x,dict):self.err('invalid_face',path,f'{i}:{face}');continue
                    k=x.get('texture')
                    if isinstance(k,str) and not k.startswith('#'):self.ref('textures',k,path,chain)
                    if isinstance(k,str) and k.startswith('#') and k[1:] not in tex and not d.get('parent'):self.err('missing_face_texvar',path,f'{i}:{face}:{k}')
                    uv=x.get('uv')
                    if uv is not None and (not isinstance(uv,list) or len(uv)!=4 or not all(type(n) in (int,float) and math.isfinite(n) for n in uv)):self.err('invalid_uv',path,f'{i}:{face}')
                    elif isinstance(uv,list) and any(n<0 or n>16 for n in uv):self.warn('uv_outside_0_16',path,f'{i}:{face}')
        elif kind=='textures' and path.endswith('.png.mcmeta'):
            pass

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--base',default='PLCraft_PNG_20261231/sources/R11.1.zip');ap.add_argument('--overlay',action='append',default=[]);ap.add_argument('--candidate',help='complete merged ZIP (not an overlay)');ap.add_argument('--out',default='PLCraft_NEW/qa/pack_report.json');ap.add_argument('--full',action='store_true');args=ap.parse_args()
    base,dups=packfiles(args.base);data=dict(base); touched=set(); coll=[]; bad=[]; layers={}
    removed=[]
    if args.candidate:
        if args.overlay:ap.error('--candidate and --overlay are mutually exclusive')
        data, cand_dups=packfiles(args.candidate);dups.extend('candidate:'+x for x in cand_dups)
        touched={p for p in data if p not in base or data[p]!=base[p]};removed=sorted(set(base)-set(data))
        layers[args.candidate]={'files':len(data),'overwrites':sorted(p for p in touched if p in base),'additions':sorted(p for p in touched if p not in base),'removed':removed}
        bad=[p for p in touched if p.startswith(('assets/','bettermodel_modern/assets/')) and (not ASSET.fullmatch(p) or '..' in p.split('/'))]
    for layer in args.overlay:
        d,du=packfiles(layer);layers[layer]={'files':len(d),'overwrites':[],'additions':[]};dups.extend(layer+':'+x for x in du)
        for p,b in d.items():
            if not (p=='pack.mcmeta' or ASSET.fullmatch(p)) or '..' in p.split('/'):bad.append([layer,p]);continue
            if p in touched and data[p]!=b:coll.append([layer,p])
            if p in base and base[p]!=b:layers[layer]['overwrites'].append(p)
            elif p not in base:layers[layer]['additions'].append(p)
            touched.add(p);data[p]=b
    scopes=lambda d:[n for n in d if n.startswith(('assets/','bettermodel_modern/assets/')) and (args.full or any(x in n for x in TARGETS) or n in touched)]
    baseline=Check(base); post=Check(data)
    for p in scopes(base):baseline.walk(p)
    for p in scopes(data):post.walk(p)
    m=json.loads(data['pack.mcmeta'])['pack']; format_ok=m.get('min_format')==[75,0] and m.get('max_format')==[75,0]
    new=sorted(post.errors-baseline.errors)
    report={'scope':'all assets' if args.full else list(TARGETS),'base':args.base,'base_sha256':sha(Path(args.base).read_bytes()) if Path(args.base).is_file() else None,'format_75_0':format_ok,'files':{'base':len(base),'merged':len(data),'overlays':layers},'stats':{'baseline':baseline.stats,'candidate':post.stats},'baseline_errors':sorted(baseline.errors),'candidate_errors':sorted(post.errors),'new_errors':new,'warnings':sorted(post.warnings),'duplicate_zip_paths':dups,'layer_collisions':coll,'illegal_paths':bad,'removed_paths':removed,'limitations':'No Minecraft client, server dispatch or gameplay verification. Vanilla refs assumed valid. Multiple layers may legitimately change baseline but conflicting writes must be reconciled.'}
    p=Path(args.out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(report,indent=2,ensure_ascii=False))
    print(json.dumps({k:report[k] for k in ('scope','format_75_0','stats')},ensure_ascii=False));print('baseline errors',len(baseline.errors),'candidate errors',len(post.errors),'new errors',len(new),'collisions',len(coll),'bad',len(bad),'removed',len(removed),'dups',len(dups),'warnings',len(post.warnings));print('report',p)
    if new:print('FIRST NEW ERRORS: ',new[:20]);
    return 1 if new or coll or bad or dups or removed or not format_ok else 0
if __name__=='__main__': raise SystemExit(main())
