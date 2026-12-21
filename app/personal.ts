import {langs,type Lang} from './config';
export type Localized = Partial<Record<Lang,string>>;
export const invitationAdmin = 'https://priglasitelnuiadmin.vercel.app/api/invitation';
export const invitationSiteId = 's3';
// Guest-only public read. A missing S3 admin record is harmless; no analytics or RSVP writes.
function clean(value:unknown,max:number,multiline=false):string|undefined {
 if(typeof value!=='string')return;
 const text=value.trim();
 if(!text||text.length>max||/[<>]/.test(text)||(!multiline&&/[\p{Cc}\p{Cf}]/u.test(text)))return;
 return text;
}
export function readPersonal(p:URLSearchParams){
 const names:Localized={},greetings:Localized={},texts:Localized={};
 for(const lang of langs){
  const name=clean(p.get('guest_'+lang),120),greet=clean(p.get('guest_greet_'+lang),160),text=clean(p.get('invitation_text_'+lang),5000,true);
  if(name)names[lang]=name;if(greet)greetings[lang]=greet;if(text)texts[lang]=text;
 }
 const guest=clean(p.get('guest'),120)||'';
 const text=clean(p.get('invitation_text'),5000,true);
 return {guest,names,greetings,texts,text};
}
export function readPublishedText(value:unknown):Localized{
 const out:Localized={};if(!value||typeof value!=='object')return out;
 for(const lang of langs){const text=clean((value as Record<string,unknown>)[lang],5000,true);if(text)out[lang]=text}
 return out;
}
