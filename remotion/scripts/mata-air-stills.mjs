// usage: node scripts/mata-air-stills.mjs <outDir> — verifikasi visual
// MataAirShort: karakter flat UTUH, kepala menempel, tidak ada overlap,
// kartu payoff UTUH, ikan kelihatan di kolam, sepertiga bawah terisi,
// bambu beruas + berdaun, jalur one-take kontinu.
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
if (!outDir) { console.error("usage: node scripts/mata-air-stills.mjs <outDir>"); process.exit(1); }
fs.mkdirSync(outDir, { recursive: true });

// [compId, prefix, frames[]]
const PLAN = [
  ["MataAirShort", "mataair", [30, 300, 600, 900, 1150, 1350, 1650, 1830, 1950, 2250, 2500, 2750]],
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
      output: path.join(outDir, `${prefix}_f${f}.jpg`),
      imageFormat: "jpeg", jpegQuality: 88, scale: 0.5,
      chromiumOptions, timeoutInMilliseconds: 180000, onBrowserLog,
    });
    console.log(`f${f} done in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  }
}
console.log("ALL DONE");
