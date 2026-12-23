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
test('no language is left to the browser that may not know it',()=>{
 const real=Intl.DateTimeFormat;
 // A browser without these languages: only the ones that every browser has.
 const poor=function(l:string,o:Intl.DateTimeFormatOptions){if(/^(ky|kk|uz)/.test(l))throw Error('unknown language '+l);return new real(l,o)} as unknown as typeof Intl.DateTimeFormat;
 Intl.DateTimeFormat=poor;
 try{for(const lang of langs)assert.match(weddingDates(lang,new Date(wedding.date)).dateLabel,/14/)}finally{Intl.DateTimeFormat=real}
});
