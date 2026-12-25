'use client';
import {memo,useEffect,useLayoutEffect,useMemo,useRef,useState,type CSSProperties,type ComponentType,type FormEvent,type ReactNode} from 'react';
import {dict,langs,labels,wedding,type Lang} from './config';
import {weddingDates} from './dates';
import {DemoActions} from './demo-actions';
import {calendarLink} from './event';
import {bench,chooseFilm,measureMbps,netLevel,phoneLevel,readEnv,seconds,tierOf,wished,type Codec,type Level,type Part,type Tier} from './quality';
import {arrived,bestCodec,coverReady,filmUrl,lightSong,OLD,picture,prime,release,scenes,tape,wait,whole,wholeStyle} from './load';
import type {Fx} from './fx';
import type {Still} from './film';
import type {Beat,Cinema} from './cinema';
import type {Stardust} from './stardust';
import type {QualityInfo} from './picker';
import {readPersonal,readPublishedText,invitationAdmin,invitationSiteId,type Localized} from './personal';
type Reply={name:string;attend:'yes'|'no';people:number;note:string};
import {readPersonalInvitation,trackInvitation,sendReply,readInvitationId,settingsUrl} from './invitation-api';
const statusText:Record<Lang,{sending:string;error:string;personalError:string}>={ky:{sending:'Жөнөтүлүүдө…',error:'Жооп сакталган жок. Кайра аракет кылыңыз.',personalError:'Чакыруу жүктөлгөн жок. Баракты жаңыртыңыз.'},ru:{sending:'Отправляем…',error:'Не удалось сохранить ответ. Попробуйте ещё раз.',personalError:'Не удалось загрузить приглашение. Обновите страницу.'},kk:{sending:'Жіберілуде…',error:'Жауап сақталмады. Қайталап көріңіз.',personalError:'Шақыру жүктелмеді. Бетті жаңартыңыз.'},uz:{sending:'Yuborilmoqda…',error:'Javob saqlanmadi. Qayta urinib ko‘ring.',personalError:'Taklifnoma yuklanmadi. Sahifani yangilang.'},tr:{sending:'Gönderiliyor…',error:'Yanıt kaydedilemedi. Tekrar deneyin.',personalError:'Davet yüklenemedi. Sayfayı yenileyin.'},en:{sending:'Sending…',error:'Your response could not be saved. Please try again.',personalError:'Invitation could not be loaded. Refresh the page.'}};
const media='/media/';
const read=(k:string)=>{try{return localStorage.getItem(k)}catch{return null}};
const write=(k:string,v:string)=>{try{localStorage.setItem(k,v)}catch{}};
const reducedMotion=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
/** Everything that moves (app/engine.ts) comes after the first screen. */
type Kit=typeof import('./engine');
/** The film stands in its own element, made before its place on the page exists. */
function Tape({film}:{film:HTMLVideoElement}){const box=useRef<HTMLDivElement>(null);useLayoutEffect(()=>{box.current?.append(film);return()=>film.remove()},[film]);return <div ref={box} style={{display:'contents'}}/>}
function Digits({value}:{value:number}){return <strong className="digit-group" aria-label={String(value)}>{String(value).padStart(2,'0').split('').map((n,i)=><span key={i} className="digit"><b key={n}>{n}</b></span>)}</strong>}
const Countdown=memo(function Countdown({target,labels}:{target:number;labels:string[]}){
 const [now,setNow]=useState(0);
 useEffect(()=>{setNow(Date.now());const tick=setInterval(()=>setNow(Date.now()),1000);return()=>clearInterval(tick)},[]);
 const remaining=Math.max(0,Math.ceil((target-(now||target))/1000)),units=[Math.floor(remaining/86400),Math.floor(remaining/3600)%24,Math.floor(remaining/60)%60,remaining%60];
 return <div className="count-grid">{units.map((v,i)=><div key={i}><Digits value={v}/><span>{labels[i]}</span></div>)}</div>
});
/** "Watch as a film": start, go on after a pause, pause. */
const reelLabel:Record<Lang,[string,string,string]>={ky:['Кино катары көрүү','Кинону улантуу','Пауза'],ru:['Смотреть как фильм','Продолжить фильм','Пауза'],kk:['Фильм ретінде көру','Фильмді жалғастыру','Кідірту'],uz:['Film kabi ko‘rish','Filmni davom ettirish','Pauza'],tr:['Film gibi izle','Filme devam et','Duraklat'],en:['Watch as a film','Continue the film','Pause']};
const rsvpLabel:Record<Lang,string>={ky:'Келериңизди ырастаңыз',ru:'Подтвердить участие',kk:'Қатысуды растау',uz:'Ishtirokni tasdiqlash',tr:'Katılımı onayla',en:'Confirm attendance'};
/** The road painted on the map, in a 1000 x 1333 box. */
const road='M503 201C499 205 481 218 476 226C472 234 470 239 476 247C482 255 505 265 512 274C520 284 524 295 523 304C522 314 523 323 506 332C489 340 450 346 422 356C394 366 355 382 338 392C320 402 319 406 319 416C319 426 325 442 338 452C350 463 373 474 392 479C411 485 422 483 452 484C482 485 539 484 573 487C606 490 633 494 651 503C669 513 677 529 681 542C685 556 683 572 675 585C667 598 655 610 633 621C611 631 578 639 542 648C507 657 460 665 422 675C384 685 337 697 313 708C290 720 288 732 283 744C278 757 277 770 283 784C289 797 302 815 319 826C337 837 361 847 386 850C411 853 439 849 470 844C501 839 541 825 573 820C604 815 633 811 657 814C681 817 704 826 717 838C731 850 737 871 738 886C739 902 734 918 723 931C713 945 697 957 675 967C653 978 615 985 591 995C567 1004 545 1013 530 1025C516 1036 506 1057 502 1064';
/** Letters stand separately so that the names can scatter; screen readers get the whole name. */
function Letters({text,m='letter-of-name'}:{text:string;m?:string}){return <span className="name" aria-hidden="true" style={{'--n':Math.max(6,Array.from(text).length)} as CSSProperties}>{Array.from(text).map((c,i)=><span className="ltr" data-m={m} key={i}><b style={{animationDelay:(.35+i*.07)+'s'}}>{c}</b></span>)}</span>}
/** Words of the letter appear one after another; spaces and line breaks stay as typed. */
function Words({text}:{text:string}){let n=0;return <>{text.split(/(\s+)/).map((w,i)=>/^\s*$/.test(w)?w:<span className="w" key={i} style={{'--i':Math.min(n++,44)} as CSSProperties}>{w}</span>)}</>}
/** Gold watch of the wedding day; the scene turns its hands, at rest it shows the hour of gathering. */
function Watch(){return <svg className="watch" data-m="watch" viewBox="0 0 200 200" aria-hidden="true"><defs><linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#fff0bf"/><stop offset=".35" stopColor="#c8993f"/><stop offset=".6" stopColor="#f6dc98"/><stop offset="1" stopColor="#8a6122"/></linearGradient><radialGradient id="dial" cx=".42" cy=".34"><stop offset="0" stopColor="#2f6e55"/><stop offset="1" stopColor="#0c2a20"/></radialGradient></defs><circle cx="100" cy="11" r="8" fill="none" stroke="url(#gold)" strokeWidth="4"/><rect x="92" y="17" width="16" height="11" rx="3" fill="url(#gold)"/><circle cx="100" cy="108" r="82" fill="url(#gold)"/><circle cx="100" cy="108" r="74" fill="#5b3f14"/><circle cx="100" cy="108" r="72" fill="url(#dial)"/><circle cx="100" cy="108" r="47" fill="none" stroke="#d8b160" strokeWidth=".7" opacity=".7"/>{Array.from({length:60},(_,i)=><path key={i} d={i%5?'M100 39v3':'M100 39v7'} stroke="#e8c777" strokeWidth={i%5?.8:2} transform={`rotate(${i*6} 100 108)`}/>)}{[['XII',100,64],['III',146,113],['VI',100,162],['IX',54,113]].map(([n,x,y])=><text key={n} x={x} y={y} textAnchor="middle" fill="#f4d992" fontSize="16" fontFamily="var(--serif)">{n}</text>)}<g className="hand hand-h" data-m="hand-h"><path d="M100 122l-4-14 4-36 4 36z" fill="url(#gold)"/></g><g className="hand hand-m" data-m="hand-m"><path d="M100 126l-2.600-18 2.600-56 2.600 56z" fill="#fff0c4"/></g><circle cx="100" cy="108" r="5" fill="url(#gold)"/></svg>}
/** A drum with numbers that rolls up to the last one. */
function Wheel({to}:{to:number}){return <i className="wheel" style={{'--n':to-1} as CSSProperties}><i className="wheel-in">{Array.from({length:to},(_,i)=><b key={i}>{String(i+1).padStart(2,'0')}</b>)}</i></i>}
function Scene({id,children}:{id:string;children:ReactNode}){return <div className={'scene scene-'+id} data-scene={id}><div className="pin">{children}</div></div>}
function Card({id,children,cls='',m,room}:{id:string;children:ReactNode;cls?:string;m?:string;room?:number}){return <section className={'paper '+cls} id={id} data-m={m} data-room={room} tabIndex={id==='rsvp'?-1:undefined}><span className="ornament" aria-hidden="true">❧</span>{children}</section>}
export default function Home(){
 const [lang,setLang]=useState<Lang>('ky'),[look,setLook]=useState<Tier>('medium'),[stage,setStage]=useState<'cover'|'opening'|'open'>('cover'),[menu,setMenu]=useState<'language'|null>(null),[guest,setGuest]=useState(''),[sound,setSound]=useState(false),[poster,setPoster]=useState<Still>('rose'),[reply,setReply]=useState<Reply|null>(null),[name,setName]=useState(''),[attend,setAttend]=useState<'yes'|'no'|''>(''),[count,setCount]=useState(1),[note,setNote]=useState('');
 const [personal,setPersonal]=useState<ReturnType<typeof readPersonal>|null>(null),[published,setPublished]=useState<Localized>({}),[languageOrder,setLanguageOrder]=useState<Lang[]>([...langs]);
 const [personalId,setPersonalId]=useState<string|null>(null),[personalLoad,setPersonalLoad]=useState<'ready'|'loading'|'error'>('ready'),[saving,setSaving]=useState(false),[saveError,setSaveError]=useState(false);
 const hasReplied=useRef(false),requestLock=useRef(false),publicReplyId=useRef<string|null>(null);
 const opening=useRef<HTMLVideoElement>(null),story=useRef<HTMLVideoElement|null>(null),film=useRef<HTMLElement>(null),audio=useRef<HTMLAudioElement>(null),wanted=useRef(false),fade=useRef(0),timer=useRef<ReturnType<typeof setTimeout>|null>(null),watchdog=useRef<ReturnType<typeof setTimeout>|null>(null),phase=useRef('cover'),replyKey=useRef('s3.reply');
 const shell=useRef<HTMLElement>(null),dustCanvas=useRef<HTMLCanvasElement>(null),fx=useRef<Fx|null>(null),veil=useRef<HTMLDivElement>(null),portal=useRef<HTMLDivElement>(null),holdFrame=useRef<HTMLCanvasElement>(null),grainFrame=useRef<HTMLCanvasElement>(null),lightCanvas=useRef<HTMLCanvasElement>(null),stardust=useRef<Stardust|null>(null);
 const [flat,setFlat]=useState(false);
 // The engine; what has been chosen for this phone and this connection; the scroll film.
 const [kit,setKit]=useState<Kit|null>(null),[level,setLevel]=useState<{phone:Level;net:Level}>({phone:2,net:2}),[pics,setPics]=useState({base:'/media/scene/',ext:'.webp'}),[clip,setClip]=useState<HTMLVideoElement|null>(null),[played,setPlayed]=useState<Partial<Record<Part,string>>>({}),[light,setLight]=useState(false);
 const own=wedding.songs[lang],song=(own?.song||'music')+(light?'-s.webm':'.m4a'),chime=useRef<HTMLAudioElement>(null),mine=useRef(own);mine.current=own;
 // The guest has tapped before everything was here; the opening goes on without its film; there are no moving scenes at all.
 const tapped=useRef(false),alone=useRef(false),bare=useRef(false),spare=useRef<()=>void>(()=>{});
 const [Picker,setPicker]=useState<ComponentType<QualityInfo>|null>(null),info=useRef<Pick<QualityInfo,'auto'|'mbps'>>({});
 // "Watch as a film"; `take` counts the restarts: every scene is set up anew.
 const [show,setShow]=useState<'off'|'play'|'pause'|'end'>('off'),[take,setTake]=useState(0),cinema=useRef<Cinema|null>(null),line=useRef<HTMLElement>(null),silent=useRef(false);
 const d=useMemo(()=>dict(lang),[lang]),[groom,bride]=wedding.names[lang];
 // Language and name of the guest: app/early.js has already put them on the cover, here they come into the page itself, before it is painted.
 useLayoutEffect(()=>{
  const p=new URLSearchParams(location.search),l=p.get('lang')||read('s3.lang');
  if(langs.includes(l as Lang))setLang(l as Lang);
  const info=readPersonal(p);setPersonal(info);setGuest(info.guest);setName(info.guest);setFlat(reducedMotion());
 },[]);
 useEffect(()=>{
  const p=new URLSearchParams(location.search),l=p.get('lang')||read('s3.lang'),ctrl=new AbortController();
  const id=readInvitationId();setPersonalId(id);
  if(p.has('invitation')){
   setPersonalLoad('loading');
   void readPersonalInvitation(ctrl.signal).then(data=>{
    if(!data)throw Error('Invalid invitation');
    setGuest(data.name);setName(data.name);hasReplied.current=!!data.reply;
    if(data.reply)setReply({name:data.name,attend:data.reply.attend,people:data.reply.people||1,note:data.reply.note||''});
    setPersonalLoad('ready');
   }).catch(()=>{if(!ctrl.signal.aborted)setPersonalLoad('error')});
  }else{
   replyKey.current='s3.server-reply.'+readPersonal(p).guest;
   try{const saved=JSON.parse(read(replyKey.current)||'null');if(saved?.id&&saved.reply&&['yes','no'].includes(saved.reply.attend)){publicReplyId.current=saved.id;setReply(saved.reply);hasReplied.current=true;}}catch{}
  }
  trackInvitation('view');
  void fetch(settingsUrl(),{signal:ctrl.signal,cache:'no-store',referrerPolicy:'no-referrer'}).then(async r=>{if(!r.ok)return;const data=await r.json();setPublished(readPublishedText(data.invitationText));const order=Array.isArray(data.languages)?data.languages.filter((v:unknown):v is Lang=>langs.includes(v as Lang)):[];if(order.length){const valid=[...new Set<Lang>([...order,...langs])];setLanguageOrder(valid);if(!l)setLang(valid[0])}}).catch(()=>{});
  return()=>ctrl.abort()
 },[]);
 useEffect(()=>{document.documentElement.lang=lang;document.title=groom+' & '+bride},[lang,groom,bride]);
 /**
  * Everything after the first screen, one thing after another in the order in which the guest meets it, so that
  * nothing takes the line from it: scenes, opening film, first pictures, scroll film, the other pictures.
  * The phone and the connection are measured on the way (app/quality.ts), before anything heavy is chosen.
  */
 useEffect(()=>{
  const ctrl=new AbortController(),off=()=>ctrl.signal.aborted,p=new URLSearchParams(location.search),ask=wished(p);let moved=-1e4;
  const move=()=>{moved=performance.now()};addEventListener('scroll',move,{passive:true});
  // The script in the page has kept a tap made before this code arrived.
  const w=window as Window&{s3Tap?:number};if(w.s3Tap===1)tapped.current=true;w.s3Tap=2;
  void (async()=>{
   const manual=p.get('mode')==='manual',speed=ask.phone&&!manual?undefined:bench(),codec=bestCodec(),cover=await coverReady();
   if(cover&&opening.current)opening.current.poster=cover;
   const [engine]=await Promise.all([scenes(),wholeStyle()]),env=readEnv({bench:await speed,mbps:measureMbps()});if(off())return;
   try{sessionStorage.removeItem('s3.again')}catch{}
   const auto={phone:phoneLevel(env),net:netLevel(env)},phone=ask.phone||auto.phone,net=ask.net||auto.net,small=phone===1||net===1,ext=/\.avif$/.test(cover)?'.avif':'.webp',base='/media/scene/'+(small?'s/':'');
   info.current={auto,mbps:env.mbps};setLevel({phone,net});setLook(tierOf(phone));setPics({base,ext});if(net===1&&lightSong())setLight(true);
   if(manual)void import('./picker').then(m=>setPicker(()=>m.Picker)).catch(()=>{});
   // Without the engine the invitation is still complete, only nothing moves.
   if(!engine){bare.current=true;setFlat(true);if(tapped.current)begin();return}
   setKit(engine);
   if(env.saveData||env.reducedMotion){alone.current=true;return}
   const pace=()=>ask.net?undefined:measureMbps(),slow=net===1&&(ask.net?false:/2g/.test(env.effectiveType||'')||(env.mbps??9)<.45);let best=await codec;
   /** Films: the lightest format first, the old one if the phone has promised too much. */
   const first=opening.current;
   if(first&&phase.current!=='open'&&!(slow&&phase.current!=='cover')){
    const c=chooseFilm('opening',phone,net,pace(),best);let now:Codec=c.codec;
    const put=()=>{setPlayed(o=>({...o,opening:c.tier+' '+now}));first.preload='auto';first.src=filmUrl('opening',c.tier,now);if(phase.current==='opening')void first.play()?.catch(()=>{});else prime(first,()=>phase.current==='cover')};
    let lost=false;
    // The first failure may be the line, so the same film is asked once more.
    spare.current=()=>{if(now==='h264')return;if(!lost&&first.error?.code!==3)lost=true;else{best=OLD;now='h264'}put()};put();
    await arrived(first,()=>off()||alone.current||phase.current==='open');spare.current=()=>{};
   }
   // Between swipes only: a picture that arrives during a swipe costs frames.
   const quiet=async()=>{while(!off()&&phase.current==='open'&&!engine.reel.on&&performance.now()-moved<900)await wait(200)};
   await Promise.all([...['dove','corner','envelope','cameo'].map(n=>base+n+ext),media+'still-rose'+ext].map(picture));
   const later=async()=>{for(const url of [...['garland','wreath','icons','map','hall'].map(n=>base+n+ext),media+'scene/silk'+ext]){await quiet();if(off())return;await picture(url)}};
   // On the slowest lines the still pictures carry the story first, the film joins when everything else has arrived.
   if(slow)await later();
   const load=async(best=OLD)=>{
    const c=chooseFilm('film',phone,net,pace(),best),flow=net===1||seconds('film',c.tier,c.codec,pace())>3,v=await tape(filmUrl('film',c.tier,c.codec),ctrl.signal,flow);if(off())return release(v);
    v.onloadeddata=()=>v.classList.add('ready');v.onerror=()=>{if(story.current!==v||off())return;setClip(null);release(v);if(c.codec!=='h264')void load().catch(()=>{})};
    await quiet();story.current=v;setPlayed(o=>({...o,film:c.tier+' '+c.codec}));setClip(v);prime(v,()=>phase.current!=='open');
    await arrived(v,off,6000);
   };
   await load(best).catch(()=>{});
   if(!slow)await later();
  })();
  return()=>{ctrl.abort();removeEventListener('scroll',move)}
 },[]);
 useEffect(()=>()=>release(story.current),[]);
 function changeLang(value:Lang){setMenu(null);setLang(value);write('s3.lang',value);const u=new URL(location.href);u.searchParams.set('lang',value);history.replaceState(null,'',u);}
 function fadeTo(level:number,done?:()=>void){const a=audio.current;if(!a)return;cancelAnimationFrame(fade.current);const start=performance.now(),from=a.volume;function step(t:number){if(!a)return;const k=Math.min(1,(t-start)/450);try{a.volume=from+(level-from)*k}catch{}if(k<1)fade.current=requestAnimationFrame(step);else done?.()}fade.current=requestAnimationFrame(step);}
 /** A press lets a phone play a sound later: it starts muted and stops at once, unless its time has come meanwhile. */
 function ready(m:HTMLAudioElement|null,early:()=>boolean){if(!m||!m.paused)return;m.muted=true;m.play().then(()=>{if(early()){m.pause();try{m.currentTime=0}catch{}}m.muted=false}).catch(()=>{m.muted=false})}
 const readySong=()=>ready(audio.current,()=>phase.current!=='open'||!wanted.current);
 /** The language has its own song: the envelope opens with its own sound, the song waits for the open invitation. */
 function ring(){
  const c=chime.current;wanted.current=true;setSound(true);readySong();if(!c)return;
  c.muted=false;c.volume=.55;c.play().then(()=>{if(!wanted.current||document.hidden)c.pause()}).catch(()=>{});
 }
 function hush(){
  const c=chime.current;if(!c||c.paused)return;const from=performance.now(),v=c.volume;
  const step=(t:number)=>{const k=Math.min(1,Math.max(0,(t-from)/900));try{c.volume=v*(1-k)}catch{}if(k<1&&!c.paused)requestAnimationFrame(step);else c.pause()};requestAnimationFrame(step);
 }
 function playSound(now=false){const a=audio.current;if(!a)return;if(mine.current&&phase.current!=='open'){ring();return}wanted.current=true;cancelAnimationFrame(fade.current);a.muted=false;a.volume=now?.55:0;a.play().then(()=>{if(wanted.current&&!document.hidden){setSound(true);fadeTo(.55)}else a.pause()}).catch(()=>{wanted.current=false;setSound(false)})}
 function toggleSound(){silent.current=wanted.current;if(wanted.current){wanted.current=false;setSound(false);chime.current?.pause();fadeTo(0,()=>{if(!wanted.current)audio.current?.pause()})}else playSound()}
 useEffect(()=>{const pause=()=>{cancelAnimationFrame(fade.current);audio.current?.pause();chime.current?.pause();setSound(false)};const visibility=()=>{if(document.hidden)pause();else if(wanted.current)playSound()};document.addEventListener('visibilitychange',visibility);window.addEventListener('pagehide',pause);return()=>{document.removeEventListener('visibilitychange',visibility);window.removeEventListener('pagehide',pause);cancelAnimationFrame(fade.current)}},[]);
 function reveal(){if(phase.current!=='opening')return;phase.current='open';if(timer.current)clearTimeout(timer.current);if(watchdog.current)clearTimeout(watchdog.current);opening.current?.pause();setStage('open');window.scrollTo(0,0);if(wanted.current&&!document.hidden&&(mine.current||audio.current?.paused)){hush();playSound(true)}}
 // Another language may bring another song: it goes on from its first beat.
 const sung=useRef(song);
 useEffect(()=>{if(sung.current===song)return;sung.current=song;if(phase.current==='open'&&wanted.current&&!document.hidden)playSound()},[song]);
 /** The seal is pressed. If the scenes are still on their way, the page answers at once and opens as soon as they are here. */
 function start(){
  if(phase.current!=='cover')return;
  if(kit||bare.current){begin();return}
  tapped.current=true;document.documentElement.setAttribute('data-tapped','');
  // An iPhone lets the song play only from the touch itself.
  if(readEnv().ios&&!wanted.current){if(mine.current){readySong();ready(chime.current,()=>phase.current==='cover')}else playSound()}
 }
 function begin(){
  if(phase.current!=='cover')return;phase.current='opening';trackInvitation('open');setStage('opening');setMenu(null);if(!wanted.current)playSound();
  if(shell.current&&!reducedMotion()){const w=shell.current.clientWidth;fx.current?.sparks(w/2,innerHeight/2,90,8);navigator.vibrate?.(18)}
  const v=opening.current;if(reducedMotion()||!v||!fx.current||!portal.current){reveal();return}
  watchdog.current=setTimeout(reveal,14000);
  // On a weak line the film takes part only if it will not stop half way: it is here, or the rest comes faster than it plays.
  if(!v.getAttribute('src')||level.net===1&&!whole(v)&&v.readyState<4&&!(v.readyState>1&&(info.current.mbps||0)>.6)){alone.current=true;v.removeAttribute('src');v.load();return}
  v.muted=true;v.play().catch(()=>{});
 }
 useEffect(()=>{if(kit&&look!=='lite'&&stage!=='cover'&&grainFrame.current)kit.grain(grainFrame.current)},[kit,look,stage]);
 // The film runs by itself behind the cards; the finger leads it where it has the screen to itself.
 useEffect(()=>{if(!kit||stage!=='open'||!shell.current||flat)return;return kit.runFilm(shell.current,clip,holdFrame.current,look==='lite',setPoster,()=>setClip(null))},[kit,stage,look,clip,flat,take]);
 // Decoration layer: petals and gold dust above every stage, scroll scenes after the reveal.
 useEffect(()=>{if(!kit||!dustCanvas.current)return;const f=kit.createFx(dustCanvas.current,look,reducedMotion(),media+'scene/petals'+pics.ext);fx.current=f;f.ambient(phase.current==='open',true);return()=>{f.destroy();fx.current=null}},[kit,look]);
 // The graphics chip is woken while the guest reads the cover, so that nothing has to be compiled later.
 useEffect(()=>{if(!kit||!lightCanvas.current||reducedMotion())return;const c=lightCanvas.current,t=setTimeout(()=>{try{stardust.current=kit.createStardust(c,look)}catch{}},phase.current==='cover'&&!tapped.current?250:0);return()=>{clearTimeout(t);stardust.current?.destroy();stardust.current=null}},[kit,look]);
 useEffect(()=>{if(kit&&tapped.current)begin()},[kit]);
 useEffect(()=>{const el=shell.current,f=fx.current,v=opening.current,layer=portal.current;if(!kit||stage!=='opening'||!el||!f||!v||!layer||reducedMotion())return;const stop=kit.mountOpening(el,layer,v,f,look==='lite',alone.current,reveal);return()=>{stop();release(v)}},[kit,stage]);
 useEffect(()=>{
  const el=shell.current,f=fx.current;if(!kit||!el||!f||reducedMotion())return;
  f.ambient(stage==='open',true);
  if(stage!=='open')return;
  f.storm(1.1);const stop=kit.mountStage(el,f,stardust.current?.ready()?stardust.current:null);
  const touch=(e:PointerEvent)=>f.sparks(e.clientX-el.getBoundingClientRect().left,e.clientY,9,2.6);
  window.addEventListener('pointerdown',touch,{passive:true});
  return()=>{window.removeEventListener('pointerdown',touch);stop()}
 },[stage,look,kit,take]);
 useEffect(()=>()=>cinema.current?.stop(),[]);
 /** The invitation turns its own pages from the titles to the fireworks, together with the song. */
 function watch(){
  const el=shell.current,a=audio.current;if(phase.current!=='open'||flat||!kit||!el||show==='play')return;
  cinema.current?.stop();setMenu(null);(document.activeElement as HTMLElement|null)?.blur?.();
  // This press lets the video run even on an iPhone that saves its battery.
  void clip?.play()?.catch(()=>{});
  // The song starts from its beginning, unless the guest has switched it off.
  if(a&&!silent.current){const again=()=>{try{a.currentTime=0}catch{}playSound()};if(a.paused)again();else fadeTo(0,again)}
  cinema.current=kit.runCinema(el,{beat:(mine.current||wedding.music) as Beat|null,audio:()=>audio.current,rewind:()=>setTake(n=>n+1),film:()=>(story.current?.readyState||0)>2,reading:Math.max(4.5,Math.min(16,letter.length/18-1.2)),line:()=>line.current,state:setShow});
 }
 function leaveFilm(){cinema.current?.stop();setShow('off')}
 function toRsvp(){
  setMenu(null);leaveFilm();const target=document.getElementById('rsvp'),v=veil.current;if(!target)return;
  // The card may still be tilted by its scene, so its place comes from the layout, not from the picture.
  const place=()=>{const box=target.parentElement!;return box.getBoundingClientRect().top+scrollY+target.offsetTop-78};
  const go=()=>{window.scrollTo({top:place(),behavior:'instant'});target.focus({preventScroll:true})};
  if(reducedMotion()||!v||Math.abs(target.getBoundingClientRect().top)<innerHeight*1.5){target.focus({preventScroll:true});window.scrollTo({top:place(),behavior:reducedMotion()?'instant':'smooth'});return}
  v.classList.add('shut');fx.current?.storm(.7);setTimeout(()=>{go();setTimeout(()=>v.classList.remove('shut'),120)},420);
 }
 const date=useMemo(()=>new Date(wedding.date),[]);
 const localizedGuest=personal?.names[lang]||guest;
 const greet=personal?.greetings[lang]||(localizedGuest?d.dearName.replace('{name}',localizedGuest):d.dear);
 const letter=personal?.texts[lang]||personal?.text||published[lang]||d.letter;
 const {dateLabel,month,weekdays}=useMemo(()=>weddingDates(lang,date),[lang,date]);
 const countLabels=useMemo(()=>[d.days,d.hours,d.minutes,d.seconds],[d]);
 async function submit(e:FormEvent){
  e.preventDefault();if(requestLock.current||!attend||!name.trim()||personalLoad!=='ready')return;
  requestLock.current=true;setSaving(true);setSaveError(false);
  const r:Reply={name:name.trim(),attend,people:attend==='yes'?count:0,note:note.trim()};
  try{
   const result=await sendReply(r,hasReplied.current,publicReplyId.current);
   if(result.uuid)publicReplyId.current=result.uuid;
   const saved:Reply={name:r.name,attend:result.reply.attend,people:result.reply.people||0,note:result.reply.note||''};
   hasReplied.current=true;setReply(saved);
   if(kit&&shell.current&&fx.current&&!reducedMotion())void kit.sealReply(shell.current,fx.current,saved.attend==='yes');
   if(!personalId&&result.uuid)write(replyKey.current,JSON.stringify({id:result.uuid,reply:saved}));
  }catch{setSaveError(true)}finally{setSaving(false);requestLock.current=false}
 }
 const calendar=calendarLink(lang,stage==='open'?navigator.userAgent:'');
 const pic=(n:string)=>pics.base+n+pics.ext,still=(n:string)=>'url('+media+'still-'+n+pics.ext+')';
 return <main ref={shell} className={'shell '+look+(flat?' flat':'')} style={kit?{'--dove':'url('+pic('dove')+')','--icons':'url('+pic('icons')+')','--silk':'url('+media+'scene/silk'+pics.ext+')'} as CSSProperties:undefined} data-stage={stage} data-phone={level.phone} data-net={level.net} data-opening={played.opening} data-film={played.film} data-show={show}>
 <audio ref={audio} src={media+song} preload="none" loop/>
 {own&&<audio ref={chime} src={media+own.opening} preload={kit?'auto':'none'}/>}
 <canvas ref={dustCanvas} className="fx" aria-hidden="true"/><canvas ref={lightCanvas} className="fx stardust" aria-hidden="true"/><div ref={veil} className="veil" aria-hidden="true"/><div ref={portal} className="portal" aria-hidden="true"><i className="core"/><i className="rays"/>{[0,1,2].map(i=><i className="wave" key={i}/>)}{[0,1,2,3,4,5,6].map(i=><i className="bird" key={i}><i/></i>)}<i className="whiteout"/></div>
 <header className="top">
 <button type="button" className="pill lang-pill" suppressHydrationWarning aria-label={d.language} aria-haspopup="dialog" aria-expanded={menu==='language'} onClick={()=>setMenu(menu==='language'?null:'language')}>{lang.toUpperCase()} <svg viewBox="0 0 12 12" aria-hidden="true"><path d="m2.5 4.5 3.5 3 3.5-3"/></svg></button>
 <div className="header-spacer"/>
 {Picker&&<Picker lang={lang} level={level} played={played} {...info.current}/>}
 {stage==='open'&&<a className="pill rsvp-shortcut" href="#rsvp" onClick={e=>{e.preventDefault();toRsvp()}}>{rsvpLabel[lang]}</a>}
 {(show==='play'||show==='pause')&&<button type="button" className="pill sound-pill reel-pill" data-reel-key="" aria-label={reelLabel[lang][show==='play'?2:1]} onClick={()=>show==='play'?cinema.current?.pause():cinema.current?.resume()}><svg viewBox="0 0 24 24" aria-hidden="true">{show==='play'?<path d="M9 6v12m6-12v12"/>:<path className="full" d="M8 5.500v13l11-6.500z"/>}</svg></button>}
 {stage!=='cover'&&<button type="button" className="pill sound-pill" data-reel-key="" aria-pressed={sound} aria-label={sound?d.soundOff:d.soundOn} onClick={toggleSound}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 10h4l5-4v12l-5-4H4z"/>{sound?<path d="M16 9a4.5 4.5 0 0 1 0 6m2-8a7.5 7.5 0 0 1 0 10"/>:<path d="m16.5 10 4 4m0-4-4 4"/>}</svg></button>}
 </header>
 <DemoActions lang={lang}/>
 {menu&&<div className="shade" onClick={()=>setMenu(null)} onKeyDown={e=>{if(e.key==='Escape')setMenu(null)}}><aside className="menu choice-menu" role="dialog" aria-modal="true" aria-label={d.language} onClick={e=>e.stopPropagation()}><button className="close" aria-label={d.close} onClick={()=>setMenu(null)}>×</button><h2>{d.language}</h2><div className="languages">{languageOrder.map(l=><button key={l} aria-pressed={lang===l} onClick={()=>changeLang(l)}>{labels[langs.indexOf(l)]}<span>{lang===l?'✓':''}</span></button>)}</div></aside></div>}
 {stage!=='open'?<section className={'cover '+(stage==='opening'?'playing':'')}>
 <div className="cover-image"><picture><source type="image/avif"/><img alt="" decoding="async" fetchPriority="high" suppressHydrationWarning/></picture><script dangerouslySetInnerHTML={{__html:'s3Cover()'}}/></div><video ref={opening} className="opening" playsInline muted preload="none" onEnded={reveal} onError={()=>{if(opening.current?.getAttribute('src'))spare.current()}} onWaiting={()=>{if(phase.current==='opening'&&opening.current&&opening.current.currentTime>.05){if(timer.current)clearTimeout(timer.current);timer.current=setTimeout(reveal,3500)}}} onPlaying={()=>{if(timer.current)clearTimeout(timer.current)}}/>
 {stage==='cover'?<><div className={'cover-text '+(greet.length>52?'long-greet':'')} suppressHydrationWarning><h1 suppressHydrationWarning>{greet}</h1><p suppressHydrationWarning>{d.invite}</p><div className="cover-couple" suppressHydrationWarning>{groom} <i>&</i> {bride}</div></div><button aria-label={d.open} className="seal" onClick={start} suppressHydrationWarning><span className="seal-caption" suppressHydrationWarning>{d.open}</span></button><script dangerouslySetInnerHTML={{__html:'s3Text()'}}/></>:<button className="skip" onClick={reveal}>{d.skip} →</button>}
 </section>:<div className="invitation">
 <section className="film" ref={film}>
 <div className="film-bg"><div className="film-poster" style={{backgroundImage:still(poster)}}/>{!flat&&clip&&<Tape film={clip}/>}<canvas ref={holdFrame} className="film-hold"/>{look!=='lite'&&<canvas ref={grainFrame} className="grain"/>}<div className="film-shade" data-m="shade"/><div className="film-leak"/><div className="film-night" data-m="night"/><i className="bar" data-m="bar"/><i className="bar" data-m="bar"/></div>
 <div className="film-content"><Scene id="hero"><img className="corner corner-a" data-m="corner-a" src={pic('corner')} alt=""/><img className="corner corner-b" data-m="corner-b" src={pic('corner')} alt=""/><section className="hero"><div className="hero-frame"><p className="hero-greeting" data-m="hero-copy">{greet}</p><p className="eyebrow" data-m="hero-copy">{d.invite}</p><h1 aria-label={groom+' & '+bride}><Letters key={'g'+lang} text={groom}/><span className="amp" data-m="letter-of-name" aria-hidden="true"><b>&</b></span><Letters key={'b'+lang} text={bride}/></h1><p className="hero-date" data-m="hero-copy">14 — 08 — 2027</p></div><div className="hero-foot">{!flat&&<button type="button" className="play-film" data-m="hero-copy" onClick={watch}><i aria-hidden="true"/><span>{reelLabel[lang][0]}</span></button>}<a className="scroll" href="#letter" data-m="hero-copy">{d.scroll}<span>↓</span></a></div><i className="flare" aria-hidden="true"/></section></Scene>
 <div className="scene-film scene-gem" data-scene="gem" aria-hidden="true"/>
 <div className="scene-letter" data-scene="letter"><div className="env-pin" aria-hidden="true"><i className="env-glow" data-m="env-glow"/><div className="env" data-m="env"><img src={pic('envelope')} alt=""/><img className="env-seal" data-m="env-seal" src={pic('cameo')} alt=""/></div></div>
 <Card id="letter" cls="letter" m="letter-card"><img className="letter-cameo" src={pic('cameo')} alt=""/><p className="greeting" data-ink="">{greet}</p><h2 data-ink="">{d.invite}</h2><p className="invitation-copy" data-ink=""><Words text={letter}/></p><div className="signature" data-ink="">{groom} & {bride}</div></Card></div>
 <Scene id="date"><img className="garland" data-m="garland" loading="lazy" decoding="async" src={pic('garland')} alt=""/><div className="fit" data-m="fit" data-room="128"><Card id="date" cls="date-card" m="date-card"><h2>{d.date}</h2><div className="date-big" data-m="date-big" role="img" aria-label="14 / 08"><Wheel to={14}/><span> / <Wheel to={8}/></span></div><p className="date-caption">{dateLabel} · 17:00</p><div className="calendar"><div className="month">{month}</div><div className="calendar-grid">{weekdays.map((x,i)=><span key={'w'+i} className="weekday">{x}</span>)}{Array.from({length:6},(_,i)=><span key={'e'+i}/>)}{Array.from({length:31},(_,i)=><span key={i} className={i===13?'marked':i<13?'run':''} style={{'--i':i} as CSSProperties}>{i+1}{i===13&&<svg className="day-ring" data-m="day-ring" viewBox="0 0 60 60" aria-hidden="true"><circle cx="30" cy="30" r="25" pathLength="1"/><path d="m30 .5 4 4.500-4 5-4-5z"/></svg>}</span>)}</div></div><a className="solid" href={calendar} target={calendar.startsWith('/')?undefined:'_blank'} rel="noreferrer">{d.calendar}</a></Card></div></Scene>
 <Scene id="count"><section className="swing" id="countdown" data-m="swing"><i className="chain"/><i className="chain"/><img className="wreath" data-m="wreath" loading="lazy" decoding="async" src={pic('wreath')} alt=""/><div className="wreath-in" data-m="wreath-in"><h2>{d.countdown}</h2><Countdown target={date.getTime()} labels={countLabels}/></div></section></Scene>
<Scene id="program"><div className="fit" data-m="fit" data-room="84"><section className="day" id="program" data-m="day"><h2>{d.program}</h2><Watch/><div className="steps" data-m="steps"><i className="thread" data-m="thread"/><i className="bead" data-m="bead"/>{wedding.times.map((v,i)=><div className="step" data-m="step" data-time={v} key={v}><time>{v}</time><i className="medal" style={{backgroundPositionX:i*25+'%'}}/><p>{[d.welcome,d.ceremony,d.dinner,d.celebration,d.end][i]}</p></div>)}</div></section></div></Scene>
 <Scene id="venue"><div className="map" data-m="map" aria-hidden="true"><img loading="lazy" decoding="async" src={pic('map')} alt=""/><svg viewBox="0 0 1000 1333"><path className="road-glow" d={road} data-m="road"/></svg><i className="lights" data-m="lights"/></div>
 <div className="hall" data-m="hall"><p className="hall-sign"><small>{d.restaurant}</small><b>{Array.from('«'+wedding.venue+'»').map((c,i)=><i key={i} style={{'--i':i} as CSSProperties}>{c}</i>)}</b></p><div className="hall-arch"><img loading="lazy" decoding="async" src={pic('hall')} alt=""/><i className="hall-light"/><i className="gate"/><i className="gate"/></div></div>
 <Card id="venue" cls="venue-card" m="venue-card"><h2>{d.venue}</h2><p className="sub">{d.restaurant}</p><div className="venue-name">«{wedding.venue}»</div><p>{wedding.address[lang]}</p><a className="map-action" href={wedding.map} target="_blank" rel="noreferrer" aria-label={d.map}><span className="map-label"><span className="map-circle"><img src={media+'2gis.webp'} alt=""/></span><span className="map-text">{d.map}</span><span aria-hidden="true">↗</span></span></a></Card></Scene>
 <Scene id="dress"><div className="silks" aria-hidden="true">{wedding.colors.map(c=><i key={c} data-m="silk"><b style={{backgroundColor:c}}/></i>)}</div><Card id="dress" cls="dress-card" m="dress-card"><h2>{d.dress}</h2><p>{d.dressText}</p><div className="swatches">{wedding.colors.map((c,i)=><span key={c} data-m="drop" style={{background:c,'--c':c,'--i':i} as CSSProperties}/>)}</div></Card></Scene>
 <div className="scene-film scene-vow" data-scene="vow" aria-hidden="true"/>
 <div className="scene-rsvp" data-scene="rsvp">
 <Card id="rsvp" cls="rsvp" m="rsvp-card"><h2>{d.rsvp}</h2><p className="sub">{d.deadline}</p>{personalLoad!=='ready'?<p role="status">{personalLoad==='loading'?statusText[lang].sending:statusText[lang].personalError}</p>:reply?<div className="confirmed" role="status"><span className="check">✓</span><h3>{d.thanks}</h3><p>{reply.attend==='yes'?d.wait.replace('{n}',String(reply.people)):d.declined}</p><button className="outline" onClick={()=>{setName(reply.name);setAttend(reply.attend);setCount(reply.people||1);setNote(reply.note);setSaveError(false);setReply(null)}}>{d.edit}</button></div>:<form onSubmit={submit}><label className="field">{d.name}<input value={name} onChange={e=>setName(e.target.value)} required maxLength={120} autoComplete="name" readOnly={!!personalId}/></label><fieldset><legend className="sr-only">{d.rsvp}</legend>{(['yes','no'] as const).map(a=><label key={a} className={'choice '+(attend===a?'selected':'')}><input type="radio" name="attendance" required checked={attend===a} onChange={()=>{setAttend(a);setNote('')}}/>{d[a]}</label>)}</fieldset>{attend==='yes'&&<div className="people"><span>{d.people}</span><div><button type="button" aria-label="−" disabled={count<=1} onClick={()=>setCount(c=>Math.max(1,c-1))}>−</button><output>{count}</output><button type="button" aria-label="+" disabled={count>=20} onClick={()=>setCount(c=>Math.min(20,c+1))}>+</button></div></div>}{attend&&<label className="field">{attend==='yes'?d.wish:d.reason}<textarea value={note} onChange={e=>setNote(e.target.value)} rows={3} maxLength={500}/></label>}<button className="solid" type="submit" disabled={saving}>{saving?statusText[lang].sending:d.submit}</button>{saveError&&<p role="alert" className="form-error">{statusText[lang].error}</p>}</form>}</Card>
 </div>
 <footer className="scene scene-finale" data-scene="finale"><div className="pin"><i className="flash" data-m="flash"/><img className="corner corner-a" src={pic('corner')} alt=""/><div className="bye" data-m="bye"><h2>{d.final}</h2><div className="signature" role="img" aria-label={groom+' & '+bride}><Letters key={'g'+lang} text={groom} m="bye-letter"/><span className="amp" data-m="bye-letter" aria-hidden="true"><b>&</b></span><Letters key={'b'+lang} text={bride} m="bye-letter"/></div>{!flat&&<div className="encore">{show==='end'&&!reply&&<button type="button" className="play-film gold" onClick={toRsvp}><span>{rsvpLabel[lang]}</span></button>}<button type="button" className={'play-film'+(show==='end'?' again':'')} onClick={watch}><i aria-hidden="true"/><span>{show==='end'?d.replay:reelLabel[lang][0]}</span></button></div>}</div></div></footer>
 </div></section>
 {(show==='play'||show==='pause')&&<div className="film-line" aria-hidden="true"><i ref={line}/></div>}
 {show==='pause'&&<button type="button" className="play-film film-more" data-reel-key="" onClick={()=>cinema.current?.resume()}><i aria-hidden="true"/><span>{reelLabel[lang][1]}</span></button>}
 <div className="sky" aria-hidden="true"><div className="dove" data-m="dove"><i data-m="flap"/></div>
 <div className="mail" data-m="mail" hidden aria-hidden="true"><i data-p="dove"/><div className="mail-slip" data-p="slip"><b>{reply?.name}</b></div><img data-p="env" src={pic('envelope')} alt=""/><img data-p="seal" src={pic('cameo')} alt=""/></div></div>
</div>}
 </main>
}
