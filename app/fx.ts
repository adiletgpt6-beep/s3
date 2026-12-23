import type {Tier} from './quality';
/**
 * One canvas over the whole invitation: falling white rose petals, gold dust, petal storms between
 * scenes and the two interlocked golden rings of the finale. Decoration only: never takes input.
 */
type Bit={x:number;y:number;vx:number;vy:number;s:number;a:number;va:number;f:number;vf:number;k:number;life:number;fade:number;gold:boolean;delay:number;drag:number;grow:number};
type Dust={ring:number;t:number;off:number;sx:number;sy:number;s:number;p:number};
export type Fx={ambient(petals:boolean,dust:boolean):void;storm(power?:number):void;burst(x:number,y:number,n:number,power?:number):void;sparks(x:number,y:number,n:number,power?:number):void;trail(x:number,y:number):void;lanterns(on:boolean):void;bloom(x:number,y:number,n:number):void;rings(form:number,cx:number,cy:number,r:number,alpha:number):void;wind(v:number):void;flare(x:number,y:number,size?:number,go?:number):void;destroy():void};
const TAU=Math.PI*2,rnd=(a:number,b:number)=>a+Math.random()*(b-a),clamp=(v:number)=>Math.max(0,Math.min(1,v));

export function createFx(canvas:HTMLCanvasElement,tier:Tier,still:boolean):Fx{
 const ctx=canvas.getContext('2d');
 const none=()=>{};
 if(!ctx||still)return {ambient:none,storm:none,burst:none,sparks:none,trail:none,lanterns:none,bloom:none,rings:none,wind:none,flare:none,destroy:none};
 const sheet=new Image();sheet.src='/media/scene/petals.webp';
 const glow=document.createElement('canvas');glow.width=glow.height=48;
 {const g=glow.getContext('2d')!,q=g.createRadialGradient(24,24,0,24,24,24);q.addColorStop(0,'#fffdf0');q.addColorStop(.16,'#ffe9ae');q.addColorStop(.45,'#e9b95a55');q.addColorStop(1,'#e9b95a00');g.fillStyle=q;g.fillRect(0,0,48,48)}
 // A paper sky lantern, lit from below.
 const lamp=document.createElement('canvas');lamp.width=96;lamp.height=128;
 {const g=lamp.getContext('2d')!,q=g.createRadialGradient(48,92,4,48,70,60);q.addColorStop(0,'#fffbe0');q.addColorStop(.3,'#ffdc8a');q.addColorStop(.75,'#e29a3c');q.addColorStop(1,'#9c5a1e');g.fillStyle=q;g.beginPath();g.moveTo(30,108);g.bezierCurveTo(8,62,14,14,48,12);g.bezierCurveTo(82,14,88,62,66,108);g.closePath();g.fill();g.strokeStyle='#fff0c266';g.lineWidth=1.5;for(const x of [30,48,66]){g.beginPath();g.moveTo(48,12);g.quadraticCurveTo(x*1.7-34,60,36+(x-30)/1.5,108);g.stroke()}g.fillStyle='#fffbe6';g.beginPath();g.ellipse(48,108,18,4.5,0,0,TAU);g.fill()}
 // An anamorphic lens: a long golden streak and faint green and amber reflections on the other side of the picture.
 const streak=document.createElement('canvas'),ghost=document.createElement('canvas');streak.width=256;streak.height=32;ghost.width=ghost.height=64;
 {const g=streak.getContext('2d')!,q=g.createRadialGradient(0,0,0,0,0,16);q.addColorStop(0,'#fff8e2');q.addColorStop(.12,'#ffe3a6b0');q.addColorStop(.4,'#f0b65a40');q.addColorStop(1,'#e9a94a00');g.setTransform(8,0,0,.34,128,16);g.fillStyle=q;g.fillRect(-16,-16,32,32);g.setTransform(4,0,0,1,128,16);g.globalAlpha=.4;g.fillRect(-16,-16,32,32);
  const e=ghost.getContext('2d')!,c=e.createRadialGradient(32,32,0,32,32,32);c.addColorStop(0,'#7fe0ab26');c.addColorStop(.72,'#9fe8b84a');c.addColorStop(.9,'#ffd48a66');c.addColorStop(1,'#ffd48a00');e.fillStyle=c;e.fillRect(0,0,64,64)}
 const flares:{x:number;y:number;size:number;go:number;age:number}[]=[];
 const rich=tier==='ultra'?1:tier==='medium'?.6:.3;
 let limit=Math.round(9*rich)+3,dustLimit=Math.round(30*rich)+6,dpr=Math.min(devicePixelRatio||1,tier==='ultra'?2:tier==='medium'?1.5:1);
 let w=1,h=1,raf=0,last=0,slow=0,gust=0,petalsOn=false,lampsOn=false,dustOn=false,blank=true;
 let petals:Bit[]=[],dust:Bit[]=[],shots:Bit[]=[];
 let lamps:{x:number;y:number;s:number;p:number}[]=[],ring={form:0,cx:0,cy:0,r:0,alpha:0};
 const gold:Dust[]=Array.from({length:Math.round(300*rich)+70},(_,i)=>({ring:i%2,t:Math.random()*TAU,off:(Math.random()+Math.random()-1)*.09,sx:Math.random(),sy:Math.random(),s:rnd(4,12),p:rnd(0,TAU)}));
 const make=(o:Partial<Bit>):Bit=>({x:0,y:0,vx:0,vy:1,s:14,a:rnd(0,TAU),va:rnd(-.03,.03),f:rnd(0,TAU),vf:rnd(.02,.06),k:Math.floor(rnd(0,6)),life:1,fade:0,gold:false,delay:0,drag:1,grow:1,...o});
 const petal=(top:boolean)=>{const near=Math.random()**2;return make({x:rnd(-.1,1.1)*w,y:top?rnd(-120,-20):rnd(-h*.2,h),vx:rnd(-.35,.35),vy:.45+near*1.1,s:6+near*12})};
 const mote=()=>make({x:rnd(0,w),y:rnd(0,h),vx:rnd(-.12,.12),vy:rnd(-.32,-.06),s:rnd(4,12),gold:true});
 function fit(){const b=canvas.getBoundingClientRect();w=b.width||1;h=b.height||1;const W=Math.round(w*dpr),H=Math.round(h*dpr);if(canvas.width!==W||canvas.height!==H){canvas.width=W;canvas.height=H}}
 function draw(b:Bit,now:number,dt:number,alpha:number){
  b.a+=b.va*dt;b.f+=b.vf*dt;blank=false;
  if(b.gold){ctx!.globalAlpha=alpha*clamp(b.life*2)*(.45+.55*Math.sin(now*.003+b.k*9+b.s));if(ctx!.globalAlpha>.01)ctx!.drawImage(glow,b.x-b.s,b.y-b.s,b.s*2,b.s*2);return}
  if(!sheet.complete||!sheet.naturalWidth)return;
  ctx!.save();ctx!.translate(b.x,b.y);ctx!.rotate(b.a);ctx!.scale(1,.25+.75*Math.abs(Math.cos(b.f)));ctx!.globalAlpha=alpha*clamp(b.life*2);ctx!.drawImage(sheet,b.k*128,0,128,128,-b.s,-b.s,b.s*2,b.s*2);ctx!.restore();
 }
 function frame(now:number){
  raf=requestAnimationFrame(frame);const dt=Math.min(50,now-last||16)/16.67;last=now;gust*=.93**dt;
  if(!petalsOn&&!dustOn&&!shots.length&&!lamps.length&&!flares.length&&ring.alpha<=0&&blank)return;
  // A phone that cannot keep up gets fewer particles, never a frozen page.
  slow=dt>2.2?slow+1:Math.max(0,slow-.3);
  if(slow>40){limit=Math.max(4,Math.floor(limit*.6));dustLimit=Math.max(4,Math.floor(dustLimit*.6));petals.length=Math.min(petals.length,limit);dust.length=Math.min(dust.length,dustLimit);if(gold.length>120)gold.length=Math.floor(gold.length*.7);dpr=Math.max(1,dpr*.75);fit();slow=0}
  ctx!.setTransform(dpr,0,0,dpr,0,0);ctx!.globalAlpha=1;ctx!.clearRect(0,0,w,h);blank=true;
  while(petalsOn&&petals.length<limit)petals.push(petal(petals.length>limit/2));
  while(dustOn&&dust.length<dustLimit)dust.push(mote());
  petals=petals.filter(b=>{
   b.vx+=Math.sin(now*.0006+b.k)*.004*dt;b.vx*=.995;b.x+=(b.vx+Math.sin(now*.001+b.k*2)*.35)*dt;b.y+=(b.vy-gust*b.s*.05)*dt;
   if(b.y>h+30||b.x<-50||b.x>w+50){if(!petalsOn)return false;Object.assign(b,petal(true))}else if(b.y<-140)b.y=h+20;
   draw(b,now,dt,b.s>17?.95:.8);return true;
  });
  lamps=lamps.filter(b=>{b.y-=(.5+b.s*.026)*dt;b.x+=Math.sin(now*.0006+b.p)*.22*dt;if(b.y<-b.s*2){if(!lampsOn)return false;b.y=h+b.s*2}if(!lampsOn&&b.y>h)return false;blank=false;
   const a=(.82+.18*Math.sin(now*.006+b.p*5))*(lampsOn?1:.5),r=b.s*2.1;ctx!.globalAlpha=a*.5;ctx!.drawImage(glow,b.x-r,b.y-r+b.s*.2,r*2,r*2);ctx!.globalAlpha=a;ctx!.save();ctx!.translate(b.x,b.y);ctx!.rotate(Math.sin(now*.0008+b.p)*.09);ctx!.drawImage(lamp,-b.s*.6,-b.s*.8,b.s*1.2,b.s*1.6);ctx!.restore();return true});
  ctx!.globalCompositeOperation='lighter';
  dust=dust.filter(b=>{b.x+=b.vx*dt;b.y+=(b.vy-gust*.5)*dt;if(b.y<-15||b.y>h+15||b.x<-15||b.x>w+15){if(!dustOn)return false;Object.assign(b,mote(),{y:b.y<0?h+10:-10})}draw(b,now,dt,.75);return true});
  if(ring.alpha>0){
   const breathe=1+Math.sin(now*.0014)*.012;blank=false;
   for(const g of gold){
    // Each speck leaves its own place in the air and settles on one of the two rings.
    const k=clamp((ring.form-g.sx*.35)/.65),e=k*k*(3-2*k),a=g.t+now*.00028*(g.ring?1:-1),R=ring.r*(1+g.off*(1.4-e))*breathe;
    const tx=ring.cx+(g.ring?1:-1)*ring.r*.56+Math.cos(a)*R,ty=ring.cy+(g.ring?1:-1)*ring.r*.1+Math.sin(a)*R;
    const x=g.sx*w+(tx-g.sx*w)*e+Math.sin(e*Math.PI)*Math.sin(g.p)*70,y=g.sy*h+(ty-g.sy*h)*e+Math.sin(e*Math.PI)*Math.cos(g.p)*70,s=g.s*(.75+.35*Math.sin(now*.004+g.p));
    ctx!.globalAlpha=ring.alpha*(.35+.6*e)*(.65+.35*Math.sin(now*.005+g.p*3));ctx!.drawImage(glow,x-s,y-s,s*2,s*2);
   }
  }
  for(let i=flares.length;i--;){
   const f=flares[i],k=(f.age+=dt)/84;if(k>=1){flares.splice(i,1);continue}blank=false;
   const a=Math.sin(Math.min(1,k*3.2)*Math.PI/2)*(1-k)**1.4,x=f.x+f.go*w*(k-.35),W=w*f.size*(.55+.9*Math.sqrt(k)),H=W*.16,r=w*.16*f.size*(1+k*.5);
   ctx!.globalAlpha=a;ctx!.drawImage(streak,x-W,f.y-H,W*2,H*2);ctx!.drawImage(glow,x-r,f.y-r,r*2,r*2);
   for(const [at,size] of [[.45,.07],[.8,.13],[1.25,.05],[1.6,.2]]){const q=w*size*f.size;ctx!.globalAlpha=a*.55;ctx!.drawImage(ghost,x+(w/2-x)*2*at-q,f.y+(h/2-f.y)*2*at-q,q*2,q*2)}
  }
  ctx!.globalCompositeOperation='source-over';
  shots=shots.filter(b=>{
   if(b.delay>0){b.delay-=dt;blank=false;return true}
   b.x+=b.vx*dt;b.y+=b.vy*dt;b.life-=b.fade*dt;b.vx*=b.drag**dt;if(b.grow>1){b.vy*=b.drag**dt;b.s*=b.grow**dt}if(b.drag<1)b.vy=b.gold?b.vy*.965**dt:Math.min(2.4,b.vy+.09*dt);
   if(b.life<=0||b.y>h+200||b.x>w*1.7||b.x<-w*.7)return false;
   if(b.gold)ctx!.globalCompositeOperation='lighter';draw(b,now,dt,1);ctx!.globalCompositeOperation='source-over';return true;
  });
 }
 const wake=()=>{cancelAnimationFrame(raf);if(!document.hidden){last=performance.now();raf=requestAnimationFrame(frame)}};
 const resize=new ResizeObserver(fit);resize.observe(canvas);fit();wake();document.addEventListener('visibilitychange',wake);
 const room=()=>shots.length<420;
 return {
  ambient(p,d){petalsOn=p;dustOn=d},
  wind(v){gust=Math.max(-14,Math.min(14,gust*.6+v*.4))},
  storm(power=1){if(!room())return;const n=Math.round((130*rich+22)*power);for(let i=0;i<n;i++){const big=Math.random()**2,left=i%2;shots.push(make({x:left?-rnd(.05,.45)*w:rnd(1.05,1.45)*w,y:rnd(.1,1.2)*h,vx:(left?1:-1)*rnd(.014,.026)*w,vy:-rnd(.002,.011)*h,s:w*(.025+big*.105),va:rnd(-.08,.08),vf:rnd(.04,.11),delay:(i/n)*34,gold:i%5===0}))}},
  burst(x,y,n,power=6){if(!room())return;for(let i=0;i<n*(.4+rich*.6);i++){const a=rnd(0,TAU),v=rnd(.2,1)*power;shots.push(make({x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v-power*.5,s:rnd(7,18),fade:rnd(.006,.012),va:rnd(-.12,.12),drag:.975}))}},
  sparks(x,y,n,power=4){if(!room())return;for(let i=0;i<n*(.4+rich*.6);i++){const a=rnd(0,TAU),v=rnd(.1,1)*power;shots.push(make({x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,s:rnd(4,12),fade:rnd(.012,.026),gold:true,drag:.965}))}},
  // Petals fly out of the light towards the guest: they speed up and grow as they come near.
  bloom(x,y,n){if(!room())return;for(let i=0;i<n*(.35+rich*.65);i++){const a=rnd(0,TAU),v=rnd(.8,3.4);shots.push(make({x:x+Math.cos(a)*8,y:y+Math.sin(a)*12,vx:Math.cos(a)*v,vy:Math.sin(a)*v*1.35,s:rnd(3,7),fade:rnd(.008,.013),va:rnd(-.09,.09),vf:rnd(.03,.09),drag:1.03,grow:rnd(1.017,1.032),delay:rnd(0,24),gold:i%4===0}))}},
  trail(x,y){if(room())shots.push(make({x:x+rnd(-8,8),y:y+rnd(-8,8),vx:rnd(-.2,.2),vy:rnd(0,.4),s:rnd(3,9),fade:.018,gold:true,drag:.99}))},
  // Lanterns keep to the sides so that the names stay readable; only small, distant ones cross the middle.
  lanterns(on){if(on===lampsOn)return;lampsOn=on;if(on&&!lamps.length)lamps=Array.from({length:Math.round(12*rich)+5},(_,i)=>{const near=i%3===0,side=i%2?rnd(.02,.2):rnd(.8,.98);return{x:(near?side:rnd(.05,.95))*w,y:h*(1.03+rnd(0,.6)),s:near?rnd(30,46):rnd(11,20),p:rnd(0,TAU)}})},
  /** Light catches the lens for a moment; `go` is how far it slides across, in screen widths. */
  flare(x,y,size=1,go=.25){if(flares.length<3)flares.push({x,y,size,go,age:0})},
  rings(form,cx,cy,r,alpha){Object.assign(ring,{form,cx,cy,r,alpha})},
  destroy(){cancelAnimationFrame(raf);resize.disconnect();document.removeEventListener('visibilitychange',wake);ctx!.setTransform(1,0,0,1,0,0);ctx!.clearRect(0,0,canvas.width,canvas.height)}
 };
}
