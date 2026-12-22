# Sakinah · S3 — Emerald
Stage 1: mobile-first Next.js invitation, six languages, two supplied videos, automatic/manual quality. No admin, API, analytics or database. RSVP demo is stored in localStorage on the guest's device.
- `npm install && npm run dev`
- `npm run build` creates static export in out/
- `/?mode=manual&quality=lite`, medium, ultra
- `/?guest=Асан&lang=ky`
- Wedding details are demonstration values in app/config.ts.
- Three independent H.264 encodes 360/540/720, silent video and separate audio track. Source 3 is only visual inspiration, not site content.
- Architecture inspired by S1 (Next, centralized config and six locales) and S2 (single audio element, timed opening fallback, seek throttling, mobile details). No admin connection until stage 2.

V2: separate language and temporary quality controls, RSVP shortcut, hand pointing to seal, glass cards over the entire scroll-driven scene, animated countdown and single circular 2GIS link. Public settings are read-only from the S3 admin endpoint if S3 is registered; otherwise default text remains. Supports `guest_greet_ky` etc., `guest_ky` etc., and optional `invitation_text_ky` (or `invitation_text`) multiline override. No admin mutations or server RSVP.

V3: S3 is a first-class template in the shared owner/client admin. The site exposes /sakinah-invitation.json for connection checks and sends view/open/reply events to the same public API as S1/S2. Personal UUID links load the server reply; public replies are confirmed only after HTTP 204. A code must be issued in the owner cabinet before live guest access. Codes are never stored in this repository. Copies must replace invitationSiteId and deploy to their own verified origin.

V4 (optimization, same approach as S1/S2): quality is chosen automatically in `app/quality.ts` — phone tier (S1: memory, cores, screen) capped by network (S2: Save-Data/2G → lite, 3G or downlink < 1.5 → medium) and by the measured download speed of the page (needed on iPhone, which has no Network Information API: < 0.8 Mbit/s → lite, < 2.5 → medium). The opening film is preloaded while the cover is shown (not on Save-Data/2G); the scroll film is downloaded into memory during the opening on Chrome/Android and loaded natively on iOS/Safari (WebKit blob issue from S2), with one direct retry and a fallback to posters after repeated slow seeks. On 2G or Save-Data (as in S2) no film is loaded at all: the invitation fades in at once over the posters. `story-ultra.mp4` re-encoded with a keyframe every 12 frames for smooth scrubbing (lite/medium already ~11). Font is WOFF2 (WOFF fallback), cover and font are preloaded, music has faststart, media/fonts are cached via `vercel.json`. `npm run check` = types + unit tests + build.

V5: `noindex` (invitations are personal), a tab/home-screen icon (`app/icon.png`, `app/apple-icon.png`) and a JPEG link preview (`public/og.jpg`, 1200x630), because some messengers do not show WebP.

V6: the demo buttons hide while scrolling down and return on scroll up, as in S1/S2.

V7 (stage): the couple's film stays the background of the whole invitation; pinned scenes move over it. `app/stage.ts` is the scroll director (only transform, opacity and clip-path; a scene is `data-scene`, a moving part is `data-m`), `app/fx.ts` is the single canvas (rose petals, gold dust, storms, the two golden rings), `app/stage.css` holds the look, pictures are in `public/media/scene`. Order: names scatter into petals → the letter rises from the emerald envelope → calendar with a gold ring around the day → countdown wreath → gold watch that runs through the programme → map with the dove flying along the road, where the restaurant (`hall.webp`, cut from the same map picture) grows out behind opening gates under a lit sign → silk in the wedding colours → reply sealed with the cameo and taken by the dove → rings. The road is the `road` path in `app/page.tsx`, drawn over `map.webp`: change them together. Programme medallions follow the order of `wedding.times`. Weak phones get fewer particles and no shadows; with reduced motion scenes are an ordinary page. RSVP, admin API, languages, quality tiers and links are unchanged.

Timed effects (`data-live` / `data-on`): the letter writes itself, date drums, watch, hall, dress-code drops and the reply frame play by themselves once in sight, so scenes stay short (about 11 screens in all). Neighbouring scenes overlap; their boxes let taps through (`pointer-events`), only cards and links take them. Without the director or with reduced motion everything is simply visible.

Opening: `app/opening.ts` lays light, doves, petals and rings over `opening-*.mp4` by the film clock (beats are in seconds of the film), speeds up its slow middle and opens the invitation at the brightest moment; "skip" and any film failure still go straight to the first scene. The cover no longer shows the date. `@keyframes` names are shared with `globals.css`: keep them unique.
