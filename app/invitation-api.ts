import {invitationAdmin,invitationSiteId} from './personal';
const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
type Reply={attend:'yes'|'no';people:number;note?:string};
let visitId:string|undefined;
export function settingsUrl(){return invitationAdmin+'?site='+encodeURIComponent(invitationSiteId)}
function checkedUrl(){
 if(invitationSiteId==='s3'&&location.origin!=='https://sakinah-s3.vercel.app'&&!['localhost','127.0.0.1'].includes(location.hostname))throw Error('Wrong template origin');
 return settingsUrl();
}
export function readInvitationId(){const id=new URLSearchParams(location.search).get('invitation');return id&&uuid.test(id)?id:null}
function invitation(){const id=readInvitationId();if(!id&&new URLSearchParams(location.search).has('invitation'))throw Error('Invalid invitation');return id}
export async function readPersonalInvitation(signal?:AbortSignal):Promise<{name:string;reply:Reply|null}|null>{
 const id=invitation();if(!id)return null;
 const response=await fetch(checkedUrl()+'&invitation='+encodeURIComponent(id),{signal,cache:'no-store',referrerPolicy:'no-referrer'});
 if(!response.ok)throw Error('Failed to load personal invitation');
 return response.json();
}
function post(body:object){return fetch(checkedUrl(),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),referrerPolicy:'no-referrer'})}
export function trackInvitation(event:'view'|'open'){
 try{visitId??=crypto.randomUUID();void post({event,visitId,invitation:invitation()}).catch(()=>{});}catch{}
}
export async function sendReply(reply:Reply&{name:string},edit:boolean,publicId:string|null){
 const id=invitation();visitId??=crypto.randomUUID();
 const publicUuid=publicId&&uuid.test(publicId)?publicId:visitId;
 const response=await post({event:'reply',invitation:id,attend:reply.attend,people:reply.attend==='yes'?reply.people:null,note:reply.note?.trim()||'',...(id?{edit}:{name:reply.name.trim(),visitId:publicUuid})});
 if(id&&response.status===409){const existing=await readPersonalInvitation();if(existing?.reply)return {reply:existing.reply,uuid:null};}
 if(response.status!==204)throw Error('Reply not saved');
 return {reply,uuid:id?null:publicUuid};
}
