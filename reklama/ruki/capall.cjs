// the caption of the hands ad in every language : cap_LANG.png (dark green, for the light hall)
const {chromium}=require('playwright'),fs=require('fs');
const T={ru:'Самое красивое<br>приглашение на свадьбу',kk:'Мен көрген ең әдемі<br>тойға шақыру',uz:'Men ko‘rgan eng chiroyli<br>to‘y taklifnomasi',tr:'Gördüğüm en güzel<br>düğün davetiyesi',en:'The most beautiful<br>wedding invitation'};
const b64=f=>fs.readFileSync(process.env.AD+'/tex/f/'+f).toString('base64');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:420}});
for(const l in T){await p.setContent(`<style>@font-face{font-family:C;src:url(data:font/ttf;base64,${b64('CormorantGaramond_600SemiBold.ttf')})}body{margin:0;background:transparent;width:1080px}div{font:600 86px/1.12 C;color:#0c3a29;-webkit-text-stroke:1.8px #0c3a29;text-align:center;white-space:nowrap;padding:60px 0;text-shadow:0 0 14px rgba(255,250,238,.95),0 0 40px rgba(255,248,232,.9)}span{font-size:66px;letter-spacing:2px}</style><div><p style="margin:0;display:inline-block">${T[l]} <span>🥹💍❤️</span></p></div>`);
await p.evaluate(()=>document.fonts.ready);
await p.evaluate(()=>{const d=document.querySelector('div'),q=document.querySelector('p');let s=86;while(q.offsetWidth>950&&s>50){s--;d.style.fontSize=s+'px';document.querySelector('span').style.fontSize=s*.77+'px'}document.title=s});console.log(l,await p.title());
await p.screenshot({path:`cap_${l}.png`,omitBackground:true})}await b.close()})()
