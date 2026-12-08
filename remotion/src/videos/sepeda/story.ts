// Sepeda Pak Somad — story timeline for SepedaShort.
// 9 scenes x 10 s = 90 s at 30 fps (VO is 83.76 s; the last ~6 s are a
// silent tail). Scene numbers match the simple AI version's 10-second
// windows (frames read at 5/15/.../85 s).
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export const SCENES = [
  { id: 1, name: "sepeda bersih mengkilap di pagi hari" },
  { id: 2, name: "warga heran, sepeda lain berdebu" },
  { id: 3, name: "Pak Somad berjaga sampai subuh" },
  { id: 4, name: "warga berbisik, tangan tak terlihat" },
  { id: 5, name: "Dimas mengintip di balik pagar" },
  { id: 6, name: "anak kecil mencuci sepeda" },
  { id: 7, name: "kilas balik: Somad memperbaiki sepeda rusak" },
  { id: 8, name: "Somad mengajari anak memperbaiki sepeda" },
  { id: 9, name: "montir kecil kampung" },
];
export const TOTAL = SCENES.length * SCENE_FRAMES; // 2700 frames = 90 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
