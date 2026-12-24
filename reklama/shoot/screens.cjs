// node screens.cjs out=dir lang=ru win=0:1,33.2:34.6 [w=432 h=952 dsf=2 css=file q=90] : the invitation on the tall screen of the phone, moments of its film
const {launch}=require('./cdp.cjs'),fs=require('fs'),path=require('path');
const A=Object.fromEntries(process.argv.slice(2).map(a=>{const i=a.indexOf('=');return [a.slice(0,i),a.slice(i+1)]}));
const OUT=A.out,FPS=30,W=+(A.w||432),H=+(A.h||952),DSF=+(A.dsf||2),PORT=+(A.port||4340),Q=+(A.q||90),EVERY=+(A.every||1),lang=A.lang||'ky',css=A.css?fs.readFileSync(A.css,'utf8'):'';
const WIN=A.win.split(',').map(x=>x.split(':').map(v=>Math.round(+v*FPS))),inside=n=>WIN.some(([a,b])=>n>=a&&n<=b&&(n-a)%EVERY===0),last=Math.max(...WIN.map(x=>x[1]));
(async()=>{
 fs.mkdirSync(OUT,{recursive:true});const p=await launch({w:W,h:H,dsf:DSF}),t0=Date.now();let bad=0;
 p.on((m,o)=>{if(m==='Runtime.exceptionThrown'){bad++;console.log('ERR',(o.exceptionDetails.exception?.description||'').slice(0,300))}});
 let tick=+fs.readFileSync('/proc/uptime','utf8').split(' ')[0]*1000+3000;
 const frame=(dt,shot,draw=true)=>p.send('HeadlessExperimental.beginFrame',{frameTimeTicks:tick+=dt,interval:dt,noDisplayUpdates:!draw,...(shot?{screenshot:shot}:{})});
 await p.send('Fetch.enable',{patterns:[{urlPattern:'*'}]});
 p.on((m,o)=>{if(m!=='Fetch.requestPaused')return;const ok=o.request.url.startsWith('http://localhost:'+PORT+'/')||/^(blob:|data:)/.test(o.request.url);if(!ok)console.log('BLOCKED',o.request.url.slice(0,90));p.send(ok?'Fetch.continueRequest':'Fetch.failRequest',ok?{requestId:o.requestId}:{requestId:o.requestId,errorReason:'BlockedByClient'}).catch(()=>{})});
 await p.send('Page.addScriptToEvaluateOnNewDocument',{source:fs.readFileSync(__dirname+'/cam.js','utf8')});
 const loaded=new Promise(r=>p.on(m=>m==='Page.loadEventFired'&&r()));
 await p.send('Page.navigate',{url:`http://localhost:${PORT}/?lang=${lang}&quality=ultra`});await loaded;
 if(css)await p.eval(`(()=>{const s=document.createElement('style');s.textContent=${JSON.stringify(css)};document.head.append(s)})();0`);
 const art=['envelope','cameo','corner','garland','wreath','icons','petals','dove','silk','map','hall'].map(n=>`/media/scene/${n}.webp`).concat('/media/cover.webp','/media/2gis.webp');
 await p.eval(`__cam.preload(${JSON.stringify(art)})`);
 const step=async(dt,sub,shot,draw)=>{await p.eval(`__cam.pre(${dt},${sub})`);return frame(dt,shot,draw)};
 for(let i=0;i<96;i++)await step(1000/60,i%2,null,i%12===0);
 const cover=await frame(.02,{format:'jpeg',quality:Q});if(cover.screenshotData)fs.writeFileSync(path.join(OUT,'cover.jpg'),Buffer.from(cover.screenshotData,'base64'));
 await p.eval(`__cam.go(${Date.parse('2027-08-14T17:00:00+06:00')-((233*24+5)*3600-1)*1000},${+(A.flip||33.6)})`);
 let seeing=true,made=0;
 for(let n=0;n<=last;n++){
  const near=WIN.some(([a,b])=>n>=a-40&&n<=b);if(near!==seeing){await p.eval('__cam.look('+near+')');seeing=near}
  const on=inside(n);for(let j=0;j<2;j++){const r=await step(1000/60,j,on&&!j?{format:'jpeg',quality:Q}:null,on&&!j);if(on&&!j){if(r.screenshotData){fs.writeFileSync(path.join(OUT,String(n).padStart(4,'0')+'.jpg'),Buffer.from(r.screenshotData,'base64'));made++}else console.log('EMPTY',n)}}
 }
 console.log('DONE',lang,made,((Date.now()-t0)/1000).toFixed(1)+'s','bad',bad);await p.close();process.exit(0);
})().catch(e=>{console.log('FAIL',e.stack);process.exit(1)});
