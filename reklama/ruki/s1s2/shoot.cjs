// node shoot.cjs s1|s2 LANG OUT [EVERY=15] [DSF=2] [FROM=0 TO=27.6] : the invitation on the tall screen of the phone in the hand, picture by picture (30 fps).
// Everything goes by the clock of the shooting (clock.cjs from S2): no missing pictures, any computer.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [,,site,lang,out]=process.argv,E=process.env,P=require('./'+site+'.cjs'),W=432,H=952,DSF=+(E.DSF||2),EVERY=+(E.EVERY||1),FPS=30,FROM=+(E.FROM||0),TO=+(E.TO||27.6),BASE=E.BASE||P.base;
const sleep=ms=>new Promise(r=>setTimeout(r,ms)),t0=Date.now(),say=(...a)=>console.log(((Date.now()-t0)/1000).toFixed(1),...a);
(async()=>{
 fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--mute-audio']});
 const c=await b.newContext({viewport:{width:W,height:H},deviceScaleFactor:DSF,isMobile:true,hasTouch:true});
 // nothing leaves this computer: the real admin is answered here
 await c.route(u=>u.origin!==new URL(BASE).origin,r=>r.request().method()==='GET'?r.abort():r.fulfill({status:204,headers:{'access-control-allow-origin':'*'}}));
 await c.route(u=>/\/api\/invitation/.test(u.href),r=>{const m=r.request().method();if(m==='OPTIONS')return r.fulfill({status:204,headers:{'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}});return r.fulfill({status:m==='POST'?204:200,headers:{'access-control-allow-origin':'*'},contentType:'application/json',body:m==='POST'?'':'{}'})});
 await c.addInitScript(()=>{Object.defineProperty(navigator,'connection',{value:{downlink:30,effectiveType:'4g',addEventListener(){},removeEventListener(){}}});Object.defineProperty(navigator,'deviceMemory',{get:()=>8});Object.defineProperty(navigator,'hardwareConcurrency',{get:()=>8})});
 await c.addInitScript({path:path.join(__dirname,'clock.cjs')});
 const p=await c.newPage(),cdp=await c.newCDPSession(p);
 p.on('pageerror',e=>say('ERR',e.message.slice(0,200)));p.on('console',m=>{if(m.type()==='error'&&!/Failed to load|ERR_/.test(m.text()))say('LOG',m.text().slice(0,200))});
 await cdp.send('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:DSF,mobile:true});
 await p.goto(BASE+P.url(lang),{waitUntil:'load'});await p.addStyleTag({content:P.css});
 const wait=async(name,f,s=90)=>{for(const e=Date.now()+s*1e3;Date.now()<e;await sleep(150))if(await p.evaluate(f)){say(name);return}throw Error('no '+name)};
 await P.ready(p,wait,sleep);
 await p.evaluate(()=>window.__clock.hold());
 const acts=P.acts.map(([t,f])=>[Math.round(t*FPS),f]),moves=[];let made=0,jobs=[];
 const last=Math.round(TO*FPS);
 for(let n=0;n<=last;n++){
  const t=n/FPS;
  for(const [k,f] of acts)if(k===n){await p.evaluate(f);say('act',t)}
  for(const s of P.stops)if(Math.round(s.t*FPS)===n){const [a,z]=await p.evaluate(P.where,s.to);moves.push({t:s.t,d:s.d||1.05,a,z,creep:s.creep||0,soft:s.soft,till:s.till||99});say('to',JSON.stringify(s.to),a,z)}
  const m=moves[moves.length-1];
  if(m){const u=Math.min(1,(t-m.t)/m.d),e=m.soft?u*u*(3-2*u):1-(1-u)**3.2,y=m.a+(m.z-m.a)*e+Math.max(0,Math.min(t,m.till)-m.t-m.d)*m.creep;await p.evaluate(y=>window.scrollTo(0,y),y)}
  const dt=1000/FPS*(P.rate||[]).reduce((r,[a,z,k])=>t>=a&&t<z?k:r,1),shot=(n>=FROM*FPS)&&n%EVERY===0;
  await p.evaluate(([dt,shot])=>window.__clock[shot?'shot':'pass'](dt),[dt,shot]);
  if(shot){const top=await p.evaluate(()=>window.visualViewport.pageTop),{data}=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:93,optimizeForSpeed:true,clip:{x:0,y:top,width:W,height:H,scale:1}});jobs.push(fs.promises.writeFile(path.join(out,String(n).padStart(4,'0')+'.jpg'),Buffer.from(data,'base64')));made++}
 }
 await Promise.all(jobs);say('DONE',site,lang,made);await b.close();process.exit(0);
})().catch(e=>{console.error('FAIL',e);process.exit(1)});
