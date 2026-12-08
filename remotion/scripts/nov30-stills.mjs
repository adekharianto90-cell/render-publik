// usage: node scripts/nov30-stills.mjs <outDir>  — bundles ONCE, renders
// verification stills for all 5 Nov30 compositions (wide / prop close-up /
// two-character per world, plus the flagged 1230 scenes 3-4 and 0700 scene 8).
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
if (!outDir) { console.error("usage: node scripts/nov30-stills.mjs <outDir>"); process.exit(1); }
fs.mkdirSync(outDir, { recursive: true });

// [compId, prefix, frames[]] — frame = sceneStart + 45 (inside shot 0)
const PLAN = [
  ["Nov300700Short", "0700", [345, 1245, 1545, 2145]], // wide S2, 2-char S5, prop gelembung S6, kapur S8
  ["Nov301230Short", "1230", [345, 645, 945, 1845]],   // wide S2, 2-char S3 (NDC!), 2-char S4 (NDC!), prop sawi S7
  ["Nov301600Short", "1600", [645, 1545, 2745]],       // 2-char S3, prop kopi S6, wide S10
  ["Nov301900Short", "1900", [345, 1245, 1845]],       // wide S2, papan sandi S5, 2-char api S7
  ["Nov302200Short", "2200", [45, 1245, 1545]],        // wide bulan S1, prop bambu S5, 2-char S6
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
      output: path.join(outDir, `nov30_${prefix}_f${f}.jpg`),
      imageFormat: "jpeg", jpegQuality: 88, scale: 0.5,
      chromiumOptions, timeoutInMilliseconds: 180000, onBrowserLog,
    });
    console.log("still", prefix, f, ((Date.now() - t0) / 1000).toFixed(1) + "s");
  }
}
console.log("DONE");
