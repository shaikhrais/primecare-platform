import assert from 'node:assert/strict';
import {build} from 'esbuild';
import {createServer} from 'node:http';
import {chromium} from 'playwright';
const bundle=await build({stdin:{contents:`
import {PrimeComponentFactory,catalogueRegistration} from './packages/primecare_ui/web/component-catalogue';
const base=catalogueRegistration('en').metadata;
window.counts={first:0,second:0};
for(const scope of ['first','second']){
 const root=document.getElementById(scope),registration={...base,controls:base.controls.map(c=>({...c,testId:c.testId+'-'+scope}))};
 const kit=new PrimeComponentFactory(root,scope,'en',registration);
 root.append(kit.menu([{label:'Select '+scope,action:()=>{window.counts[scope]++;}}]));
}
`,resolveDir:process.cwd()},bundle:true,write:false,format:'iife',platform:'browser'});
const server=createServer((req,res)=>{
 if(req.url==='/fixture.js'){res.setHeader('content-type','text/javascript');res.end(bundle.outputFiles[0].text);}
 else if(req.url==='/'){res.setHeader('content-type','text/html');res.end('<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head><body><main id="first"></main><main id="second"></main><script src="/fixture.js"></script></body></html>');}
 else{res.writeHead(404);res.end();}
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
let browser;
try{
 browser=await chromium.launch({headless:true});
 for(const viewport of [{width:1280,height:800},{width:390,height:844}]){
  const page=await browser.newPage({viewport});const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:'+server.address().port);
  await page.locator('#second button').first().waitFor();
  const first=page.locator('#first [role=menu]'),second=page.locator('#second [role=menu]'),firstTrigger=page.locator('#first [aria-haspopup=menu]'),secondTrigger=page.locator('#second [aria-haspopup=menu]');
  const targets=[await firstTrigger.getAttribute('aria-controls'),await secondTrigger.getAttribute('aria-controls')];
  assert.notEqual(targets[0],targets[1]);assert.equal(await first.getAttribute('id'),targets[0]);assert.equal(await second.getAttribute('id'),targets[1]);
  assert.deepEqual(await page.evaluate(ids=>ids.map(id=>document.querySelectorAll('[id="'+id+'"]').length),targets),[1,1]);
  await firstTrigger.click();await first.waitFor({state:'visible'});assert.equal(await second.isVisible(),false);
  await first.getByRole('menuitem').click();await page.waitForFunction(()=>counts.first===1);assert.equal(await second.isVisible(),false);
  await secondTrigger.click();await second.waitFor({state:'visible'});assert.equal(await first.isVisible(),false);
  await page.keyboard.press('Escape');await second.waitFor({state:'hidden'});
  await secondTrigger.click();await second.getByRole('menuitem').click();await page.waitForFunction(()=>counts.second===1);
  assert.deepEqual(await page.evaluate(()=>counts),{first:1,second:1});assert.deepEqual(errors,[]);
  await page.close();console.log('PC-04 separate menu targets and controls passed '+viewport.width);
 }
}finally{if(browser)await browser.close();await new Promise(resolve=>{server.closeAllConnections();server.close(resolve);});}
