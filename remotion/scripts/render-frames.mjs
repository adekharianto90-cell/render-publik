// One-off still render: node scripts/render-frames.mjs <CompId> <prefix> <f1> [f2...]
// Reuses the nov30-stills-v2 bundling; renders only the listed frames.
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";

const [compId, prefix, ...frames] = process.argv.slice(2);
const outDir = process.argv.env?.OUT || "/home/hatch/workspace/goals/video-30-nov/files/stills-nov30-v2";
const chromiumOptions = { gl: process.env.REMOTION_GL || "swangle" };
const serveUrl = await bundle({
  entryPoint: path.resolve("src/index.ts"),
  publicDir: path.resolve("public"),
});
const onBrowserLog = (l) => {
  if (l.type === "error" || l.type === "warning") console.log(`[${l.type}]`, l.text.slice(0, 300));
};
const composition = await selectComposition({ serveUrl, id: compId, chromiumOptions });
console.log(compId, "duration", composition.durationInFrames);
fs.mkdirSync(path.join(outDir, prefix), { recursive: true });
for (const f of frames.map(Number)) {
  const t0 = Date.now();
  await renderStill({
    composition, serveUrl, frame: f,
    output: path.join(outDir, prefix, `f${f}.jpg`),
    imageFormat: "jpeg", jpegQuality: 88, scale: 0.5,
    chromiumOptions, timeoutInMilliseconds: 180000, onBrowserLog,
  });
  console.log("still", prefix, f, ((Date.now() - t0) / 1000).toFixed(1) + "s");
}
console.log("DONE");
