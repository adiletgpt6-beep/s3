import {langs,type Lang} from '../../config';
import {calendarFile} from '../../event';
import {invitationSiteId} from '../../personal';
export const dynamic='force-static';
export const dynamicParams=false;
export const generateStaticParams=()=>langs.map(lang=>({file:lang+'.ics'}));
export async function GET(_:Request,{params}:{params:Promise<{file:string}>}){
 const lang=(await params).file.replace('.ics','') as Lang;
 return new Response(calendarFile(lang,invitationSiteId),{headers:{'Content-Type':'text/calendar; charset=utf-8'}});
}
