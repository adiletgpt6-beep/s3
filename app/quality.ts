/**
 * Automatic quality (S1 device tiers + S2 network caps).
 *   lite   — weak phone, 2G / 3G, Save-Data or reduced motion;
 *   medium — average phone, or a good phone on an average connection;
 *   ultra  — strong phone on a normal connection.
 * The tier picks files (films and pictures). Effects follow deviceTier alone: a strong phone on a
 * weak connection downloads little but still shows everything.
 * The final tier is the lower of the device tier and the network cap. iOS exposes no
 * Network Information API, so the measured download speed of the page itself is used there too.
 */
export type Tier='lite'|'medium'|'ultra';
const ORDER:Tier[]=['lite','medium','ultra'];
export const lower=(a:Tier,b:Tier):Tier=>ORDER[Math.min(ORDER.indexOf(a),ORDER.indexOf(b))];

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
 /** Measured download speed in Mbit/s, if known. */
 measuredMbps?:number;
}

/** S1: phone capability only. */
export function deviceTier(e:Env):Tier{
 const cores=e.cores||4;
 if(e.reducedMotion||cores<=2||(e.memory!==undefined&&e.memory<=2))return 'lite';
 const strongIos=!!e.ios&&(e.dpr??1)>=3&&(e.screenMin??0)>=390;
 const strongAndroid=!e.ios&&(e.memory??0)>=6&&cores>=8;
 return strongIos||strongAndroid?'ultra':'medium';
}

/** S2: what the connection can deliver while the 8-second opening plays. */
export function networkCap(e:Env):Tier{
 const t=e.effectiveType||'';
 if(e.saveData||t==='slow-2g'||t==='2g')return 'lite';
 // The story film must arrive during the 5-second opening: lite 0.43 MB, medium 1.7 MB, ultra 2.4 MB.
 if(t==='3g'||(e.downlink!==undefined&&e.downlink>0&&e.downlink<1.5))return 'lite';
 if(e.measuredMbps!==undefined&&e.measuredMbps<1.5)return 'lite';
 if(e.measuredMbps!==undefined&&e.measuredMbps<4)return 'medium';
 return 'ultra';
}

export const autoTier=(e:Env):Tier=>lower(deviceTier(e),networkCap(e));

/**
 * Real download speed of the page so far, Mbit/s: all bytes received over the union of the
 * time spans during which responses were arriving (excludes server wait and idle gaps,
 * and counts parallel downloads together, so a busy link is not mistaken for a slow one).
 */
export function linkMbps(spans:{bytes:number;start:number;end:number}[]):number|undefined{
 const s=spans.filter(x=>x.bytes>0&&x.end>x.start).sort((a,b)=>a.start-b.start);
 let bytes=0,ms=0,curS=-1,curE=-1;
 for(const x of s){bytes+=x.bytes;if(x.start>curE){if(curE>curS)ms+=curE-curS;curS=x.start;curE=x.end}else curE=Math.max(curE,x.end)}
 if(curE>curS)ms+=curE-curS;
 // Too little data, or everything came from cache: no information.
 if(bytes<150000||ms<80)return;
 return bytes*8/1000/ms;
}

export function measureMbps():number|undefined{
 try{
  const list=[...performance.getEntriesByType('navigation'),...performance.getEntriesByType('resource')] as PerformanceResourceTiming[];
  return linkMbps(list.filter(r=>r.transferSize>0&&r.responseEnd>0).map(r=>({bytes:r.encodedBodySize||r.transferSize,start:r.responseStart,end:r.responseEnd})));
 }catch{return}
}

export function readEnv(measuredMbps?:number):Env{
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
  measuredMbps,
 };
}

/** All iOS browsers and desktop Safari use WebKit, where blob-backed video can fail after seeking (S2). */
export function prefersNativeVideo(ua=navigator.userAgent){
 return /iPhone|iPad|iPod/.test(ua)||(/AppleWebKit.*Version\/.*Safari/.test(ua)&&!/Chrome|Chromium|Android/.test(ua));
}
