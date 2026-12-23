import {wedding,type Lang} from './config.ts';

/** The wedding as a calendar event. Everything comes from config.ts, nothing to change here in a copy. */
const word:Record<Lang,string>={ky:'Үйлөнүү тою',ru:'Свадьба',kk:'Үйлену тойы',uz:'Nikoh to‘yi',tr:'Düğün',en:'Wedding'};
const stamp=(iso:string)=>new Date(iso).toISOString().replace(/[-:]/g,'').replace(/\.\d{3}/,'');
const event=(lang:Lang)=>({title:wedding.names[lang].join(' & ')+' · '+word[lang],place:wedding.venue+', '+wedding.address[lang],start:stamp(wedding.date),end:stamp(wedding.end)});

function googleCalendar(lang:Lang){
 const e=event(lang);
 return 'https://calendar.google.com/calendar/render?'+new URLSearchParams({action:'TEMPLATE',text:e.title,dates:e.start+'/'+e.end,location:e.place,details:wedding.map});
}

// iPhone, iPad and Safari on a Mac (an iPad says it is a Mac) take the file straight into their own
// calendar. Huawei phones without Google have only their own calendar, which reads the same file.
const readsFiles=(agent:string)=>/iPhone|iPad|iPod/.test(agent)||(/Macintosh/.test(agent)&&!/Chrome|Firefox/.test(agent))||(/HMSCore|HarmonyOS|HuaweiBrowser/.test(agent)&&!/GMSCore/.test(agent));

/** One button for every guest: it opens the calendar that this device really has. */
export const calendarLink=(lang:Lang,agent:string)=>readsFiles(agent)?'/calendar/'+lang+'.ics':googleCalendar(lang);

const safe=(text:string)=>text.replace(/[\\;,]/g,'\\$&');
// The standard asks for lines of at most 75 bytes; a longer one continues after a space.
const fold=(line:string)=>line.replace(/.{35}(?=.)/gu,'$&\r\n ');

export function calendarFile(lang:Lang,site:string){
 const e=event(lang);
 return ['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Sakinah//'+site+'//EN','CALSCALE:GREGORIAN','METHOD:PUBLISH','BEGIN:VEVENT','UID:wedding-'+site+'-'+e.start+'@sakinah.day','DTSTAMP:'+e.start,'DTSTART:'+e.start,'DTEND:'+e.end,'SUMMARY:'+safe(e.title),'LOCATION:'+safe(e.place),'URL:'+wedding.map,'END:VEVENT','END:VCALENDAR'].map(line=>fold(line)+'\r\n').join('');
}
