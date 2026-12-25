# BEE BEAUTY 3.1.0 — release validation

## Passed
- Seven Node unit tests (including mock official Instagram API sync and sanitized cache, provider error fallback, strict phone and 15-minute arrival schedule).
- SQLite schema tests: five migrations, 137 services / 20 categories, no public prices, default-open schedule, simultaneous arrival bookings, atomic time/date closure, customer uniqueness.
- Fresh local D1 migration, Astro optimized production build and Wrangler deployment dry run.
- Worker HTTP integration: public and Tamil routes, XML sitemap excluding journal, no public prices, theme and bilingual copy, manual closure, date/time booking, multi-service selection, Others, consent, CRM, invoice PDF and payments, gallery R2 simulation, backup, owner and staff permissions.
- Preferences HTTP smoke with .dev.vars absent: owner and separate staff default login, weekly holiday override/reset, changed business hours, per-time blocks/reopen, editable light palette, integration status, restricted staff access.
- Real headless Chromium, Firefox and WebKit: desktop 1440px and mobile 390px, device-light initial theme, light-to-dark switch, image loading, React Bits hydration, search, mobile navigation, Tamil page, owner login, calendar, admin visual editor, numeric booking input, multi-service time-based confirmation. WebKit WPE headless works despite a host check for missing desktop GTK libraries. These are browser-engine tests, not actual Safari/iOS, Edge, physical devices, or all historical browsers.

## Not completed / environment-specific
- No live Cloudflare deployment, production traffic/load, DNS or real historical data migration.
- Meta Instagram and WhatsApp credentials were not supplied or generated; official Instagram requests/cache were tested with mock provider responses only. No external live message or account verification. Links and manual WhatsApp chat available without API.
- Real Windows startup not executed; tested with Node 24 in Linux. Instructions support Node 22+.
- Tamil public copy should be reviewed by owner; admin is English and existing PDF invoice generator lacks Tamil Unicode fonts.
- Gallery intentionally empty; decorative images are illustrative. No test records, real secrets, installed dependencies or local database state shipped.
