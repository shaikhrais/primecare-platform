from pathlib import Path
import urllib.request,urllib.parse,re,concurrent.futures,json
ROOT=Path(__file__).parent; DIST=ROOT/'dist'; BASE='https://www.tsoqprinting.com/'
home=(ROOT/'source-home.html').read_text()
def norm(ref,base):
 u=urllib.parse.urljoin(base,ref); p=urllib.parse.urlparse(u)
 if p.netloc not in ('www.tsoqprinting.com','tsoqprinting.com'):return None
 return p.path.lstrip('/') or 'index.html'
def fetch(path):
 try:
  with urllib.request.urlopen(BASE+urllib.parse.quote(path,safe='/%.~-'),timeout=30) as r:
   if r.status!=200:return path,None
   return path,r.read()
 except Exception:return path,None
pages={'index.html':home}; paths=set()
for ref in re.findall(r'href=["\']([^"\']+)',home,re.I):
 p=norm(ref,BASE)
 if p and p.endswith(('.html','.htm')) and not p.startswith('orders-sub/'):paths.add(p)
with concurrent.futures.ThreadPoolExecutor(max_workers=14) as ex:
 for p,data in ex.map(fetch,paths):
  if data and b'<html' in data.lower():pages[p]=data.decode('utf-8',errors='replace')
print('Pages fetched:',len(pages),flush=True)
assets=set()
def asset(ref,base):
 p=norm(ref,base)
 if p and not (p.startswith('downloads/') and not p.endswith('.gif')) and not p.lower().endswith(('.html','.htm','.php')) and not ref.startswith(('data:','#','mailto:','tel:','javascript:')):assets.add(p)
for p,h in pages.items():
 for ref in re.findall(r'(?:src|href)=["\']([^"\']+)',h,re.I):
  if not ref.endswith('.js') and not ('downloads/' in ref and re.search(r'href=[\"\']'+re.escape(ref),h,re.I)) and (re.search(r'\.(css|png|jpe?g|gif|svg|webp|ico|woff2?|pdf)(?:[?#]|$)',ref,re.I)):asset(ref,BASE+p)
 for ref in re.findall(r'url\(["\']?([^\)"\']+)',h):asset(ref,BASE+p)
done=set();failed=[]
for depth in range(4):
 pending=assets-done
 if not pending:break
 with concurrent.futures.ThreadPoolExecutor(max_workers=18) as ex:
  for p,data in ex.map(fetch,pending):
   done.add(p)
   if data is None:failed.append(p);continue
   out=DIST/p;out.parent.mkdir(parents=True,exist_ok=True)
   if p.endswith('.css'):
    css=data.decode('utf-8',errors='replace')
    for ref in re.findall(r'url\(["\']?([^\)"\']+)',css):asset(ref,BASE+p)
    css=re.sub(r'url\((["\']?)([^\)"\']+)\1\)',lambda m:'url('+m[1]+'/'+norm(m[2],BASE+p)+m[1]+')' if norm(m[2],BASE+p) and not m[2].startswith('data:') else m[0],css)
    data=css.encode()
   out.write_bytes(data)
 print('Assets:',len(done),'queued:',len(assets),flush=True)
for p,h in pages.items():
 h=re.sub(r'<script\b[\s\S]*?</script\s*>','',h,flags=re.I)
 h=re.sub(r'<meta[^>]+(?:verification|msvalidate)[^>]*>','',h,flags=re.I)
 h=re.sub(r'<link[^>]+rel=["\']canonical[^>]*>','',h,flags=re.I)
 def rewrite(m):
  ref=m[3]; n=norm(ref,BASE+p)
  if ref.startswith(('#','mailto:','tel:','data:','javascript:')):return m[0]
  if n:
   u=urllib.parse.urlparse(urllib.parse.urljoin(BASE+p,ref)); suffix=('?'+u.query if u.query else '')+('#'+u.fragment if u.fragment else '')
   if n in pages or n in done:return m[1]+m[2]+'/'+n+suffix+m[2]
   return m[1]+m[2]+urllib.parse.urljoin(BASE+p,ref)+m[2]
  return m[0]
 h=re.sub(r'((?:src|href|action)=)(["\'])(.*?)\2',rewrite,h,flags=re.I)
 h=re.sub(r'url\((["\']?)([^\)"\']+)\1\)',lambda m:'url('+m[1]+'/'+norm(m[2],BASE+p)+m[1]+')' if norm(m[2],BASE+p) and not m[2].startswith('data:') else m[0],h)
 h=h.replace('</head>','<meta name="robots" content="noindex,nofollow"><link rel="stylesheet" href="/clone.css"></head>')
 h=h.replace('</body>','<script src="/config.js"></script><script src="/app.js"></script></body>')
 out=DIST/p;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(h)
(DIST/'pages.json').write_text(json.dumps(sorted(pages)))
(ROOT/'build-report.json').write_text(json.dumps({'pages':len(pages),'assets':len(done),'failedAssets':failed},indent=2))
print('Build complete',len(pages),'pages',len(done),'assets',len(failed),'unavailable assets',flush=True)
