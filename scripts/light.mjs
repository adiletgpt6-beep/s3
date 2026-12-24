/**
 * Second half of `npm run build`: makes the exported page light.
 *
 * Next writes a complete static page, but its first visit costs 130 KB of framework that one page does not need.
 * This step takes the finished out/index.html and
 *  - replaces the framework by a bundle of the same components with Preact (3 KB instead of React's 55 KB); everything
 *    that is not needed for the cover stays in separate files that app/page.tsx asks for later;
 *  - puts the part of the style sheet that the cover needs into the page itself; the whole sheet comes with the scenes.
 * `next dev` and a plain `next build` show the same invitation without this step. If the page does not look as expected,
 * the build stops: a half-converted page must never be published.
 */
import {build,transform} from 'esbuild';
import postcss from 'postcss';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {brotliCompressSync} from 'node:zlib';

const OUT='out',STATIC='/_next/static/';
const must=(ok,what)=>{if(!ok)throw Error('light build: '+what)};
const read=f=>readFileSync(OUT+f,'utf8'),kb=s=>(brotliCompressSync(s).length/1024).toFixed(1)+' KB';
let html=read('/index.html');
must(html.includes('<div id="s3"><main ')&&html.includes('s3Cover()'),'the page has changed, look at app/layout.tsx and app/page.tsx');

// 1. Code.
const target=['chrome64','edge79','firefox67','safari12'];
const {metafile}=await build({
 entryPoints:{s3:'scripts/light.tsx'},outdir:OUT+STATIC+'chunks',entryNames:'[name]-[hash]',chunkNames:'s3-[name]-[hash]',
 bundle:true,splitting:true,format:'esm',minify:true,target,metafile:true,legalComments:'none',logLevel:'warning',logLimit:5,
 // Old Safari trips only over rare forms of destructuring that are not used here; Next leaves it as it is too.
 supported:{destructuring:true},
 jsx:'automatic',jsxImportSource:'preact',tsconfigRaw:{},define:{'process.env.NODE_ENV':'"production"'},
 alias:{'react-dom/client':'preact/compat/client','react-dom':'preact/compat','react/jsx-runtime':'preact/jsx-runtime',react:'preact/compat'},
});
const files=Object.entries(metafile.outputs).map(([path,o])=>({url:path.slice(OUT.length),...o})),entry=files.find(f=>f.entryPoint==='scripts/light.tsx');
must(entry,'no entry');must(!Object.keys(metafile.inputs).some(f=>/node_modules\/(react|react-dom|next)\//.test(f)),'React has slipped into the bundle');
const fixed=f=>f.imports.filter(i=>i.kind==='import-statement').map(i=>i.path.slice(OUT.length));
const near=fixed(entry),engine=files.find(f=>f.entryPoint==='app/engine.ts');must(engine,'no app/engine.ts');
// The scenes with whatever they need besides the files of the first screen (app/load.ts brings them).
const scenes=[engine.url,...fixed(engine).filter(u=>!near.includes(u)&&u!==entry.url)];

// 2. Style: what the cover can show before the whole sheet is here (the language menu and the shop buttons included).
const sheet=html.match(/<link rel="stylesheet" href="([^"]+\.css)"[^>]*>/);must(sheet&&html.split('rel="stylesheet"').length===2,'one style sheet expected');
const css=postcss.parse(read(sheet[1])),cover=html.slice(html.indexOf('<body'),html.indexOf('</main>'));
const known={
 '.':new Set([...[...cover.matchAll(/ class="([^"]*)"/g)].flatMap(m=>m[1].split(/\s+/)),...'wait lite medium ultra flat long-greet shade menu choice-menu close languages demo-bar demo-action demo-back demo-order is-away'.split(' ')]),
 '#':new Set(['s3']),tag:new Set(['html','body','aside','nav','h2','a','span','*',...[...cover.matchAll(/<([a-z][\w-]*)/gi)].map(m=>m[1].toLowerCase())]),
};
const LATER=/^\[(data-calm|data-title|data-reel|data-live|data-on|data-far|hidden|data-show="(play|pause|end)"|data-stage="(open|opening)")/;
/** Splits at commas that are not inside brackets. */
const parts=s=>{const out=[''];let deep=0;for(const c of s){if('(['.includes(c))deep++;if(')]'.includes(c))deep--;if(c===','&&!deep)out.push('');else out[out.length-1]+=c}return out};
/** Can this selector mean something on the cover? In doubt it can. */
function matters(selector){
 let rest='',i=0;const s=selector;
 while(i<s.length){
  const m=/^:(is|where|not|has|nth-[\w-]+|lang|dir)\(/.exec(s.slice(i));if(!m){rest+=s[i++];continue}
  let deep=1,j=i+m[0].length;const from=j;while(deep&&j<s.length){if(s[j]==='(')deep++;if(s[j]===')')deep--;j++}
  if((m[1]==='is'||m[1]==='where')&&!parts(s.slice(from,j-1)).some(matters))return false;
  if(m[1]==='has')return false;
  rest+=/[\w\])]$/.test(rest)?'':'*';i=j;
 }
 if((rest.match(/\[[^\]]*\]/g)||[]).some(a=>LATER.test(a)))return false;
 rest=rest.replace(/\[[^\]]*\]/g,'').replace(/::?[\w-]+(\([^)]*\))?/g,'');
 return (rest.match(/[.#]?-?[_a-z][\w-]*|\*/gi)||[]).every(t=>t[0]==='.'?known['.'].has(t.slice(1)):t[0]==='#'?known['#'].has(t.slice(1)):known.tag.has(t.toLowerCase()));
}
const first=css.clone();
first.walkRules(r=>{if(r.parent.type==='atrule'&&/keyframes$/.test(r.parent.name))return;const keep=r.selectors.filter(matters);if(keep.length)r.selectors=keep;else r.remove()});
const moves=new Set();first.walkDecls(/^(-webkit-)?animation(-name)?$/,d=>d.value.split(/[\s,]+/).forEach(w=>moves.add(w)));
first.walkAtRules(/keyframes$/,a=>{if(!moves.has(a.params))a.remove()});
for(let n=0;n<3;n++)first.walkAtRules(/^(media|supports|layer)$/,a=>{if(a.nodes&&!a.nodes.length)a.remove()});
// The letters are declared once, in the page: a second declaration would make the text blink.
css.walkAtRules('font-face',a=>a.remove());
const whole=css.toString(),inline=first.toString(),styleUrl=STATIC+'css/s3-'+createHash('sha256').update(whole).digest('hex').slice(0,8)+'.css';
must(!inline.includes('/media/'),'the cover asks for a picture in its style');writeFileSync(OUT+styleUrl,whole);

// 3. The page.
const early=html.match(/<script>(window\.s3Words=[\s\S]*?)<\/script>/);must(early,'app/early.js is missing');
const small=(await transform(early[1],{minify:true,target,supported:{destructuring:true}})).code.trim();must(!/<\/script/i.test(small),'early.js');
html=html.replace(early[0],()=>'').replace(sheet[0],'')
 .replace(/<link rel="preload" as="script"[^>]*>/g,'').replace(/<script[^>]* src="\/_next\/[^"]*"[^>]*><\/script>/g,'')
 .replace(/<script>(\(self\.__next_f|self\.__next_f)[\s\S]*?<\/script>/g,'').replace('<div hidden=""><!--$--><!--/$--></div>','').replace(/<\/main><\/div><!--\$--><!--\/\$-->/,'</main></div>').replace(/^<!DOCTYPE html><!--[\w-]*-->/,'<!DOCTYPE html>');
must(!/__next|\/_next\//.test(html),'something of the framework is left in the page');
const head='<style>'+inline+'</style><script>'+small+'</script><script type="module" src="'+entry.url+'" onerror="s3Again()"></script>'+near.map(u=>'<link rel="modulepreload" href="'+u+'"/>').join('');
html=html.replace(/<meta name="viewport"[^>]*>/,m=>m+head).replace('<body>','<body data-style="'+styleUrl+'" data-engine="'+scenes.join(' ')+'">');
must(html.includes(entry.url)&&html.includes('data-engine='),'the page has changed');
writeFileSync(OUT+'/index.html',html);

console.log('Light page:');
console.log('  page with the style of the cover '+kb(html)+', whole style sheet '+kb(whole));
for(const f of files)console.log('  '+(f===entry?'first ':near.includes(f.url)?'first ':'later ')+f.url.split('/').pop()+' '+kb(read(f.url)));
