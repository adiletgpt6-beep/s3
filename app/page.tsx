'use client';
import {memo,useEffect,useMemo,useRef,useState,type FormEvent,type ReactNode} from 'react';
import {dict,langs,labels,locale,wedding,type Lang} from './config';
import {DemoActions} from './demo-actions';
import {autoTier,lower,measureMbps,prefersNativeVideo,readEnv,type Tier} from './quality';
import {readPersonal,readPublishedText,invitationAdmin,invitationSiteId,type Localized} from './personal';
type Reply={name:string;attend:'yes'|'no';people:number;note:string};
import {readPersonalInvitation,trackInvitation,sendReply,readInvitationId,settingsUrl} from './invitation-api';
const statusText:Record<Lang,{sending:string;error:string;personalError:string}>={ky:{sending:'Жөнөтүлүүдө…',error:'Жооп сакталган жок. Кайра аракет кылыңыз.',personalError:'Чакыруу жүктөлгөн жок. Баракты жаңыртыңыз.'},ru:{sending:'Отправляем…',error:'Не удалось сохранить ответ. Попробуйте ещё раз.',personalError:'Не удалось загрузить приглашение. Обновите страницу.'},kk:{sending:'Жіберілуде…',error:'Жауап сақталмады. Қайталап көріңіз.',personalError:'Шақыру жүктелмеді. Бетті жаңартыңыз.'},uz:{sending:'Yuborilmoqda…',error:'Javob saqlanmadi. Qayta urinib ko‘ring.',personalError:'Taklifnoma yuklanmadi. Sahifani yangilang.'},tr:{sending:'Gönderiliyor…',error:'Yanıt kaydedilemedi. Tekrar deneyin.',personalError:'Davet yüklenemedi. Sayfayı yenileyin.'},en:{sending:'Sending…',error:'Your response could not be saved. Please try again.',personalError:'Invitation could not be loaded. Refresh the page.'}};
const media='/media/';
const read=(k:string)=>{try{return localStorage.getItem(k)}catch{return null}};
const write=(k:string,v:string)=>{try{localStorage.setItem(k,v)}catch{}};
const reducedMotion=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
const slowNetwork=()=>/(^|-)2g/.test((navigator as Navigator&{connection?:{effectiveType?:string}}).connection?.effectiveType||'');
const saveData=()=>!!(navigator as Navigator&{connection?:{saveData?:boolean}}).connection?.saveData;
// 2G or Save-Data (as in S2): no opening film and no scroll film, the invitation opens at once over the posters.
const lean=()=>slowNetwork()||saveData();
function Digits({value}:{value:number}){return <strong className="digit-group" aria-label={String(value)}>{String(value).padStart(2,'0').split('').map((n,i)=><span key={i} className="digit"><b key={n}>{n}</b></span>)}</strong>}
const Countdown=memo(function Countdown({target,labels}:{target:number;labels:string[]}){
 const [now,setNow]=useState(0);
 useEffect(()=>{setNow(Date.now());const tick=setInterval(()=>setNow(Date.now()),1000);return()=>clearInterval(tick)},[]);
 const remaining=Math.max(0,Math.ceil((target-(now||target))/1000)),units=[Math.floor(remaining/86400),Math.floor(remaining/3600)%24,Math.floor(remaining/60)%60,remaining%60];
 return <div className="count-grid">{units.map((v,i)=><div key={i}><Digits value={v}/><span>{labels[i]}</span></div>)}</div>
});
const rsvpLabel:Record<Lang,string>={ky:'Келериңизди ырастаңыз',ru:'Подтвердить участие',kk:'Қатысуды растау',uz:'Ishtirokni tasdiqlash',tr:'Katılımı onayla',en:'Confirm attendance'};
function Card({id,children,cls=''}:{id:string;children:ReactNode;cls?:string}){return <section className={'paper '+cls} id={id} tabIndex={id==='rsvp'?-1:undefined}><span className="ornament" aria-hidden="true">❧</span>{children}</section>}
export default function Home(){
 const [lang,setLang]=useState<Lang>('ky'),[tier,setTier]=useState<Tier>('medium'),[stage,setStage]=useState<'cover'|'opening'|'open'>('cover'),[menu,setMenu]=useState<'language'|null>(null),[guest,setGuest]=useState(''),[sound,setSound]=useState(false),[ready,setReady]=useState(false),[poster,setPoster]=useState('rose'),[tierKnown,setTierKnown]=useState(false),[storySrc,setStorySrc]=useState(''),[reply,setReply]=useState<Reply|null>(null),[name,setName]=useState(''),[attend,setAttend]=useState<'yes'|'no'|''>(''),[count,setCount]=useState(1),[note,setNote]=useState('');
 const [personal,setPersonal]=useState<ReturnType<typeof readPersonal>|null>(null),[published,setPublished]=useState<Localized>({}),[languageOrder,setLanguageOrder]=useState<Lang[]>([...langs]);
 const [personalId,setPersonalId]=useState<string|null>(null),[personalLoad,setPersonalLoad]=useState<'ready'|'loading'|'error'>('ready'),[saving,setSaving]=useState(false),[saveError,setSaveError]=useState(false);
 const hasReplied=useRef(false),requestLock=useRef(false),publicReplyId=useRef<string|null>(null);
 const opening=useRef<HTMLVideoElement>(null),story=useRef<HTMLVideoElement>(null),film=useRef<HTMLElement>(null),audio=useRef<HTMLAudioElement>(null),wanted=useRef(false),fade=useRef(0),timer=useRef<ReturnType<typeof setTimeout>|null>(null),watchdog=useRef<ReturnType<typeof setTimeout>|null>(null),phase=useRef('cover'),replyKey=useRef('s3.reply'),storyBlob=useRef<{ctrl?:AbortController;url?:string}>({}),manual=useRef(false),tierRef=useRef<Tier>('medium'),directRetry=useRef(false),slowSeeks=useRef(0);
 tierRef.current=tier;
 const d=useMemo(()=>dict(lang),[lang]),[groom,bride]=wedding.names[lang];
 useEffect(()=>{
  const p=new URLSearchParams(location.search),l=p.get('lang')||read('s3.lang');
  if(langs.includes(l as Lang))setLang(l as Lang);
  const q=p.get('quality')||p.get('q'),isManual=p.get('mode')==='manual'||!!q;
  const aliases:Record<string,Tier>={high:'ultra',light:'lite',ultra:'ultra',medium:'medium',lite:'lite'};
  manual.current=!!(isManual&&q&&aliases[q]);setTier(manual.current?aliases[q as string]:autoTier(readEnv()));setTierKnown(true);
  const info=readPersonal(p);setPersonal(info);setGuest(info.guest);setName(info.guest);
  const ctrl=new AbortController();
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
   replyKey.current='s3.server-reply.'+info.guest;
   try{const saved=JSON.parse(read(replyKey.current)||'null');if(saved?.id&&saved.reply&&['yes','no'].includes(saved.reply.attend)){publicReplyId.current=saved.id;setReply(saved.reply);hasReplied.current=true;}}catch{}
  }
  trackInvitation('view');
  void fetch(settingsUrl(),{signal:ctrl.signal,cache:'no-store',referrerPolicy:'no-referrer'}).then(async r=>{if(!r.ok)return;const data=await r.json();setPublished(readPublishedText(data.invitationText));const order=Array.isArray(data.languages)?data.languages.filter((v:unknown):v is Lang=>langs.includes(v as Lang)):[];if(order.length){const valid=[...new Set<Lang>([...order,...langs])];setLanguageOrder(valid);if(!l)setLang(valid[0])}}).catch(()=>{});
  return()=>ctrl.abort()
 },[]);
 useEffect(()=>{document.documentElement.lang=lang;document.title=groom+' & '+bride},[lang,groom,bride]);
 /** Lower the automatic tier if the cover downloaded slowly; never raises it. */
 function refineTier():Tier{const t=tierRef.current;if(manual.current)return t;const next=lower(t,autoTier(readEnv(measureMbps())));if(next!==t){tierRef.current=next;setTier(next)}return next}
 // Warm up the opening film while the guest reads the cover (skipped for Save-Data and reduced motion).
 useEffect(()=>{
  if(!tierKnown||stage!=='cover'||saveData()||reducedMotion()||slowNetwork())return;
  let idle=0,t:ReturnType<typeof setTimeout>|undefined;
  const w=window as Window&{requestIdleCallback?:(cb:()=>void,o?:{timeout:number})=>number;cancelIdleCallback?:(id:number)=>void};
  const warm=()=>{const v=opening.current;if(!v||phase.current!=='cover')return;const url=media+'opening-'+refineTier()+'.mp4';if(v.getAttribute('src')!==url){v.preload='auto';v.src=url}};
  const later=()=>{if(w.requestIdleCallback)idle=w.requestIdleCallback(warm,{timeout:2500});else t=setTimeout(warm,1200)};
  if(document.readyState==='complete')later();else window.addEventListener('load',later,{once:true});
  return()=>{window.removeEventListener('load',later);if(idle)w.cancelIdleCallback?.(idle);if(t)clearTimeout(t)};
 },[tierKnown,stage,tier]);
 // Download the scroll film into memory during the opening so seeking is instant after reveal.
 function prefetchStory(){
  if(storyBlob.current.ctrl||reducedMotion()||lean()||prefersNativeVideo())return;
  const ctrl=new AbortController();storyBlob.current={ctrl};
  fetch(media+'story-'+tierRef.current+'.mp4',{signal:ctrl.signal}).then(r=>{if(!r.ok)throw Error('story');return r.blob()}).then(b=>{
   const u=URL.createObjectURL(b);
   if(phase.current!=='open'){storyBlob.current.url=u;return}
   const v=story.current;if(!v||v.readyState<2)setStorySrc(u);else URL.revokeObjectURL(u);
  }).catch(()=>{});
 }
 useEffect(()=>()=>{const s=storyBlob.current;s.ctrl?.abort();if(s.url)URL.revokeObjectURL(s.url)},[]);
 function changeLang(value:Lang){setMenu(null);setLang(value);write('s3.lang',value);const u=new URL(location.href);u.searchParams.set('lang',value);history.replaceState(null,'',u);}
 function fadeTo(level:number,done?:()=>void){const a=audio.current;if(!a)return;cancelAnimationFrame(fade.current);const start=performance.now(),from=a.volume;function step(t:number){if(!a)return;const k=Math.min(1,(t-start)/450);try{a.volume=from+(level-from)*k}catch{}if(k<1)fade.current=requestAnimationFrame(step);else done?.()}fade.current=requestAnimationFrame(step);}
 function playSound(){const a=audio.current;if(!a)return;wanted.current=true;cancelAnimationFrame(fade.current);a.volume=0;a.play().then(()=>{if(wanted.current&&!document.hidden){setSound(true);fadeTo(.55)}else a.pause()}).catch(()=>{wanted.current=false;setSound(false)})}
 function toggleSound(){if(wanted.current){wanted.current=false;setSound(false);fadeTo(0,()=>{if(!wanted.current)audio.current?.pause()})}else playSound()}
 useEffect(()=>{const pause=()=>{cancelAnimationFrame(fade.current);audio.current?.pause();setSound(false)};const visibility=()=>{if(document.hidden)pause();else if(wanted.current)playSound()};document.addEventListener('visibilitychange',visibility);window.addEventListener('pagehide',pause);return()=>{document.removeEventListener('visibilitychange',visibility);window.removeEventListener('pagehide',pause);cancelAnimationFrame(fade.current)}},[]);
 function reveal(){if(phase.current!=='opening')return;phase.current='open';if(timer.current)clearTimeout(timer.current);if(watchdog.current)clearTimeout(watchdog.current);opening.current?.pause();prefetchStory();if(!lean())setStorySrc(storyBlob.current.url||media+'story-'+tierRef.current+'.mp4');setStage('open');window.scrollTo(0,0)}
 function start(){if(phase.current!=='cover')return;phase.current='opening';trackInvitation('open');setStage('opening');setMenu(null);playSound();if(reducedMotion()||lean()){reveal();return}const v=opening.current;if(!v){reveal();return}const url=media+'opening-'+refineTier()+'.mp4';if(v.getAttribute('src')!==url)v.src=url;v.preload='auto';v.muted=true;v.play().catch(reveal);timer.current=setTimeout(()=>{if(v.currentTime<.05)reveal()},2500);watchdog.current=setTimeout(reveal,14000);}
 useEffect(()=>{if(stage!=='open')return;let raf=0;let last=0;const v=story.current;let bad=false;const update=()=>{raf=0;const el=film.current;if(!el)return;const r=el.getBoundingClientRect();const p=Math.max(0,Math.min(1,-r.top/Math.max(1,r.height-innerHeight)));const next=p>.65?'rings':p>.33?'hands':'rose';setPoster(prev=>prev===next?prev:next);if(v&&!bad&&v.readyState>=2&&!v.seeking&&Number.isFinite(v.duration)){const t=p*(v.duration-.08);if(Math.abs(v.currentTime-t)>.12&&performance.now()-last>90){last=performance.now();try{v.currentTime=t}catch{bad=true;setReady(false)}}}else if(v&&!bad&&v.seeking&&performance.now()-last>2500){last=performance.now();if(++slowSeeks.current>=3){bad=true;setReady(false);setStorySrc('')}}};const schedule=()=>{if(!raf)raf=requestAnimationFrame(update)};window.addEventListener('scroll',schedule,{passive:true});window.addEventListener('resize',schedule);v?.addEventListener('seeked',schedule);v?.addEventListener('loadeddata',schedule);schedule();return()=>{cancelAnimationFrame(raf);window.removeEventListener('scroll',schedule);window.removeEventListener('resize',schedule);v?.removeEventListener('seeked',schedule);v?.removeEventListener('loadeddata',schedule)}},[stage,tier]);
 const date=useMemo(()=>new Date(wedding.date),[]);
 const localizedGuest=personal?.names[lang]||guest;
 const greet=personal?.greetings[lang]||(localizedGuest?d.dearName.replace('{name}',localizedGuest):d.dear);
 const letter=personal?.texts[lang]||personal?.text||published[lang]||d.letter;
 const {dateLabel,month,weekdays}=useMemo(()=>{const wd=new Intl.DateTimeFormat(locale[lang],{weekday:'short',timeZone:'UTC'});return {dateLabel:new Intl.DateTimeFormat(locale[lang],{day:'numeric',month:'long',year:'numeric',timeZone:'Asia/Bishkek'}).format(date),month:new Intl.DateTimeFormat(locale[lang],{month:'long',year:'numeric',timeZone:'Asia/Bishkek'}).format(date),weekdays:Array.from({length:7},(_,i)=>wd.format(new Date(Date.UTC(2027,7,2+i))))}},[lang,date]);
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
   if(!personalId&&result.uuid)write(replyKey.current,JSON.stringify({id:result.uuid,reply:saved}));
  }catch{setSaveError(true)}finally{setSaving(false);requestLock.current=false}
 }
 function calendar(){const content=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Sakinah//S3//EN','BEGIN:VEVENT','UID:s3-wedding-20270814@sakinah.day','DTSTAMP:20261221T120000Z','DTSTART:20270814T110000Z','DTEND:20270814T150000Z','SUMMARY:'+groom+' & '+bride,'LOCATION:Ала-Тоо, Бишкек','END:VEVENT','END:VCALENDAR'].join('\r\n');const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([content],{type:'text/calendar;charset=utf-8'}));a.download='sakinah-wedding.ics';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
 return <main className={'shell '+tier} data-stage={stage} data-quality={tier}>
 <audio ref={audio} src={media+'music.m4a'} preload="none" loop/>
 <header className="top">
 <button type="button" className="pill lang-pill" aria-label={d.language} aria-haspopup="dialog" aria-expanded={menu==='language'} onClick={()=>setMenu(menu==='language'?null:'language')}>{lang.toUpperCase()} <svg viewBox="0 0 12 12" aria-hidden="true"><path d="m2.5 4.5 3.5 3 3.5-3"/></svg></button>
 <div className="header-spacer"/>
 {stage==='open'&&<a className="pill rsvp-shortcut" href="#rsvp" onClick={e=>{e.preventDefault();setMenu(null);const target=document.getElementById('rsvp');target?.focus({preventScroll:true});target?.scrollIntoView({block:'start',behavior:reducedMotion()?'auto':'smooth'})}}>{rsvpLabel[lang]}</a>}
 {stage!=='cover'&&<button type="button" className="pill sound-pill" aria-pressed={sound} aria-label={sound?d.soundOff:d.soundOn} onClick={toggleSound}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 10h4l5-4v12l-5-4H4z"/>{sound?<path d="M16 9a4.5 4.5 0 0 1 0 6m2-8a7.5 7.5 0 0 1 0 10"/>:<path d="m16.5 10 4 4m0-4-4 4"/>}</svg></button>}
 </header>
 <DemoActions lang={lang}/>
 {menu&&<div className="shade" onClick={()=>setMenu(null)} onKeyDown={e=>{if(e.key==='Escape')setMenu(null)}}><aside className="menu choice-menu" role="dialog" aria-modal="true" aria-label={d.language} onClick={e=>e.stopPropagation()}><button className="close" aria-label={d.close} onClick={()=>setMenu(null)}>×</button><h2>{d.language}</h2><div className="languages">{languageOrder.map(l=><button key={l} aria-pressed={lang===l} onClick={()=>changeLang(l)}>{labels[langs.indexOf(l)]}<span>{lang===l?'✓':''}</span></button>)}</div></aside></div>}
 {stage!=='open'?<section className={'cover '+(stage==='opening'?'playing':'')}>
 <div className="cover-image"/><video ref={opening} className="opening" playsInline muted preload="none" poster={media+'cover.webp'} onEnded={reveal} onError={()=>phase.current==='opening'&&reveal()} onWaiting={()=>{if(phase.current==='opening'&&opening.current&&opening.current.currentTime>.05){if(timer.current)clearTimeout(timer.current);timer.current=setTimeout(reveal,3500)}}} onPlaying={()=>{if(timer.current)clearTimeout(timer.current);if(phase.current==='opening')prefetchStory()}}/>
 {stage==='cover'?<><div className={'cover-text '+(greet.length>52?'long-greet':'')}><h1>{greet}</h1><p>{d.invite}</p><div className="cover-couple">{groom} <i>&</i> {bride}</div></div><button aria-label={d.open} className="seal" onClick={start}><span className="seal-caption">{d.open}</span></button><div className="cover-bottom"><div className="date-line">14 · 08 · 2027</div></div></>:<button className="skip" onClick={reveal}>{d.skip} →</button>}
 </section>:<div className="invitation">
 <section className="film" ref={film}>
 <div className="film-bg"><div className="film-poster" style={{backgroundImage:'url('+media+poster+'.webp)'}}/>{!reducedMotion()&&storySrc&&<video key={tier} ref={story} muted playsInline preload="auto" src={storySrc} className={ready?'story ready':'story'} onLoadedData={()=>setReady(true)} onError={()=>{setReady(false);if(storySrc.startsWith('blob:')&&!directRetry.current){directRetry.current=true;URL.revokeObjectURL(storySrc);setStorySrc(media+'story-'+tier+'.mp4')}}}/>}<div className="film-shade"/></div>
 <div className="film-content"><section className="hero"><div className="hero-frame"><p className="hero-greeting">{greet}</p><p className="eyebrow">{d.invite}</p><h1>{groom}<span>&</span>{bride}</h1><p className="hero-date">14 — 08 — 2027</p></div><a className="scroll" href="#letter">{d.scroll}<span>↓</span></a></section>
 <Card id="letter" cls="letter"><p className="greeting">{greet}</p><h2>{d.invite}</h2><p className="invitation-copy">{letter}</p><div className="signature">{groom} & {bride}</div></Card>
 <Card id="date" cls="date-card"><h2>{d.date}</h2><div className="date-big">14<span> / 08</span></div><p className="date-caption">{dateLabel} · 17:00</p><div className="calendar"><div className="month">{month}</div><div className="calendar-grid">{weekdays.map((x,i)=><span key={'w'+i} className="weekday">{x}</span>)}{Array.from({length:6},(_,i)=><span key={'e'+i}/>)}{Array.from({length:31},(_,i)=><span key={i} className={i===13?'marked':''}>{i+1}</span>)}</div></div><button className="solid" onClick={calendar}>{d.calendar}</button></Card>
 <Card id="countdown" cls="countdown"><h2>{d.countdown}</h2><Countdown target={date.getTime()} labels={countLabels}/></Card>
 <div className="details">
 <Card id="program"><h2>{d.program}</h2><div className="timeline">{wedding.times.map((v,i)=><div key={v}><time>{v}</time><span className="node"/><p>{[d.welcome,d.ceremony,d.dinner,d.celebration,d.end][i]}</p></div>)}</div></Card>
 
 <Card id="venue"><h2>{d.venue}</h2><p className="sub">{d.restaurant}</p><div className="venue-name">«{wedding.venue}»</div><p>{wedding.address[lang]}</p><a className="map-action" href={wedding.map} target="_blank" rel="noreferrer" aria-label={d.map}><span className="map-label"><span className="map-circle"><img src={media+'2gis.webp'} alt=""/></span><span className="map-text">{d.map}</span><span aria-hidden="true">↗</span></span></a></Card>
 <Card id="dress"><h2>{d.dress}</h2><p>{d.dressText}</p><div className="swatches">{wedding.colors.map(c=><span key={c} style={{background:c}}/>)}</div></Card>
 <Card id="rsvp" cls="rsvp"><h2>{d.rsvp}</h2><p className="sub">{d.deadline}</p>{personalLoad!=='ready'?<p role="status">{personalLoad==='loading'?statusText[lang].sending:statusText[lang].personalError}</p>:reply?<div className="confirmed" role="status"><span className="check">✓</span><h3>{d.thanks}</h3><p>{reply.attend==='yes'?d.wait.replace('{n}',String(reply.people)):d.declined}</p><button className="outline" onClick={()=>{setName(reply.name);setAttend(reply.attend);setCount(reply.people||1);setNote(reply.note);setSaveError(false);setReply(null)}}>{d.edit}</button></div>:<form onSubmit={submit}><label className="field">{d.name}<input value={name} onChange={e=>setName(e.target.value)} required maxLength={120} autoComplete="name" readOnly={!!personalId}/></label><fieldset><legend className="sr-only">{d.rsvp}</legend>{(['yes','no'] as const).map(a=><label key={a} className={'choice '+(attend===a?'selected':'')}><input type="radio" name="attendance" required checked={attend===a} onChange={()=>{setAttend(a);setNote('')}}/>{d[a]}</label>)}</fieldset>{attend==='yes'&&<div className="people"><span>{d.people}</span><div><button type="button" aria-label="−" disabled={count<=1} onClick={()=>setCount(c=>Math.max(1,c-1))}>−</button><output>{count}</output><button type="button" aria-label="+" disabled={count>=20} onClick={()=>setCount(c=>Math.min(20,c+1))}>+</button></div></div>}{attend&&<label className="field">{attend==='yes'?d.wish:d.reason}<textarea value={note} onChange={e=>setNote(e.target.value)} rows={3} maxLength={500}/></label>}<button className="solid" type="submit" disabled={saving}>{saving?statusText[lang].sending:d.submit}</button>{saveError&&<p role="alert" className="form-error">{statusText[lang].error}</p>}</form>}</Card>
 <footer className="finale"><div className="finale-card"><span className="ornament">❧</span><h2>{d.final}</h2><div className="signature">{groom} & {bride}</div></div></footer>
 </div></div></section></div>}
 </main>
}
