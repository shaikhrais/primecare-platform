// Serve the saved pages first. Additional source pages and artwork stay on this origin.
const SOURCE = 'https://www.tsoqprinting.com';
const SCRIPT = '<script src="/config.js"></script><script src="/app.js"></script>';
function relative(ref, path) {
  if (!ref || /^(#|mailto:|tel:|data:|javascript:)/i.test(ref)) return ref;
  const u = new URL(ref, SOURCE + path);
  return ['www.tsoqprinting.com', 'tsoqprinting.com', 'tsoq-layout-clone.pages.dev'].includes(u.hostname) ? u.pathname + u.search + u.hash : ref;
}
export default {
 async fetch(request, env) {
  const url = new URL(request.url);
  if (!['GET','HEAD'].includes(request.method)) return new Response('This layout preview does not accept submissions.',{status:405});
  if (url.pathname.startsWith('/orders-sub/')) {
   const shell = await env.ASSETS.fetch(new Request(new URL('/index.html',url),request));
   return new HTMLRewriter().on('#center_content',{element(el){el.setInnerContent('<h1>Ordering preview</h1><p>This independent layout preview does not accept orders or payments.</p><p><a href="/home/how-to-order.html">How to order</a> · <a href="/contact.html">Contact information</a></p>',{html:true});}}).transform(shell);
  }
  const asset = await env.ASSETS.fetch(request);
  if (asset.status !== 404) return asset;
  if (/^\/(?:cdn-cgi|_js)\//.test(url.pathname) || !/\.(?:html?|css|png|jpe?g|gif|svg|webp|ico|pdf|zip|eps|ai|psd|tiff?)$/i.test(url.pathname)) return asset;
  try {
   const upstream = await fetch(SOURCE + url.pathname + url.search,{redirect:'follow',cf:{cacheTtl:3600,cacheEverything:true}});
   if (!upstream.ok || !['www.tsoqprinting.com','tsoqprinting.com'].includes(new URL(upstream.url).hostname)) return asset;
   const headers = new Headers();
   headers.set('Content-Type',upstream.headers.get('Content-Type') || 'application/octet-stream');
   headers.set('X-Robots-Tag','noindex, nofollow');headers.set('Cache-Control','public, max-age=300');headers.set('X-Content-Type-Options','nosniff');
   const response = new Response(upstream.body,{status:200,headers});
   if (!headers.get('Content-Type').includes('text/html')) return response;
   return new HTMLRewriter()
    .on('script,base,meta[http-equiv="refresh"],link[rel="canonical"]',{element(el){el.remove();}})
    .on('*',{element(el){
     for(const [name,value] of el.attributes) if(name.toLowerCase().startsWith('on')) el.removeAttribute(name);
     for(const name of ['href','src','action']){const ref=el.getAttribute(name);if(ref)el.setAttribute(name,relative(ref,url.pathname));}
     el.removeAttribute('target');
    }})
    .on('head',{element(el){el.append('<meta name="robots" content="noindex,nofollow"><link rel="icon" type="image/svg+xml" sizes="any" href="/favicon.svg?v=1"><link rel="stylesheet" href="/clone.css">',{html:true});}})
    .on('body',{element(el){el.append(SCRIPT,{html:true});}})
    .transform(response);
  } catch { return asset; }
 }
};
