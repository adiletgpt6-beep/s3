/**
 * "Watch as a film": the invitation turns its own pages, from the titles to the fireworks. The director only
 * moves the scroll, so every scene plays exactly as it does under a finger. Cuts wait for a strong beat of the
 * music. Any touch stops the film, and it goes on from the place where the guest has left the page.
 */
export type Beat={first:number;bar:number};
/**
 * Shared with the scenes (stage.ts) and the projectionist (film.ts).
 * `on`: the film leads the page; `shut`: the black bars close like eyelids; `pulse`: a quarter of a bar, seconds.
 */
export const reel={on:false,shut:0,pulse:0};

/** Seconds until the first strong beat at least `least` seconds away; `at` is the place in the song, `length` its loop. */
export function untilBeat(beat:Beat|null,at:number,length:number,least:number,step=1){
 if(!beat)return least;const gap=beat.bar*step;
 for(let pass=0;pass<3;pass++){
  const start=pass*length+beat.first-at,wait=start+Math.max(0,Math.ceil((least-start)/gap-1e-6))*gap;
  if(wait<(pass+1)*length-at)return wait;
 }
 return least;
}

type Shot={
 /** Where the camera stops: scene and screens past its top; 'read' puts the card in the middle of the screen. */
 to:[scene:string,past:number|'read'];
 /** Seconds of the way there and seconds to stay (at least: then the cut waits for its beat). */
 move:number;stay:number;
 curve?:'in'|'line';
 /** The beat falls `after` seconds after the camera has passed this place; otherwise it is the moment of arrival. */
 hit?:[scene:string,past:number,after:number];
 /** The camera creeps on while it stays, screens. `half`: half a bar is a good enough beat for this cut. */
 creep?:number;half?:boolean;
 /** [move, stay] when there is no moving film, only stills. */
 still?:[number,number];
};
/** The director's cut: change the pace here. The numbers of `hit` follow the moments of the scenes in stage.ts. */
const SHOTS:Shot[]=[
 {to:['hero',0],move:0,stay:5.15},
 // The names scatter exactly when the stone lights up on the bride's finger (film.ts, STONE).
 {to:['hero',.62],move:2.1,stay:0,curve:'in'},
 {to:['letter',-.82],move:4.3,stay:0,curve:'line',still:[2.2,0]},
 {to:['letter','read'],move:4.3,stay:5,hit:['letter',-.04,.05]},
 {to:['date',.06],move:2,stay:3.1,hit:['date',-.4,2.55],creep:.08,half:true},
 {to:['count',.08],move:1.9,stay:2.5,hit:['count',-.12,.05],creep:.06,half:true},
 {to:['program',.04],move:1.8,stay:4.2,hit:['program',-.42,.75],creep:.16,half:true},
 {to:['venue',.04],move:2,stay:3.5,hit:['venue',-.3,2.15],creep:.04},
 {to:['venue',.52],move:1.5,stay:2.5,creep:.02,half:true},
 {to:['dress',.04],move:2.1,stay:3,hit:['dress',-.26,.7],creep:.05,half:true},
 {to:['vow',-.12],move:2.2,stay:6.4,hit:['dress',.42,.15],creep:.22,still:[2.2,1.6]},
 {to:['rsvp','read'],move:2.3,stay:2.3,hit:['rsvp',-.5,.05]},
 {to:['finale',.15],move:4.2,stay:8.5,hit:['finale',.1,.07]},
];
const clamp=(v:number,a=0,b=1)=>Math.max(a,Math.min(b,v));
const curve=(q:Shot,k:number)=>q.curve==='in'?k*k:q.curve==='line'?k:k*k*(3-2*k);

export type Cinema={pause():void;resume():void;stop():void};
export type CinemaOptions={
 beat:Beat|null;audio():HTMLAudioElement|null;
 /** Puts every scene back to its first second; called behind the closed bars. */
 rewind():void;
 /** Is the couple's film moving, or are there only stills? */
 film():boolean;
 /** Seconds the guest needs for the letter. */
 reading:number;
 /** The golden line that shows how much is left. */
 line():HTMLElement|null;
 state(s:'play'|'pause'|'end'):void;
};

export function runCinema(shell:HTMLElement,o:CinemaOptions):Cinema{
 let raf=0,last=0,H=1,most=0,off=false,want=0,alien=0,song=-.45;
 // Where the film stands: shot, on the way or staying, its seconds, the place it left from, the second of the next cut.
 let i=0,moving=false,s=0,from=0,cut=-1,prologue=1;
 const tops=new Map<string,number>(),cards=new Map<string,[number,number]>();
 function measure(){
  H=shell.querySelector<HTMLElement>('[data-scene="hero"]>.pin')?.offsetHeight||innerHeight;most=document.documentElement.scrollHeight-innerHeight;
  shell.querySelectorAll<HTMLElement>('[data-scene]').forEach(e=>tops.set(e.dataset.scene!,e.getBoundingClientRect().top+scrollY));
  // A card taller than the picture between the bars is read from its first line to the last one. The letter is
  // read when the envelope has gone down far enough to uncover the signature.
  for(const k of ['letter','rsvp']){const c=shell.querySelector<HTMLElement>('#'+k),t=tops.get(k)||0,top=t+(c?.offsetTop||0),h=c?.offsetHeight||0,mid=k==='letter'?Math.max(t+H*.5,top+h/2-H/2):top+h/2-H/2;cards.set(k,h>H*.8?[top-H*.1,Math.max(top-H*.1,top+h-H*.9)]:[mid,mid])}
 }
 const spot=(k:string,u:number)=>Math.min(most,(tops.get(k)||0)+u*H);
 const place=({to:[k,u]}:Shot)=>u==='read'?cards.get(k)![0]:spot(k,u);
 const rest=(q:Shot)=>q.to[1]==='read'?cards.get(q.to[0])![1]:Math.min(most,place(q)+(q.creep||0)*H);
 const time=(q:Shot):[number,number]=>q.still&&!o.film()?q.still:[q.move,q.to[0]==='letter'&&q.to[1]==='read'?Math.max(q.stay,o.reading):q.stay];
 /** Seconds from the start of a move to the moment that belongs on the beat. */
 function lead(q:Shot){
  const move=time(q)[0];if(!q.hit)return move;
  const to=place(q),k=clamp((spot(q.hit[0],q.hit[1])-scrollY)/Math.max(1,to-scrollY));let a=0,b=1;
  for(let n=0;n<14;n++){const m=(a+b)/2;if(curve(q,m)<k)a=m;else b=m}
  return move*b+q.hit[2];
 }
 /** The music is the clock; without it the film counts the same bars in silence. */
 function wait(least:number,step=1){const d=o.audio()?.duration;return untilBeat(o.beat,Math.max(0,song),d&&Number.isFinite(d)&&d>1?d:1e6,least,step)}
 const go=(y:number)=>{want=y;window.scrollTo({top:y,behavior:'instant'})};
 function step(now:number){
  raf=requestAnimationFrame(step);const dt=Math.min(.5,(now-last)/1000),a=o.audio();last=now;s+=dt;
  if(a&&!a.paused&&a.readyState>2&&(prologue!==1||a.currentTime<1.2))song=a.currentTime;else{song+=dt;if(a&&a.duration>1&&song>a.duration)song-=a.duration}
  if(prologue){
   // Lights out; in the dark the page goes back to its first second and dust writes the names; the first strong beat opens the picture.
   if(prologue===1){reel.shut=1-(1-clamp(s/.62))**2;if(s>.72){prologue=2;s=0;cut=wait(1.5)-1.4}}
   else if(prologue===2){if(s>=cut){go(0);o.rewind();delete shell.dataset.reel;measure();prologue=3;s=0;cut=wait(1.2)}}
   else if(s>=cut){const k=clamp((s-cut)/1.05);reel.shut=1-k*(2-k);if(k>=1){prologue=0;s-=cut;cut=-1}}
   return;
  }
  // Somebody else moves the page (a scroll bar, the browser itself): the guest leads now.
  if(Math.abs(scrollY-want)>Math.max(24,H*.05)){if(++alien>2){pause();return}}else alien=0;
  const q=SHOTS[i],[move,stay]=time(q);
  if(moving){
   const k=clamp(s/move),to=place(q);go(from+(to-from)*curve(q,k));
   if(k>=1){moving=false;s=0;from=to;cut=-1}
  }else{
   const end=rest(q),next=SHOTS[i+1];if(end>from)go(from+(end-from)*clamp(s/Math.max(1,stay*1.3)));
   if(s>=stay){
    if(!next){finish();return}
    // Everything has been said: the cut waits for its beat.
    if(cut<0){const l=lead(next);cut=next.curve?s:s+wait(l,next.half?.5:1)-l}
    if(s>=cut){i++;moving=true;s=0;from=scrollY}
   }
  }
  const el=o.line();if(!el)return;
  let all=0,done=0;SHOTS.forEach((x,n)=>{const [m,r]=time(x);all+=m+r;done+=n<i?m+r:n>i?0:moving?Math.min(m,s):m+Math.min(r,s)});el.style.transform=`scaleX(${(done/all).toFixed(4)})`;
 }
 const start=()=>{cancelAnimationFrame(raf);last=performance.now();raf=requestAnimationFrame(step)};
 // The screen must not go dark in the middle of the film.
 type Lock={release():Promise<void>};let lock:Promise<Lock|null>|null=null;
 const sleepless=(on:boolean)=>{
  if(!on){void lock?.then(l=>l?.release()).catch(()=>{});lock=null;return}
  try{lock??=(navigator as Navigator&{wakeLock?:{request(type:'screen'):Promise<Lock>}}).wakeLock?.request('screen').catch(()=>null)??null}catch{}
 };
 const halt=()=>{reel.on=false;cancelAnimationFrame(raf);sleepless(false)};
 // During the prologue there is nothing on the screen yet to stop at.
 function pause(){if(off||!reel.on||prologue)return;halt();o.state('pause')}
 function resume(){
  if(off||reel.on)return;measure();alien=0;cut=-1;const y=scrollY;
  if(Math.abs(y-want)>H*.1){
   // The guest has moved the page: the film goes on from the scene that is on the screen now.
   i=0;while(i<SHOTS.length-1&&place(SHOTS[i+1])<=y+H*.12)i++;moving=false;from=y;s=Math.max(0,time(SHOTS[i])[1]-1.6);
  }else if(moving){const q=SHOTS[i],k=curve(q,clamp(s/time(q)[0]));from=k<.98?(y-place(q)*k)/(1-k):y}
  want=y;delete shell.dataset.reel;reel.on=true;sleepless(true);o.state('play');start();
 }
 function finish(){halt();off=true;clean();o.state('end')}
 // A touch belongs to the guest: the page stops under the finger, buttons on the cards work as always.
 const own=(e:Event)=>!!(e.target as Element|null)?.closest?.('[data-reel-key]');
 const touch=(e:Event)=>{if(!own(e))pause()};
 const key=(e:KeyboardEvent)=>{if(!reel.on||own(e)||['Tab','Shift','Control','Alt','Meta'].includes(e.key))return;if([' ','Enter','Escape'].includes(e.key))e.preventDefault();pause()};
 // Whoever reads on by hand does not need the big button any more; the small one in the header stays.
 const moved=()=>{if(!reel.on&&!off){if(Math.abs(scrollY-want)>H*.6)shell.dataset.reel='away';else delete shell.dataset.reel}};
 const seen=()=>{if(document.hidden){cancelAnimationFrame(raf);lock=null}else if(reel.on){sleepless(true);start()}};
 const size=()=>{const k=SHOTS[i].to[0],was=tops.get(k)||0;measure();from+=(tops.get(k)||0)-was;if(reel.on)want=scrollY};
 const ways=['touchstart','pointerdown','wheel'] as const;
 ways.forEach(t=>window.addEventListener(t,touch,{passive:true}));window.addEventListener('keydown',key);window.addEventListener('scroll',moved,{passive:true});window.addEventListener('resize',size);document.addEventListener('visibilitychange',seen);
 function clean(){ways.forEach(t=>window.removeEventListener(t,touch));window.removeEventListener('keydown',key);window.removeEventListener('scroll',moved);window.removeEventListener('resize',size);document.removeEventListener('visibilitychange',seen);delete shell.dataset.reel}
 measure();shell.dataset.reel='dark';reel.on=true;reel.shut=0;reel.pulse=o.beat?o.beat.bar/4:0;sleepless(true);o.state('play');start();
 return{pause,resume,stop(){if(off)return;halt();off=true;reel.shut=0;clean()}};
}
