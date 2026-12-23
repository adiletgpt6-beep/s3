import {test} from 'node:test';
import assert from 'node:assert/strict';
import {langs} from '../app/config.ts';
import {calendarFile,calendarLink} from '../app/event.ts';

const chrome=(system:string,more='')=>`Mozilla/5.0 (${system}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 ${more}Safari/537.36`;
const safari=(system:string,more='')=>`Mozilla/5.0 (${system}) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 ${more}Safari/604.1`;

test('one button: devices with a calendar of their own take the file',()=>{
 for(const agent of [safari('iPhone; CPU iPhone OS 18_5 like Mac OS X','Mobile/15E148 '),safari('Macintosh; Intel Mac OS X 10_15_7'),chrome('Linux; Android 10; JNY-LX1; HMSCore 6.15.0.312','HuaweiBrowser/15.0.4.312 Mobile ')])
  assert.equal(calendarLink('ru',agent),'/calendar/ru.ics',agent);
});
test('one button: all others open Google Calendar with the wedding filled in',()=>{
 for(const agent of [chrome('Linux; Android 10; K','Mobile '),chrome('Linux; Android 10; MAR-LX1M; HMSCore 6.15.0.312; GMSCore 22.26.15','HuaweiBrowser/15.0.4.312 Mobile '),chrome('Macintosh; Intel Mac OS X 10_15_7'),chrome('Windows NT 10.0; Win64; x64')]){
  const link=new URL(calendarLink('ru',agent));
  assert.equal(link.host,'calendar.google.com');
  assert.equal(link.searchParams.get('dates'),'20270814T110000Z/20270814T150000Z');
  assert.equal(link.searchParams.get('text'),'Нурбек & Арууке · Свадьба');
 }
});
test('the file keeps to the standard in every language',()=>{
 for(const lang of langs){
  const file=calendarFile(lang,'s3');
  assert.ok(file.includes('DTSTART:20270814T110000Z\r\n')&&file.endsWith('END:VCALENDAR\r\n'));
  for(const line of file.split('\r\n'))assert.ok(new TextEncoder().encode(line).length<=75,line);
 }
});
