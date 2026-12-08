// Perahu Pak Darto — story timeline for PerahuShort.
// 9 scenes x 10 s = 90 s at 30 fps (VO is 83.02 s; the last ~7 s are a
// silent tail, same as the Seruling version). Scene numbers match the
// simple AI version's 10-second windows (frames read at 5/15/.../85 s).
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export const SCENES = [
  { id: 1, name: "perahu penuh ikan saat subuh" },
  { id: 2, name: "dermaga pagi, warga heran" },
  { id: 3, name: "Pak Darto berjaga malam" },
  { id: 4, name: "lima nelayan berbisik" },
  { id: 5, name: "Raka bersembunyi di balik jaring" },
  { id: 6, name: "nelayan membawa ember, Raka mengintip" },
  { id: 7, name: "nelayan menuang ikan ke perahu" },
  { id: 8, name: "badai, Pak Darto menyelamatkan dua nelayan" },
  { id: 9, name: "pagi damai, kebaikan kembali" },
];
export const TOTAL = SCENES.length * SCENE_FRAMES; // 2700 frames = 90 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
