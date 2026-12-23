import {locale,type Lang} from './config.ts';

/**
 * Chrome on many devices does not know Kyrgyz, Kazakh and Uzbek: it writes "2027 M08 14" or switches to English.
 * These are the words that the other browsers show, so that every guest reads the same date. Weekdays go without
 * their dots: seven of them share the width of a small phone.
 */
const own:Partial<Record<Lang,{months:string;week:string;day(d:number,m:string,y:number):string}>>={
 ky:{months:'январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь',week:'дүй шейш шарш бейш жума ишм жек',day:(d,m,y)=>`${y}-ж., ${d}-${m}`},
 kk:{months:'қаңтар ақпан наурыз сәуір мамыр маусым шілде тамыз қыркүйек қазан қараша желтоқсан',week:'дс сс ср бс жм сб жс',day:(d,m,y)=>`${y} ж. ${d} ${m}`},
 uz:{months:'yanvar fevral mart aprel may iyun iyul avgust sentabr oktabr noyabr dekabr',week:'Dush Sesh Chor Pay Jum Shan Yak',day:(d,m,y)=>`${d}-${m}, ${y}`},
};

/** The day of the wedding in Bishkek, its month and the weekdays from Monday, in the language of the guest. */
export function weddingDates(lang:Lang,date:Date){
 const mine=own[lang],timeZone='Asia/Bishkek';
 if(mine){
  const [y,m,d]=new Intl.DateTimeFormat('en-CA',{year:'numeric',month:'2-digit',day:'2-digit',timeZone}).formatToParts(date).filter(p=>p.type!=='literal').map(p=>+p.value),name=mine.months.split(' ')[m-1];
  return {dateLabel:mine.day(d,name,y),month:name+', '+y,weekdays:mine.week.split(' ')};
 }
 const week=new Intl.DateTimeFormat(locale[lang],{weekday:'short',timeZone:'UTC'});
 return {
  dateLabel:new Intl.DateTimeFormat(locale[lang],{day:'numeric',month:'long',year:'numeric',timeZone}).format(date),
  month:new Intl.DateTimeFormat(locale[lang],{month:'long',year:'numeric',timeZone}).format(date),
  weekdays:Array.from({length:7},(_,i)=>week.format(new Date(Date.UTC(2027,7,2+i)))),
 };
}
