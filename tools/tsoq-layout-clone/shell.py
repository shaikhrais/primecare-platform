from pathlib import Path
from bs4 import BeautifulSoup
root=Path(__file__).parent/'dist'
for p in root.rglob('*.html'):
 if p.name=='404.html':continue
 soup=BeautifulSoup(p.read_text(),'html.parser');fluid=soup.select_one('#fluid');side=soup.select_one('#sideNav');bar=soup.select_one('#brand-bar');search=soup.select_one('#searchSite')
 if not fluid or not side:continue
 if not soup.select_one('#page-workspace'):
  workspace=soup.new_tag('div',id='page-workspace');aside=soup.new_tag('aside',id='catalog-sidebar');aside['aria-label']='Printing products';fluid.insert_before(workspace)
  if bar:workspace.insert_before(bar.extract())
  if search:aside.append(search.extract())
  aside.append(side.extract());workspace.append(aside);workspace.append(fluid.extract());fluid['role']='main';fluid['aria-label']='Page content'
 nav=soup.select_one('#headerNav');bar=soup.select_one('#brand-bar')
 if nav and bar and not soup.select_one('#sticky-top-bar'):
  top=soup.new_tag('div',id='sticky-top-bar');nav.insert_before(top);top.append(nav.extract());top.append(bar.extract())
 p.write_text(str(soup))
print('Sidebar and content are separate layout regions')
