'use client';

import {useEffect,useState} from 'react';
import type {Lang} from './config';
import {invitationSiteId} from './personal';

const TEMPLATE_ORIGIN='https://sakinah-s3.vercel.app';
const CATALOG='https://sakinah-day.vercel.app/';
const WHATSAPP='996998083828';
const labels:Record<Lang,{catalog:string;order:string;message:string}>={
 ky:{catalog:'Шаблондор',order:'Буйрутма берүү',message:'Саламатсызбы! S3 «Зымырыт конверт» чакыруу шаблонуна буйрутма бергим келет.'},
 ru:{catalog:'Шаблоны',order:'Заказать шаблон',message:'Здравствуйте! Хочу заказать шаблон приглашения S3 «Изумрудный конверт».'},
 kk:{catalog:'Үлгілер',order:'Тапсырыс беру',message:'Сәлеметсіз бе! S3 «Зүбәржат конверт» шақыру үлгісіне тапсырыс бергім келеді.'},
 uz:{catalog:'Shablonlar',order:'Buyurtma berish',message:'Assalomu alaykum! S3 «Zumrad konvert» taklifnoma shablonini buyurtma qilmoqchiman.'},
 tr:{catalog:'Şablonlar',order:'Sipariş ver',message:'Merhaba! S3 «Zümrüt zarf» davetiye şablonunu sipariş etmek istiyorum.'},
 en:{catalog:'Templates',order:'Order template',message:'Hello! I would like to order the S3 Emerald Envelope invitation template.'},
};

export function isTemplateDemo(url:URL,siteId=invitationSiteId){
 if(siteId!=='s3')return false;
 if(url.origin!==TEMPLATE_ORIGIN&&!['localhost','127.0.0.1'].includes(url.hostname))return false;
 // Keep sales actions out of invitations addressed to actual guests.
 return ![...url.searchParams.keys()].some(key=>key==='invitation'||key==='guest'||key.startsWith('guest_'));
}

export function DemoActions({lang}:{lang:Lang}){
 const [show,setShow]=useState(false);
 const [away,setAway]=useState(false);
 useEffect(()=>{setShow(isTemplateDemo(new URL(window.location.href)))},[]);
 // Step aside while the guest reads down, come back on scroll up.
 useEffect(()=>{
  let from=window.scrollY;
  const onScroll=()=>{
   const y=window.scrollY;
   if(y>=40&&Math.abs(y-from)<12)return;
   setAway(y>=40&&y>from);
   from=y;
  };
  window.addEventListener('scroll',onScroll,{passive:true});
  return ()=>window.removeEventListener('scroll',onScroll);
 },[]);
 if(!show)return null;
 const d=labels[lang];
 const back=new URL(CATALOG);back.searchParams.set('lang',lang);
 const sample=new URL(TEMPLATE_ORIGIN);sample.searchParams.set('lang',lang);
 const order='https://wa.me/'+WHATSAPP+'?text='+encodeURIComponent(d.message+'\n'+sample.href);
 return <nav className={away?'demo-bar is-away':'demo-bar'} aria-label={d.catalog}>
  <a href={back.href} className="demo-action demo-back" data-catalog-button>
   <svg width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M15 5l-7 7 7 7" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"/></svg>
   <span>{d.catalog}</span>
  </a>
  <a href={order} target="_blank" rel="noopener noreferrer" className="demo-action demo-order" data-order-button>
   <svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path fill="#25d366" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm5.8 14.2c-.2.7-1.4 1.3-2 1.4-.5.1-1.2.1-1.9-.1a17 17 0 0 1-1.8-.7 13.6 13.6 0 0 1-5.2-4.6c-.4-.5-1.2-1.6-1.2-3s.8-2.2 1-2.5c.3-.3.6-.4.8-.4h.6c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .6l-.3.5-.4.5c-.2.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.4 1.2 2.1 1.5 2.4 1.5.3.2.5.1.7-.1l.9-1.1c.2-.3.4-.4.7-.2l2 1c.3.1.5.2.5.3.1.2.1.8-.1 1.5Z"/></svg>
   <span>{d.order}</span>
  </a>
 </nav>
}
