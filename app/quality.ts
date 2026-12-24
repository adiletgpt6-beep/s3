/**
 * Automatic quality. The phone and the connection are judged separately, each on three levels:
 *   phone 1 weak, 2 average, 3 strong: how much moves and shines (class of .shell: lite | medium | ultra);
 *   net   1 weak, 2 average, 3 good:   which films and pictures are fetched and in which order.
 * A strong phone on a weak connection downloads little but still shows everything; a weak phone on a good
 * connection gets a sharper film with light effects. iOS says nothing about its connection and no phone tells
 * how fast it really is, so both are also measured: the speed of the page's own files and a small calculation.
 */
export type Level=1|2|3;
export type Tier='lite'|'medium'|'ultra';
export type Codec='av1'|'hevc'|'h264';
export type Part='opening'|'film';
export const TIERS:readonly Tier[]=['lite','medium','ultra'];
export const tierOf=(l:Level):Tier=>TIERS[l-1];

export interface Env {
 reducedMotion:boolean;
 cores?:number;
 memory?:number;
 dpr?:number;
 screenMin?:number;
 ios?:boolean;
 saveData?:boolean;
 effectiveType?:string;
 downlink?:number;
 /** Measured on the page's own files, Mbit/s. */
 mbps?:number;
 /** Milliseconds of the calculation in bench(). */
 bench?:number;
}

/** bench(): a phone slower than this is weak whatever its papers say, one faster than that is strong. */
export const SLOW=20,FAST=6;

export function phoneLevel(e:Env):Level{
 const cores=e.cores||4;
 if(e.reducedMotion||cores<=2||(e.memory!==undefined&&e.memory<=2))return 1;
 const strong=e.ios?(e.dpr??1)>=3&&(e.screenMin??0)>=390:(e.memory??0)>=6&&cores>=8;
 // Eight slow cores look good on paper; an iPhone with a small screen or a phone with 6 GB is better than it looks.
 if(e.bench!==undefined&&e.bench>SLOW)return strong?2:1;
 if(e.bench!==undefined&&e.bench<FAST&&(e.ios||(e.memory??0)>=4))return 3;
 return strong?3:2;
}

export function netLevel(e:Env):Level{
 if(e.saveData)return 1;
 // What has really been measured is worth more than what the browser remembers from another place.
 if(e.mbps!==undefined)return e.mbps<1.5?1:e.mbps<6?2:3;
 if(/2g|3g/.test(e.effectiveType||''))return 1;
 const d=e.downlink||0;
 return d>0&&d<1.5?1:d>0&&d<6?2:3;
}

/** Kilobytes of the films in public/media: 360p, 540p, 720p (tests/quality.test.ts compares them with the files). */
export const WEIGHT:Record<Part,Record<Codec,[number,number,number]>>={
 opening:{av1:[114,283,514],hevc:[126,395,702],h264:[235,811,984]},
 film:{av1:[426,982,1912],hevc:[623,1167,2591],h264:[813,2000,3344]},
};
/** Seconds: the opening film arrives while the guest reads the cover, the scroll film also has the time of the opening. */
const PATIENCE:Record<Part,number>={opening:2.5,film:6.5};

/** How long this film is on its way, seconds; an unknown line counts as a fast one. */
export const seconds=(part:Part,tier:Tier,codec:Codec,mbps?:number)=>mbps?WEIGHT[part][codec][TIERS.indexOf(tier)]*8.2/1000/mbps:0;
/**
 * The sharpest film for this connection that is also here in time. `best` is the lightest format the phone plays and
 * whether its video chip does the work: without that help a weak phone gets a new format only in the smallest size.
 */
export function chooseFilm(part:Part,phone:Level,net:Level,mbps:number|undefined,best:{codec:Codec;hard:boolean}):{tier:Tier;codec:Codec}{
 const codec=phone===1&&!best.hard?'h264':best.codec;
 for(let l=Math.min(phone===1?2:3,net);l>1;l--)
  if(seconds(part,tierOf(l as Level),codec,mbps)<=PATIENCE[part])return{tier:tierOf(l as Level),codec};
 return{tier:'lite',codec:best.codec};
}

/**
 * Real download speed, Mbit/s: all bytes received over the union of the time spans during which responses were
 * arriving (waiting and idle gaps do not count, parallel downloads count once, so a busy link is not mistaken for
 * a slow one). `rtt`: the first round trips of a connection carry little on any link; without this correction a
 * distant server looks like a slow line.
 */
export function linkMbps(spans:{bytes:number;start:number;end:number}[],rtt=0):number|undefined{
 const s=spans.filter(x=>x.bytes>0&&x.end>=x.start).sort((a,b)=>a.start-b.start);
 let bytes=0,busy=0,from=-1,to=-1;
 for(const x of s){bytes+=x.bytes;if(x.start>to){busy+=to-from;from=x.start;to=x.end}else to=Math.max(to,x.end)}
 busy+=to-from;
 // Too little data, or everything came from the cache: no information.
 if(bytes<60000)return;
 busy=Math.max(4,busy);let ms=busy;
 for(let i=0;i<4;i++){const window=Math.min(bytes,bytes/ms*rtt);ms=Math.max(busy/4,busy-rtt*Math.max(0,Math.log2(window/14600+1)-1))}
 return bytes*8/1000/ms;
}

/** iPhones before iOS 16.4 do not tell the size of a file; these are known (kilobytes). */
export const KNOWN:Record<string,number>={'cover.avif':53,'cover-s.avif':19,'cover.webp':101,'cover-s.webp':38,'cormorant-cyr.woff2':15,'cormorant-lat.woff2':15};
export function measureMbps():number|undefined{
 try{
  const list=([...performance.getEntriesByType('navigation'),...performance.getEntriesByType('resource')] as PerformanceResourceTiming[]).map(r=>{
   const {name,requestStart,responseStart,responseEnd,encodedBodySize}=r;let {transferSize}=r;
   if(transferSize===undefined&&responseEnd-requestStart>25)transferSize=(KNOWN[name.slice(name.lastIndexOf('/')+1)]||0)*1024;
   return {requestStart,responseStart,responseEnd,encodedBodySize,transferSize};
  }).filter(r=>r.transferSize>0&&r.responseEnd>0&&r.responseStart>0);
  const rtt=Math.min(1000,...list.map(r=>r.responseStart-r.requestStart).filter(v=>v>0));
  // A file confirmed by the server but taken from the cache (304) has a body that never travelled.
  return linkMbps(list.map(r=>({bytes:Math.min(r.transferSize,r.encodedBodySize||r.transferSize),start:r.responseStart,end:r.responseEnd})),rtt);
 }catch{return}
}

function work(p:Float64Array,n:number){let s=0;for(let i=0;i<n;i++){const k=i&1023,v=Math.sin(i*.013+s*1e-9);p[k]+=(v-p[k])*.24;s+=p[(k*7)&1023]*v}return s}
/**
 * A small calculation like those the scenes make, milliseconds: the best of a few tries, a busy moment does not count.
 * Every try is a task of its own and the first ones are short, so that even the slowest phone stays responsive.
 */
export async function bench(tries=6):Promise<number>{
 const p=new Float64Array(1024),whole=90000;let best=1e3,n=whole/6;
 for(let i=0;i<tries;i++){
  await new Promise(r=>setTimeout(r));
  const t=performance.now(),sum=work(p,n),ms=(performance.now()-t)*whole/n;
  if(sum===sum&&i)best=Math.min(best,ms);if(ms<45)n=whole;
 }
 return best;
}

const NAMES:Record<string,Level>={lite:1,light:1,medium:2,ultra:3,high:3};
/** Levels asked for in the address: ?quality=lite|medium|ultra for both, ?phone=1..3 and ?net=1..3 for one of them. */
export function wished(p:URLSearchParams):{phone?:Level;net?:Level}{
 const both=NAMES[p.get('quality')||p.get('q')||''],one=(k:string)=>{const n=Number(p.get(k));return n===1||n===2||n===3?n:both};
 return {phone:one('phone'),net:one('net')};
}

export function readEnv(more:Partial<Env>={}):Env{
 const n=navigator as Navigator&{deviceMemory?:number;connection?:{saveData?:boolean;effectiveType?:string;downlink?:number}};
 const c=n.connection;
 return {
  reducedMotion:matchMedia('(prefers-reduced-motion: reduce)').matches,
  cores:n.hardwareConcurrency,
  memory:n.deviceMemory,
  dpr:window.devicePixelRatio||1,
  screenMin:Math.min(screen.width,screen.height),
  ios:/iPhone|iPad|iPod/.test(n.userAgent)||(n.platform==='MacIntel'&&n.maxTouchPoints>1),
  saveData:c?.saveData,
  effectiveType:c?.effectiveType,
  downlink:c?.downlink,
  ...more,
 };
}

/** All iOS browsers and desktop Safari use WebKit, where blob-backed video can fail after seeking (S2). */
export function prefersNativeVideo(ua=navigator.userAgent){
 return /iPhone|iPad|iPod/.test(ua)||(/AppleWebKit.*Version\/.*Safari/.test(ua)&&!/Chrome|Chromium|Android/.test(ua));
}
