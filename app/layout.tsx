import type { Metadata, Viewport } from 'next';
import {readFileSync} from 'node:fs';
import {dict,langs,wedding} from './config';
import './globals.css';
import './stage.css';
export const metadata: Metadata = {metadataBase:new URL('https://sakinah-s3.vercel.app'),title:'Нурбек & Арууке',description:'Сиздерди үйлөнүү тоюбузга чакырабыз',robots:{index:false,follow:false},openGraph:{type:'website',images:[{url:'/og.jpg',width:1200,height:630}]}};
export const viewport:Viewport={width:'device-width',initialScale:1,themeColor:'#173a2e'};
// app/early.js runs before the first paint: the first picture, the language of the cover and an early tap do not wait for the code.
const WORDS=Object.fromEntries(langs.map(l=>{const d=dict(l);return [l,[d.dear,d.dearName,d.invite,d.open,wedding.names[l],/^[a-z]/i.test(d.dear)?1:0]]}));
const EARLY='window.s3Words='+JSON.stringify(WORDS)+';'+readFileSync('app/early.js','utf8');
export default function Layout({children}:{children:React.ReactNode}){
 return <html lang="ky" suppressHydrationWarning><head><script dangerouslySetInnerHTML={{__html:EARLY}}/></head><body><div id="s3">{children}</div></body></html>}
