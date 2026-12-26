// S1: what the finger does on the pages. Seconds of the video.
exports.base='http://localhost:3101';
exports.url=l=>`/?lang=${l}&mode=manual&quality=ultra&gl=1`;
exports.css=`.lang-btn,.rsvp-shortcut,.music-btn,.order-btn,.quality-btn,.film-skip-intro,.film-cue,.film-tap,.movie-ui,.movie-card,[data-movie-start]{visibility:hidden!important}*:focus,*:focus-visible{outline:0!important}#rsvp-note{height:44px!important;min-height:0!important}.rsvp-section form>*{margin-top:18px!important}`;
exports.ready=async(p,wait,sleep)=>{await wait('seal',()=>!!document.querySelector('.film-greet.is-on')&&document.fonts.status==='loaded');await sleep(4000)};
exports.rate=[[1.15,4.35,2.3]];
const GUEST={ky:'Айгүл Асанова',ru:'Ольга Смирнова',kk:'Әсел Нұрланова',uz:'Dilnoza Karimova',tr:'Ayşe Yılmaz',en:'Emma Wilson'};
const fill=`(()=>{const GUEST_=${JSON.stringify(GUEST)};const e=document.getElementById('rsvp-name'),g=GUEST_[document.documentElement.lang.slice(0,2)]||GUEST_.en;Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(e,g);e.dispatchEvent(new Event('input',{bubbles:true}))})()`;
exports.acts=[[17.0,fill],[1.02,()=>document.querySelector('.film-seal').click()],
 [21.17,()=>document.querySelector('.rsvp-option').click()],
 [22.24,()=>{const f=document.querySelector('.rsvp-section form');f&&f.requestSubmit()}]];
// place of a scene: 0 it stands, 1 it is read, 2 it is gone
exports.stops=[{t:6.93,to:['calendar',.95],creep:14},{t:9.33,to:['program',.55],creep:60},{t:12.93,to:['venue',.13],creep:40,d:1.2},{t:14.78,to:['venue',.95],creep:14,d:1.5},{t:17.28,to:['countdown',.75],creep:14},{t:19.38,to:['rsvp',0]},{t:23.8,to:['end',0],d:1.3}];
exports.where=to=>{const [name,k]=to,H=innerHeight,max=document.documentElement.scrollHeight-H;if(name==='end')return [scrollY,max];
 const el=document.querySelector(`[data-scene="${name}"]`),r=el.getBoundingClientRect(),top=r.top+scrollY,exit=Number(el.dataset.exit||0)*H,hold=r.height-H-exit;
 if(name==='rsvp'){const y=document.querySelector('.rsvp-option').getBoundingClientRect();return [scrollY,y.top+scrollY+y.height/2-H*.57]}
 return [scrollY,top+k*hold]};
