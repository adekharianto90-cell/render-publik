// BuTini0700 — Gelas Bu Tini Berembun (kondensasi), slot 07:00 Minggu 29 Nov 2026.
// Varian BuTiniShort: dunia three.js (butini.ts) + komposisi (BuTini0700.tsx)
// disalin dari folder butini/; yang berbeda hanya STORY + captions + VO ini.
// 7 beat naskah dipecah jadi 10 adegan x 10 dtk (TOTAL 3000 frame = 100 dtk).
// Jam dinding: 06:30 di semua adegan. Prop: gelas (segar = berembun,
// gagal = bening kering). Karakter di balik counter HARUS y: 0.5 supaya
// mulut TERLIHAT di atas gentong (gentong prop gelas puncaknya y=1.56,
// mulut di y=1.16+lift — lift 0.3 menyembunyikan mulut di balik gentong,
// lift 0.5 mengangkat mulut ke 1.66, aman). Berlaku untuk SEMUA video
// 29 Nov (prop lain juga tinggi: magnet sendok 1.72, keranjang tape
// 1.62, pot tanaman 1.53).
// Kamera: tiap adegan membawa `shots` (shots[0] = cam) — butini.ts memotong
// keras antar shot di tiap jeda VO, jadi framing/angle berubah di tiap beat.
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export type PropKind = "jamJeruk" | "gelas" | "sendok" | "tape" | "tanaman" | "kain";
export type PropState = "segar" | "layu" | "gagal";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // tini | fajar | wati | sari | ninik | slamet
  x: number;
  y?: number; // lift behind the counter so the mouth clears the prop
  z?: number; // default -0.3 (behind the counter); 2.2 = in front of the stall
  ry?: number;
  expr?: Expr;
  action?: string; // idle | holdLimes | point | nod | shakeHead | armsCrossed | lookClock | wave | leanIn
};
export type CamDef = { pos: [number, number, number]; target: [number, number, number]; push?: number };
export type SceneDef = {
  id: number;
  name: string;
  light: LightKind;
  chars: CharSpec[];
  prop: PropKind;
  propState: PropState;
  digitalTime?: string | null; // orange-clock digits (placeholder story)
  clockTime?: string | null; // analog wall clock (29 Nov stories)
  hand?: "in" | "take" | null; // hand entering from the top of frame
  handX?: number;
  handShot?: number; // ROUND 3 (butini.ts): shot index during which the hand descends; optional, unused by this story
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Gelas Bu Tini Selalu Berembun Setiap Pagi, Padahal Tidak Ada Esnya? #viral",
  voFile: "vo-butini-0700.mp3",
  scenes: [
    {
      id: 1, name: "close-up gelas berembun", light: "pagi", chars: [],
      prop: "gelas", propState: "segar", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
      shots: [
        { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
        { pos: [0.15, 1.7, 3.45], target: [0.28, 1.22, 0.95], push: 0.04 },
        { pos: [0.3, 1.25, 3.8], target: [0.3, 1.35, 0.95], push: 0.05 },
      ],
    },
    {
      id: 2, name: "Bu Tini letakkan gelas, jam 06:30", light: "pagi",
      chars: [{ key: "tini", x: -0.1, y: 0.5, expr: "smile", action: "lookClock" }],
      prop: "gelas", propState: "segar", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.85, 5.5], target: [-0.1, 1.42, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [-0.1, 1.42, 0], push: 0.08 },
        { pos: [0.6, 2.3, 4.2], target: [2.0, 2.85, -2.4], push: 0.04 },
        { pos: [0.25, 1.62, 4.25], target: [0.25, 1.28, 0.9], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [-0.1, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 3, name: "Fajar curiga es", light: "pagi",
      chars: [{ key: "fajar", x: 0, y: 0.5, expr: "suspicious", action: "armsCrossed" }],
      prop: "gelas", propState: "segar", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
        { pos: [0, 1.65, 3.9], target: [0, 1.35, 0.2], push: 0.05 },
        { pos: [-1.6, 1.85, 4.6], target: [0, 1.42, 0], push: 0.06 },
      ],
    },
    {
      id: 4, name: "Fajar yakin es digosok", light: "pagi",
      chars: [{ key: "fajar", x: 0, y: 0.5, expr: "suspicious", action: "point" }],
      prop: "gelas", propState: "segar", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
        { pos: [0.2, 1.65, 4.1], target: [0.25, 1.3, 0.7], push: 0.05 },
        { pos: [-1.4, 1.3, 4.6], target: [0, 1.5, 0], push: 0.06 },
      ],
    },
    {
      id: 5, name: "Fajar cuci gelas, simpan di rak hangat", light: "pagi",
      chars: [{ key: "fajar", x: 0.3, y: 0.5, expr: "calm", action: "leanIn" }],
      prop: "gelas", propState: "segar", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.8, 5.2], target: [0.1, 1.35, 0.5], push: 0.06 },
      shots: [
        { pos: [0, 1.8, 5.2], target: [0.1, 1.35, 0.5], push: 0.06 },
        { pos: [0.15, 1.75, 4.7], target: [0.15, 1.32, 0.6], push: 0.05 },
        { pos: [-1.3, 1.85, 4.9], target: [0.3, 1.4, 0.5], push: 0.06 },
      ],
    },
    {
      id: 6, name: "gelas bening kering, pembeli kecewa", light: "pagi",
      chars: [
        { key: "wati", x: -0.95, z: 2.2, ry: 0.3, expr: "worried", action: "leanIn" },
        { key: "sari", x: 0, z: 2.2, expr: "calm", action: "nod" },
        { key: "tini", x: 0.7, y: 0.5, expr: "smile" },
      ],
      prop: "gelas", propState: "gagal", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
      shots: [
        { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
        { pos: [0, 1.7, 7.4], target: [-0.45, 1.3, 2.0], push: 0.05 }, // A: medium dua ibu (dua kepala + hijab lebar ~2.15, butuh jarak 5.2 supaya utuh)
        { pos: [0, 1.7, 5.0], target: [-0.45, 1.35, 2.2], push: 0.05 }, // B: two-shot dua ibu (kamera mundur supaya kepala tidak terpotong tepi)
        { pos: [0, 2.3, 6.4], target: [0, 1.2, 1.8], push: 0.04 },
      ],
    },
    {
      id: 7, name: "Bu Tini tersenyum, rahasia sederhana", light: "pagi",
      chars: [{ key: "tini", x: 0, y: 0.5, expr: "smile", action: "nod" }],
      prop: "gelas", propState: "gagal", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.8, 5.1], target: [0, 1.35, 0.2], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.1], target: [0, 1.35, 0.2], push: 0.08 },
        { pos: [0, 1.65, 4.0], target: [0, 1.3, 0.3], push: 0.05 },
        { pos: [1.6, 1.85, 4.7], target: [0, 1.4, 0.2], push: 0.06 },
      ],
    },
    {
      id: 8, name: "penjelasan: uap air jadi embun", light: "pagi",
      chars: [
        { key: "tini", x: -0.7, y: 0.5, expr: "smile", action: "nod" },
        { key: "fajar", x: 0.7, y: 0.5, expr: "smile", action: "nod" },
      ],
      prop: "gelas", propState: "segar", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.8, 5.6], target: [0, 1.4, 0.2], push: 0.06 },
      shots: [
        { pos: [0, 1.8, 5.6], target: [0, 1.4, 0.2], push: 0.06 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [-1.5, 1.85, 4.9], target: [0, 1.42, 0.2], push: 0.06 },
      ],
    },
    {
      id: 9, name: "Fajar usap gelas berembun bangga", light: "pagi",
      chars: [
        { key: "fajar", x: 0, y: 0.5, expr: "smile", action: "point" },
        { key: "tini", x: -0.7, y: 0.5, expr: "smile" },
      ],
      prop: "gelas", propState: "segar", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.85, 5.5], target: [0, 1.42, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [0, 1.42, 0], push: 0.08 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [0, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 10, name: "warung damai, gelas berembun", light: "pagi",
      chars: [
        { key: "tini", x: -0.7, y: 0.5, expr: "smile" },
        { key: "fajar", x: 0.7, y: 0.5, expr: "smile", action: "nod" },
      ],
      prop: "gelas", propState: "segar", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 2.2, 8.0], target: [0, 1.45, 0], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 8.0], target: [0, 1.45, 0], push: 0.05 },
        { pos: [0, 1.9, 6.4], target: [0, 1.4, 0], push: 0.05 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENES.length * SCENE_FRAMES; // 3000 frames = 100 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
