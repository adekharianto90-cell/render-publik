// Seruling Kebun Pisang — story timeline for SerulingShort.
// 10 scenes x 10 s = 100 s at 30 fps (VO is 92.66 s; the last ~7 s are a silent tail,
// same as the AI version). Scene numbers match the AI version's s01..s10.
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export const SCENES = [
  { id: 1, name: "kebun pisang malam" },
  { id: 2, name: "tiga warga berbisik" },
  { id: 3, name: "pemuda senter" },
  { id: 4, name: "pemuda masuk kebun, sorot senter menyapu" },
  { id: 5, name: "pemuda mengintip dari balik daun" },
  { id: 6, name: "kakek buta main seruling" },
  { id: 7, name: "close-up kakek main seruling" },
  { id: 8, name: "warga duduk melingkar mendengarkan kakek" },
  { id: 9, name: "kakek tersenyum memegang seruling" },
  { id: 10, name: "kebun pisang damai malam" },
];
export const TOTAL = SCENES.length * SCENE_FRAMES; // 3000 frames = 100 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
