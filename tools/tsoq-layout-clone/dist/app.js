(() => {
 'use strict';
 const key='tsoq-loading-delay';
 const saved=Number(localStorage.getItem(key));
 let delay=localStorage.getItem(key)!==null && Number.isFinite(saved)?Math.max(0,Math.min(15000,saved)):(window.CLONE_CONFIG?.loadingDelayMs??3000);
 let seq=0; let controller;
 const content=()=>document.querySelector('#center_content');
 const overlay=document.createElement('div');overlay.id='page-loader';overlay.setAttribute('role','status');overlay.setAttribute('aria-live','polite');overlay.innerHTML='<div class="loader-card"><div class="loader-ring"></div><strong>Loading page</strong><span>Please wait a moment</span></div>';document.body.append(overlay);
 const settings=document.createElement('div');settings.id='clone-settings';settings.innerHTML='<button id="settings-toggle" aria-expanded="false">Loading settings</button><form id="delay-form" hidden><label for="delay-seconds">Page loading delay (seconds)</label><input id="delay-seconds" type="number" min="0" max="15" step="0.1"><div><button type="submit">Save</button><button type="button" id="delay-reset">Reset to 3s</button></div><p id="settings-feedback" role="status">Saved for this browser</p></form>';document.body.append(settings);
 const input=settings.querySelector('input');input.value=delay/1000;
 settings.querySelector('#settings-toggle').onclick=e=>{const form=settings.querySelector('form');form.hidden=!form.hidden;e.target.setAttribute('aria-expanded',String(!form.hidden));};
 settings.querySelector('form').onsubmit=e=>{e.preventDefault();if(!input.checkValidity())return;delay=Math.round(Number(input.value)*1000);localStorage.setItem(key,String(delay));settings.querySelector('#settings-feedback').textContent=`Saved: ${delay/1000} second${delay===1000?'':'s'}`;};
 settings.querySelector('#delay-reset').onclick=()=>{delay=3000;input.value=3;localStorage.removeItem(key);settings.querySelector('#settings-feedback').textContent='Reset to 3 seconds';};
 const notice=document.createElement('div');notice.id='clone-notice';notice.textContent='Layout preview · Independent clone · Orders and payments are disabled';document.body.prepend(notice);
 function busy(on){if(on&&content()){const rect=content().getBoundingClientRect();overlay.style.top=Math.max(0,rect.top)+'px';overlay.style.left=Math.max(0,rect.left)+'px';overlay.style.width=rect.width+'px';overlay.style.right='auto';}overlay.classList.toggle('visible',on);content()?.setAttribute('aria-busy',String(on));if(content())content().inert=on;}
 function styles(doc){document.querySelectorAll('[data-page-style]').forEach(e=>e.remove());document.querySelectorAll('head > style').forEach(e=>e.remove());doc.querySelectorAll('head > style').forEach(s=>{const c=s.cloneNode(true);c.dataset.pageStyle='true';document.head.append(c);});doc.querySelectorAll('head link[rel="stylesheet"]').forEach(s=>{if(!Array.from(document.querySelectorAll('link[rel="stylesheet"]')).some(l=>l.href===s.href))document.head.append(s.cloneNode(true));});}
 function hashScroll(url){if(url.hash){document.getElementById(decodeURIComponent(url.hash.slice(1)))?.scrollIntoView();}else window.scrollTo({top:0,behavior:'instant'});}
 async function navigate(url,push=true){
  const n=++seq;controller?.abort();controller=new AbortController();busy(true);
  try{
   const [res]=await Promise.all([fetch(url.pathname+url.search,{signal:controller.signal}),new Promise(r=>setTimeout(r,delay))]);
   if(!res.ok)throw Error('Page not available');
   const doc=new DOMParser().parseFromString(await res.text(),'text/html');const next=doc.querySelector('#center_content');next?.querySelectorAll('.summitlogo,.orderNow,#email,#phoneTF,#phone,#testimonials').forEach(e=>{e.remove();});if(!next)throw Error('This page cannot be loaded');if(n!==seq)return;
   styles(doc);content().replaceWith(next);document.title=doc.title;if(push)history.pushState({},'',url.pathname+url.search+url.hash);busy(false);init();hashScroll(url);
  }catch(err){if(n!==seq||err.name==='AbortError')return;busy(false);const box=document.createElement('div');box.className='load-error';box.setAttribute('role','alert');box.textContent='This page could not load. Please try again.';const close=document.createElement('button');close.textContent='Dismiss';close.onclick=()=>box.remove();box.append(close);content()?.prepend(box);}
 }
 function mountBrandBar(){const c=content();if(!c||document.querySelector('#brand-bar'))return;const bar=document.createElement('header');bar.id='brand-bar';bar.setAttribute('aria-label','Company logo and quick links');c.querySelectorAll('.summitlogo,.orderNow,#email,#phoneTF,#phone,#testimonials').forEach(e=>{bar.append(e);});c.before(bar);}
 mountBrandBar();
 function init(){
  document.querySelectorAll('a').forEach(a=>{let u=new URL(a.href,location.href);if(['www.tsoqprinting.com','tsoqprinting.com'].includes(u.hostname)){a.setAttribute('href',u.pathname+u.search+u.hash);u=new URL(a.href,location.href);}if(u.origin===location.origin)a.removeAttribute('target');});
  document.querySelectorAll('input[placeholder="Search Products"]').forEach(i=>{i.oninput=()=>{const term=i.value.toLowerCase();document.querySelectorAll('#menu li:not(#searchMobile)').forEach(li=>{li.hidden=!!term&&!li.textContent.toLowerCase().includes(term);});};});
  
 }
 document.addEventListener('click',e=>{const a=e.target.closest('a');if(!a||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||a.download)return;const u=new URL(a.href,location.href);if(u.origin!==location.origin){if(u.hostname.endsWith('tsoqprinting.com')||u.protocol==='tel:'||u.protocol==='mailto:'){e.preventDefault();alert('This is an independent layout preview. Ordering and contact actions are disabled.');}return;}if(!u.pathname.endsWith('.html')&&u.pathname!=='/')return;if(u.pathname===location.pathname&&u.hash){return;}e.preventDefault();document.querySelector('#headerNav')?.classList.remove('mobile-open');navigate(u);});
 document.addEventListener('submit',e=>{if(e.target.id==='delay-form')return;e.preventDefault();alert('Preview only. No order or message has been sent.');});
 window.addEventListener('popstate',()=>navigate(new URL(location.href),false));
 document.querySelector('#headerNav .button')?.addEventListener('click',()=>document.querySelector('#headerNav').classList.toggle('mobile-open'));
 init();busy(true);setTimeout(()=>{if(seq===0)busy(false);},delay);
})();
