// S2: what the finger does on the pages. Seconds of the video.
exports.base='http://localhost:4173';
exports.url=l=>`/?lang=${l}`;
exports.css=`.topbar,.demo-bar,.playfilm,.cue,.seal__hand,#skip,#film-line,#film-pause,#film-more,.encore,.locket__hint,.footer,#act-rsvp-hint{visibility:hidden!important}.tale__marks{display:none!important}*:focus,*:focus-visible{outline:0!important}#rsvp{translate:0 106px}#rsvp-msg{height:44px!important;min-height:0!important}#cut{display:none!important}`;
exports.ready=async(p,wait,sleep)=>{await wait('seal',()=>document.documentElement.dataset.gold==='1'&&document.getElementById('opening-video').readyState>=3&&document.fonts.status==='loaded');await sleep(1500);
 await p.evaluate(()=>{const f=()=>{const s=window.__s2,g=s&&s.garden,k=window.__sharp||2;if(s)s.view.sharp=k;if(g){g.fixed=true;g.scale=k}requestAnimationFrame(f)};f();Object.defineProperty(window.__s2.view,'frame',{get:()=>0,set(){}})})};
exports.rate=[[1.15,4.35,1.65]];
const page=n=>`document.querySelector('.tale__mark[data-page="${n}"]')?.click()`;
const GUEST={ky:'Айгүл Асанова',ru:'Ольга Смирнова',kk:'Әсел Нұрланова',uz:'Dilnoza Karimova',tr:'Ayşe Yılmaz',en:'Emma Wilson'};
const fill=`(()=>{const GUEST_=${JSON.stringify(GUEST)};const e=document.getElementById('rsvp-name'),g=GUEST_[document.documentElement.lang.slice(0,2)]||GUEST_.en;Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(e,g);e.dispatchEvent(new Event('input',{bubbles:true}))})()`;
exports.acts=[[17.0,fill],[1.02,()=>document.getElementById('seal').click()],[8.0,page(2)],[8.6,page(3)],
 [21.17,()=>document.getElementById('rsvp-yes').click()],
 [22.24,()=>document.querySelector('#rsvp form').requestSubmit()],
 [24.5,()=>{document.getElementById('rsvp').style.visibility='hidden'}]];
exports.stops=[{t:6.93,to:0},{t:9.33,to:1,d:1.2,creep:30},{t:12.93,to:2,d:1.3,creep:14},{t:14.78,to:3,d:1.3,creep:40},{t:17.28,to:4,d:1.4,creep:30},{t:19.38,to:6,d:1.2},{t:23.8,to:7,d:1.3}];
exports.where=i=>{let y=window.__s2.film.places[i];return [scrollY,y]};
