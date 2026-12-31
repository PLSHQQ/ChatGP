#!/usr/bin/env python3
"""Rebuild exact PLCraft candidate from its immutable active base and scoped delta."""
import hashlib,sys,zipfile,json
from pathlib import Path
if len(sys.argv)!=4:raise SystemExit("usage: rebuild_from_delta.py ACTIVE.zip DELTA.zip CANDIDATE.zip")
base,delta,out=map(Path,sys.argv[1:])
manifest=json.loads(Path(__file__).with_name('pack_manifest.json').read_text())
assert hashlib.sha1(base.read_bytes()).hexdigest()==manifest['base_sha1']
def contents(z):
 with zipfile.ZipFile(z) as q:
  files=[x.filename for x in q.infolist() if not x.is_dir()]
  if len(files)!=len(set(files)):raise ValueError('duplicate assets')
  if any(k.startswith('/') or '..' in k.split('/') for k in files):raise ValueError('unsafe path')
  return {k:q.read(k) for k in files}
a=contents(base);d=contents(delta)
assert set(d)==set(manifest['added'])|set(manifest['changed'])
assert all(k.startswith('assets/') for k in d)
a.update(d)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for k,v in sorted(a.items()):
  i=zipfile.ZipInfo(k,(2026,12,31,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v)
assert len(a)==manifest['files']
actual=hashlib.sha256(out.read_bytes()).hexdigest()
assert actual==manifest['sha256'], (actual,manifest['sha256'])
print('verified',out,actual)
