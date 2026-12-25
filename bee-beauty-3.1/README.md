# BEE BEAUTY 3.1 — Prema Makeover

Cloud-ready website + business management portal for Bee Beauty Prema Makeover, Gudiyatham. Astro server-rendered public pages, React islands, Cloudflare Worker, D1 and R2. All technology is free to use; free-tier limits and optional services may incur costs. This ZIP is **source code**, not a deployed site.

## Quick start — Windows

1. Extract ZIP. Install Node.js 22+ from https://nodejs.org/ (Python 3 optional for tests/migration).
2. Open `bee-beauty-3.1` in VS Code. Double-click `start-windows.bat`, OR open a PowerShell terminal:

```powershell
npm ci
Copy-Item .dev.vars.example .dev.vars
npm run db:local
npm run dev
```

Open http://127.0.0.1:8787/; English public website. Tamil: http://127.0.0.1:8787/ta. Admin: http://127.0.0.1:8787/admin. Select Owner and use initial local password requested by owner: `Diversity@123`. This password is intentionally only accepted on loopback URLs. **Before any public deployment, replace it with a unique 16+ character secret using Wrangler secret put.** Never commit .dev.vars or real secrets. Staff local default: `BeeStaff@1234` (separate from owner). Both example passwords are refused on non-loopback URLs. If .dev.vars is absent or either value is empty, the loopback-only defaults are used. For a configured custom password, use that password rather than the example. Restart after changing .dev.vars. Do not expose local development to the internet. Keep terminal open; Ctrl+C stops it.

## Review the website

- Light Ivory / Gold and Dark Midnight Navy / Royal Gold design; follows device preference by default, visitor toggle persists in browser; CSS 3D perspective, floating brand emblem, React Bits SpotlightCard & StarBorder with license preserved; no paid design assets. Motion off/subtle/full selectable. Reduced-motion preference honored.
- Supplied BB crown original + transparent variant + compact mark + favicon (ICO 16/32/48) + Apple/PWA icons in `public/photos/`. Decorative hero/still-life images are illustrative AI concepts from v2, not real customer work. Supplied Google Maps/Facebook-link screenshots are in `photos/references/`, never shipped as public gallery images; the links are integrated directly. Source PDF is deliberately not bundled because it contains prices. The extracted service JSON includes no prices. The AI-assisted logo variants preserve the brand, but are adaptations rather than exact vector tracing.
- 20 categories and 137 individual catalogue rows, from the non-combo portion of the PDF. All public prices omitted (including service JSON and structured data); internal prices can be entered for invoices. Tamil names translated/transliterated for every imported item; owner should review local spelling and ambiguous source wording such as “Full Face Laziers” and “Advanced GDD.” The admin operational UI is English.
- Gallery starts blank; upload genuine customer-approved images under Photo albums. Browser resizes large uploads (where supported); R2 file limit is 5 MB. Upload multi-image albums, reorder/remove images, publish (or unpublish); masonry layout and lightbox. Deleting a record does not delete its underlying R2 object; manage stale media through Cloudflare with care.
- Business address, provided Google Maps/Plus Code, two Instagram accounts and Facebook URL, email, founder Prema and WhatsApp number provided by owner integrated. Maps directions uses supplied short link, map iframe uses supplied address and Plus Code (verified embed URL configurable). Instagram profile links are always visible. Official API auto-feed for two authorized professional accounts is available after configuration; manually supplied public post/reel embeds also work subject to Instagram settings. No scraping. Review button links to provided Google listing; no fake ratings.

## Owner admin — first launch

1. **Availability calendar:** dates open by default except configured weekly holidays and manual overrides. Default hours 09:00–22:00 IST, arrival intervals 15 minutes (last 21:45). Select a date and open/close it or block/reopen individual times. Month buttons open, close or reset dates. Unlimited simultaneous bookings per open arrival time, 366-day horizon. Past times hidden. Closing a date or time does not cancel existing confirmed appointments. Calendar refreshes every 10 seconds and on focus; D1 rechecks date and time availability atomically. No staff selection. Rate limit prevents abusive repeated submissions, not a daily booking cap.
2. **Appointments:** read bookings, selected services, Others, notes, phone number, date, arrival time, and status. Customers receive on-screen confirmation and an optional free WhatsApp button with reference, date and arrival time. Clicking opens WhatsApp for the customer to send manually; no automated WhatsApp delivery claimed. Owner can contact customer manually, cancel or mark completed. Earlier time/staff appointment records remain in database.
3. **Business & SEO:** visual editor tabs:
   - Business details (founder, email, title, address, phone/WhatsApp, directions, social links, hours/weekly holidays, booking notice).
   - Theme & animations: editable light and dark color palettes (eight tokens each), default appearance, motion setting, live swatch preview, reset.
   - Page text: English/Tamil copy editor for each page, navigation, homepage section headings, form labels, privacy policy, footer, promo.
   - Images: logo, favicon, hero, bridal and about images. App icons remain bundled sizes by default.
   - Navigation: toggle and reorder links; section toggles; public pages remain accessible by direct URL; Home/Book fixed.
   - SEO: Google verification token, GA4 measurement ID (opt-in), page title/description overrides. Use confirmed custom path e.g. /services/threading-eyebrow or /ta/services/threading-eyebrow.
   - Promotions: editable dismissible announcement banner; offers module separately publishes current offers.
   - Save edits then open public website. Site layout and operational labels are not a freeform drag/drop CMS — structured content is editable. Use service/album/reviews modules for collections; service category names are editable per record.
4. **CRM and billing:** customer CRUD, CSV import/export (max 50), invoice selection from internal menu, custom line items, discount, tax, partial payments, PDF, secure bearer link and manual WhatsApp sharing. Blank service prices must be entered on invoice; no GSTIN assumed. PDF Helvetica ASCII rendering of Tamil needs future Unicode font support. Loyalty/referrals/memberships are manually managed customer-linked ledger records; inventory and expenses remain manually maintained. No payment gateway, auto payroll or automatic reminders.
5. **Marketing:** official Meta Cloud API campaign processing only if credentials/approved variable-free template configured, consent required. Manual WhatsApp chat is independent and free. Bulk API fees may apply; no live provider credentials tested.
6. **Backups:** owner JSON backup (records + date calendar + R2 metadata; no R2 image bytes); SQL export with script. Keep private and encrypt. Never copy customer PII or secrets into public repo. Retention/deletion procedure, tax/legal compliance and security review remain owner responsibilities.

## Cloudflare workers.dev (free-tier target)

Keep pinned Astro 5 + Cloudflare adapter 12 + Wrangler 4. Use Node 22+, npm ci, and your Cloudflare account. Local mode needs no Cloudflare account. Free D1/Workers plan and R2 allowance have limits; R2 may require billing activation. No custom domain required.

```bash
npx wrangler login
npx wrangler d1 create bee-beauty
npx wrangler r2 bucket create bee-beauty-media
```

Replace placeholder D1 ID in wrangler.jsonc with actual database ID; preserve binding names DB, MEDIA and bucket name. If migrating V2, point to its existing DB only after secure backup/staging verification. Set PUBLIC_ORIGIN to preferred HTTPS workers.dev hostname after Cloudflare provides it; use no trailing path. Run:

```bash
npm run db:remote
npx wrangler secret put ADMIN_PASSWORD
# Choose a NEW long unique password, not the local example.
# Optional:
npx wrangler secret put STAFF_PASSWORD
npm run deploy
```

The adapter may emit a generic KV session warning; this application uses D1 sessions rather than Astro KV. Worker wrapper serves built Astro and cron for campaign and session cleanup. Monitor costs; no automated account setup performed. Ensure HTTPS, restrict credential distribution, consider WAF/Turnstile, review privacy notice, and test live before sharing.

Cloudflare docs: https://developers.cloudflare.com/workers/ ; https://developers.cloudflare.com/d1/platform/pricing/ ; https://developers.cloudflare.com/r2/pricing/ ; https://v5.docs.astro.build/en/guides/integrations-guide/cloudflare/

## SEO launch checklist

- Actual dynamic XML: `/sitemap.xml`. Actual `/robots.txt`. Sitemap contains both English and Tamil URLs for published services/albums, not admin or invoice routes.
- Each public page server-renders canonical and hreflang tags, page title/description, OG image, BeautySalon and Service schema (no prices or fake ratings), semantic headings, descriptive alt text. Invalid paths return 404.
- Claim/verify Google Business Profile via https://business.google.com/. Keep NAP/name, phone, hours and address consistent. The map link is supplied, not independently verified against live Google listing. Set a direct review link once obtained. 
- Add site to https://search.google.com/search-console/ . Enter verification token via admin. Submit the full public `/sitemap.xml` after deployment. Set PUBLIC_ORIGIN correctly and confirm all URLs return 200.
- Write genuine local service descriptions; avoid keyword stuffing and duplicate descriptions. Publish actual portfolio and service descriptions. GA4 optional and opt-in. Verify Rich Results Test, Core Web Vitals, accessibility and indexing; no guaranteed ranking.
- PWA manifest and service worker (static assets/offline fallback; never cache admin or API data). Test actual installation in device browsers.

## Upgrade from V2 and migrate V1

V3 retains V2 records, sessions, invoices, customers, media, campaigns and business schema. Back up D1 and R2 separately. V3 migration 0003 adds booking_dates, confirmed business defaults, original logo paths, and publication of imported services with no prices. Untouched initial v2 seed records are draft-hidden to avoid duplication; custom/priced records remain. V3 migration 0004 adds missing Tamil names. V3.1 migration 0005 adds time blocks and official Instagram cache, updates only untouched default wording, and enables default opening hours when empty. Existing manual closures and historical appointments are preserved; clear overrides using Reset to weekly schedule. Old journal records are archived in backups, with no public or admin journal page. Test on staging before applying to live D1. Copy custom settings and review before deploying; the confirmed new business identity is intentionally applied in 0003.

For local V2 or V3.0 data: stop server, back up its .wrangler/state directory, then copy state into the V3.1 folder only if binding/DB ID is identical; run migrations locally. Do not include .wrangler or .dev.vars in ZIP/Git. In V1 Python project, use original backup utility, then scripts/migrate-v1.py against an original SQLite backup; safest migrate into staging V2 first and verify totals, images, credentials and records, then apply V3 migrations as above. V1 script converts records, prices in paise, upload paths, generates new invoice bearer links and preserves legacy appointment status but resets its workflow to Requested; manually map/check imported appointments. Do not migrate passwords, sessions or old queued campaigns. Live production data not available for testing. Backups must be treated as private.

## Tests

```bash
npm test
npm run build
```

Node unit tests + SQLite schema verification. `tests/smoke.py` verifies real Worker/D1/R2 local HTTP operations and XML. `tests/browser_smoke.py` optionally uses Python Playwright and Chromium; creates synthetic bookings and expects disposable local database. Never run on production. PowerShell: `$env:BB_TEST_PASSWORD="your-local-test-password"; python tests/smoke.py`. Use CHROMIUM_PATH to point at installed Chromium and BB_TEST_URL to use a different local port. Use BB_BROWSER=firefox or BB_BROWSER=webkit for corresponding installed Playwright browsers. tests/preferences_smoke.py tests schedule overrides, individual time blocks, permissions and local defaults. See TEST_RESULTS.md for release validation. No installed dependencies, builds, production secrets, database state or test records shipped. The local password examples are intentional.

Limitations: Google links are external and not authenticated Google Business management APIs; Instagram official feed requires credentials, live provider checks, deployment, SEO indexing, actual Safari/iOS, Edge and physical-device and production load tests are not completed (headless Chromium, Firefox and WebKit engine checks passed). Owner/editor content strings and translated catalogue should be reviewed by Prema. Admin dashboard remains English. No actual price data included, no historical offers preloaded, no mock portfolio. Default password local only; do not use it remotely.


## 3.1 — Troubleshooting owner/staff login

Use `http://localhost:8787/admin` or `http://127.0.0.1:8787/admin` with the Owner role / `Diversity@123`; Staff / `BeeStaff@1234` on local development only. Do not add a space to either password. From the project directory copy .dev.vars.example to .dev.vars if missing and restart Wrangler. Eight failed attempts trigger a 15-minute rate limit. If testing on a LAN address, preview or workers.dev, these known defaults are deliberately refused; provision unique 16+ character secrets for both roles. No passwords should be sent in chat or committed to Git. To change local passwords edit .dev.vars, restart; to rotate deployed credentials use Wrangler secrets. Old sessions expire after 8 hours; revoke sessions explicitly in D1 after secret rotation if necessary.

## Official Instagram automatic feed (two accounts)

Both provided profile links work without a token. A public profile alone does **not** authorize Graph API access. Switch each account to a professional (business/creator) account if necessary. In the owner-controlled Meta app configure Instagram API with Instagram Login, obtain the Instagram professional account ID and access token for each account with `instagram_business_basic` permission. Use the official authorization flow / app dashboard and approved access appropriate to your account; obtain and renew tokens according to Meta instructions. In wrangler.jsonc set `IG_API_VERSION` to a supported Graph API version from your app dashboard, and `IG_ACCOUNT_1` / `IG_ACCOUNT_2` to numeric IDs. Store tokens securely:

```bash
npx wrangler secret put IG_TOKEN_1
npx wrangler secret put IG_TOKEN_2
```

In local testing set the corresponding values in the private .dev.vars. The Worker requests the latest eight media permalinks per account using the official Graph API with an authorization header, caches the sanitized results in D1, and checks for refresh every five minutes (successful data cached for 30 minutes). Admin > Business & SEO > Social & WhatsApp API shows configuration, status and manual sync. No customer data is sent to Instagram. Embedded content is delivered by Instagram and may be blocked by privacy controls; the account links remain available. Last good cache retained up to seven days on provider errors. Do not put tokens in the website editor. Live API authorization and token renewal were not tested; token renewal is a manual owner task.

Official documentation: https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/

## WhatsApp Business API setup

Free click-to-chat remains usable without credentials. To enable official campaigns, create/authorize your Meta Business app, add WhatsApp, register the business number and get the WhatsApp phone-number ID and authorized token. Configure `WA_PHONE_ID`, `WA_API_VERSION`, `WA_TEMPLATE` (approved variable-free marketing template), `WA_LANGUAGE` in wrangler.jsonc. Use `npx wrangler secret put WA_TOKEN`, `npx wrangler secret put WA_APP_SECRET` and `npx wrangler secret put WA_VERIFY_TOKEN`. Configure webhook URL `https://YOUR-HOST/api/webhook` with the same verification token; subscribe to message-status events. Send only to opted-in contacts. The API is not a free unlimited messaging service. On-screen booking confirmation and optional WhatsApp chat do not trigger automatic messages. No credentials have been generated or account access undertaken. Official documentation: https://developers.facebook.com/documentation/business-messaging/whatsapp/overview/
