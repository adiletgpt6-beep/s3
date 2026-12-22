import type {Fx} from './fx';
/**
 * Scroll director. Scenes are pinned with position:sticky; this file only moves things that are
 * already on the page (transform, opacity, clip-path), so without it the invitation is still complete.
 * `u` is the number of screens scrolled past the top of a scene, `end` is the scene height in screens.
 */
export const clamp=(v:number,a=0,b=1)=>Math.max(a,Math.min(b,v));
export const span=(v:number,a:number,b:number)=>{const t=clamp((v-a)/(b-a));return t*t*(3-2*t)};
const mix=(a:number,b:number,t:number)=>a+(b-a)*t;
/** Arrives with a slight overshoot. */
const land=(t:number)=>{const u=1-clamp(t);return 1-u*u*u+.4*u*u*(1-u)};
const come=(u:number,a:number,b:number)=>1-land((u-a)/(b-a));
const quick=(u:number,a:number,b:number)=>{const t=clamp((u-a)/(b-a));return t*t};
type Pose={x?:number;y?:number;z?:number;rx?:number;ry?:number;r?:number;s?:number;o?:number};
function put(el:HTMLElement|null,p:Pose){
 if(!el)return;const o=p.o??1;
 el.style.transform=`perspective(1100px) translate3d(${(p.x||0).toFixed(1)}px,${(p.y||0).toFixed(1)}px,${(p.z||0).toFixed(1)}px) rotateX(${(p.rx||0).toFixed(2)}deg) rotateY(${(p.ry||0).toFixed(2)}deg) rotate(${(p.r||0).toFixed(2)}deg) scale(${(p.s??1).toFixed(4)})`;
 el.style.opacity=o>=.999?'':o.toFixed(3);el.style.visibility=o<=.002?'hidden':'';
}
type Track={el:HTMLElement;top:number;size:number;near:boolean;run:(u:number,end:number)=>void};
// The dove leads the guest: [scene, screens past its top, x, y, scale].
const ROUTE:[string,number,number,number,number][]=[
 ['hero',.12,-.3,.42,.9],['hero',.75,.5,.2,1.15],['letter',-.05,.84,.2,.8],['letter',.6,1.35,.05,.7],
 ['date',-.55,1.3,.5,1],['date',-.1,.2,.17,.85],['date',.6,-.35,.08,.8],
 ['count',-.5,-.3,.6,1],['count',.1,.5,.87,.95],['count',1,1.35,.7,1],
 ['program',.1,1.3,.2,.9],['program',1,.84,.93,.75],['venue',-.5,1.25,.5,.9],['venue',0,.5,.2,.8],
 ['dress',-.45,1.3,.35,1],['dress',.35,.5,.955,.62],['dress',1.1,-.35,.6,1],
 ['finale',-.6,-.3,.5,1.2],['finale',.15,.8,.13,.85],['finale',.8,.72,.15,.8],
];
export function mountStage(shell:HTMLElement,fx:Fx):()=>void{
 const $=(k:string)=>shell.querySelector<HTMLElement>(`[data-m="${k}"]`),$$=(k:string)=>[...shell.querySelectorAll<HTMLElement>(`[data-m="${k}"]`)];
 const scene=(k:string)=>shell.querySelector<HTMLElement>(`[data-scene="${k}"]`);
 const view={w:390,h:800,y:scrollY,speed:0};let t=0,dirty=true;
 const tracks:Track[]=[],by:Record<string,Track>={},measures:(()=>void)[]=[],ticks:((dt:number)=>void)[]=[];
 const track=(k:string,run:Track['run'])=>{const el=scene(k);if(el)tracks.push(by[k]={el,top:0,size:1,near:false,run})};
 /** Runs once when the guest passes a point downwards; re-arms when they go back up. */
 const once=(fn:()=>void)=>{let done=false;return (on:boolean)=>{if(on&&!done){done=true;if(!dirty)fn()}else if(!on)done=false}};
 const middle=(el:HTMLElement|null)=>{const b=(el||shell).getBoundingClientRect(),s=shell.getBoundingClientRect();return [b.left-s.left+b.width/2,b.top+b.height/2] as const};
 /** Scale that keeps tall content of a pinned scene inside short screens. */
 const fits=new Map<HTMLElement,number>();
 $$('fit').forEach(el=>measures.push(()=>{const k=Math.min(1,(view.h-Number(el.dataset.room||96))/Math.max(1,el.offsetHeight));fits.set(el,k);el.style.scale=String(k)}));

 {// Names open into petals and the camera flies between the roses.
  const letters=$$('letter-of-name'),low=$('corner-a'),high=$('corner-b'),copy=$$('hero-copy'),blow=once(()=>fx.storm(1));
  track('hero',u=>{
   letters.forEach((l,i)=>{const k=quick(u,.16+((i*7)%11)*.018,.78+((i*5)%7)*.02),side=((i*37)%19)/9-1;put(l,{x:side*view.w*.5*k,y:-view.h*(.12+((i*13)%7)*.05)*k,r:side*120*k,ry:k*160,s:1+k*.5,o:1-k})});
   copy.forEach((c,i)=>put(c,{y:-u*view.h*(.1+i*.04),o:1-span(u,.08+i*.05,.42+i*.05)}));
   const sway=Math.sin(t*.7)*1.1,f=quick(u,0,1.05);
   put(low,{x:-view.w*.75*f,y:view.h*.22*f,r:sway-14*f,s:1+f*1.5,o:1-span(u,.75,1.05)});
   put(high,{x:view.w*.75*f,y:-view.h*.24*f,r:180+sway+14*f,s:1+f*1.3,o:1-span(u,.75,1.05)});
   blow(u>.3);
  });
 }
 {// The emerald envelope arrives, its cameo seal gives way and the letter rises out of it.
  const env=$('env'),seal=$('env-seal'),card=$('letter-card');let height=0;
  measures.push(()=>{height=card?.offsetHeight||0});
  const crack=once(()=>{const [x,y]=middle(seal);fx.sparks(x,y,46,6);fx.burst(x,y,16,5)});
  track('letter',u=>{
   const c=come(u,-.75,-.05),fall=quick(u,.72,1.3),float=Math.sin(t*1.1)*4*(1-fall);
   const y=view.h*(.55*c+1.05*fall)+float;
   put(env,{x:-view.w*.3*c,y,rx:c*50+fall*36,r:c*-16+fall*9,s:1-c*.3,o:1-span(fall,.8,1)});
   const pop=clamp((u-.02)/.3);put(seal,{y:-view.h*.16*Math.sin(pop*Math.PI)+view.h*.5*pop*pop*pop,z:pop*120,ry:pop*300,r:pop*40,s:1+pop*.35,o:1-span(pop,.72,1)});
   crack(u>.04);
   if(card){
    // Paper stays inside the envelope until it has risen above its middle.
    const top=(1-u)*view.h,mouth=view.h*.66+y,hidden=height-(mouth-top);
    card.style.clipPath=fall>=1||hidden<=0?'':`inset(-60px -60px ${Math.min(height,hidden).toFixed(1)}px -60px)`;
    const k=span(u,.15,1);put(card,{rx:(1-k)*-16,s:.86+k*.14});
   }
  });
 }
 {// Roses drop from above, the calendar swings in like a door and a gold ring closes around the day.
  const garland=$('garland'),card=$('date-card'),ring=$('day-ring'),glint=once(()=>{const [x,y]=middle(ring);fx.sparks(x,y,40,4.5)});
  track('date',(u,end)=>{
   const c=come(u,-.62,.02),out=quick(u,end-1.12,end-.42),g=come(u,-.3,.3);
   put(garland,{y:Math.min(0,u)*view.h-view.h*.42*g-view.h*.4*out,o:span(u,-.4,-.3),r:Math.sin(t*.8)*.7,s:1.04+g*.1});
   put(card,{x:-view.w*1.05*c+view.w*1.1*out,ry:-78*c+72*out,z:-160*c,y:Math.sin(t*.9)*3});
   const k=span(u,.12,.62);ring?.style.setProperty('--ring',String(1-k));glint(k>.97);
  });
 }
 {// The countdown wreath hangs on gold chains, swings with the scroll, then the guest flies through it.
  const swing=$('swing'),wreath=$('wreath'),inside=$('wreath-in');let a=0,v=0;
  ticks.push(dt=>{const tr=by.count;if(!tr?.near)return;v+=(-a*.012-v*.045+clamp(view.speed,-60,60)*.0045)*dt;a+=v*dt;dirty=dirty||Math.abs(v)>.002});
  track('count',(u,end)=>{
   const c=come(u,-.6,.1),f=quick(u,end-1.12,end-.32);
   put(swing,{y:-view.h*1.05*c,r:a+Math.sin(t*.9)*1.1,o:span(u,-.64,-.56)});
   put(wreath,{s:1+f*4.2,r:f*-55+Math.sin(t*.35)*2,o:1-span(f,.55,.95)});
   put(inside,{s:1+f*1.4,o:1-span(u,end-1.1,end-.8)});
   swing?.style.setProperty('--chain',String(1-span(u,end-1.12,end-.95)));
  });
 }
 {// The programme unrolls between two rods; medallions spin into place one by one.
  const roll=$('scroll'),paper=$('scroll-paper'),foot=$('rod-b'),items=$$('step');let height=1;
  measures.push(()=>{height=paper?.offsetHeight||1});
  track('program',(u,end)=>{
   const c=come(u,-.6,-.05),open=span(u,-.12,.58)*(1-span(u,end-1.12,end-.55)),up=quick(u,end-.8,end-.3);
   put(roll,{y:view.h*.5*c-view.h*.8*up,rx:c*46,s:1-c*.25});
   if(paper)paper.style.clipPath=`inset(0 0 ${((1-open)*100).toFixed(2)}% 0)`;
   if(foot)foot.style.transform=`translate3d(0,${((open-1)*height).toFixed(1)}px,0)`;
   items.forEach((el,i)=>{const k=clamp((open-(.26+i*.13))/.2),q=1-land(k);el.style.setProperty('--spin',(q*-200).toFixed(1)+'deg');el.style.setProperty('--pop',Math.max(0,1-q).toFixed(3));el.style.setProperty('--show',k.toFixed(3));el.style.setProperty('--slide',(q*34).toFixed(1)+'px')});
  });
 }
 const road=shell.querySelector<SVGPathElement>('[data-m="road"]'),svg=road?.ownerSVGElement,length=road?.getTotalLength()||0;let way=0,onMap=0;
 {// The map tilts up from the table, gold runs along the road behind the dove, the hall lights up.
  const map=$('map'),lights=$('lights'),info=$('venue-card'),small={s:.87,y:0};
  // When the address rises, the whole map (with the hall) must fit above it on any screen.
  measures.push(()=>{if(!map||!info)return;const room=view.h-info.offsetHeight-18-10-64;small.s=Math.min(.87,room/map.offsetHeight);small.y=64+room/2-view.h/2});
  const arrive=once(()=>{const [x,y]=middle(lights);fx.sparks(x,y,60,5.5)});
  track('venue',(u,end)=>{
   const c=come(u,-.65,.05),last=end-1,near=span(u,last-.62,last-.3);way=span(u,.05,last-.72);
   put(map,{y:view.h*.35*c+small.y*near,rx:62*c+Math.sin(t*.6)*1.2,r:-9*c,s:(1-c*.35)*mix(1,small.s,near)});
   if(road){road.style.strokeDashoffset=String(length*(1-way));road.style.opacity=way>.004?'1':'0'}
   if(lights)lights.style.opacity=(span(way,.93,1)*(.8+.2*Math.sin(t*2.4))).toFixed(3);
   put(info,{y:view.h*.6*come(u,last-.62,last-.18),rx:-30*come(u,last-.62,last-.18),o:span(u,last-.62,last-.45)});
   onMap=span(u,-.15,.05)*(1-span(u,last-.35,last+.05));arrive(way>.985);
  });
 }
 {// Silk in the wedding colours falls from above.
  const silks=$$('silk'),card=$('dress-card');
  track('dress',(u,end)=>{
   const out=quick(u,end-1.1,end-.4);
   silks.forEach((s,i)=>{const k=land((u+.5-i*.07)/.55);s.style.transform=`translate3d(0,${(Math.min(0,u)*view.h-view.h*.9*out*(1+i%2*.2)).toFixed(1)}px,0) skewX(${(Math.sin(t*.9+i*.8)*1.1+clamp(view.speed,-30,30)*.09).toFixed(2)}deg) scaleY(${Math.max(0,k).toFixed(4)})`});
   put(card,{y:view.h*.5*come(u,-.3,.25)-view.h*.25*out,rx:-34*come(u,-.3,.25),o:span(u,-.35,0)*(1-span(u,end-.75,end-.45))});
  });
 }
 {// Night falls and the reply card stands up out of the dark.
  const card=$('rsvp-card'),night=$('night');
  track('rsvp',(u,end)=>{fx.ambient(u<-.6||u>end-.5,true);const k=clamp((u+.95)/.7),q=1-land(k);if(k>=1){if(card){card.style.transform='';card.style.opacity='';card.style.visibility=''}}else put(card,{y:q*view.h*.22,rx:(1-k)*-42,s:1-(1-k)*.14});if(night)night.style.opacity=(span(u,-1,-.1)*.62).toFixed(3)});
 }
 {// Gold dust gathers into two interlocked rings above the names.
  const card=$('bye');let shots=0,wait=0;const party=once(()=>{shots=7;wait=10;fx.storm(.3)});
  ticks.push(dt=>{if(!shots)return;wait-=dt;if(wait>0)return;wait=22+Math.random()*16;shots--;const x=view.w*(.15+Math.random()*.7),y=view.h*(.12+Math.random()*.32);fx.sparks(x,y,56,6.5);fx.burst(x,y,8,5)});
  track('finale',(u,end)=>{
   const form=clamp((u+.45)/1),r=Math.min(view.w*.2,view.h*.13),drop=Math.max(0,-u)*view.h*.35;
   fx.rings(form,view.w/2,view.h*.31+drop,r*(1+span(form,.8,1)*.06),span(u,-.75,-.3));
   put(card,{y:view.h*.24*(1-span(u,-.15,.4)),s:.9+.1*span(u,-.15,.4),o:span(u,-.1,.35)});party(u>Math.min(.42,end-1.05));
  });
 }
 // The dove follows its route with a little inertia; over the map it flies along the road.
 const dove=$('dove'),flap=$('flap');let dx=-200,dy=300,tilt=0,side=1,shed=0,wing:Animation|undefined;
 let stops:{y:number;p:number[]}[]=[];
 measures.push(()=>{stops=ROUTE.flatMap(([k,u,...p])=>by[k]?[{y:by[k].top+u*view.h,p}]:[]).sort((a,b)=>a.y-b.y)});
 ticks.push(dt=>{
  if(!dove||!stops.length)return;
  const i=stops.findIndex(s=>s.y>view.y),b=stops[i<0?stops.length-1:i],a=stops[i<0?stops.length-1:Math.max(0,i-1)];
  const k=a===b?0:span(view.y,a.y,b.y);
  let x=mix(a.p[0],b.p[0],k)*view.w,y=mix(a.p[1],b.p[1],k)*view.h+Math.sin(t*1.3)*7,s=mix(a.p[2],b.p[2],k);
  if(onMap>.001&&by.venue.near&&road&&svg){
   const box=svg.getBoundingClientRect(),left=shell.getBoundingClientRect().left,q=road.getPointAtLength(length*way);
   x=mix(x,box.left-left+q.x/1000*box.width,onMap);y=mix(y,box.top+q.y/1333*box.height-16,onMap);s=mix(s,.55,onMap);
  }
  const e=Math.abs(x-dx)>view.w*3?1:1-Math.exp(-dt*mix(.075,.3,onMap)),mx=(x-dx)*e,my=(y-dy)*e;dx+=mx;dy+=my;
  if(Math.abs(mx)>.35)side+=(Math.sign(mx)-side)*Math.min(1,.16*dt);
  const v=Math.hypot(mx,my);tilt+=(clamp(my/(Math.abs(mx)+3)*26,-26,26)*Math.sign(side||1)-tilt)*.12*dt;
  dove.style.transform=`translate3d(${dx.toFixed(1)}px,${dy.toFixed(1)}px,0) translate(-50%,-50%) rotate(${tilt.toFixed(1)}deg) scale(${(s*(Math.abs(side)<.15?.15*Math.sign(side||1):side)).toFixed(3)},${s.toFixed(3)})`;
  dove.style.visibility=dx<-90||dx>view.w+90?'hidden':'visible';
  wing??=flap?.getAnimations?.()[0];if(wing)wing.playbackRate=.75+Math.min(1.1,v*.09);
  shed+=v;if(shed>16&&dx>0&&dx<view.w){shed=0;fx.trail(dx-side*24*s,dy+8)}
 });

 function measure(){
  view.w=shell.clientWidth;view.h=probe.offsetHeight||innerHeight;
  measures.forEach(f=>f());
  for(const tr of tracks){tr.top=tr.el.getBoundingClientRect().top+scrollY;tr.size=tr.el.offsetHeight}
  measures.forEach(f=>f());dirty=true;
 }
 const probe=document.createElement('i');probe.style.cssText='position:absolute;top:0;width:0;height:100svh;visibility:hidden;pointer-events:none';shell.append(probe);
 let raf=0,last=0;
 function frame(now:number){
  raf=requestAnimationFrame(frame);const dt=Math.min(50,now-last)/16.67;last=now;t=now*.001;
  const gap=scrollY-view.y,before=view.y;view.y=Math.abs(gap)<.3||Math.abs(gap)>view.h*2.5?scrollY:view.y+gap*(1-Math.exp(-.24*dt));view.speed=view.y-before;
  if(Math.abs(view.speed)>1)fx.wind(view.speed*.16);
  for(const tr of tracks){const u=(view.y-tr.top)/view.h,end=tr.size/view.h,near=u>-1.4&&u<end+.3;if(near||tr.near||dirty)tr.run(u,end);tr.near=near}
  dirty=false;for(const f of ticks)f(dt);
 }
 const wake=()=>{cancelAnimationFrame(raf);if(!document.hidden){last=performance.now();raf=requestAnimationFrame(frame)}};
 // The keyboard only changes the window height: scenes use svh and must not jump under the guest's fingers.
 const ro=new ResizeObserver(measure);ro.observe(shell);$$('letter-card').concat($$('scroll-paper'),$$('fit')).forEach(e=>ro.observe(e));
 measure();wake();window.addEventListener('resize',measure);document.addEventListener('visibilitychange',wake);
 return()=>{cancelAnimationFrame(raf);ro.disconnect();probe.remove();fx.rings(0,0,0,0,0);window.removeEventListener('resize',measure);document.removeEventListener('visibilitychange',wake)};
}

const wait=(ms:number)=>new Promise(r=>setTimeout(r,ms));
/** After the reply is saved: the card folds into the emerald envelope, the cameo seals it, the dove takes it away. */
export async function sealReply(shell:HTMLElement,fx:Fx,happy:boolean){
 const card=shell.querySelector<HTMLElement>('[data-m="rsvp-card"]'),mail=shell.querySelector<HTMLElement>('[data-m="mail"]');if(!card||!mail)return;
 const part=(k:string)=>mail.querySelector<HTMLElement>(`[data-p="${k}"]`)!,moving:Animation[]=[];
 const play=(e:Element,k:Keyframe[],o:KeyframeAnimationOptions)=>{const a=e.animate(k,{fill:'both',...o});moving.push(a);return a};
 const w=shell.clientWidth,h=innerHeight,left=shell.getBoundingClientRect().left;
 try{
  // The answer is already stored, so a failure here may only cost the decoration.
  play(card,[{opacity:1,transform:'none'},{opacity:1,transform:'perspective(1000px) rotateX(40deg) scale(.8,.45)',offset:.6},{opacity:0,transform:'perspective(1000px) scale(.45,.12)'}],{duration:800,easing:'cubic-bezier(.6,0,.4,1)'});
  await wait(480);mail.hidden=false;
  for(const k of ['seal','dove'])part(k).style.opacity='0';
  play(part('env'),[{transform:'translateY(60px) scale(.5)',opacity:0},{transform:'none',opacity:1}],{duration:520,easing:'cubic-bezier(.2,1.4,.5,1)'});
  play(part('slip'),[{transform:'translateY(-150%) rotate(-4deg)',opacity:0},{transform:'translateY(-115%) rotate(-2deg)',opacity:1,offset:.3},{transform:'none',opacity:1}],{duration:1150,easing:'ease-in-out'});
  await wait(1150);
  play(part('seal'),[{transform:'scale(3.4) rotate(-35deg)',opacity:0},{transform:'scale(.88)',opacity:1,offset:.7},{transform:'none',opacity:1}],{duration:480,easing:'cubic-bezier(.6,0,.8,.6)'});
  await wait(340);navigator.vibrate?.(25);const b=part('seal').getBoundingClientRect();fx.sparks(b.left-left+b.width/2,b.top+b.height/2,50,5.5);await wait(280);
  play(part('dove'),[{transform:`translate(${-w*.9}px,${-h*.25}px) scale(1.3)`,opacity:1},{transform:'none',opacity:1}],{duration:1000,easing:'ease-out'});await wait(1050);
  play(mail,[{transform:'none'},{transform:`translate(${-w*.07}px,${-h*.1}px) rotate(-5deg)`,offset:.25},{transform:`translate(${w*.12}px,${-h*.32}px) rotate(5deg) scale(.72)`,offset:.6},{transform:`translate(${w*.42}px,${-h*.85}px) rotate(-4deg) scale(.25)`}],{duration:2200,easing:'ease-in'});
  await wait(1950);
 }catch{}finally{moving.forEach(a=>a.cancel());mail.hidden=true}
 {const top=card.parentElement!.getBoundingClientRect().top+card.offsetTop;if(top<70||top>h*.6)window.scrollBy({top:top-Math.max(90,(h-card.offsetHeight)/2.4),behavior:'instant'})}
 card.animate([{opacity:0,transform:'translateY(36px) scale(.94)'},{opacity:1,transform:'none'}],{duration:700,easing:'cubic-bezier(.2,1.25,.5,1)'});
 if(happy)for(let i=0;i<3;i++){fx.burst(w*(.2+i*.3),h*(.3+(i%2)*.1),26,8);fx.sparks(w*(.2+i*.3),h*(.3+(i%2)*.1),34,6);await wait(230)}
}
