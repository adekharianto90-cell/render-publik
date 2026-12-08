// usage: node scripts/sawit-stills.mjs <outDir> — Sawit vs Badak verification.
// Bundles once, renders all planned stills (shot-2 reframe per scene +
// hook wide + pasangan cek-gerak: dua frame berbeda waktu dalam satu shot
// untuk membuktikan karakter benar-benar bergerak, bukan hanya zoom kamera).
// Frames are scene-local: shot 2 starts at sceneStart + 165 (55% reframe),
// so scene N shot-2 frame = (N-1)*300 + 200 (held pose, after the fast
// 30% transition). One still per scene minimum.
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
if (!outDir) { console.error("usage: node scripts/sawit-stills.mjs <outDir>"); process.exit(1); }
fs.mkdirSync(outDir, { recursive: true });

// [compId, prefix, frames[]]
const PLAN = [
  // SawitBadak (9 scenes): hook wide 150, shot-2 per scene, + pasangan
  // cek-gerak: S1 (60 vs 240), S3 (650 vs 800), S5 (1250 vs 1400),
  // S7 (1850 vs 2000) + wide S6 (1550, papan suaka harus utuh)
  // + wide S4 (950, dua badak harus muat di frame)
  // + S1 shot 3 (270) dan S4 shot 3 (1180) — belum pernah di-still
  // + akhir shot 2 (890 S3, 1480 S5, 2690 S9): push-in 22% di akhir shot
  // panjang memotong subjek di tepi frame (bukti: f1180 ronde 4)
  // + wide S8 (2150) dan S9 (2500): wide dua adegan ini belum pernah
  // di-still, dan f1850 membuktikan karakter bisa hilang di tepi wide
  ["SawitBadakShort", "sawit", [60, 150, 200, 240, 270, 500, 650, 800, 890, 950, 1100, 1180, 1250, 1400, 1480, 1550, 1700, 1850, 2000, 2150, 2300, 2500, 2600, 2690]],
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
