import type {Fx} from './fx';
import {clamp,span} from './stage';
/**
 * Without the film (weak connection, blocked autoplay, a stall) the same scene runs on its own clock over
 * the cover picture, so nobody waits for the network. Light, doves, petals and rings over the opening film. Everything follows the film's own clock, so a slow
 * phone stays in step. `done` opens the invitation at the brightest moment; the returned function
 * (called on any way out, "skip" included) melts the light away from the centre and uncovers the first scene.
 */
export function mountOpening(shell:HTMLElement,layer:HTMLElement,film:HTMLVideoElement,fx:Fx,lite:boolean,still:boolean,done:()=>void):()=>void{
 const part=(k:string)=>layer.querySelector<HTMLElement>('.'+k)!,rays=part('rays'),core=part('core'),light=part('whiteout');
 const waves=[...layer.querySelectorAll<HTMLElement>('.wave')],birds=[...layer.querySelectorAll<HTMLElement>('.bird')];
 const w=shell.clientWidth,h=innerHeight,cx=w/2,cy=h/2,playing:Animation[]=[];let raf=0,step=0,over=false,own=still,t=0,last=performance.now(),idle=0;
 const wave=(i:number,ms:number)=>playing.push(waves[i].animate([{transform:'translate(-50%,-50%) scale(.3)',opacity:1},{transform:'translate(-50%,-50%) scale(2.5)',opacity:0}],{duration:ms,easing:'cubic-bezier(.15,.6,.3,1)'}));
 const fly=()=>birds.forEach((b,i)=>{
  // Out of the light, past the guest: each dove takes its own side and comes close.
  const a=[-2.5,-.62,-1.95,2.75,-1.15,.42,-2.15][i],far=Math.max(w,h)*.8,x=Math.cos(a)*far,y=Math.sin(a)*far,side=x<0?-1:1,big=[2.1,1.7,1.25,2.5,1.5,2.3,1.1][i];
  playing.push(b.animate([{transform:`translate(-50%,-50%) scale(${side*.06},.06)`,opacity:0},{opacity:1,offset:.12},{transform:`translate(calc(-50% + ${x*.2}px),calc(-50% + ${y*.2-h*.04}px)) scale(${side*.42},.42) rotate(-8deg)`,offset:.45},{transform:`translate(calc(-50% + ${x}px),calc(-50% + ${y}px)) scale(${side*big},${big}) rotate(-16deg)`,opacity:1}],{duration:1700+i*70,delay:i*130,easing:'cubic-bezier(.45,.05,.7,.6)',fill:'backwards'}));
 });
 const beats:[number,()=>void][]=[
  [.02,()=>{wave(0,1100);navigator.vibrate?.(20)}],
  [.9,()=>{wave(1,1300);fx.sparks(cx,cy,110,11)}],
  [1.25,()=>{fx.bloom(cx,cy,70);fx.sparks(cx,cy,80,7);navigator.vibrate?.([18,40,30])}],
  [1.75,fly],[2.6,()=>fx.bloom(cx,cy,46)],[3.9,()=>{fx.bloom(cx,cy,40);fx.sparks(cx,cy,60,9)}],
  [5.9,()=>{wave(2,1200);fx.sparks(cx,cy,140,12);fx.bloom(cx,cy,60)}],
 ];
 layer.classList.add('on');
 function frame(now:number){
  if(over)return;raf=requestAnimationFrame(frame);const dt=Math.min(120,Math.max(0,now-last))/1000;last=now;
  const pace=t<1.7?1.15:t<4.9?(lite?1.5:1.9):1.25;
  if(!own){if(film.currentTime>t+.001){t=film.currentTime;idle=0}else if((idle+=dt)>(t?.45:.8)){own=true;film.pause()}}
  if(own)t+=dt*pace;
  while(step<beats.length&&t>=beats[step][0])beats[step++][1]();
  // The film lingers while the doors part, so that stretch runs faster.
  if(!own&&film.playbackRate!==pace)film.playbackRate=pace;
  const push=span(t,.9,6.7),jolt=span(t,.85,1)*(1-span(t,1,1.7))*7;
  film.style.transform=`translate(${(Math.sin(t*71)*jolt).toFixed(1)}px,${(Math.cos(t*83)*jolt).toFixed(1)}px) scale(${(1+push*(step&&t&&film.currentTime<1.2?1.5:.42)+jolt*.004).toFixed(4)})`;
  const tap=1-span(t,.1,.9),open=span(t,1,2.3);
  rays.style.opacity=Math.max(tap*.75,open*(.72+.2*Math.sin(t*5))).toFixed(3);
  rays.style.transform=`translate(-50%,-50%) rotate(${(t*16).toFixed(1)}deg) scale(${(3*(.45+open*.35+push*.5)).toFixed(3)})`;
  core.style.opacity=Math.max(tap*.9,open*.8).toFixed(3);core.style.transform=`translate(-50%,-50%) scale(${(5*(.22+tap*.12+open*.2+span(t,4.5,6.7)*.75)).toFixed(3)})`;
  // Two rings gather in the light, then the guest flies through them.
  const through=span(t,5.75,6.75);fx.rings(clamp((t-3.4)/1.7),cx,cy,Math.min(w*.2,h*.13)*(1+through*through*5),span(t,3.4,4)*(1-span(t,6.45,6.75)));
  light.style.opacity=span(t,5.95,6.7).toFixed(3);
  if(t>=6.72)done();
 }
 raf=requestAnimationFrame(frame);
 return()=>{
  if(over)return;over=true;cancelAnimationFrame(raf);fx.rings(0,0,0,0,0);film.style.transform='';film.playbackRate=1;
  playing.forEach(a=>a.cancel());rays.style.opacity=core.style.opacity='0';light.style.opacity='1';
  const from=performance.now();
  const melt=(now:number)=>{const k=clamp((now-from)/1250),e=k*k*(3-2*k);light.style.setProperty('--hole',(e*135-34).toFixed(1)+'%');if(k<1)requestAnimationFrame(melt);else{light.style.opacity='0';light.style.removeProperty('--hole');layer.classList.remove('on')}};
  requestAnimationFrame(melt);
 };
}
