# Frameisle Website

The official landing page for Frameisle. It is intentionally isolated from the
macOS app source so the website can be developed and deployed independently.
The site is available in the same 17 languages as the app.

## Local development

```bash
npm install
npm run dev
```

The site defaults to English and follows the browser language, with a manual
language picker on every page.

## GitHub Pages build (current deployment)

Public builds are hosted at
`https://xlongdev.github.io/frameisle-player/` with no custom domain, Cloudflare
account, or signing key. Generate the static site with:

```bash
npm run build:pages
```

The output is `dist/client`, ready to publish from the repository root or the
`Website/` directory with GitHub Actions. It contains a `.nojekyll` marker, a
`/download` redirect to GitHub Releases, a static `privacy.txt` and
`license.txt`, and a `/releases` entry page.

The Cloudflare Worker endpoints (`/api/releases.json`, `/api/locale`, and
`/updates/appcast.xml`) are deliberately absent from this build. Sparkle stays
disabled in the distributed app, and the download button links directly to
GitHub Releases. A release catalog can be added later, once a signed release
is published.

## Cloudflare build (future custom domain)

```bash
npm run build
npm run dev:cloudflare
```

This emits the Worker plus static assets and reads the release catalog from
R2. See [Cloudflare deployment and publishing](DEPLOYMENT.md).

## Download link

The Cloudflare default download destination is `/download`, which resolves the
current release from R2. `/releases` and the homepage version badge read the
same catalog. To override the destination, set `VITE_DOWNLOAD_URL`.

## Verification

```bash
npm run test:i18n
npm run test:sites
npm run check:worker
npm run test:releases
npm run build:pages
```
