// Runs before the first paint; layout.tsx puts it into the page itself. Plain old JavaScript on purpose.
(function(w,d,n){
 var p=new URLSearchParams(location.search),c=n.connection||{},root=d.documentElement,W=w.s3Words;
 function saved(k){try{return localStorage.getItem(k)}catch(e){}}
 function clean(v,max){v=(v||'').trim();return v&&v.length<=max&&!/[<>\u0000-\u001f\u007f-\u009f]/.test(v)?v:''}
 // On a slow connection the button is visible before the code is here: remember the tap and show that it was heard.
 w.addEventListener('click',function(e){if(!w.s3Tap&&e.target.closest&&e.target.closest('.seal')){w.s3Tap=1;root.setAttribute('data-tapped','')}},true);
 var lang=p.get('lang')||saved('s3.lang');if(!W[lang])lang='ky';root.lang=lang;
 // Only the letters of this language, only a picture that suits this connection.
 var level=p.get('net')||{light:1,lite:1,medium:2,high:3,ultra:3}[p.get('quality')||p.get('q')],weak=level?level==1:c.saveData||/2g|3g/.test(c.effectiveType||'')||c.downlink>0&&c.downlink<1.5||n.deviceMemory<=1;
 var f=d.createElement('link');f.rel='preload';f.as='font';f.type='font/woff2';f.crossOrigin='';f.href='/fonts/cormorant-'+(W[lang][5]?'lat':'cyr')+'.woff2';d.head.appendChild(f);
 // The code of the page has not arrived (a broken line): the page starts again by itself, no more than three times.
 w.s3Again=function(){
  try{var k='s3.again',c=+sessionStorage.getItem(k)||0;if(c<3){sessionStorage.setItem(k,c+1);setTimeout(function(){location.reload()},1200*(c+1))}}catch(e){}
 };
 // The words appear in their own letters and do not blink; whoever has a very slow line waits no more than 0.8 s.
 function ink(){root.classList.remove('wait')}
 root.classList.add('wait');setTimeout(ink,800);
 w.s3Cover=function(){
  var i=d.querySelector('.cover-image img'),s=i&&i.previousElementSibling,u='/media/cover'+(weak?'-s':'');
  if(!i||i.getAttribute('src'))return;
  i.onerror=function(){i.onerror=null;s.remove()};s.setAttribute('srcset',u+'.avif');i.setAttribute('src',u+'.webp');
 };
 // The page is built in Kyrgyz; other languages and the name of the guest do not wait for the code either.
 w.s3Text=function(){
  var t=W[lang],h=d.querySelector('.cover-text h1'),who=clean(p.get('guest_'+lang),120)||clean(p.get('guest'),120),own=clean(p.get('guest_greet_'+lang),160);
  try{d.fonts.load('20px "Cormorant '+(W[lang][5]?'L':'C')+'"',t[2]).then(ink,ink)}catch(e){ink()}
  if(!h)return;var hello=own||(who?t[1].replace('{name}',function(){return who}):t[0]);
  if(hello!==W.ky[0]){h.textContent=hello;if(hello.length>52)h.parentNode.className+=' long-greet'}
  if(lang==='ky')return;
  h.nextElementSibling.textContent=t[2];d.querySelector('.seal-caption').textContent=t[3];d.querySelector('.seal').setAttribute('aria-label',t[3]);
  var b=d.querySelector('.cover-couple');b.firstChild.data=t[4][0];b.lastChild.data=t[4][1];d.querySelector('.lang-pill').firstChild.data=lang.toUpperCase();
 };
})(window,document,navigator);
