from pathlib import Path
from bs4 import BeautifulSoup
import json,re,urllib.parse
root=Path(__file__).parent/'dist'; issues=[];pages=list(root.rglob('*.html'))
for p in pages:
 s=BeautifulSoup(p.read_text(),'html.parser')
 for el in s.select('script[src],link[rel="stylesheet"],img[src]'):
  ref=el.get('src',el.get('href',''))
  if ref.startswith('/') and not (root/urllib.parse.unquote(urllib.parse.urlparse(ref).path.lstrip('/'))).exists():issues.append((str(p.relative_to(root)),ref))
 assert s.select_one('script[src="/app.js"]'),str(p)
 assert not s.select('script[src*="googletagmanager"]')
print(json.dumps({'pages':len(pages),'missingAssets':issues},indent=2))
assert pages
