#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,re
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1];m=json.loads((root/'source/manifest.json').read_text());src=(root/m['source']).read_bytes();parts=[];expected=1
for f in m['fragments']:
 p=root/'content'/f['file'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==f['sha256'];assert f['start']==expected;expected=f['end']+1;parts.append(b)
assert b''.join(parts)==src and hashlib.sha256(src).hexdigest()==m['sha256'];assert expected==m['lines']+1
pages={p:BeautifulSoup(p.read_text(),'html.parser') for p in root.rglob('*.html') if 'templates' not in p.parts}
errors=[];links=0
for p,s in pages.items():
 ids=[x['id'] for x in s.select('[id]')];assert len(ids)==len(set(ids)),p
 for a in s.select('[href], [src]'):
  value=a.get('href',a.get('src'));u=urlsplit(value)
  if u.scheme or u.netloc:continue
  dest=(p.parent/unquote(u.path)).resolve() if u.path else p
  links+=1
  if not dest.exists():errors.append((p.name,value,'missing'))
  elif u.fragment and dest in pages and not pages[dest].find(id=unquote(u.fragment)):errors.append((p.name,value,'missing anchor'))
assert not errors,errors
idx=json.loads((root/'assets/js/search-index.js').read_text().removeprefix('window.PANTHEON_INDEX = ').strip().removesuffix(';'))
for row in idx:
 u=urlsplit(row['url']);assert pages[root/u.path].find(id=u.fragment),row['url']
assert len(pages[root/'heroes.html'].select('.hero-card'))==20
print(f'PASS: {len(pages)} HTML pages, {links} local references, {len(idx)} search anchors, exact source reconstruction, 20 hero cards.')
