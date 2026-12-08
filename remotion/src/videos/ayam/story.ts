// Ayam Pak Somad — story timeline for AyamShort.
// 10 scenes x 10 s = 100 s at 30 fps (VO is 96.07 s; the last ~4 s are a silent tail,
// same as the Seruling version). Scene numbers match the AI version's s01..s10.
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export const SCENES = [
  { id: 1, name: "kandang saat subuh" },
  { id: 2, name: "Pak Somad berjaga malam" },
  { id: 3, name: "bulu ayam dan bunga" },
  { id: 4, name: "tiga warga berbisik" },
  { id: 5, name: "Dimas bersembunyi di balik pohon" },
  { id: 6, name: "anak kecil mendekat jinjit" },
  { id: 7, name: "anak mengambil telur, meninggalkan bunga" },
  { id: 8, name: "Pak Somad menangkap anak itu dengan baik" },
  { id: 9, name: "Pak Somad memberi seekor ayam" },
  { id: 10, name: "pagi damai, kandang ramai" },
];
export const TOTAL = SCENES.length * SCENE_FRAMES; // 3000 frames = 100 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
