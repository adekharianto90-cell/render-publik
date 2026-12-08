// usage: node scripts/nov30-stills-r4.mjs <outDir> — round-4 final verification
// stills for the last two fixes (suffix _r4).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const tmpDir = process.env.REMOTION_TMP || path.resolve(__dirname, "..", "..", ".remotion-tmp");
fs.mkdirSync(tmpDir, { recursive: true });
process.env.TEMP = process.env.TMP = tmpDir;
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";

const outDir = process.argv[2];
if (!outDir) { console.error("usage: node scripts/nov30-stills-r4.mjs <outDir>"); process.exit(1); }
fs.mkdirSync(outDir, { recursive: true });

// [compId, prefix, frames[]]
const PLAN = [
  ["Nov301230Short", "1230", [345]],        // papan: kanvas 1280 (teks bermargin)
  ["Nov302200Short", "2200", [1245, 1545]], // fill hangat dari arah kamera (wajah)
];

const chromiumOptions = { gl: process.env.REMOTION_GL || "swangle" };
const serveUrl = await bundle({
  entryPoint: path.resolve(process.env.BRIDGE_ENTRY || "src/index.ts"),
  publicDir: path.resolve("public"),
});
const onBrowserLog = (l) => {
  if (l.type === "error" || l.type === "warning") console.log(`[${l.type}]`, l.text.slice(0, 300));
};
for (const [compId, prefix, frames] of PLAN) {
  const composition = await selectComposition({ serveUrl, id: compId, chromiumOptions });
  console.log(compId, "duration", composition.durationInFrames);
  for (const f of frames) {
    const t0 = Date.now();
    await renderStill({
      composition, serveUrl, frame: f,
      output: path.join(outDir, `nov30_${prefix}_f${f}_r4.jpg`),
      imageFormat: "jpeg", jpegQuality: 88, scale: 0.5,
      chromiumOptions, timeoutInMilliseconds: 180000, onBrowserLog,
    });
    console.log("still", prefix, f, ((Date.now() - t0) / 1000).toFixed(1) + "s");
  }
}
console.log("DONE");
