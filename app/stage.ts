import type {Fx} from './fx';
import type {Stardust} from './stardust';
import {reel} from './cinema';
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
/** Writes only what has changed: most parts stand still most of the time. */
const drawn=new WeakMap<HTMLElement,string>();
function put(el:HTMLElement|null,p:Pose){
 if(!el)return;const o=p.o??1,hidden=o<=.002;
 const v=hidden?'':`perspective(1100px) translate3d(${(p.x||0).toFixed(1)}px,${(p.y||0).toFixed(1)}px,${(p.z||0).toFixed(1)}px) rotateX(${(p.rx||0).toFixed(2)}deg) rotateY(${(p.ry||0).toFixed(2)}deg) rotate(${(p.r||0).toFixed(2)}deg) scale(${(p.s??1).toFixed(4)})`,key=v+o.toFixed(3);
 if(drawn.get(el)===key)return;drawn.set(el,key);
 if(!hidden)el.style.transform=v;el.style.opacity=o>=.999?'':o.toFixed(3);el.style.visibility=hidden?'hidden':'';
}
type Track={el:HTMLElement;top:number;size:number;near:boolean;run:(u:number,end:number)=>void};
// The dove leads the guest: [scene, screens past its top, x, y, scale].
// It leaves the picture for the two scenes that belong to the film alone.
const ROUTE:[string,number,number,number,number][]=[
 ['hero',0,-.35,.5,.9],['hero',.3,1.35,.12,1.15],['letter',-.75,1.35,.34,.8],['letter',-.25,.84,.2,.8],['letter',.35,1.35,.05,.7],
 ['date',-.5,1.3,.5,1],['date',-.1,.2,.17,.85],['date',.3,-.35,.08,.8],
 ['count',-.4,-.3,.6,1],['count',.02,.5,.87,.95],['count',.36,1.35,.7,1],
 ['program',-.2,1.3,.2,.9],['program',.22,.84,.93,.75],['venue',-.5,1.25,.5,.9],['venue',0,.5,.2,.8],
 ['dress',-.45,1.3,.35,1],['dress',.12,.86,.5,.75],['dress',.5,-.4,.6,1],
 ['finale',-.62,-.4,.5,1.2],['finale',-.08,.8,.13,.85],['finale',.13,.74,.15,.8],
];
export function mountStage(shell:HTMLElement,fx:Fx,dust:Stardust|null):()=>void{
 const $=(k:string)=>shell.querySelector<HTMLElement>(`[data-m="${k}"]`),$$=(k:string)=>[...shell.querySelectorAll<HTMLElement>(`[data-m="${k}"]`)];
 const scene=(k:string)=>shell.querySelector<HTMLElement>(`[data-scene="${k}"]`);
 const view={w:390,h:800,y:scrollY,speed:0};let t=0,dirty=true;
 const tracks:Track[]=[],by:Record<string,Track>={},measures:(()=>void)[]=[],ticks:((dt:number)=>void)[]=[],undo:(()=>void)[]=[];
 const track=(k:string,run:Track['run'])=>{const el=scene(k);if(el)tracks.push(by[k]={el,top:0,size:1,near:false,run})};
 /** Runs once when the guest passes a point downwards; re-arms when they go back up. */
 const once=(fn:()=>void)=>{let done=false;return (on:boolean)=>{if(on&&!done){done=true;if(!dirty)fn()}else if(!on)done=false}};
 const middle=(el:HTMLElement|null)=>{const b=(el||shell).getBoundingClientRect(),s=shell.getBoundingClientRect();return [b.left-s.left+b.width/2,b.top+b.height/2] as const};
 /** Scale that keeps tall content of a pinned scene inside short screens. */
 const fits=new Map<HTMLElement,number>();
 $$('fit').forEach(el=>measures.push(()=>{const k=Math.min(1,(view.h-Number(el.dataset.room||96))/Math.max(1,el.offsetHeight));fits.set(el,k);el.style.scale=String(k)}));

 {// Opening titles: golden dust writes the names over the film, they turn to gold, a flare runs over them, the roses open.
  const letters=[...shell.querySelectorAll<HTMLElement>('.hero h1 b')];let s=-1,clock=0,shown=false,gone=false,place='',cast=1.3;
  // "Watch as a film" begins in the dark: the names turn to gold at the moment when the picture opens.
  const dark=reel.shut>.9;
  // The line may move when a font arrives late: the grains then get new places while they are still in the air.
  const spot=()=>{const b=letters[0].getBoundingClientRect(),e=letters[letters.length-1].getBoundingClientRect();return [b.left,b.top,e.right,e.bottom].map(Math.round).join()};
  const write=()=>{place=spot();return dust?dust.write(letters):dark};
  if((dust||dark)&&letters.length&&scrollY<innerHeight*.2){
   shell.dataset.title='dust';undo.push(()=>{delete shell.dataset.title;dust?.blow(1)});
   void (document.fonts?.ready||Promise.resolve()).then(()=>{if(shell.dataset.title==='dust'){if(write())s=0;else delete shell.dataset.title}});
   ticks.push(()=>{
    // Real seconds: titles last as long on a slow phone. Whoever scrolls at once does not wait for them.
    const past=Math.min(.3,t-clock);clock=t;if(s<0||gone)return;const u=by.hero?(view.y-by.hero.top)/view.h:0;
    s+=past*(u>.6?40:u>.03?4:1);if(!shown&&u<.03&&spot()!==place)write();dust?.gather(clamp((s-.15)/1.75));
    if(!shown&&(dark?reel.shut<1:s>cast)){shown=true;cast=s;shell.dataset.title='gold'}
    if(shown&&s>cast+.45)dust?.blow(clamp((s-cast-.45)/1.7));if(shown&&s>cast+2.3)gone=true;
   });
  }
  delete shell.dataset.reel;
 }
 {// Cinema: black bars and a bright, unshaded picture whenever the film has the screen to itself.
  const bars=$$('bar'),shade=$('shade');let born=-1,was='',film=reel.on?1:0,size=[0,0];
  // Each bar has 44% of the screen in reserve behind the edge: they can meet in the middle.
  measures.push(()=>{size=bars.map(b=>b.offsetHeight-view.h*.44)});
  ticks.push(dt=>{film=clamp(film+(reel.on?dt:-dt)/40);
   if(born<0)born=t;const past=(k:string,a:number,b:number)=>by[k]?span((view.y-by[k].top)/view.h,a,b):0;
   const alone=Math.max(past('hero',.3,.55)*(1-past('letter',-.85,-.5)),past('dress',.45,.75)*(1-past('rsvp',-.75,-.4))),end=past('finale',-.5,-.15);
   const k=Math.max(span(t-born,.1,1)*(1-past('letter',-.85,-.5)),alone,end,span(film,0,1)),light=Math.max(alone,end*.55),shut=reel.shut,key=[k,light,shut].map(v=>v.toFixed(3)).join()+view.h;if(key===was)return;was=key;
   bars.forEach((b,i)=>{b.style.transform=`translate3d(0,${(((k-1)*(size[i]+2)+shut*view.h*.42)*(i?-1:1)).toFixed(1)}px,0)`;b.style.visibility=k<.003&&!shut?'hidden':'visible'});
   if(shade)shade.style.opacity=(1-light*.86).toFixed(3);
  });
 }
 {// Names open into petals and the camera flies between the roses.
  const letters=$$('letter-of-name'),low=$('corner-a'),high=$('corner-b'),copy=$$('hero-copy'),blow=once(()=>fx.storm(1));
  track('hero',u=>{
   letters.forEach((l,i)=>{const k=quick(u,.1+((i*7)%11)*.012,.55+((i*5)%7)*.015),side=((i*37)%19)/9-1;put(l,{x:side*view.w*.5*k,y:-view.h*(.12+((i*13)%7)*.05)*k,r:side*120*k,ry:k*160,s:1+k*.5,o:1-k})});
   copy.forEach((c,i)=>put(c,{y:-u*view.h*(.1+i*.04),o:1-span(u,.05+i*.03,.3+i*.03)}));
   const sway=Math.sin(t*.7)*1.1,f=quick(u,0,.75);
   put(low,{x:-view.w*.75*f,y:view.h*.22*f,r:sway-14*f,s:1+f*1.5,o:1-span(u,.5,.75)});
   put(high,{x:view.w*.75*f,y:-view.h*.24*f,r:180+sway+14*f,s:1+f*1.3,o:1-span(u,.5,.75)});
   blow(u>.2);
  });
 }
 {// The emerald envelope arrives, its cameo seal gives way and the letter rises out of it.
  const glow=$('env-glow'),lines=[...shell.querySelectorAll<HTMLElement>('[data-ink]')];let opened=0,pen=0,places:number[]=[];
  const env=$('env'),seal=$('env-seal'),card=$('letter-card');let height=0;
  measures.push(()=>{height=card?.offsetHeight||0;places=lines.map(l=>l.offsetTop+Math.min(30,l.offsetHeight*.5))});if(card)card.dataset.live='';undo.push(()=>{delete card?.dataset.live});
  const crack=once(()=>{const [x,y]=middle(seal);fx.flare(x,y,1.1);fx.sparks(x,y,90,8);fx.burst(x,y-view.h*.04,34,9);fx.storm(.22);opened=t});
  // Gold follows the pen while the names are being signed.
  ticks.push(()=>{if(!pen)return;const k=(t-pen)/1.15,sign=lines[lines.length-1];if(k>=1||!sign){pen=0;return}const b=sign.getBoundingClientRect(),l=shell.getBoundingClientRect().left;fx.trail(b.left-l+b.width*(.12+.76*k),b.top+b.height*.55)});
  track('letter',(u,end)=>{
   const c=come(u,-.75,-.05),fall=quick(u,.16,.62),slip=Math.max(0,u-(end-1))*view.h,float=Math.sin(t*1.1)*4*(1-fall);
   const y=view.h*(.55*c+1.05*fall)+float;
   put(env,{x:-view.w*.3*c,y,rx:c*50+fall*36,r:c*-16+fall*9,s:1-c*.3,o:1-span(fall,.8,1)});
   const pop=clamp((u+.06)/.24);put(seal,{y:-view.h*.16*Math.sin(pop*Math.PI)+view.h*.5*pop*pop*pop,z:pop*120,ry:pop*300,r:pop*40,s:1+pop*.35,o:1-span(pop,.72,1)});
   crack(u>-.04);
   if(glow){const g=clamp((t-opened)/.5)*(1-.5*span(t-opened,.7,2.2));glow.style.opacity=(u>-.04?g*(1-span(fall,0,.5)):0).toFixed(3);glow.style.translate=`0 ${y.toFixed(1)}px`}
   if(card){
    // Paper stays inside the envelope until it has risen above its middle.
    const top=(.6-u)*view.h,mouth=view.h*.66+y-slip,hidden=height-(mouth-top);
    card.style.clipPath=fall>=1||hidden<=0?'':`inset(-60px -60px ${Math.min(height,hidden).toFixed(1)}px -60px)`;
    for(const [i,l] of lines.entries())if(!l.dataset.on&&(fall>=1||top+places[i]<Math.min(mouth,view.h*.92))){l.dataset.on='1';if(l===lines[lines.length-1])pen=t+.15}
    const k=span(u,0,.5);put(card,{rx:(1-k)*-16,s:.86+k*.14});
   }
  });
 }
 {// Roses drop from above, the calendar swings in like a door and a gold ring closes around the day.
  const garland=$('garland'),card=$('date-card'),ring=$('day-ring'),big=$('date-big');
  // The date plays by itself as soon as it is in sight: drums roll, days light up one by one, gold closes around the day.
  let began=0,beat=0;if(card)card.dataset.live='';undo.push(()=>{delete card?.dataset.live;delete card?.dataset.on});
  ticks.push(()=>{if(!began||beat>2)return;const s=t-began;
   if(beat<1&&s>1.75){beat=1;const [x,y]=middle(big);fx.sparks(x,y,60,7)}
   if(beat<2&&s>2.5){beat=2;const [x,y]=middle(ring);fx.flare(x,y,.9,-.2);fx.sparks(x,y,90,8);fx.burst(x,y,30,8)}
   if(s>3)beat=3});
  track('date',(u,end)=>{
   const c=come(u,-.62,.02),out=quick(u,end-1.12,end-.42),g=come(u,-.3,.3);
   put(garland,{y:Math.min(0,u)*view.h-view.h*.42*g-view.h*.4*out,o:span(u,-.4,-.3),r:Math.sin(t*.8)*.7,s:1.04+g*.1});
   put(card,{x:-view.w*1.05*c+view.w*1.1*out,ry:-78*c+72*out,z:-160*c,y:Math.sin(t*.9)*3});
   if(!began&&u>-.4){began=t;if(card)card.dataset.on='1'}
  });
 }
 {// The countdown wreath hangs on gold chains, swings with the scroll, then the guest flies through it.
  const swing=$('swing'),wreath=$('wreath'),inside=$('wreath-in');let a=0,v=0;
  const hang=once(()=>{const [x,y]=middle(inside);fx.flare(x-view.w*.2,y-view.h*.17,1,.5)});
  ticks.push(dt=>{const tr=by.count;if(!tr?.near)return;v+=(-a*.012-v*.045+clamp(view.speed,-60,60)*.0045)*dt;a+=v*dt;dirty=dirty||Math.abs(v)>.002});
  track('count',(u,end)=>{
   const c=come(u,-.6,.1),f=quick(u,end-1.02,end-.25);
   put(swing,{y:-view.h*1.05*c,r:a+Math.sin(t*.9)*1.1,o:span(u,-.64,-.56)});
   put(wreath,{s:1+f*4.2,r:f*-55+Math.sin(t*.35)*2,o:1-span(f,.55,.95)});
   put(inside,{s:1+f*1.4,o:1-span(u,end-1,end-.7)});hang(u>-.12);
   swing?.style.setProperty('--chain',String(1-span(u,end-1.02,end-.86)));
  });
 }
 {// The gold watch runs through the wedding day by itself: at every hour the thread reaches the next event and lights it.
  const day=$('day'),watch=$('watch'),hour=$('hand-h'),minute=$('hand-m'),thread=$('thread'),bead=$('bead'),items=$$('step');
  const hours=items.map(e=>{const [h,m]=(e.dataset.time||'0:0').split(':').map(Number);return h+m/60}),at=(i:number)=>.7+i*pace;let pace=.36,began=0,lit=0,spots:number[]=[],ended=false;
  if(day)day.dataset.live='';undo.push(()=>{delete day?.dataset.live;items.forEach(e=>delete e.dataset.on)});
  measures.push(()=>{spots=items.map(e=>e.offsetTop+e.offsetHeight/2)});
  track('program',(u,end)=>{
   const c=come(u,-.6,0),up=quick(u,end-1.05,end-.4);
   put(day,{y:view.h*.6*c-view.h*.5*up,rx:c*38-up*30,s:1-c*.2,o:1-span(up,.6,1)});
   if(watch)watch.style.rotate=(Math.sin(t*1.5)*2.4+c*30+clamp(view.speed,-40,40)*.15).toFixed(2)+'deg';
   // In the film every hour strikes on a beat of the music.
   if(!began&&u>-.42){began=t;if(reel.on&&reel.pulse)pace=reel.pulse}if(ended||!hours.length)return;
   const s=began?t-began:0,n=hours.length;let h=mix(12,hours[0],span(s,.05,at(0))),y=spots[0]*span(s,.4,at(0));
   for(let i=1;i<n;i++){const k=span(s,at(i)-.31,at(i));h+=(hours[i]-hours[i-1])*k;y+=(spots[i]-spots[i-1])*k}
   if(hour)hour.style.transform=`rotate(${(h*30).toFixed(1)}deg)`;if(minute)minute.style.transform=`rotate(${(h*360).toFixed(1)}deg)`;
   if(thread)thread.style.transform=`scaleY(${(y/Math.max(1,spots[n-1])).toFixed(4)})`;
   if(bead){bead.style.transform=`translate(-50%,${y.toFixed(1)}px)`;bead.style.opacity=s>.4?'1':'0'}
   while(lit<n&&s>=at(lit)){const e=items[lit++];e.dataset.on='1';if(u<end-.6){const [x,yy]=middle(e);fx.sparks(x,yy,lit===n?70:30,lit===n?7:4.500)}}
   if(s>at(n-1)+.3)ended=true;
  });
 }
 const road=shell.querySelector<SVGPathElement>('[data-m="road"]'),svg=road?.ownerSVGElement,length=road?.getTotalLength()||0;let way=0,onMap=0;
 {// The map tilts up from the table, gold runs along the road behind the dove, the hall lights up.
  const map=$('map'),lights=$('lights'),info=$('venue-card'),small={s:.87,y:0};
  // When the address rises, the whole map (with the hall) must fit above it on any screen.
  measures.push(()=>{if(!map||!info)return;const room=view.h-info.offsetHeight-18-10-64;small.s=Math.min(.87,room/map.offsetHeight);small.y=64+room/2-view.h/2});
  const hall=$('hall');let grown=0,room=1,shown=false,flown=0,there=false;
  measures.push(()=>{if(hall)room=Math.min(1,(small.s*(map?.offsetHeight||1)+34)/hall.offsetHeight)});
  if(hall)hall.dataset.live='';undo.push(()=>{delete hall?.dataset.live;delete hall?.dataset.on});
  const arrive=once(()=>{const [x,y]=middle(lights);fx.flare(x,y,1.15,.2);fx.sparks(x,y,110,9);fx.burst(x,y,22,8)});
  // The hall grows out of the map by itself as soon as the dove has reached it, then its gates open and the sign lights up.
  ticks.push(dt=>{const on=way>.985&&!!by.venue?.near;if(!by.venue?.near){flown=0;return}
   // The dove does not wait for the finger: the road is flown in two seconds; whoever scrolls on makes it faster.
   if(there)flown=clamp(flown+dt/126);else flown=0;grown=clamp(grown+(on?dt/50:-dt/26));if(grown>.6&&!shown&&hall){shown=true;hall.dataset.on='1'}else if(grown<.05&&shown&&hall){shown=false;delete hall.dataset.on}});
  track('venue',(u,end)=>{
   const c=come(u,-.65,.05),last=end-1,near=span(u,last-.4,last-.08);there=u>-.3;way=there?Math.max(span(flown,0,1),span(u,last-.48,last-.2)):0;
   put(map,{y:view.h*.35*c+small.y*near,rx:62*c+Math.sin(t*.6)*1.2,r:-9*c,s:(1-c*.35)*mix(1,small.s,near)});
   {const k=land(grown),m=map?.offsetHeight||1;put(hall,{y:mix(m*.38,mix(view.h*.04,small.y,near),clamp(k)),s:Math.max(.02,k)*mix(1,room,near)*.98,rx:(1-clamp(k))*55,o:span(grown,0,.18)})}
   if(road){road.style.strokeDashoffset=String(length*(1-way));road.style.opacity=way>.004?'1':'0'}
   if(lights)lights.style.opacity=(span(way,.93,1)*(.8+.2*Math.sin(t*2.4))).toFixed(3);
   put(info,{y:view.h*.6*come(u,last-.38,last+.02),rx:-30*come(u,last-.38,last+.02),o:span(u,last-.38,last-.22)});
   onMap=span(u,-.35,-.15)*(1-span(u,last-.35,last+.05));arrive(way>.985);
  });
 }
 {// Silk in the wedding colours falls from above.
  const silks=$$('silk'),card=$('dress-card'),drops=$$('drop');let began=0,fell=0;
  if(card)card.dataset.live='';undo.push(()=>{delete card?.dataset.live;delete card?.dataset.on});
  // Every colour falls off its silk as a drop and splashes into the card.
  ticks.push(()=>{while(began&&fell<drops.length&&t-began>.62+fell*.17){const [x,y]=middle(drops[fell++]);fx.sparks(x,y,26,4.5);if(fell===drops.length)fx.burst(x-view.w*.3,y,20,7)}});
  track('dress',(u,end)=>{
   const out=quick(u,.14,.74);if(!began&&u>-.26&&card){began=t;card.dataset.on='1'}
   silks.forEach((s,i)=>{const k=land((u+.64-i*.06)/.5);s.style.transform=`translate3d(0,${(Math.min(0,u)*view.h-view.h*.9*out*(1+i%2*.2)).toFixed(1)}px,0) skewX(${(Math.sin(t*.9+i*.8)*1.1+clamp(view.speed,-30,30)*.09).toFixed(2)}deg) scaleY(${Math.max(0,k).toFixed(4)})`});
   put(card,{y:view.h*.5*come(u,-.45,.04)-view.h*.25*out,rx:-34*come(u,-.45,.04),o:span(u,-.48,-.15)*(1-span(u,.4,.66))});
  });
 }
 // Every firework throws light on the couple.
 let dark=0,bang=0;
 {// Night falls and the reply card stands up out of the dark.
  const card=$('rsvp-card'),night=$('night');let seen='';
  if(card)card.dataset.live='';
  const answer=(e:Event)=>{const i=e.target as HTMLInputElement;if(i.type!=='radio')return;const [x,y]=middle(i.parentElement);const yes=i===card?.querySelector('input[type=radio]');fx.sparks(x,y,yes?80:20,yes?8:3);if(yes){fx.burst(x,y,36,9);fx.storm(.25)}};
  card?.addEventListener('change',answer);undo.push(()=>{card?.removeEventListener('change',answer);delete card?.dataset.live;delete card?.dataset.on});
  const rise=once(()=>{const w=view.w;fx.flare(w*.2,view.h*.62,1,.6);fx.sparks(w*.08,view.h*.45,50,7);fx.sparks(w*.92,view.h*.45,50,7)});
  track('rsvp',(u,end)=>{fx.ambient(u<-.6||u>end-.5,true);if(u>-.5&&card&&!card.dataset.on)card.dataset.on='1';rise(u>-.5);const k=clamp((u+.95)/.7),q=1-land(k);if(k>=1){if(card){card.style.transform='';card.style.opacity='';card.style.visibility=''}}else put(card,{y:q*view.h*.22,rx:(1-k)*-42,s:1-(1-k)*.14});dark=span(u,-1,-.1)*.62});
  ticks.push(dt=>{bang*=.95**dt;const o=(dark*(1-.62*Math.min(1,bang))).toFixed(3);if(night&&o!==seen)night.style.opacity=seen=o});
 }
 {// Gold dust gathers into two interlocked rings above the names.
  // The names, scattered at the very beginning, come back together; rockets rise and lanterns fly off.
  const card=$('bye'),names=$$('bye-letter'),flash=$('flash');let shots=0,wait=0,joined=0;const rockets:{x:number;y:number;to:number;v:number}[]=[];
  const party=once(()=>{shots=9;wait=4;joined=t;bang=1;fx.lanterns(true);fx.flare(view.w/2,view.h*.31,1.3,.15);fx.sparks(view.w/2,view.h*.31,130,10)});
  ticks.push(dt=>{
   if(shots&&(wait-=dt)<=0){wait=20+Math.random()*18;shots--;rockets.push({x:view.w*(.12+Math.random()*.76),y:view.h,to:view.h*(.08+Math.random()*.3),v:view.h*.021})}
   for(let i=rockets.length;i--;){const r=rockets[i];r.y-=r.v*dt;r.v*=.988**dt;fx.trail(r.x,r.y);if(r.y<=r.to||r.v<1.5){rockets.splice(i,1);bang=1.15;dust?.burst(r.x,r.y,.85+Math.random()*.5);fx.sparks(r.x,r.y,dust?26:90,8.5);fx.sparks(r.x,r.y,dust?12:30,4);fx.burst(r.x,r.y,7,5)}}
  });
  track('finale',u=>{
   const form=clamp((u+.62)/.62),r=Math.min(view.w*.2,view.h*.13),drop=Math.max(0,-u)*view.h*.35,ring:[number,number,number,number,number]=[form,view.w/2,view.h*.31+drop,r*(1+span(form,.8,1)*.06),span(u,-.75,-.3)];
   if(dust){ring[3]*=1.02;dust.rings(...ring)}else fx.rings(...ring);
   put(card,{y:view.h*.2*(1-span(u,-.4,.1)),o:span(u,-.45,-.1)});party(u>.1);if(u<-.6)fx.lanterns(false);
   names.forEach((l,i)=>{const k=1-span(u,-.4+((i*7)%11)*.012,-.02+((i*5)%7)*.02),side=((i*37)%19)/9-1;put(l,{x:side*view.w*.6*k,y:-view.h*(.2+((i*13)%7)*.06)*k,r:side*150*k,ry:k*180,s:1+k*.8,o:1-k})});
   if(flash){const s=joined?t-joined:9;flash.style.opacity=(s<1.6?Math.sin(Math.min(1,s/.25)*Math.PI/2)*(1-span(s,.25,1.6))*.85:0).toFixed(3)}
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
 let raf=0,last=0,heavy=0,calm=Number(shell.dataset.calm||0);const born=performance.now();
 function frame(now:number){
  raf=requestAnimationFrame(frame);const dt=Math.min(50,now-last)/16.67;last=now;t=now*.001;
  // A phone that keeps missing frames loses costly shadows and shimmer first, then the rest of the luxury.
  if(now-born>1800){heavy=dt>1.75?heavy+1:Math.max(0,heavy-.5);if(heavy>50&&calm<2){heavy=0;calm++;shell.dataset.calm=String(calm)}}
  const gap=scrollY-view.y,before=view.y;view.y=Math.abs(gap)<.3||Math.abs(gap)>view.h*2.5?scrollY:view.y+gap*(1-Math.exp(-.24*dt));view.speed=view.y-before;
  if(Math.abs(view.speed)>1)fx.wind(view.speed*.16);
  for(const tr of tracks){const u=(view.y-tr.top)/view.h,end=tr.size/view.h,near=u>-1.12&&u<end+.12;if(near||tr.near||dirty)tr.run(u,end);if(near!==tr.near||dirty)tr.el.toggleAttribute('data-far',!near);tr.near=near}
  dirty=false;for(const f of ticks)f(dt);
 }
 const wake=()=>{cancelAnimationFrame(raf);if(!document.hidden){last=performance.now();raf=requestAnimationFrame(frame)}};
 // The keyboard only changes the window height: scenes use svh and must not jump under the guest's fingers.
 const ro=new ResizeObserver(measure);ro.observe(shell);$$('letter-card').concat($$('day'),$$('fit')).forEach(e=>ro.observe(e));
 measure();wake();window.addEventListener('resize',measure);document.addEventListener('visibilitychange',wake);
 return()=>{cancelAnimationFrame(raf);undo.forEach(f=>f());tracks.forEach(k=>k.el.removeAttribute('data-far'));fx.lanterns(false);ro.disconnect();probe.remove();fx.rings(0,0,0,0,0);dust?.rings(0,0,0,0,0);window.removeEventListener('resize',measure);document.removeEventListener('visibilitychange',wake)};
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
