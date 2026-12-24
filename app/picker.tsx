import {useEffect,useState} from 'react';
import {dict,type Lang} from './config';
import {wished,type Level,type Part} from './quality';
/**
 * Quality by hand, only for the owner's link (/?mode=manual); guests never load this file. A choice is written into
 * the address and the invitation starts again from its cover, exactly as it would on such a phone and connection.
 */
export type QualityInfo={lang:Lang;level:{phone:Level;net:Level};played:Partial<Record<Part,string>>;auto?:{phone:Level;net:Level};mbps?:number};
type Words={phone:string;net:string;phones:[string,string,string];nets:[string,string,string];found:string;now:string;opening:string;film:string;none:string;hint:string;short:[string,string]};
const words:Record<Lang,Words>={
 ky:{phone:'Телефон',net:'Интернет',phones:['Начар','Орточо','Жакшы'],nets:['Начар','Орточо','Жакшы'],found:'Автоматтык тандоо',now:'Азыр',opening:'ачылышы',film:'тасма',none:'сүрөт',hint:'Тандоодон кийин чакыруу башынан ачылат.',short:['Авто','Өзүмдүкү']},
 ru:{phone:'Телефон',net:'Интернет',phones:['Слабый','Средний','Хороший'],nets:['Слабый','Средний','Хороший'],found:'Автоматический выбор',now:'Сейчас',opening:'открытие',film:'фильм',none:'картинка',hint:'После выбора приглашение начнётся сначала.',short:['Авто','Своё']},
 kk:{phone:'Телефон',net:'Интернет',phones:['Әлсіз','Орташа','Жақсы'],nets:['Әлсіз','Орташа','Жақсы'],found:'Автоматты таңдау',now:'Қазір',opening:'ашылуы',film:'фильм',none:'сурет',hint:'Таңдағаннан кейін шақыру басынан ашылады.',short:['Авто','Өзімдікі']},
 uz:{phone:'Telefon',net:'Internet',phones:['Kuchsiz','O‘rtacha','Yaxshi'],nets:['Sekin','O‘rtacha','Tez'],found:'Avtomatik tanlov',now:'Hozir',opening:'ochilish',film:'film',none:'rasm',hint:'Tanlangandan so‘ng taklifnoma boshidan ochiladi.',short:['Avto','O‘zimniki']},
 tr:{phone:'Telefon',net:'İnternet',phones:['Zayıf','Orta','İyi'],nets:['Yavaş','Orta','Hızlı'],found:'Otomatik seçim',now:'Şu an',opening:'açılış',film:'film',none:'resim',hint:'Seçimden sonra davetiye baştan açılır.',short:['Oto','Özel']},
 en:{phone:'Phone',net:'Internet',phones:['Weak','Average','Good'],nets:['Slow','Average','Fast'],found:'Automatic choice',now:'Now',opening:'opening',film:'film',none:'picture',hint:'After a choice the invitation starts from the beginning.',short:['Auto','Custom']},
};
const SIZE={lite:'360p',medium:'540p',ultra:'720p'} as Record<string,string>,KIND={av1:'AV1',hevc:'HEVC',h264:'H.264'} as Record<string,string>;
const LEVELS=[1,2,3] as const,NAME=['lite','medium','ultra'] as const;

export function Picker({lang,level,played,auto,mbps}:QualityInfo){
 const [open,setOpen]=useState(false),d=dict(lang),t=words[lang],ask=wished(new URLSearchParams(location.search)),whole=ask.phone&&ask.phone===ask.net?ask.phone:0,free=!ask.phone&&!ask.net;
 useEffect(()=>{if(!open)return;const key=(e:KeyboardEvent)=>{if(e.key==='Escape')setOpen(false)};addEventListener('keydown',key);return()=>removeEventListener('keydown',key)},[open]);
 const go=(set:{quality?:string;phone?:Level;net?:Level})=>{
  const u=new URL(location.href);['quality','q','phone','net'].forEach(k=>u.searchParams.delete(k));u.searchParams.set('mode','manual');
  Object.entries(set).forEach(([k,v])=>{if(v)u.searchParams.set(k,String(v))});u.hash='';location.replace(u);
 };
 const film=(s?:string)=>{if(!s)return t.none;const [size,kind]=s.split(' ');return SIZE[size]+' '+KIND[kind]};
 const row=(k:'phone'|'net',names:string[])=><div className="q-row"><span>{t[k]}</span><div>{LEVELS.map(n=><button key={n} type="button" aria-pressed={ask[k]===n} className={!ask[k]&&level[k]===n?'found':''} onClick={()=>go({phone:ask.phone,net:ask.net,[k]:ask[k]===n?undefined:n})}>{names[n-1]}</button>)}</div></div>;
 return <>
 <button type="button" className="pill quality-pill" aria-label={d.quality} aria-haspopup="dialog" aria-expanded={open} onClick={()=>setOpen(!open)}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h9m5 0h2M4 17h2m5 0h9"/><circle cx="15.500" cy="7" r="2.500"/><circle cx="8.500" cy="17" r="2.500"/></svg><span>{whole?d[NAME[whole-1]]:t.short[free?0:1]}</span></button>
 {open&&<div className="shade q-shade" onClick={()=>setOpen(false)}><aside className="menu choice-menu q-menu" role="dialog" aria-modal="true" aria-label={d.quality} onClick={e=>e.stopPropagation()}><button className="close" aria-label={d.close} onClick={()=>setOpen(false)}>×</button><h2>{d.quality}</h2>
 <div className="qualities"><button type="button" aria-pressed={free} onClick={()=>go({})}>{d.auto}<span>{free?'✓':''}</span></button>{LEVELS.map(n=><button key={n} type="button" aria-pressed={whole===n} onClick={()=>go({quality:NAME[n-1]})}>{d[NAME[n-1]]}<small>{SIZE[NAME[n-1]]}</small></button>)}</div>
 {row('phone',t.phones)}{row('net',t.nets)}
 <p className="q-info">{auto&&<>{t.found}: {t.phone.toLowerCase()} — {t.phones[auto.phone-1].toLowerCase()}, {t.net.toLowerCase()} — {t.nets[auto.net-1].toLowerCase()}{mbps?' ('+(mbps<10?mbps.toFixed(1):Math.round(mbps))+' Mbit/s)':''}.<br/></>}{t.now}: {t.opening} {film(played.opening)}, {t.film} {film(played.film)}.<br/>{t.hint}</p>
 </aside></div>}
 </>;
}
