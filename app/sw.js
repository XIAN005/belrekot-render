const V='belrekot-v124',FILES=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png'];
/* Paj la (navigasyon) sòti sou rezo a DABÒ (max 4 s) pou toujou gen dènye vèsyon; si pa gen rezo, li sòti nan kachèt. Rès fichye yo: kachèt dabò. */
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>Promise.all(FILES.map(f=>c.add(f).catch(()=>{})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('belrekot-')&&x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
const fresh=(req,ms)=>new Promise((ok,no)=>{const t=setTimeout(()=>no('timeout'),ms);fetch(req).then(r=>{clearTimeout(t);ok(r)},e=>{clearTimeout(t);no(e)})});
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET')return;
 if(u.origin===location.origin){
  if(u.pathname.startsWith('/api/'))return;
  if(r.mode==='navigate'){e.respondWith(caches.open(V).then(async c=>{try{const x=await fresh(r,4000);if(x&&x.ok){c.put('./index.html',x.clone());return x}throw 0}catch(_){return await c.match('./index.html')||await c.match(r)||fetch(r)}}));return}
  e.respondWith(caches.open(V).then(async c=>{const hit=await c.match(r)||(r.mode==='navigate'?await c.match('./index.html'):undefined);
   const net=fresh(r,hit?15000:30000).then(x=>{if(x&&x.ok)c.put(r,x.clone());return x});
   if(hit){net.catch(()=>{});return hit}
   return net.catch(()=>Response.error())}))}
 else if(/fonts\.(googleapis|gstatic)\.com/.test(u.host)){
  e.respondWith(caches.match(r).then(h=>h||fetch(r).then(x=>{const c=x.clone();caches.open(V).then(y=>y.put(r,c));return x}).catch(()=>Response.error())))}});
