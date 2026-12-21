import {invitationAdmin,invitationSiteId} from '../personal';
export const dynamic='force-static';
export function GET(){return Response.json({format:'sakinah-invitation/1',siteId:invitationSiteId,adminEndpoint:invitationAdmin})}
