from pathlib import Path
from bs4 import BeautifulSoup
import re,shutil,json
root=Path(__file__).parent/'dist'
for p in root.rglob('*.html'):
 h=p.read_text();h=h.replace('href="/downloads/','href="https://www.tsoqprinting.com/downloads/').replace("href='/downloads/","href='https://www.tsoqprinting.com/downloads/")
 if '<script src="/app.js"' not in h:h+='\n<script src="/config.js"></script><script src="/app.js"></script>'
 if 'href="/clone.css"' not in h:h=h.replace('</head>','<link rel="stylesheet" href="/clone.css"></head>')
 p.write_text(h)
shutil.move(str(root/'downloads'),str(root.parent/'original-template-downloads'))
# Substitute missing source images with an honest, local placeholder.
for name in ['gift-card-sleeves','hole-punch-and-slit-options']:
 from PIL import Image,ImageDraw
 im=Image.new('RGB',(600,240),'#f0f5fa');d=ImageDraw.Draw(im);d.text((24,100),'Product illustration unavailable on source site',fill='#244266');im.save(root/f'_images/plastic/{name}.png')
from PIL import Image
Image.new('RGB',(32,32),'#edf1f5').save(root/'_images/common/steel-bkgrd.png')
# Initial loader should not end a subsequent navigation early.
p=root/'app.js';h=p.read_text().replace('setTimeout(()=>busy(false),delay);','setTimeout(()=>{if(seq===0)busy(false);},delay);');p.write_text(h)
(root/'_headers').write_text('/*\n  X-Robots-Tag: noindex, nofollow\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n')

for p in root.rglob('*.html'):
 h=p.read_text().replace('src="/downloads/','src="https://www.tsoqprinting.com/downloads/')
 p.write_text(h)
print('Finalized')
