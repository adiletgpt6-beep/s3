// Runs before the page: time, chance and animation frames belong to the camera.
(()=>{
 let T=0,id=1,seed=20270814;const rafs=new Map(),timers=new Map(),native=window.requestAnimationFrame.bind(window),MC=window.MessageChannel,D=Date;
 let epoch=1798092000000;
 Math.random=()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 performance.now=()=>T;
 class V extends D{constructor(...a){a.length?super(...a):super(epoch+T)}static now(){return epoch+T}}window.Date=V;
 window.requestAnimationFrame=f=>{const i=++id;rafs.set(i,f);return i};window.cancelAnimationFrame=i=>{rafs.delete(i)};
 const add=(f,ms,every,a)=>{const i=++id;timers.set(i,{f,a,at:T+Math.max(+ms||0,0),every,i});return i};
 window.setTimeout=(f,ms,...a)=>add(f,ms,0,a);window.setInterval=(f,ms,...a)=>add(f,ms,Math.max(1,+ms||1),a);window.clearTimeout=window.clearInterval=i=>{timers.delete(i)};
 window.requestIdleCallback=f=>add(()=>f({didTimeout:false,timeRemaining:()=>40}),1,0,[]);window.cancelIdleCallback=window.clearTimeout;
 const flush=()=>new Promise(r=>{const c=new MC();c.port1.onmessage=()=>{c.port1.close();r()};c.port2.postMessage(0)});
 const err=(k,e)=>console.error(k+' '+(e&&e.stack||e));
 native(function tick(){native(tick);
  const list=[...rafs.keys()];for(const i of list){const f=rafs.get(i);if(!f)continue;rafs.delete(i);try{f(T)}catch(e){err('RAF',e)}}});
 const hold=[];
 // While the camera only runs towards its part of the reel, nothing is painted: the scene lives on, the pictures are not needed.
 window.__blind=false;
 for(const [C,names] of [[window.CanvasRenderingContext2D,['drawImage','fillRect','fill','stroke','clearRect']],[window.WebGLRenderingContext,['drawArrays','drawElements','clear']],[window.WebGL2RenderingContext,['drawArrays','drawElements','clear','drawArraysInstanced','drawElementsInstanced']]])if(C)for(const n of names){const f=C.prototype[n];C.prototype[n]=function(...a){if(window.__blind&&this.canvas.isConnected)return;return f.apply(this,a)}}
 window.__cuts=[];
 window.__cam={
  time:()=>T,
  look(on){window.__blind=!on},
  /** What the page shows now: second of the song, scroll. */
  log(){return [+window.__studio.song.t.toFixed(3),Math.round(scrollY),document.querySelector('main').dataset.stage||'']},
  /** sub: number of the picture inside one frame of the reel; the couple's film changes only at the first one. */
  async pre(dt,sub){
   T+=dt;const s=window.__studio,news=[];
   if(s)for(const m of s.media){m.advance(dt/1000);const p=m.paint(sub);if(p)news.push(p)}
   if(news.length)await Promise.all(news);
   if(s&&!sub)for(const m of s.media)m.after();
   for(;;){const due=[...timers.values()].filter(t=>t.at<=T).sort((a,b)=>a.at-b.at||a.i-b.i);if(!due.length)break;
    for(const t of due){if(!timers.has(t.i))continue;if(t.every)t.at+=t.every;else timers.delete(t.i);try{t.f(...t.a)}catch(e){err('TIMER',e)}await null}}
   await flush();await flush();
   const late=[...document.images].filter(i=>!i.complete);if(late.length)await Promise.all(late.map(i=>new Promise(r=>{i.addEventListener('load',r);i.addEventListener('error',r)})));
   return s?+s.song.t.toFixed(4):0},
  async preload(urls){await Promise.all(urls.map(u=>new Promise(r=>{const i=new Image();i.onload=i.onerror=r;i.src=u;hold.push(i)})));await Promise.all([document.fonts.load('400 40px Cormorant','Урматтуу Nurbek & өүң 14'),document.fonts.ready]);return hold.filter(i=>!i.naturalWidth).map(i=>i.src)},
  /** The song starts; the countdown will flip all its digits on the given second. */
  go(target,flip){const s=window.__studio;s.song.on=true;s.song.t=0;epoch=target-T-flip*1000},
 };
})();
