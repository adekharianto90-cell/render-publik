// One-off still render for Dec06 videos (aturan 1 Des id 13: stills dulu sebelum render).
// usage: node scripts/dec06-stills.mjs <CompId> <outDir> <frame,frame,...> [scale]
// Bundles src/index.ts once, renders the listed frames as f<frame>.jpg (scale 0.5).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const tmpDir = process.env.REMOTION_TMP || path.resolve(__dirname, "..", "..", ".remotion-tmp");
fs.mkdirSync(tmpDir, { recursive: true });
process.env.TEMP = process.env.TMP = tmpDir;
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
const [compId, outDir, framesArg, scale = "0.5"] = process.argv.slice(2);
if (!compId || !outDir || !framesArg) {
  console.error("usage: node scripts/dec06-stills.mjs <CompId> <outDir> <frame,frame,...> [scale]");
  process.exit(1);
}
fs.mkdirSync(outDir, { recursive: true });
const chromiumOptions = { gl: process.env.REMOTION_GL || "swangle" };
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), publicDir: path.resolve("public") });
const composition = await selectComposition({ serveUrl, id: compId, chromiumOptions });
console.log(compId, "duration", composition.durationInFrames);
const onBrowserLog = (l) => { if (l.type === "error" || l.type === "warning") console.log(`[${l.type}]`, l.text.slice(0, 300)); };
for (const f of framesArg.split(",").map(Number)) {
  const t0 = Date.now();
  await renderStill({ composition, serveUrl, frame: f, output: path.join(outDir, `f${f}.jpg`), imageFormat: "jpeg", jpegQuality: 88, scale: Number(scale),
    chromiumOptions, timeoutInMilliseconds: 180000, onBrowserLog });
  console.log("still", compId, f, ((Date.now() - t0) / 1000).toFixed(1) + "s");
}
console.log("DONE", compId);
