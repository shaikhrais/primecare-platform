from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlparse,urljoin
root=Path(__file__).parent/'dist'
selectors='.summitlogo,.orderNow,#email,#phoneTF,#phone,#testimonials'
for p in root.rglob('*.html'):
 soup=BeautifulSoup(p.read_text(),'html.parser');c=soup.select_one('#center_content')
 if c:
  bar=soup.new_tag('header',id='brand-bar');bar['aria-label']='Company logo and quick links'
  for node in list(c.select(selectors)):
   bar.append(node.extract())
  if bar.contents:c.insert_before(bar)
 if soup.head:
  for old in soup.select('link[rel="icon"],link[rel="shortcut icon"]'):old.decompose()
  icon=soup.new_tag('link',rel='icon',type='image/svg+xml',href='/favicon.svg?v=1');icon['sizes']='any';soup.head.append(icon)
 for el in soup.select('[href]'):
  ref=el['href'];u=urlparse(urljoin('https://www.tsoqprinting.com/'+str(p.relative_to(root)),ref))
  if u.hostname in ('www.tsoqprinting.com','tsoqprinting.com','tsoq-layout-clone.pages.dev') and not ref.startswith('#'):
   el['href']=u.path+('?' + u.query if u.query else '')+('#'+u.fragment if u.fragment else '')
   if el.get('target')=='_blank':del el['target']
 for el in soup.select('[onClick],[onclick],[onchange]'):
  for attr in list(el.attrs):
   if attr.lower().startswith('on'):del el[attr]
 p.write_text(str(soup))
(root/'404.html').write_text('<!doctype html><title>Page unavailable</title><h1>Page unavailable</h1><p><a href="/index.html">Return home</a></p>')
print('Shared brand bar and relative internal links applied')
