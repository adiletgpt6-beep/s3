// Small CDP client + deterministic browser: every frame is asked for by hand (HeadlessExperimental.beginFrame)
const {spawn}=require('child_process'),fs=require('fs'),os=require('os'),path=require('path');
const BIN='/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
exports.launch=async({w=432,h=768,dsf=2.5,threads=1}={})=>{
 const dir=fs.mkdtempSync(path.join(process.env.TMPD||os.tmpdir(),'reel-'));
 const args=['--headless','--no-sandbox','--remote-debugging-port=0','--user-data-dir='+dir,'--no-first-run','--mute-audio','--hide-scrollbars','--disable-extensions','--disable-background-networking','--disable-component-update','--disable-sync',
  '--deterministic-mode','--enable-begin-frame-control','--run-all-compositor-stages-before-draw','--disable-new-content-rendering-timeout','--disable-threaded-animation','--disable-threaded-scrolling','--disable-checker-imaging','--disable-image-animation-resync','--disable-smooth-scrolling',
  '--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--enable-webgl','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--force-device-scale-factor='+dsf,'--force-color-profile=srgb','--font-render-hinting=none','--disable-lcd-text',`--window-size=${w},${h}`,'about:blank'];
 const proc=spawn(BIN,args,{stdio:['ignore','ignore','pipe']});
 const url=await new Promise((ok,no)=>{let b='';proc.stderr.on('data',d=>{b+=d;const m=b.match(/DevTools listening on (ws:\/\/\S+)/);if(m)ok(m[1])});proc.on('exit',c=>no(Error('exit '+c+' '+b.slice(-600))));setTimeout(()=>no(Error('no devtools '+b.slice(-600))),20000)});
 const ws=new WebSocket(url);await new Promise((ok,no)=>{ws.onopen=ok;ws.onerror=no});
 let id=0;const wait=new Map(),subs=[];
 ws.onmessage=m=>{const o=JSON.parse(m.data);if(o.id){const p=wait.get(o.id);wait.delete(o.id);o.error?p.no(Error(p.m+': '+o.error.message)):p.ok(o.result)}else subs.forEach(f=>f(o))};
 const send=(method,params={},sessionId)=>new Promise((ok,no)=>{const i=++id;wait.set(i,{ok,no,m:method});ws.send(JSON.stringify({id:i,method,params,sessionId}))});
 const {targetId}=await send('Target.createTarget',{url:'about:blank',width:w,height:h,enableBeginFrameControl:true});
 const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
 const s=(m,p)=>send(m,p,sessionId);
 await s('Page.enable');await s('Runtime.enable');await s('Network.enable');
 await s('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:dsf,mobile:true});
 await s('Emulation.setTouchEmulationEnabled',{enabled:true});
 const page={send:s,on:f=>subs.push(o=>o.sessionId===sessionId&&f(o.method,o.params)),
  async eval(expression){const r=await s('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value},
  async close(){try{await send('Browser.close')}catch{}await new Promise(r=>{proc.on('exit',r);setTimeout(()=>{proc.kill('SIGKILL');setTimeout(r,300)},1500)});try{fs.rmSync(dir,{recursive:true,force:true,maxRetries:5,retryDelay:200})}catch{}}};
 return page};
