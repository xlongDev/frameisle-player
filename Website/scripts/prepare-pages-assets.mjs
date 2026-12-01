#!/usr/bin/env node
import { copyFile, mkdir, writeFile } from "node:fs/promises";

// GitHub Pages only serves static files. The Cloudflare Worker endpoints are
// intentionally omitted: Sparkle stays disabled until there is a signing key,
// and the download button points straight at GitHub Releases.
const out = new URL("../dist/client/", import.meta.url);
const releases = "https://github.com/xlongDev/frameisle-player/releases/latest";

await Promise.all([
  copyFile(new URL("../../PRIVACY.md", import.meta.url), new URL("privacy.txt", out)),
  copyFile(new URL("../../LICENSE", import.meta.url), new URL("license.txt", out)),
]);

await mkdir(new URL("releases/", out), { recursive: true });
await copyFile(new URL("index.html", out), new URL("releases/index.html", out));

await mkdir(new URL("download/", out), { recursive: true });
await writeFile(new URL(".nojekyll", out), "");
await writeFile(new URL("download/index.html", out), `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta http-equiv="refresh" content="0; url=${releases}">
    <title>Frameisle Player downloads</title>
  </head>
  <body>
    <p>Redirecting to <a href="${releases}">GitHub Releases</a>…</p>
  </body>
</html>
`);

console.log("Prepared GitHub Pages assets in dist/client");
