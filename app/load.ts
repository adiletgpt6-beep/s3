import {prefersNativeVideo,type Codec,type Part,type Tier} from './quality';
/**
 * What is fetched and how: the rest of the style sheet, the pictures and the films in the format this phone likes best.
 * The order is decided in app/page.tsx: one thing after another, as the guest meets them.
 */
export type Best={codec:Codec;hard:boolean};
/** H.264 plays everywhere and every phone has a chip for it. */
export const OLD:Best={codec:'h264',hard:true};
export const filmUrl=(part:Part,tier:Tier,codec:Codec)=>'/media/'+part+'-'+tier+(codec==='h264'?'':'-'+codec)+'.mp4';
export const wait=(ms:number)=>new Promise<void>(r=>setTimeout(r,ms));

/** The lightest format played smoothly here (AV1; HEVC on Apple devices) and whether the video chip does the work. */
export async function bestCodec():Promise<Best>{
 const codec:Codec=prefersNativeVideo()?'hevc':'av1',type='video/mp4; codecs="'+(codec==='hevc'?'hvc1.1.6.L93.B0':'av01.0.05M.08')+'"';
 try{
  if(!document.createElement('video').canPlayType(type))return OLD;
  const ask=navigator.mediaCapabilities.decodingInfo({type:'file',video:{contentType:type,width:720,height:1280,bitrate:400000,framerate:24}});
  const i=await Promise.race([ask,wait(1500)]);
  return i&&i.supported&&i.smooth?{codec,hard:i.powerEfficient}:OLD;
 }catch{return OLD}
}

/** The same song at half the weight for weak connections; Apple devices keep the usual file, they do not all know this one. */
export const lightSong=()=>!prefersNativeVideo()&&!!document.createElement('audio').canPlayType('audio/webm; codecs="opus"');

/** The first picture is whole (or will not come); gives its address: the format in which the other pictures are fetched too. */
export function coverReady():Promise<string>{
 const i=document.querySelector<HTMLImageElement>('.cover-image img');
 return new Promise(done=>{
  const end=()=>done(i?.naturalWidth?i.currentSrc:'');
  if(!i||i.complete&&i.naturalWidth)return end();
  i.addEventListener('load',end,{once:true});setTimeout(end,5000);
 });
}

/** The server refuses a file (the page is older than the last publication, or the host wants to see a browser first): the page starts again (app/early.js, three times at most). */
const again=()=>{(window as Window&{s3Again?:()=>void}).s3Again?.();return wait(4000)};
/** The build leaves in the page only the look of the cover (scripts/light.mjs); the whole style sheet comes after it. Without it nothing may open, so a broken line is asked until it answers. */
export async function wholeStyle(){
 const href=document.body.dataset.style;if(!href)return;
 for(let n=1;;n++){
  const l=document.createElement('link');l.rel='stylesheet';l.href=href;
  if(await new Promise(done=>{l.onload=()=>done(true);l.onerror=()=>done(false);document.head.append(l)})){delete document.body.dataset.style;return}
  if(n===5)void again();
  l.remove();await wait(Math.min(5000,700*n));
 }
}
/**
 * The scenes. A browser never repeats an import that has failed, so the file is first brought into its cache, with
 * several tries; the import then takes it from there. Without the scenes the invitation is a plain page.
 */
export async function scenes(){
 for(const url of (document.body.dataset.engine||'').split(' ').filter(Boolean))for(let n=1;n<6;n++){
  try{const r=await fetch(url);if(!r.ok&&r.status<500){await again();break}if(r.ok&&await r.arrayBuffer())break}catch{}
  await wait(700*n);
 }
 return import('./engine').catch(()=>null);
}

const kept:HTMLImageElement[]=[];
/** A picture comes into the memory of the browser; it is decoded only where it is shown. */
export const picture=(url:string)=>new Promise<void>(done=>{const i=new Image();i.onload=i.onerror=()=>done();i.src=url;kept.push(i)});

/** Has all of this film arrived? */
export function whole(v:HTMLVideoElement|null){
 try{return !!v&&v.duration>0&&v.buffered.length>0&&v.buffered.end(v.buffered.length-1)>=v.duration-.25}catch{return false}
}
/** Waits until the film is here, fails or is not wanted any more. */
export async function arrived(v:HTMLVideoElement,stop:()=>boolean,ms=15000){
 for(const from=performance.now();performance.now()-from<ms&&!stop()&&!v.error&&!whole(v)&&!(v.readyState>3&&v.networkState===1);)await wait(120);
}
/** iPhones fetch a film only when it plays: a silent start, stopped at once, fills its buffer while the guest reads the cover. */
export function prime(v:HTMLVideoElement,resting:()=>boolean){
 if(prefersNativeVideo())v.play()?.then(()=>{if(resting()){v.pause();v.currentTime=0}}).catch(()=>{});
}

/**
 * The scroll film gets its element before it is needed, so at the reveal it is on the screen at once. In memory (not on
 * Apple devices) seeking is instant; a film that would come too late that way (`flow`) runs straight from the network
 * while the rest of it is still coming.
 */
export async function tape(url:string,signal:AbortSignal,flow:boolean):Promise<HTMLVideoElement>{
 let src=url;
 if(!flow&&!prefersNativeVideo()){
  // A line that has gone silent is asked once more.
  for(let n=0;;n++)try{
   const own=new AbortController(),end=()=>own.abort();let quiet=setTimeout(end,9000);signal.addEventListener('abort',end);
   const r=await fetch(url,{signal:own.signal});if(!r.ok||!r.body)throw Error(url);
   const parts:BlobPart[]=[],reader=r.body.getReader();
   for(;;){const {done,value}=await reader.read();clearTimeout(quiet);if(done)break;parts.push(value as BlobPart);quiet=setTimeout(end,9000)}
   src=URL.createObjectURL(new Blob(parts,{type:'video/mp4'}));break;
  }catch(e){if(signal.aborted||n)throw e}
 }
 const v=document.createElement('video');v.muted=v.playsInline=true;v.setAttribute('muted','');v.setAttribute('playsinline','');v.preload='auto';v.className='story';v.src=src;
 return v;
}
/** Gives the decoder and the memory back. */
export function release(v:HTMLVideoElement|null){if(!v)return;const src=v.src;v.pause();v.removeAttribute('src');v.load();if(src.startsWith('blob:'))URL.revokeObjectURL(src)}
