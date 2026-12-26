// S3: what the finger does on the pages. Seconds of the video.
exports.base='http://localhost:4351';
exports.url=l=>`/?lang=${l}`;
exports.css=`.bar,.demo-bar,.sound-pill,.top,.skip,.grain,.play-film,.hero .scroll,.hero-foot,.encore{display:none!important}*:focus,*:focus-visible{outline:0!important}`;
exports.ready=async(p,wait,sleep)=>{await wait('seal',()=>!!document.querySelector('button.seal')&&document.fonts.status==='loaded');await sleep(3000)};
exports.rate=[[1.15,4.35,1.9]];
const GUEST={ky:'Айгүл Асанова',ru:'Ольга Смирнова',kk:'Әсел Нұрланова',uz:'Dilnoza Karimova',tr:'Ayşe Yılmaz',en:'Emma Wilson'};
const fill=`(()=>{const GUEST_=${JSON.stringify(GUEST)};const e=document.querySelector('.rsvp input'),g=GUEST_[document.documentElement.lang.slice(0,2)]||GUEST_.en;Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(e,g);e.dispatchEvent(new Event('input',{bubbles:true}))})()`;
exports.acts=[[17.0,fill],[1.02,()=>document.querySelector('button.seal').click()],
 [21.17,()=>document.querySelector('.rsvp fieldset label').click()],
 [22.24,()=>document.querySelector('.rsvp form').requestSubmit()]];
exports.stops=[{t:9.33,to:['gem',.5],creep:12,d:1.6},{t:14.35,to:['venue',.55],creep:14,d:2.2},{t:19.38,to:['rsvp',0],d:1.3},{t:23.8,to:['end',0],d:1.3}];
exports.where=to=>{const [name,k]=to,H=innerHeight,max=document.documentElement.scrollHeight-H;if(name==='end')return [scrollY,max];
 const r=document.querySelector(`[data-scene="${name}"]`).getBoundingClientRect(),top=r.top+scrollY;
 if(name==='rsvp'){const y=document.querySelector('.rsvp fieldset label').getBoundingClientRect();return [scrollY,y.top+scrollY+y.height/2-H*.74]}
 return [scrollY,top+k*(r.height-H)]};
