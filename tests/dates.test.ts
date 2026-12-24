import {test} from 'node:test';
import assert from 'node:assert/strict';
import {langs,locale,wedding} from '../app/config.ts';
import {weddingDates} from '../app/dates.ts';

// Node knows every language, so it shows what a browser with all the words would write.
test('the date is written as a browser that knows the language writes it',()=>{
 for(const lang of langs)for(const iso of [wedding.date,'2026-01-31T23:30:00+06:00','2028-12-01T00:10:00+06:00']){
  const date=new Date(iso),say=(o:Intl.DateTimeFormatOptions)=>new Intl.DateTimeFormat(locale[lang],{timeZone:'Asia/Bishkek',...o}).format(date),{dateLabel,month,weekdays}=weddingDates(lang,date);
  assert.equal(dateLabel,say({day:'numeric',month:'long',year:'numeric'}),lang+' '+iso);
  assert.ok(month.toLowerCase().includes(say({month:'long'}).toLowerCase()),lang+' '+month);
  assert.deepEqual(weekdays,Array.from({length:7},(_,i)=>new Intl.DateTimeFormat(locale[lang],{weekday:'short',timeZone:'UTC'}).format(new Date(Date.UTC(2027,7,2+i))).replace('.','')));
 }
});
test('nothing is asked of the browser: it may not know the language, and the answer is slow',()=>{
 const real=Intl.DateTimeFormat;
 Intl.DateTimeFormat=function(){throw Error('asked')} as unknown as typeof Intl.DateTimeFormat;
 try{for(const lang of langs)assert.match(weddingDates(lang,new Date(wedding.date)).dateLabel,/14/)}finally{Intl.DateTimeFormat=real}
});
test('every month of the year in every language',()=>{
 for(const lang of langs)for(let i=0;i<12;i++){
  const date=new Date(Date.UTC(2027,i,14,9)),say=(o:Intl.DateTimeFormatOptions)=>new Intl.DateTimeFormat(locale[lang],{timeZone:'Asia/Bishkek',...o}).format(date).replace(/\u00a0/g,' '),{dateLabel,month}=weddingDates(lang,date);
  assert.equal(dateLabel,say({day:'numeric',month:'long',year:'numeric'}));
  if(/ru|tr|en/.test(lang))assert.equal(month,say({month:'long',year:'numeric'}));
 }
});
