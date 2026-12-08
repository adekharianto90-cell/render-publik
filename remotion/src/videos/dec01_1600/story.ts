// Dec01_1600 — Gelas Bu Tini Berembun, sekuel (bukan karena es), slot 16:00 Senin 1 Des 2026.
// Varian BuTiniShort gaya 30 Nov: dunia three.js dapur (butini.ts) + komposisi
// (Dec01_1600.tsx); pola disalin dari nov30_1600 (RianChar + kamera RianShort).
// Naskah id27 (11 adegan rencana -> dipadatkan jadi 9 adegan x 10 dtk,
// TOTAL 2700 frame = 90 dtk). VO 0-85,3 dtk (223 kata).
// Dunia: dapur rumah Bu Tini pagi hari — kulkas, meja dapur kayu dekat jendela,
// teko, panci + rice cooker beruap, wastafel, gentong, jam dinding 05.30,
// cahaya pagi hangat dari jendela, papan "DAPUR BU TINI". Karakter: Bu Tini
// (daster oranye hangat + kerudung). Prop: gelas kaca — state "berembun"
// (tetesan air di luar gelas terlihat jelas) vs "bening"; `filled` = gelas
// sudah diisi air (mulai adegan 4, saat VO menuang dari teko).
// ANTI-TEMBUS: hanya satu karakter di semua adegan — tidak ada pasangan.
// Karakter berdiri di tanah (y=0, tanpa counter); tidak ada lift.
// Kamera: tiap adegan membawa `shots` (shots[0] = cam) — planShots memilih
// reframe aman di 55% adegan, jadi framing/angle berubah di tiap beat.
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export type PropKind = "gelas";
export type PropState = "berembun" | "bening";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // tini
  x: number;
  y?: number; // lift (tidak dipakai di dapur — karakter berdiri di tanah)
  z?: number; // default -0.15 (belakang); 2.2 = depan
  ry?: number;
  expr?: Expr;
  action?: string; // idle | point | nod | shakeHead | armsCrossed | lookClock | wave | leanIn | celup
};
export type CamDef = { pos: [number, number, number]; target: [number, number, number]; push?: number; noPush?: boolean };
export type SceneDef = {
  id: number;
  name: string;
  light: LightKind;
  chars: CharSpec[];
  prop: PropKind;
  propState: PropState;
  digitalTime?: string | null; // tidak dipakai di dunia dapur
  clockTime?: string | null; // jam dinding analog 05.30 (adegan pagi)
  hand?: "in" | "take" | null; // tidak dipakai di dunia dapur
  handX?: number;
  handShot?: number;
  filled?: boolean; // gelas sudah diisi air (mulai adegan 4 — VO menuang)
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Ternyata Ini yang Membuat Gelas Bu Tini Berembun, Bukan Karena Es #viral",
  voFile: "vo-dec01-1600.mp3",
  scenes: [
    {
      id: 1, name: "hook: gelas berembun, padahal tidak ada es", light: "pagi",
      chars: [{ key: "tini", x: 0, expr: "worried", action: "leanIn" }],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "05:30",
      cam: { pos: [0.3, 1.5, 3.0], target: [0.3, 1.05, 0.95], push: 0.06 },
      shots: [
        { pos: [0.3, 1.5, 3.0], target: [0.3, 1.05, 0.95], push: 0.06 },
        { pos: [0, 1.8, 5.2], target: [0, 1.4, -0.15], push: 0.05 },
        { pos: [-1.4, 1.3, 3.6], target: [0.3, 1.1, 0.95], push: 0.05 },
      ],
    },
    {
      id: 2, name: "malam: cuci gelas, simpan di kulkas", light: "malam",
      chars: [{ key: "tini", x: -1.9, z: 0.9, expr: "calm", action: "celup" }],
      prop: "gelas", propState: "bening", digitalTime: null, clockTime: null,
      cam: { pos: [-0.6, 1.8, 4.6], target: [-1.9, 1.2, 0.2], push: 0.06 },
      shots: [
        { pos: [-0.6, 1.8, 4.6], target: [-1.9, 1.2, 0.2], push: 0.06 },
        { pos: [-1.3, 1.7, 0.2], target: [-2.75, 1.2, -1.5], push: 0.05 },
        { pos: [-1.2, 1.6, 2.9], target: [-2.2, 1.0, 0.9], push: 0.05 },
      ],
    },
    {
      id: 3, name: "pagi 05.30: ambil gelas, dapur hangat lembap", light: "pagi",
      chars: [{ key: "tini", x: 0, expr: "smile", action: "celup" }],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "05:30",
      cam: { pos: [0, 2.3, 8.2], target: [0, 1.5, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 2.3, 8.2], target: [0, 1.5, -0.5], push: 0.05 },
        { pos: [1.7, 1.6, 0.6], target: [2.0, 1.0, -1.6], push: 0.05 },
        { pos: [1.6, 2.5, 0.6], target: [2.2, 2.55, -2.55], push: 0.05 },
      ],
    },
    {
      id: 4, name: "tuang air suhu ruang dari teko, bukan es", light: "pagi",
      chars: [{ key: "tini", x: 0, expr: "calm", action: "celup" }],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "05:30", filled: true,
      cam: { pos: [0.5, 1.7, 4.4], target: [0.6, 1.05, 0.85], push: 0.06 },
      shots: [
        { pos: [0.5, 1.7, 4.4], target: [0.6, 1.05, 0.85], push: 0.06 },
        // FIX 28 Nov (cacat f1100): dulu dari depan-kanan (0.9,1.9,2.6) — wajah
        // Tini (0,-0.15) terpotong setengah di tepi kiri. Kini dari kiri-depan
        // (-1.5,1.6,3.0): close-up bersih teko (1.05,1.0,0.7) + gelas berembun
        // (0.3,1.07,0.95); kepala Tini sepenuhnya di luar frame kiri
        // (NDC x -1.48, tepi kepala -1.16).
        { pos: [-1.5, 1.6, 3.0], target: [0.7, 1.05, 0.85], push: 0.05 },
        { pos: [1.8, 1.8, 4.4], target: [0, 1.4, -0.15], push: 0.06 },
      ],
    },
    {
      id: 5, name: "titik embun muncul, air di dalam tak berkurang", light: "pagi",
      chars: [{ key: "tini", x: 0, expr: "smile", action: "point" }],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "05:30", filled: true,
      cam: { pos: [0.3, 1.5, 3.0], target: [0.3, 1.05, 0.95], push: 0.06 },
      shots: [
        { pos: [0.3, 1.5, 3.0], target: [0.3, 1.05, 0.95], push: 0.06 },
        { pos: [0, 1.8, 5.2], target: [0.15, 1.3, 0.5], push: 0.05 },
        { pos: [-1.4, 1.3, 3.6], target: [0.3, 1.1, 0.95], push: 0.05 },
      ],
    },
    {
      id: 6, name: "twist: bukan airnya yang dingin, tapi gelasnya", light: "pagi",
      chars: [{ key: "tini", x: 0, expr: "smile", action: "point" }],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "05:30", filled: true,
      cam: { pos: [0, 1.85, 5.5], target: [0, 1.42, -0.15], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [0, 1.42, -0.15], push: 0.08 },
        { pos: [0.3, 1.5, 3.0], target: [0.3, 1.05, 0.95], push: 0.06 },
        { pos: [-1.3, 1.7, 0.2], target: [-2.75, 1.2, -1.5], push: 0.05 },
      ],
    },
    {
      id: 7, name: "uap menempel di gelas dingin jadi embun", light: "pagi",
      chars: [{ key: "tini", x: 0, expr: "smile", action: "point" }],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "05:30", filled: true,
      cam: { pos: [0, 1.85, 5.5], target: [0, 1.42, -0.15], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [0, 1.42, -0.15], push: 0.08 },
        { pos: [0.3, 1.35, 2.9], target: [0.3, 1.05, 0.95], push: 0.05 },
        { pos: [0, 2.0, 7.0], target: [0.5, 1.2, -0.8], push: 0.05 },
      ],
    },
    {
      id: 8, name: "bantahan mitos: bukan es, bocor, panas, ajaib", light: "pagi",
      chars: [{ key: "tini", x: 0, expr: "calm", action: "shakeHead" }],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "05:30", filled: true,
      cam: { pos: [0, 1.8, 5.2], target: [0, 1.4, -0.15], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.2], target: [0, 1.4, -0.15], push: 0.08 },
        { pos: [0.3, 1.25, 3.4], target: [0.3, 1.1, 0.95], push: 0.05 },
        { pos: [-1.7, 1.9, 4.6], target: [0, 1.45, -0.15], push: 0.06 },
      ],
    },
    {
      id: 9, name: "CTA: gelas kalian pernah berembun juga?", light: "pagi",
      chars: [{ key: "tini", x: 0, expr: "smile", action: "wave" }],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "05:30", filled: true,
      cam: { pos: [0, 2.3, 8.2], target: [0, 1.5, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 2.3, 8.2], target: [0, 1.5, -0.5], push: 0.05 },
        { pos: [0, 1.85, 5.5], target: [0, 1.42, -0.15], push: 0.08 },
        { pos: [0.3, 1.5, 3.0], target: [0.3, 1.05, 0.95], push: 0.06 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENES.length * SCENE_FRAMES; // 2700 frames = 90 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
