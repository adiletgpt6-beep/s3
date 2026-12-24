import type {Tier} from './quality';
/**
 * Thousands of golden lights drawn by the graphics chip in one call: they write the couple's names over the
 * film, turn into two interlocked rings in the finale and burst as fireworks. All motion is computed in the
 * shader, so the processor only passes a few numbers per frame. Without WebGL there is simply no stardust:
 * the names and the rings then appear the way they did before.
 */
export type Stardust={ready():boolean;write(letters:HTMLElement[]):boolean;gather(k:number):void;blow(k:number):void;rings(form:number,cx:number,cy:number,r:number,alpha:number):void;burst(x:number,y:number,power?:number):void;destroy():void};
const VERTEX=`precision highp float;
attribute vec4 a;attribute vec2 h;uniform float mode,T,K,B,dpr;uniform vec2 res;uniform vec4 box;uniform vec3 tone;varying vec4 c;
void main(){
 vec2 p;float s,l;vec3 col=mix(vec3(1.,.66,.25),vec3(1.,.93,.72),a.w);
 vec2 from=vec2((a.x*1.6-.3)*res.x,(1.08-a.y*1.25)*res.y)+vec2(sin(T*.9+a.z*6.3),cos(T*.7+a.w*6.3))*38.;
 if(mode<.5){
  // Names: grains fly in along curves and settle from left to right, then the wind takes them.
  float at=(h.x-box.x)/max(1.,box.y),d=.40*at+.16*a.z,k=smoothstep(d,d+.44,K),q=smoothstep(.55*at,.55*at+.45,B);
  vec2 way=vec2(mix(from.x,h.x,.5)+(a.w-.5)*res.x*.8,h.y+(a.z-.5)*res.y*.42);
  p=mix(mix(from,way,k),mix(way,h,k),k)+vec2(sin(T*3.+a.x*40.),cos(T*2.6+a.y*40.))*.45;
  p+=vec2(26.+a.x*130.,-30.-a.y*170.)*q*q+vec2(sin(T*2.+a.z*12.),cos(T*1.7+a.w*12.))*22.*q;
  s=mix(2.7,1.7,k)*(.65+.7*a.y)+step(.972,a.w)*3.4;l=mix(.42,.95,k)*(1.-q)*smoothstep(0.,.1,K)*(.62+.38*sin(T*6.+a.w*60.));
 }else if(mode<1.5){
  // Two rings held in each other, turning in the air; a bright spot runs along the gold.
  float side=a.x<.5?-1.:1.,f=a.y*6.2832+T*.16*side,tilt=side<0.?.30:-1.02,sway=sin(T*.55)*.42,w=(a.z-.5);
  vec3 u=vec3(1.,0.,0.),v=vec3(0.,cos(tilt),sin(tilt)),n=vec3(0.,-sin(tilt),cos(tilt));
  vec3 o=vec3(side*.50,0.,0.)+(u*cos(f)+v*sin(f))*(1.+w*w*w*.34)+n*(a.w-.5)*.20;
  o=vec3(o.x*cos(sway)+o.z*sin(sway),o.y,o.z*cos(sway)-o.x*sin(sway));
  float z=1./(1.-o.z*.26);vec2 goal=box.xy+vec2(o.x,-o.y)*box.z*z;
  float d=.45*a.z,k=smoothstep(d,d+.55,K);
  p=mix(from,goal,k)+vec2(sin(k*3.1416)*sin(a.w*6.3),sin(k*3.1416)*cos(a.w*6.3))*80.;
  float spot=pow(.5+.5*cos(f-T*1.15*side-1.),18.)+.55*pow(.5+.5*cos(f+T*.8+2.4),30.);
  s=(mix(2.4,1.5,k)+spot*.55)*z*(.7+.6*a.w)+step(.985,a.z)*3.2;l=box.w*mix(.30,.42+.22*o.z+spot*.75,k)*(.7+.3*sin(T*5.+a.x*90.));col=mix(col,vec3(1.,.97,.86),spot*.8);
 }else{
  // Fireworks: a ball of sparks with drag and gravity; K is its age in seconds.
  vec4 g=fract(a+box.z*vec4(.137,.731,.419,.917));float f=g.x*6.2832,cz=g.y*2.-1.,sz=sqrt(1.-cz*cz),v=box.w*(.62+.38*g.z),q=K/2.1;
  p=box.xy+vec2(cos(f)*sz,sin(f)*sz)*v*(1.-exp(-2.3*K))/2.3+vec2(0.,30.*K*K);
  s=(2.5+1.2*g.w)*(1.-q*.45);l=pow(max(0.,1.-q),1.5)*mix(1.,step(.45,fract(sin(g.w*91.+floor(T*20.))*43.7)),smoothstep(.45,.9,q))*mix(.22,1.,smoothstep(0.,.4,K))*B;col=mix(tone,vec3(1.,.95,.84),exp(-K*4.5)+.25*g.w);
 }
 gl_Position=vec4(p.x/res.x*2.-1.,1.-p.y/res.y*2.,0.,1.);gl_PointSize=l<.004?0.:max(1.,s*dpr*2.1);c=vec4(col*l,0.);
}`;
const FRAGMENT=`precision mediump float;varying vec4 c;void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);gl_FragColor=c*(exp(-r*5.)*1.25-.008);}`;
const COLOURS=[[1,.74,.32],[1,.9,.78],[.42,1,.68],[1,.62,.46]];

export function createStardust(canvas:HTMLCanvasElement,tier:Tier):Stardust|null{
 const gl=canvas.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false,depth:false,stencil:false,powerPreference:'low-power'});
 if(!gl)return null;
 const program=gl.createProgram()!;
 for(const [type,code] of [[gl.VERTEX_SHADER,VERTEX],[gl.FRAGMENT_SHADER,FRAGMENT]] as const){const s=gl.createShader(type)!;gl.shaderSource(s,code);gl.compileShader(s);gl.attachShader(program,s)}
 gl.bindAttribLocation(program,0,'a');gl.bindAttribLocation(program,1,'h');gl.linkProgram(program);
 const N=tier==='ultra'?4600:tier==='medium'?2800:1400,dpr=Math.min(devicePixelRatio||1,tier==='ultra'?2:tier==='medium'?1.5:1.2),seeds=new Float32Array(N*4);
 for(let i=0;i<seeds.length;i++)seeds[i]=Math.random();
 const buffer=(i:number,size:number,data:Float32Array)=>{const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,size,gl.FLOAT,false,0,0);return b};
 buffer(0,4,seeds);const homes=buffer(1,2,new Float32Array(N*2));
 gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.clearColor(0,0,0,0);
 const u=(n:string)=>gl.getUniformLocation(program,n),places=()=>({mode:u('mode'),T:u('T'),K:u('K'),B:u('B'),dpr:u('dpr'),res:u('res'),box:u('box'),tone:u('tone')});let at:ReturnType<typeof places>;
 // The driver builds the shader in the background. The first question about it stops the page until it is done, so it is asked only when the lights are needed.
 const ready=()=>{if(!at&&!lost){if(gl.getProgramParameter(program,gl.LINK_STATUS)){gl.useProgram(program);at=places()}else lost=true}return !lost};
 let w=0,h=0,raf=0,lost=false,shown=false,last=0,slow=0,share=1;const born=performance.now();
 const name={k:0,b:1,box:[0,1,0,0]},ring={k:0,box:[0,0,0,0]},shots:{t:number;box:number[];tone:number[]}[]=[];
 function fit(){const W=canvas.clientWidth||innerWidth,H=canvas.clientHeight||innerHeight;if(W===w&&H===h&&canvas.width>1)return;w=W;h=H;canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);gl!.viewport(0,0,canvas.width,canvas.height)}
 const busy=()=>(name.k>0&&name.b<1)||ring.box[3]>.004||shots.length>0;
 function frame(){
  raf=0;if(!ready())return;
  if(!busy()){if(shown){shown=false;canvas.style.display='none';canvas.width=canvas.height=1}return}
  if(!shown){shown=true;canvas.style.display='block';w=0}fit();
  const now=performance.now(),T=(now-born)/1000,gap=now-last;last=now;
  // A phone that cannot keep up draws fewer grains.
  slow=gap>40&&gap<400?slow+1:Math.max(0,slow-.5);if(slow>12&&share>.4){share*=.65;slow=0}const all=Math.round(N*share);gl!.clear(gl!.COLOR_BUFFER_BIT);gl!.uniform1f(at.T,T);gl!.uniform1f(at.dpr,dpr);gl!.uniform2f(at.res,w,h);
  const draw=(mode:number,K:number,B:number,box:number[],n:number)=>{gl!.uniform1f(at.mode,mode);gl!.uniform1f(at.K,K);gl!.uniform1f(at.B,B);gl!.uniform4f(at.box,box[0],box[1],box[2],box[3]);gl!.drawArrays(gl!.POINTS,0,n)};
  if(name.k>0&&name.b<1)draw(0,name.k,name.b,name.box,all);
  if(ring.box[3]>.004)draw(1,ring.k,0,ring.box,all);
  for(let i=shots.length;i--;){const s=shots[i],age=(now-s.t)/1000;if(age>2.1){shots.splice(i,1);continue}gl!.uniform3f(at.tone,s.tone[0],s.tone[1],s.tone[2]);const n=Math.round(all*.11);draw(2,age,1,s.box,n);if(tier!=='lite'&&share>.5)for(let j=1;j<4;j++)if(age>j*.045)draw(2,age-j*.045,.62**j,s.box,n)}
  raf=requestAnimationFrame(frame);
 }
 const wake=()=>{if(!raf&&!lost)raf=requestAnimationFrame(frame)};
 const loss=(e:Event)=>{e.preventDefault();lost=true;canvas.style.display='none'};canvas.addEventListener('webglcontextlost',loss);canvas.style.display='none';
 return{
  ready,
  /** Takes the letters as they stand on the screen and finds a place in them for every grain. */
  write(letters){
   if(!ready())return false;const frameBox=canvas.parentElement!.getBoundingClientRect(),c=document.createElement('canvas'),W=canvas.parentElement!.clientWidth,H=innerHeight;c.width=W;c.height=H;const g=c.getContext('2d',{willReadFrequently:true});if(!g)return false;
   let left=W,right=0,high=H,low=0;g.fillStyle='#fff';g.textBaseline='alphabetic';g.textAlign='center';
   for(const l of letters){const b=l.getBoundingClientRect(),s=getComputedStyle(l);if(!b.width)continue;g.font=`${s.fontStyle} ${s.fontWeight} ${s.fontSize} ${s.fontFamily}`;const m=g.measureText('Нg'),up=m.fontBoundingBoxAscent||parseFloat(s.fontSize)*.92,down=m.fontBoundingBoxDescent||parseFloat(s.fontSize)*.29;
    g.fillText(l.textContent||'',b.left-frameBox.left+b.width/2,b.top+b.height/2+(up-down)/2);left=Math.min(left,b.left-frameBox.left);right=Math.max(right,b.right-frameBox.left);high=Math.min(high,b.top);low=Math.max(low,b.bottom)}
   high=Math.max(0,Math.floor(high)-8);const rows=Math.min(H,Math.ceil(low)+8)-high;if(rows<1)return false;
   const d=g.getImageData(0,high,W,rows).data,spots:number[]=[];for(let y=0;y<rows;y++)for(let x=0;x<W;x++)if(d[(y*W+x)*4+3]>110)spots.push(x,y+high);
   if(spots.length<200)return false;const out=new Float32Array(N*2);for(let i=0;i<N;i++){const k=Math.floor(Math.random()*spots.length/2)*2;out[i*2]=spots[k]+Math.random();out[i*2+1]=spots[k+1]+Math.random()}
   gl.bindBuffer(gl.ARRAY_BUFFER,homes);gl.bufferData(gl.ARRAY_BUFFER,out,gl.STATIC_DRAW);name.box=[left,right-left,0,0];name.k=.001;name.b=0;wake();return true;
  },
  gather(k){name.k=Math.max(.001,k);wake()},
  blow(k){name.b=k;wake()},
  rings(form,cx,cy,r,alpha){ring.k=form;ring.box=[cx,cy,r,alpha];if(alpha>.004)wake()},
  burst(x,y,power=1){if(lost||shots.length>7)return;shots.push({t:performance.now(),box:[x,y,Math.random()*10,(tier==='lite'?250:300)*power],tone:COLOURS[Math.floor(Math.random()*COLOURS.length)]});wake()},
  destroy(){cancelAnimationFrame(raf);lost=true;canvas.removeEventListener('webglcontextlost',loss);canvas.style.display='none';gl.getExtension('WEBGL_lose_context')?.loseContext()}
 };
}
