// TEMPORARY verification only — render f1740 (58 dtk, underwater) for MataAirShort. DELETE after use.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const tmpDir = path.resolve(__dirname, "..", "..", ".remotion-tmp");
fs.mkdirSync(tmpDir, { recursive: true });
process.env.TEMP = process.env.TMP = tmpDir;
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
const outDir = process.argv[2];
fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), publicDir: path.resolve("public") });
const composition = await selectComposition({ serveUrl, id: "MataAirShort", chromiumOptions: { gl: "swangle" } });
await renderStill({ composition, serveUrl, frame: 1740, output: path.join(outDir, "mataair_f1740.jpg"), imageFormat: "jpeg", jpegQuality: 88, scale: 0.5, chromiumOptions: { gl: "swangle" }, timeoutInMilliseconds: 180000 });
console.log("f1740 DONE");
