// Dec01_0700 — Jendela Rumah Mbah Sastro (REBUILD gaya 30 Nov dari video
// 28 Nov), slot 07:00 Senin 1 Des 2026.
// Varian Nov30_1600: dunia three.js (butini.ts) + komposisi (Dec01_0700.tsx)
// mengikuti pola nov30_1600/; yang berbeda hanya STORY + captions + VO ini.
// 9 adegan x 10 dtk (TOTAL 2700 frame = 90 s). Dunia: rumah kampung Mbah
// Sastro (fasad kayu + jendela berdaun penutup, teras, pagar, halaman,
// langit fajar). Karakter: anak (KID), pemuda (RIAN), tetangga + warga
// (townsfolk), Mbah Sastro di flashback (ELDER).
// Prop misteri: JENDELA — state "tertutup" (malam, adegan 4) vs "terbuka"
// (pagi, adegan 1/2/6/7/8/9) vs "membuka" (terbuka perlahan: adegan 3
// saat fajar, adegan 5 sebelum subuh). Bunga di ambang: satu kuntum
// (adegan 6) -> memenuhi ambang (adegan 8) -> karangan bunga (adegan 9).
// ANTI-TEMBUS: dua karakter berdampingan SELALU pola depan (z=2.2) vs
// belakang (z=-0.15) dengan dx=1.4 — jarak 3D kepala ~2,73 (>= 1,40).
// Karakter berdiri di tanah (y=0, tanpa lift/counter); tidak ada jam.
// Kamera: tiap adegan membawa `shots` (shots[0] = cam) — butini.ts memotong
// keras antar shot di tiap jeda VO, jadi framing/angle berubah di tiap beat.
// Kepala anak (build "kid") lebih rendah dari dewasa: pusat kepala ~1,07
// (bukan 1,44) — target close-up anak memakai y ~1,05.
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export type PropKind = "jendela";
export type PropState = "terbuka" | "tertutup" | "membuka";
export type LightKind = "pagi" | "siang" | "sore" | "malam" | "fajar" | "subuh" | "warm";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // anak | pemuda | tetangga | sastro | warga | sari | dimas
  x: number;
  y?: number; // lift (tidak dipakai — karakter berdiri di tanah)
  z?: number; // default -0.15 (belakang); 2.2 = depan
  ry?: number;
  expr?: Expr;
  action?: string; // idle | point | nod | shakeHead | armsCrossed | lookClock | wave | leanIn
};
export type CamDef = { pos: [number, number, number]; target: [number, number, number]; push?: number; noPush?: boolean };
export type SceneDef = {
  id: number;
  name: string;
  light: LightKind;
  chars: CharSpec[];
  prop: PropKind;
  propState: PropState;
  digitalTime?: string | null; // tidak dipakai di dunia rumah
  clockTime?: string | null; // tidak ada jam dinding di dunia rumah
  hand?: "in" | "take" | null; // tidak dipakai di dunia rumah
  handX?: number;
  handShot?: number;
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Jendela Rumah Mbah Sastro Selalu Terbuka Setiap Pagi, Padahal Rumahnya Kosong? #viral",
  voFile: "vo-dec01-0700.mp3",
  scenes: [
    {
      id: 1, name: "hook: rumah pagi, jendela terbuka, rumah kosong", light: "pagi",
      chars: [],
      prop: "jendela", propState: "terbuka", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.1, 9.0], target: [0, 1.6, -2.0], push: 0.05 },
      shots: [
        { pos: [0, 2.1, 9.0], target: [0, 1.6, -2.0], push: 0.05 },
        { pos: [0.6, 1.7, 4.6], target: [0, 1.55, -2.0], push: 0.05 },
        { pos: [-3.2, 1.4, 5.5], target: [0, 1.5, -2.0], push: 0.06 },
      ],
    },
    {
      id: 2, name: "dua warga berbisik: arwah Mbah Sastro membuka jendela", light: "malam",
      chars: [
        { key: "warga", x: -0.7, z: -0.15, expr: "suspicious", action: "leanIn" },
        { key: "sari", x: 0.7, z: 2.2, expr: "worried", action: "leanIn" },
      ],
      prop: "jendela", propState: "terbuka", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.2, 8.6], target: [0, 1.5, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 8.6], target: [0, 1.5, -0.5], push: 0.05 },
        { pos: [1.6, 1.7, 4.4], target: [0.7, 1.4, 2.2], push: 0.05 },
        { pos: [-1.6, 1.7, 4.4], target: [-0.7, 1.4, -0.15], push: 0.05 },
      ],
    },
    {
      id: 3, name: "tetangga berjaga semalaman, jendela terbuka saat fajar", light: "malam",
      chars: [{ key: "tetangga", x: -0.4, z: 0.8, expr: "worried", action: "lookClock" }],
      prop: "jendela", propState: "membuka", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.9, 7.8], target: [0, 1.3, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 1.9, 7.8], target: [0, 1.3, -0.5], push: 0.05 },
        { pos: [0.9, 1.7, 3.4], target: [0, 1.6, -2.0], push: 0.05 },
        { pos: [-1.9, 1.8, 4.6], target: [-0.4, 1.35, 0.8], push: 0.05 },
      ],
    },
    {
      id: 4, name: "pemuda bersembunyi di balik pagar, menatap jendela tertutup", light: "malam",
      chars: [{ key: "pemuda", x: 0, z: 0.9, expr: "worried", action: "leanIn" }],
      prop: "jendela", propState: "tertutup", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.9, 7.4], target: [0, 1.4, 0], push: 0.05 },
      shots: [
        { pos: [0, 1.9, 7.4], target: [0, 1.4, 0], push: 0.05 },
        { pos: [1.3, 1.7, 3.6], target: [0, 1.42, 0.9], push: 0.05 },
        { pos: [-1.2, 1.8, 3.2], target: [0, 1.6, -2.0], push: 0.05 },
      ],
    },
    {
      id: 5, name: "sebelum subuh: langkah kecil, jendela terbuka perlahan", light: "subuh",
      chars: [{ key: "anak", x: -0.7, z: 1.2, expr: "calm", action: "idle" }],
      prop: "jendela", propState: "membuka", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.9, 8.2], target: [-0.2, 1.4, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 1.9, 8.2], target: [-0.2, 1.4, -0.5], push: 0.05 },
        { pos: [0.8, 1.7, 3.2], target: [0, 1.6, -2.0], push: 0.05 },
        { pos: [-1.8, 1.6, 4.4], target: [-0.7, 1.05, 1.2], push: 0.05 },
      ],
    },
    {
      id: 6, name: "TWIST: anak membuka jendela, meletakkan bunga", light: "pagi",
      chars: [{ key: "anak", x: -0.5, z: 0.1, expr: "smile", action: "point" }],
      prop: "jendela", propState: "terbuka", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.7, 5.6], target: [-0.2, 1.25, -1.0], push: 0.05 },
      shots: [
        { pos: [0, 1.7, 5.6], target: [-0.2, 1.25, -1.0], push: 0.05 },
        { pos: [0.9, 1.5, 2.6], target: [0.1, 1.1, -1.9], push: 0.05 },
        { pos: [-2.0, 1.3, 4.2], target: [-0.2, 1.3, -1.2], push: 0.06 },
      ],
    },
    {
      id: 7, name: "flashback: Mbah Sastro memberi permen lewat jendela", light: "warm",
      chars: [
        { key: "sastro", x: -0.2, z: -2.35, expr: "smile", action: "point" },
        { key: "anak", x: 0.55, z: 0.5, expr: "smile", action: "point" },
      ],
      prop: "jendela", propState: "terbuka", digitalTime: null, clockTime: null,
      cam: { pos: [0.1, 1.7, 5.2], target: [0.1, 1.35, -1.2], push: 0.05 },
      shots: [
        { pos: [0.1, 1.7, 5.2], target: [0.1, 1.35, -1.2], push: 0.05 },
        { pos: [-0.9, 1.6, 2.8], target: [0, 1.4, -2.0], push: 0.05 },
        { pos: [1.4, 1.5, 3.0], target: [0.55, 1.05, 0.5], push: 0.05 },
      ],
    },
    {
      id: 8, name: "seluruh kampung meletakkan bunga di ambang jendela", light: "pagi",
      chars: [
        { key: "warga", x: -1.4, z: -0.15, expr: "smile", action: "point" },
        { key: "sari", x: 0, z: 2.2, expr: "smile", action: "point" },
        { key: "dimas", x: 1.4, z: -0.15, expr: "smile", action: "nod" },
      ],
      prop: "jendela", propState: "terbuka", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.0, 9.2], target: [0, 1.5, -1.0], push: 0.05 },
      shots: [
        { pos: [0, 2.0, 9.2], target: [0, 1.5, -1.0], push: 0.05 },
        { pos: [0.9, 1.5, 2.8], target: [0, 1.25, -1.9], push: 0.05 },
        { pos: [-2.2, 1.8, 5.0], target: [-0.7, 1.4, 0.5], push: 0.06 },
      ],
    },
    {
      id: 9, name: "anak tersenyum: Mbah Sastro masih menjaga kampung", light: "pagi",
      chars: [{ key: "anak", x: -0.7, z: 0.9, expr: "smile", action: "wave" }],
      prop: "jendela", propState: "terbuka", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 7.2], target: [0, 1.3, -0.8], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 7.2], target: [0, 1.3, -0.8], push: 0.05 },
        { pos: [0.3, 1.6, 3.6], target: [-0.7, 1.05, 0.9], push: 0.05 },
        { pos: [0, 2.4, 9.4], target: [0, 1.5, -1.0], push: 0.05 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENES.length * SCENE_FRAMES; // 2700 frames = 90 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
