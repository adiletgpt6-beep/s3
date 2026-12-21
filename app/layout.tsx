import type { Metadata, Viewport } from 'next';
import './globals.css';
export const metadata: Metadata = {metadataBase:new URL('https://sakinah-s3.vercel.app'),title:'Азамат & Айдана · Sakinah',description:'Үйлөнүү тоюбузга чакырабыз',openGraph:{images:['/media/cover.webp']}};
export const viewport:Viewport={width:'device-width',initialScale:1,themeColor:'#173a2e'};
export default function Layout({children}:{children:React.ReactNode}){return <html lang="ky"><body>{children}</body></html>}
