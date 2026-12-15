// Final render for BelimbingLalatShort via the sandbox entry (bundles only this video).
// usage: node scripts/benih-render.mjs <out.mp4> [startFrame endFrame] [scale] [concurrency]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const tmpDir = process.env.REMOTION_TMP || path.resolve(__dirname, "..", "..", ".remotion-tmp");
fs.mkdirSync(tmpDir, { recursive: true });
process.env.TEMP = process.env.TMP = tmpDir;
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";
const [out, startF, endF, scale = "1.3333", conc = "2"] = process.argv.slice(2);
const chromiumOptions = { gl: process.env.REMOTION_GL || "swangle" };
const serveUrl = await bundle({ entryPoint: path.resolve("src/sandboxes/belimbinglalat/index.tsx"), publicDir: path.resolve(".remotion-tmp/empty-public") });
const composition = await selectComposition({ serveUrl, id: "BelimbingLalatShort", chromiumOptions });
console.log("composition", composition.width, "x", composition.height, composition.durationInFrames, "frames @", composition.fps);
const t0 = Date.now();
let last = 0;
await renderMedia({
  composition, serveUrl, codec: "h264", crf: 16, scale: Number(scale),
  outputLocation: out, chromiumOptions, concurrency: Number(conc),
  timeoutInMilliseconds: 300000,
  ...(startF !== undefined ? { frameRange: [Number(startF), Number(endF)] } : {}),
  onProgress: ({ progress, renderedFrames }) => {
    if (renderedFrames - last >= 60 || progress === 1) {
      last = renderedFrames;
      console.log(`progress ${(progress * 100).toFixed(1)}% frames ${renderedFrames} elapsed ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
  },
});
console.log("render done", out, ((Date.now() - t0) / 1000).toFixed(0) + "s");
