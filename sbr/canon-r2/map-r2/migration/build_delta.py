from pathlib import Path
import zipfile,gzip,hashlib,json
import numpy as np
s=Path(__file__).resolve().parents[1]/'build_terrain.py'
env={'__file__':str(s),'__name__':'delta_setup'}
exec(compile(s.read_text().split('with zipfile.ZipFile(BASE) as base:')[0],str(s),'exec'),env)
root=env['ROOT'];old=env['BASE'];new=root/'map-r2/PLCraftFrontier-1.1.1-CanonTerrain-R2.jar'
rows=[]
with zipfile.ZipFile(old) as o,zipfile.ZipFile(new) as n:
 for stage in range(1,10):
  a=env['read_map'](gzip.decompress(o.read(f'terrain/{stage}.frt.gz')),stage)
  b=env['read_map'](gzip.decompress(n.read(f'terrain/{stage}.frt.gz')),stage)
  assert a[:3]==b[:3] and b[3][:len(a[3])]==a[3] and a[5]==b[5]
  for y,z,x in zip(*np.nonzero(a[-1]!=b[-1])):
   rows.append((int(x)+1024*(stage-1),int(y)+64,int(z),a[3][a[-1][y,z,x]],b[3][b[-1][y,z,x]]))
rows.sort(key=lambda r:(r[0]//16,r[2]//16,r[1],r[2],r[0]))
out=root/'map-r2/migration/terrain_delta.tsv.gz'
raw=("\n".join("\t".join(map(str,r)) for r in rows)+"\n").encode()
out.write_bytes(gzip.compress(raw,mtime=0))
meta={'rows':len(rows),'sha256':hashlib.sha256(raw).hexdigest(),'source_jar_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'target_jar_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'chunks':len(set((r[0]//16,r[2]//16) for r in rows))}
(root/'map-r2/migration/manifest.json').write_text(json.dumps(meta,indent=2))
print(meta)
