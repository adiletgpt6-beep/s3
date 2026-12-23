import {clamp} from './stage';
import {reel} from './cinema';
/**
 * Projectionist of the scroll film. Behind the cards the film simply runs, as in a cinema. In the two
 * full-frame scenes (the flight through the emerald, the exchange of rings) the finger leads it, and when
 * the finger rests it goes on by itself. Jumps are hidden by a dissolve from a still of the last frame.
 * If the browser refuses to play (battery saver), the scroll leads the film everywhere, as before.
 */
export type Still='rose'|'gem'|'hands'|'rings'|'walk';
// Montage of public/media/film-*.mp4, seconds. The cuts between shots are covered with film light.
const STONE=7.083,HANDS=12.58,RINGS=30.04,WALK=42.42;
/** [scene, screens past its top, second of the film, does the finger lead from here on] */
const PATH:[string,number,number,boolean][]=[
 ['hero',0,0,true],['hero',.4,STONE,true],['letter',-.68,HANDS,false],['date',-.35,17.9,false],['count',-.2,21.9,false],['program',-.3,25.9,false],
 ['dress',.42,RINGS-.12,true],['rsvp',-.3,WALK,false],['finale',.15,51.9,false],
];
/** While nobody leads: a part of the film, where it ends and where it goes on from. */
const PARTS=[{to:6.95,back:.02},{to:29.25,back:HANDS+.1},{to:41.6,back:RINGS+.5},{to:51.8,back:WALK+.6}];
const TAPS=['pointerup','touchend','click'] as const;
const part=(t:number)=>t<STONE-.03?0:t<RINGS-.6?1:t<WALK-.6?2:3;

export function runFilm(shell:HTMLElement,v:HTMLVideoElement|null,hold:HTMLCanvasElement|null,lite:boolean,still:(s:Still)=>void,fail:()=>void):()=>void{
 let keys:{y:number;t:number;led:boolean}[]=[],h=1,anchor:{y:number;t:number}|null=null,moved=-1e4,raf=0,timer=0,asked=0,slow=0,from=0,off=false,refused=false,seen=false,dissolving=0;
 const scenes=()=>{h=shell.querySelector<HTMLElement>('[data-scene="hero"]>.pin')?.offsetHeight||innerHeight;const top=new Map<string,number>();shell.querySelectorAll<HTMLElement>('[data-scene]').forEach(e=>top.set(e.dataset.scene!,e.getBoundingClientRect().top+scrollY));keys=PATH.filter(k=>top.has(k[0])).map(([s,u,t,led])=>({y:top.get(s)!+u*h,t,led}))};
 const spot=(y:number)=>{let i=0;while(i<keys.length-1&&y>=keys[i+1].y)i++;return i};
 const on=(i:number,y:number)=>{const a=keys[i],b=keys[i+1];return b?a.t+(b.t-a.t)*clamp((y-a.y)/Math.max(1,b.y-a.y)):a.t};
 /** The finger continues from the frame where the film was resting and joins the common path at the next mark. */
 function place(y:number){
  const i=spot(y),a=keys[i],b=keys[i+1];
  if(anchor&&b&&anchor.y>=a.y&&anchor.y<=b.y&&anchor.t>a.t-.4&&anchor.t<b.t+.4){
   if(y>=anchor.y)return Math.max(anchor.t,anchor.t+(b.t-anchor.t)*clamp((y-anchor.y)/Math.max(1,b.y-anchor.y)));
   return Math.min(anchor.t,a.t+(anchor.t-a.t)*clamp((y-a.y)/Math.max(1,anchor.y-a.y)));
  }
  return on(i,y);
 }
 const picture=()=>{const t=place(scrollY);still(t<STONE?'rose':t<HANDS?'gem':t<RINGS-1?'hands':t<WALK-1?'rings':'walk')};
 /** Where the film enters the part that belongs to this place on the page. */
 const entry=(i:number,y:number)=>{const home=part(keys[i].t+.7);return keys[i].led?place(y):home===1?Math.min(PARTS[1].to-3,keys[i].t+.4):PARTS[home].back};
 function dissolve(to:number,first=false){
  if(!v||dissolving)return;const id=dissolving=performance.now();
  // A film that arrives late appears over the still picture at once in the right place.
  if(first)v.style.opacity='0';else try{const c=hold?.getContext('2d');if(hold&&c&&v.videoWidth){hold.width=v.videoWidth;hold.height=v.videoHeight;c.drawImage(v,0,0);hold.style.transition='none';hold.style.opacity='1'}}catch{}
  const show=()=>{if(dissolving!==id)return;dissolving=0;v.removeEventListener('seeked',show);clearTimeout(late);v.style.opacity='';if(hold&&!first){void hold.offsetWidth;hold.style.transition='opacity .9s ease';hold.style.opacity='0'}next()};
  const late=setTimeout(show,1500);v.addEventListener('seeked',show);v.currentTime=to;
 }
 const play=()=>{if(v&&v.paused&&!refused&&!document.hidden)v.play()?.catch((e:Error)=>{if(e.name==='NotAllowedError'){refused=true;next()}})};
 function next(){if(!raf&&!off)raf=requestAnimationFrame(step)}
 const again=(ms:number)=>{clearTimeout(timer);timer=window.setTimeout(next,ms)};
 function step(now:number){
  raf=0;if(off||!keys.length)return;
  if(!v||!seen){
   if(!v||v.readyState<2||!Number.isFinite(v.duration)){picture();return}
   seen=true;const to=entry(spot(scrollY),scrollY);if(Math.abs(v.currentTime-to)>.6){picture();dissolve(to,true);return}
  }
  if(dissolving)return;
  // Behind closed bars the first frame waits for the picture to open.
  if(reel.shut>.97){if(!v.paused)v.pause();again(40);return}
  const y=scrollY,i=spot(y),b=keys[i+1],resting=reel.on&&!refused||now-moved>170,running=!v.paused;
  // The guest watched this scene to its end and scrolls on: the film is already further, let it run.
  const ahead=running&&!!b&&y>=from&&v.currentTime>b.t-.2&&part(v.currentTime)===part(b.t+.1);
  if((refused||keys[i].led&&!ahead)&&!resting){
   if(running){v.pause();anchor={y,t:v.currentTime}}
   const t=Math.min(v.duration-.05,place(y)),gap=Math.abs(v.currentTime-t);again(180);
   if(running&&gap>1.7){dissolve(t);return}
   if(!v.seeking&&gap>(lite?.09:.04)&&now-asked>(lite?80:30)){asked=now;slow=0;v.currentTime=t}
   else if(v.seeking&&now-asked>2500){asked=now;if(++slow>=3){off=true;fail();picture()}}
   return;
  }
  if(refused)return;
  // The film runs by itself and stays in the part of the story that belongs to this place on the page.
  if(resting)from=y;
  const t=v.currentTime,here=part(t),home=keys[i].led?part(Math.max(place(y),ahead?t:0)):part(keys[i].t+.7);
  // "Watch as a film": a shot that is about to end runs on into the next one by itself, through the cut of the montage.
  const cut=reel.on&&home===here+1&&PARTS[here].to-t<1.3;
  if(here!==home&&!cut&&!(keys[i].led&&here===home+1&&t<PARTS[home].to+(reel.on?3:.4))){dissolve(entry(i,y));return}
  if(t>PARTS[here].to&&!cut&&!(here===0&&(reel.on?y>1:keys[i].led&&place(y)>STONE-.1))){dissolve(PARTS[here].back);return}
  play();again(Math.max(50,Math.min(350,(PARTS[here].to-t)*1000)));
 }
 const scroll=()=>{moved=performance.now();next()};
 const measure=()=>{scenes();next()};
 const wake=()=>{if(document.hidden)v?.pause();else next()};
 // Battery saver on iPhone lets the film run only after a touch.
 const touch=()=>{if(refused&&v)v.play()?.then(()=>{refused=false;next()}).catch(()=>{})};
 const ro=new ResizeObserver(measure);ro.observe(shell);measure();
 window.addEventListener('scroll',scroll,{passive:true});TAPS.forEach(k=>window.addEventListener(k,touch));document.addEventListener('visibilitychange',wake);
 v?.addEventListener('seeked',next);v?.addEventListener('loadeddata',next);
 return()=>{off=true;cancelAnimationFrame(raf);clearTimeout(timer);ro.disconnect();window.removeEventListener('scroll',scroll);TAPS.forEach(k=>window.removeEventListener(k,touch));document.removeEventListener('visibilitychange',wake);v?.removeEventListener('seeked',next);v?.removeEventListener('loadeddata',next)};
}
/** Living film grain: one small drawing that jumps about (stage.css), so it costs the phone next to nothing. */
export function grain(c:HTMLCanvasElement){
 const W=c.width=Math.min(560,c.clientWidth||454),H=c.height=Math.min(1100,c.clientHeight||908),g=c.getContext('2d');if(!g)return;
 const d=g.createImageData(W,H),p=new Uint32Array(d.data.buffer);
 for(let i=0;i<p.length;i++){const n=(Math.random()+Math.random()+Math.random())/1.5-1;p[i]=n>0?n*190<<24|0xf0faff:-n*255<<24}
 g.putImageData(d,0,0);
}
