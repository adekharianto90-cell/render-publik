// usage: node scripts/nov30-stills-v2.mjs <outDir> — v2 (RianShort restyle) verification.
// Bundles once, renders all planned stills (shot-2 reframe per scene +
// key shot-1 / close-up / movement-pair frames). One still per scene minimum.
// Frames are scene-local: shot 2 starts at sceneStart + 165 (55% reframe),
// so scene N shot-2 frame = (N-1)*300 + 200 (held pose, after the fast
// 30% transition). 1230 scene 10 is only 150 frames: shot-2 at 2700+100.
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
if (!outDir) { console.error("usage: node scripts/nov30-stills-v2.mjs <outDir>"); process.exit(1); }
fs.mkdirSync(outDir, { recursive: true });

// [compId, prefix, frames[]]
const PLAN = [
  // 0700 bengkel (10 scenes x 300f): shot-2 per scene + tub close-up (scene 1 shot 1)
  // + wide shot-1 frames (f350/1250/1850/2450/2750) for the sign check:
  // "TAMBAL BAN PAK DEDI" must read FULLY in the wides (28 Nov 2026).
  ["Nov300700Short", "0700", [150, 200, 350, 500, 800, 1100, 1250, 1400, 1700, 1850, 2000, 2300, 2450, 2600, 2750, 2900]],
  // 1230 pasar (scene 10 = 150f): shot-2 per scene + hook (scene 1 shot 1)
  ["Nov301230Short", "1230", [150, 200, 500, 800, 1100, 1400, 1700, 2000, 2300, 2600, 2800]],
  // 1600 kopi: shot-2 per scene + movement pair (scene 3 shot 1: f610 early vs f700/f750 held)
  ["Nov301600Short", "1600", [200, 500, 610, 700, 800, 1100, 1400, 1650, 1700, 1950, 2000, 2250, 2300, 2550, 2600, 2850, 2900]],
  // 1900 gardu (9 scenes): shot-2 per scene + Kromo named (f833, detik 27.76) +
  // scene-3 wide 3 chars (f700) + board close-up (f1300) + detik-85 (f2550)
  ["Nov301900Short", "1900", [200, 500, 700, 800, 833, 1100, 1300, 1400, 1700, 2000, 2300, 2550, 2600]],
  // 2200 bambu (10 scenes): shot-2 per scene
  ["Nov302200Short", "2200", [200, 500, 800, 1100, 1400, 1700, 2000, 2300, 2600, 2900]],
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
  fs.mkdirSync(path.join(outDir, prefix), { recursive: true });
  for (const f of frames) {
    const t0 = Date.now();
    await renderStill({
      composition, serveUrl, frame: f,
      output: path.join(outDir, prefix, `f${f}.jpg`),
      imageFormat: "jpeg", jpegQuality: 88, scale: 0.5,
      chromiumOptions, timeoutInMilliseconds: 180000, onBrowserLog,
    });
    console.log("still", prefix, f, ((Date.now() - t0) / 1000).toFixed(1) + "s");
  }
}
console.log("DONE");
