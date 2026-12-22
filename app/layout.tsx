import type { Metadata, Viewport } from 'next';
import {preload} from 'react-dom';
import './globals.css';
import './stage.css';
export const metadata: Metadata = {metadataBase:new URL('https://sakinah-s3.vercel.app'),title:'Нурбек & Арууке',description:'Сиздерди үйлөнүү тоюбузга чакырабыз',robots:{index:false,follow:false},openGraph:{type:'website',images:[{url:'/og.jpg',width:1200,height:630}]}};
export const viewport:Viewport={width:'device-width',initialScale:1,themeColor:'#173a2e'};
export default function Layout({children}:{children:React.ReactNode}){
 // The cover is a CSS background (the LCP element): let the browser fetch it and the display font with the HTML.
 preload('/media/cover.webp',{as:'image',fetchPriority:'high'});
 preload('/fonts/cormorant.woff2',{as:'font',type:'font/woff2',crossOrigin:''});
 return <html lang="ky"><body>{children}</body></html>}
