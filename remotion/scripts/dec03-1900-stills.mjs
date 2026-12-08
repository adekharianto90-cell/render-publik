// usage: node scripts/dec03-1900-stills.mjs <outPrefix> <frame,frame,...> [scale]  (bundles once, jpeg)
// Same pattern as butini-stills.mjs: bundled Chromium, gl defaults to "swangle",
// TEMP/TMP default to the project .remotion-tmp folder (never /tmp, a 512 MB tmpfs).
// Requires Dec031900Short registered in src/Root.tsx (coordinator merges
// the three 3 Dec registrations); during production it used a temporary
// entry point src/Dec03_1900StillsRoot.tsx, deleted after stills were done.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const tmpDir = process.env.REMOTION_TMP || path.resolve(__dirname, "..", "..", ".remotion-tmp");
fs.mkdirSync(tmpDir, { recursive: true });
process.env.TEMP = process.env.TMP = tmpDir;
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
const [prefix, frames, scale = "0.5"] = process.argv.slice(2);
const chromiumOptions = { gl: process.env.REMOTION_GL || "swangle" };
const serveUrl = await bundle({ entryPoint: path.resolve(__dirname, "..", "src", "index.ts"), publicDir: path.resolve("public") });
const composition = await selectComposition({ serveUrl, id: "Dec031900Short", chromiumOptions });
const onBrowserLog = (l) => { if (l.type === "error" || l.type === "warning") console.log(`[${l.type}]`, l.text.slice(0, 300)); };
for (const f of frames.split(",").map(Number)) {
  const t0 = Date.now();
  await renderStill({ composition, serveUrl, frame: f, output: `${prefix}${f}.jpg`, imageFormat: "jpeg", jpegQuality: 88, scale: Number(scale),
    chromiumOptions, timeoutInMilliseconds: 180000, onBrowserLog });
  console.log("still", f, ((Date.now() - t0) / 1000).toFixed(1) + "s");
}
