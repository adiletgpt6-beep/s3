import {test} from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,readFileSync,statSync} from 'node:fs';
import {wedding} from '../app/config.ts';
import {chooseFilm,KNOWN,linkMbps,netLevel,phoneLevel,prefersNativeVideo,TIERS,wished,WEIGHT,type Codec,type Env,type Level,type Part} from '../app/quality.ts';

const strongAndroid:Env={reducedMotion:false,cores:8,memory:8,dpr:2.75};
const strongIphone:Env={reducedMotion:false,cores:6,ios:true,dpr:3,screenMin:393};
const midPhone:Env={reducedMotion:false,cores:8,memory:4,dpr:2};
const weakPhone:Env={reducedMotion:false,cores:4,memory:2,dpr:1.5};
const file=(f:string)=>new URL('../public/'+f,import.meta.url),kb=(f:string)=>statSync(file(f)).size/1024;

test('the phone is judged by its papers and by a small calculation',()=>{
 assert.equal(phoneLevel(strongAndroid),3);
 assert.equal(phoneLevel(strongIphone),3);
 assert.equal(phoneLevel({...strongIphone,screenMin:375}),2);
 assert.equal(phoneLevel(midPhone),2);
 assert.equal(phoneLevel(weakPhone),1);
 assert.equal(phoneLevel({reducedMotion:false,cores:2}),1);
 assert.equal(phoneLevel({...strongAndroid,reducedMotion:true}),1);
 // Eight slow cores with 4 GB: average on paper, weak in fact. An older small iPhone: average on paper, strong in fact.
 assert.equal(phoneLevel({...midPhone,bench:25}),1);
 assert.equal(phoneLevel({...midPhone,bench:12}),2);
 assert.equal(phoneLevel({...strongIphone,dpr:2,screenMin:414,bench:5}),3);
 // A busy moment does not turn the best phone into the weakest one, a fast processor does not add memory.
 assert.equal(phoneLevel({...strongAndroid,bench:30}),2);
 assert.equal(phoneLevel({...weakPhone,bench:4}),1);
});

test('the connection is judged by what has been measured, then by what the browser says',()=>{
 const net=(e:Partial<Env>)=>netLevel({reducedMotion:false,...e});
 assert.equal(net({effectiveType:'4g',downlink:10}),3);
 assert.equal(net({effectiveType:'4g',downlink:3}),2);
 assert.equal(net({effectiveType:'4g',downlink:1.2}),1);
 assert.equal(net({effectiveType:'3g',downlink:9}),1);
 assert.equal(net({effectiveType:'2g'}),1);
 assert.equal(net({}),3);
 assert.equal(net({mbps:.6}),1);
 assert.equal(net({mbps:3}),2);
 assert.equal(net({mbps:20}),3);
 assert.equal(net({mbps:20,effectiveType:'3g'}),3);
 assert.equal(net({mbps:.6,effectiveType:'4g',downlink:10}),1);
 assert.equal(net({mbps:50,saveData:true}),1);
});

test('the film is the sharpest one that arrives in time',()=>{
 const av1={codec:'av1',hard:true} as const,soft={codec:'av1',hard:false} as const,old={codec:'h264',hard:true} as const;
 assert.deepEqual(chooseFilm('film',3,3,50,av1),{tier:'ultra',codec:'av1'});
 assert.deepEqual(chooseFilm('film',3,3,undefined,av1),{tier:'ultra',codec:'av1'});
 assert.deepEqual(chooseFilm('film',3,2,3,av1),{tier:'medium',codec:'av1'});
 assert.deepEqual(chooseFilm('film',3,2,3,old),{tier:'medium',codec:'h264'});
 // The old format is twice as heavy: on the same line it is chosen a size smaller.
 assert.deepEqual(chooseFilm('film',3,2,2,av1),{tier:'medium',codec:'av1'});
 assert.deepEqual(chooseFilm('film',3,2,2,old),{tier:'lite',codec:'h264'});
 assert.deepEqual(chooseFilm('film',3,1,1,av1),{tier:'lite',codec:'av1'});
 // A weak phone gets no more than 540p, and without a video chip for the new format the old one.
 assert.deepEqual(chooseFilm('film',1,3,50,av1),{tier:'medium',codec:'av1'});
 assert.deepEqual(chooseFilm('film',1,3,50,soft),{tier:'medium',codec:'h264'});
 assert.deepEqual(chooseFilm('film',2,3,50,soft),{tier:'ultra',codec:'av1'});
 for(const part of ['opening','film'] as Part[])for(const phone of [1,2,3] as Level[])for(const best of [av1,soft,old]){
  let last=0;
  for(const mbps of [.1,.5,1,2,4,8,16,64]){
   const net=netLevel({reducedMotion:false,mbps}),c=chooseFilm(part,phone,net,mbps,best),l=TIERS.indexOf(c.tier);
   assert.ok(l>=last,'a faster line never gives a worse film');last=l;
   if(l)assert.ok(WEIGHT[part][c.codec][l]*8.2/1000/mbps<=6.5,`${part} ${c.tier} ${c.codec} is late at ${mbps} Mbit/s`);
  }
 }
});

test('levels asked for in the address',()=>{
 const w=(q:string)=>wished(new URLSearchParams(q));
 assert.deepEqual(w(''),{phone:undefined,net:undefined});
 assert.deepEqual(w('mode=manual'),{phone:undefined,net:undefined});
 assert.deepEqual(w('mode=manual&quality=lite'),{phone:1,net:1});
 assert.deepEqual(w('q=ultra'),{phone:3,net:3});
 assert.deepEqual(w('quality=medium&net=1'),{phone:2,net:1});
 assert.deepEqual(w('phone=1&net=3'),{phone:1,net:3});
 assert.deepEqual(w('phone=7&net=x&quality=best'),{phone:undefined,net:undefined});
});

test('WebKit detection for native video',()=>{
 assert.equal(prefersNativeVideo('Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/131 Mobile/15E148 Safari/604.1'),true);
 assert.equal(prefersNativeVideo('Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Mobile Safari/537.36'),false);
});

test('link speed counts parallel downloads once and skips gaps',()=>{
 // 2 x 100 KB in parallel over 400 ms, then 100 KB over 200 ms after a 1 s gap: 300 KB in 600 ms = 4 Mbit/s.
 const spans=[{bytes:100000,start:0,end:400},{bytes:100000,start:100,end:400},{bytes:100000,start:1400,end:1600}];
 assert.equal(linkMbps(spans),4);
 // A distant server: part of the time went into the first round trips, the line itself is faster than it looks.
 assert.ok(linkMbps(spans,200)!>4);
 assert.equal(linkMbps([{bytes:20000,start:0,end:100}]),undefined);
});

test('sizes written in the code are the sizes of the files',()=>{
 for(const part of ['opening','film'] as Part[])for(const codec of ['av1','hevc','h264'] as Codec[])TIERS.forEach((tier,i)=>{
  const real=kb(`media/${part}-${tier}${codec==='h264'?'':'-'+codec}.mp4`);
  assert.ok(Math.abs(real/WEIGHT[part][codec][i]-1)<.02,`${part} ${tier} ${codec}: ${real.toFixed(0)} KB`);
 });
 for(const [name,size] of Object.entries(KNOWN))assert.ok(Math.abs(kb((name.endsWith('woff2')?'fonts/':'media/')+name)-size)<1.5,name);
});

test('every picture exists in both formats, the light one is really lighter',()=>{
 const pair=(f:string)=>{for(const e of ['.avif','.webp'])assert.ok(existsSync(file('media/'+f+e)),f+e);assert.ok(kb('media/'+f+'.avif')<kb('media/'+f+'.webp'),f)};
 for(const n of ['cover','cover-s','still-rose','still-gem','still-hands','still-rings','still-walk','scene/petals','scene/silk'])pair(n);
 for(const n of ['dove','corner','envelope','cameo','garland','wreath','icons','map','hall']){pair('scene/'+n);pair('scene/s/'+n);assert.ok(kb(`media/scene/s/${n}.avif`)<kb(`media/scene/${n}.avif`),n)}
 for(const s of ['music',...Object.values(wedding.songs).map(o=>o!.song)])assert.ok(kb(`media/${s}-s.webm`)<kb(`media/${s}.m4a`)*.55,'the light song '+s);
 for(const o of Object.values(wedding.songs))assert.ok(existsSync(file('media/'+o!.opening)),o!.opening);
 // Nothing is asked for that is not there.
 for(const f of ['app/page.tsx','app/globals.css','app/stage.css','app/stage.ts','app/fx.ts','app/film.ts','app/opening.ts'])
  for(const m of readFileSync(new URL('../'+f,import.meta.url),'utf8').matchAll(/\/((?:media|fonts)\/[\w/.-]+\.\w+)/g))assert.ok(existsSync(file(m[1])),f+' '+m[1]);
});
