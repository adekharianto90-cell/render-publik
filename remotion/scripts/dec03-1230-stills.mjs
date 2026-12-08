// usage: node scripts/dec03-1230-stills.mjs <outPrefix> <frame,frame,...> [scale]
// Stills lokal Dec031230Short via sandbox entry (komposisi belum terdaftar
// di Root.tsx). Model: scripts/rian-stills.mjs.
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
const entry = process.env.BRIDGE_ENTRY || path.resolve("src/sandboxes/dec03_1230/index.tsx");
const serveUrl = await bundle({ entryPoint: entry, publicDir: path.resolve("public") });
const composition = await selectComposition({ serveUrl, id: "Dec031230Short", chromiumOptions });
const onBrowserLog = (l) => { if (l.type === "error" || l.type === "warning") console.log(`[${l.type}]`, l.text.slice(0, 300)); };
for (const f of frames.split(",").map(Number)) {
  const t0 = Date.now();
  await renderStill({ composition, serveUrl, frame: f, output: `${prefix}${f}.jpg`, imageFormat: "jpeg", jpegQuality: 88, scale: Number(scale),
    chromiumOptions, timeoutInMilliseconds: 180000, onBrowserLog });
  console.log("still", f, ((Date.now() - t0) / 1000).toFixed(1) + "s");
}
