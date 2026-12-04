from pathlib import Path
from bs4 import BeautifulSoup
import json,re,urllib.parse
root=Path(__file__).parent/'dist'; issues=[];pages=list(root.rglob('*.html'))
for p in pages:
 s=BeautifulSoup(p.read_text(),'html.parser')
 for el in s.select('script[src],link[rel="stylesheet"],img[src]'):
  ref=el.get('src',el.get('href',''))
  if ref.startswith('/') and not (root/urllib.parse.unquote(urllib.parse.urlparse(ref).path.lstrip('/'))).exists():issues.append((str(p.relative_to(root)),ref))
 if p.name!='404.html':assert s.select_one('script[src="/app.js"]'),str(p)
 assert not s.select('script[src*="googletagmanager"]')
print(json.dumps({'pages':len(pages),'missingAssets':issues},indent=2))
assert pages
for p in pages:
 if p.name=='404.html':continue
 soup=BeautifulSoup(p.read_text(),'html.parser');bar=soup.select_one('#brand-bar');c=soup.select_one('#center_content')
 assert bar and c and not c.select_one("#brand-bar"), str(p)
 workspace=soup.select_one("#page-workspace");aside=soup.select_one("#catalog-sidebar")
 assert workspace and aside and aside.parent is workspace and c.parent.parent is workspace,str(p)
 assert not c.select_one("#sideNav"),str(p)
 top=soup.select_one("#sticky-top-bar")
 assert top and top.select_one("#headerNav") and top.select_one("#brand-bar"),str(p)
 assert not c.select('.summitlogo,.orderNow,#email,#phoneTF,#testimonials'),str(p)
 assert not soup.select('a[href^="https://www.tsoqprinting.com"],a[href^="http://www.tsoqprinting.com"]'),str(p)
