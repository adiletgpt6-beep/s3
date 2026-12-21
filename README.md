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
