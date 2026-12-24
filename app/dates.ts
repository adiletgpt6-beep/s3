import type {Lang} from './config.ts';

/**
 * Chrome on many devices does not know Kyrgyz, Kazakh and Uzbek: it writes "2027 M08 14" or switches to English.
 * These are the words that the other browsers show, so that every guest reads the same date. Weekdays go without
 * their dots: seven of them share the width of a small phone. The other languages stand here too: asking the browser
 * costs a weak phone a tenth of a second, exactly when the first screen should come to life.
 */
const words:Record<Lang,{months:string;of?:string;week:string;day(d:number,m:string,y:number):string;month?(m:string,y:number):string}>={
 ky:{months:'январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь',week:'дүй шейш шарш бейш жума ишм жек',day:(d,m,y)=>`${y}-ж., ${d}-${m}`},
 ru:{months:'январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь',of:'января февраля марта апреля мая июня июля августа сентября октября ноября декабря',week:'пн вт ср чт пт сб вс',day:(d,m,y)=>`${d} ${m} ${y} г.`,month:(m,y)=>`${m} ${y} г.`},
 kk:{months:'қаңтар ақпан наурыз сәуір мамыр маусым шілде тамыз қыркүйек қазан қараша желтоқсан',week:'дс сс ср бс жм сб жс',day:(d,m,y)=>`${y} ж. ${d} ${m}`},
 uz:{months:'yanvar fevral mart aprel may iyun iyul avgust sentabr oktabr noyabr dekabr',week:'Dush Sesh Chor Pay Jum Shan Yak',day:(d,m,y)=>`${d}-${m}, ${y}`},
 tr:{months:'Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık',week:'Pzt Sal Çar Per Cum Cmt Paz',day:(d,m,y)=>`${d} ${m} ${y}`,month:(m,y)=>`${m} ${y}`},
 en:{months:'January February March April May June July August September October November December',week:'Mon Tue Wed Thu Fri Sat Sun',day:(d,m,y)=>`${d} ${m} ${y}`,month:(m,y)=>`${m} ${y}`},
};

/** The day of the wedding in Bishkek (six hours ahead of UTC all year round), its month and the weekdays from Monday, in the language of the guest. */
export function weddingDates(lang:Lang,date:Date){
 const w=words[lang],there=new Date(date.getTime()+6*36e5),y=there.getUTCFullYear(),m=there.getUTCMonth(),name=w.months.split(' ')[m];
 return {dateLabel:w.day(there.getUTCDate(),w.of?.split(' ')[m]??name,y),month:w.month?.(name,y)??name+', '+y,weekdays:w.week.split(' ')};
}
