// Jendela Mbah Sastro — story timeline for JendelaShort.
// 9 scenes x 10 s = 90 s at 30 fps (VO is 87.62 s; the last ~2 s are a
// silent tail). Scene numbers match the simple AI version's 10-second
// windows (frames read at 5/15/.../85 s).
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export const SCENES = [
  { id: 1, name: "rumah pagi, jendela terbuka" },
  { id: 2, name: "dua warga berbisik" },
  { id: 3, name: "tetangga berjaga semalaman" },
  { id: 4, name: "pemuda bersembunyi di balik pagar" },
  { id: 5, name: "langkah kecil, jendela terbuka perlahan" },
  { id: 6, name: "anak membuka jendela, meletakkan bunga" },
  { id: 7, name: "kilas balik: Mbah Sastro memberi permen" },
  { id: 8, name: "seluruh kampung meletakkan bunga" },
  { id: 9, name: "anak tersenyum, kenangan tak pergi" },
];
export const TOTAL = SCENES.length * SCENE_FRAMES; // 2700 frames = 90 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
