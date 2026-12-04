import {test} from 'node:test';
import assert from 'node:assert/strict';
import worker from './dist/_worker.js';
const origin='https://tsoq-layout-clone.pages.dev';
test('existing saved pages do not fetch the source',async()=>{
 const old=globalThis.fetch;globalThis.fetch=()=>{throw Error('Unexpected source request');};
 try{const response=await worker.fetch(new Request(origin+'/banners.html'),{ASSETS:{fetch:async()=>new Response('saved page')}});assert.equal(await response.text(),'saved page');}finally{globalThis.fetch=old;}
});
test('submission requests never reach either backend',async()=>{
 const res=await worker.fetch(new Request(origin+'/orders-sub/index.html',{method:'POST',body:'example'}),{ASSETS:{fetch:()=>{throw Error('No submission allowed');}}});assert.equal(res.status,405);
});
test('unknown non-page endpoints do not contact the source',async()=>{
 const old=globalThis.fetch;globalThis.fetch=()=>{throw Error('Unexpected source request');};
 try{const response=await worker.fetch(new Request(origin+'/private-api'),{ASSETS:{fetch:async()=>new Response('missing',{status:404})}});assert.equal(response.status,404);}finally{globalThis.fetch=old;}
});
test('additional HTML pages use local links and remove source scripts',async()=>{
 const oldFetch=globalThis.fetch;const oldRewriter=globalThis.HTMLRewriter;let requested;const handlers=[];
 globalThis.fetch=async url=>{requested=url;return {ok:true,url,body:'source',headers:new Headers({'Content-Type':'text/html'})};};
 globalThis.HTMLRewriter=class{on(selector,handler){handlers.push([selector,handler]);return this;}transform(response){return response;}};
 try{await worker.fetch(new Request(origin+'/banners/price-list.html'),{ASSETS:{fetch:async()=>new Response('missing',{status:404})}});assert.equal(requested,'https://www.tsoqprinting.com/banners/price-list.html');assert.ok(handlers.some(([selector])=>selector.includes('script')));const attrs=new Map([['href','https://www.tsoqprinting.com/contact.html#contact'],['onclick','tracking()']]);const element={attributes:[...attrs],getAttribute:n=>attrs.get(n),setAttribute:(n,v)=>attrs.set(n,v),removeAttribute:n=>attrs.delete(n)};handlers.find(([s])=>s==='*')[1].element(element);assert.equal(attrs.get('href'),'/contact.html#contact');assert.equal(attrs.has('onclick'),false);}finally{globalThis.fetch=oldFetch;globalThis.HTMLRewriter=oldRewriter;}
});
