// BuTini1230 — Paku Menempel di Sendok Bu Tini (magnet), slot 12:30 Minggu 29 Nov 2026.
// Varian BuTiniShort: dunia three.js (butini.ts) + komposisi (BuTini1230.tsx)
// disalin dari folder butini/; yang berbeda hanya STORY + captions + VO ini.
// 7 beat naskah dipecah jadi 9 adegan x 10 dtk (TOTAL 2700 frame = 90 dtk).
// Jam dinding: 12:15 di semua adegan. Prop: sendok (segar = paku menempel
// di sendok, gagal = paku tergeletak di counter).
// ATURAN KERAS SENDOK: magnet prop SANGAT tinggi (puncak y≈1.72) — karakter
// di balik counter HARUS berdiri di x >= 0.6 (bayangan magnet menyembunyikan
// mulut pada x < 0.6 bahkan dengan lift 0.5). Semua karakter di balik counter
// di sini memakai y: 0.5 + x 0.6-1.05. Karakter di depan counter (z: 2.2)
// memakai y default (tanpa lift).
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
  action?: string; // idle | point | nod | shakeHead | armsCrossed | lookClock | wave | leanIn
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
  title: "Kenapa Paku Selalu Menempel di Sendok Bu Tini, Padahal Sendoknya Biasa Saja? #viral",
  voFile: "vo-butini-1230.mp3",
  scenes: [
    {
      id: 1, name: "close-up sendok, paku menempel", light: "siang", chars: [],
      prop: "sendok", propState: "segar", digitalTime: null, clockTime: "12:15",
      cam: { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
      shots: [
        { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
        { pos: [0.15, 1.7, 3.45], target: [0.28, 1.22, 0.95], push: 0.04 },
        { pos: [0.3, 1.25, 3.8], target: [0.3, 1.35, 0.95], push: 0.05 },
      ],
    },
    {
      id: 2, name: "Bu Tini letakkan sendok, jam 12:15", light: "siang",
      chars: [{ key: "tini", x: 0.7, y: 0.5, expr: "smile", action: "lookClock" }],
      prop: "sendok", propState: "segar", digitalTime: null, clockTime: "12:15",
      cam: { pos: [0, 1.85, 5.5], target: [0.7, 1.42, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [0.7, 1.42, 0], push: 0.08 },
        { pos: [0.6, 2.3, 4.2], target: [2.0, 2.85, -2.4], push: 0.04 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [0.7, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 3, name: "Pakde Slamet tidak percaya, Fajar menggeleng", light: "siang",
      chars: [
        { key: "slamet", x: -0.2, z: 2.2, ry: 0.2, expr: "suspicious", action: "shakeHead" },
        { key: "fajar", x: 0.7, y: 0.5, expr: "calm", action: "shakeHead" },
      ],
      prop: "sendok", propState: "segar", digitalTime: null, clockTime: "12:15",
      cam: { pos: [0, 1.8, 5.6], target: [0, 1.4, 1.0], push: 0.07 },
      shots: [
        { pos: [0, 1.8, 5.6], target: [0, 1.4, 1.0], push: 0.07 },
        { pos: [0, 1.65, 4.6], target: [-0.2, 1.35, 2.2], push: 0.05 },
        { pos: [-1.6, 1.85, 4.6], target: [0.7, 1.42, 0], push: 0.06 },
      ],
    },
    {
      id: 4, name: "Slamet tuduh lem / magnet mainan", light: "siang",
      chars: [
        { key: "slamet", x: -0.2, z: 2.2, ry: 0.2, expr: "suspicious", action: "point" },
        { key: "fajar", x: 0.7, y: 0.5, expr: "calm", action: "shakeHead" },
      ],
      prop: "sendok", propState: "segar", digitalTime: null, clockTime: "12:15",
      cam: { pos: [0, 1.8, 5.0], target: [-0.2, 1.4, 2.2], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.0], target: [-0.2, 1.4, 2.2], push: 0.08 },
        { pos: [0.2, 1.65, 4.1], target: [0.3, 1.3, 0.9], push: 0.05 },
        { pos: [-1.4, 1.3, 4.6], target: [-0.2, 1.5, 2.2], push: 0.06 },
      ],
    },
    {
      id: 5, name: "Slamet panaskan sendok di kompor", light: "siang",
      // ANTI-TEMBUS 28 Nov 2026: Slamet dipindah ke DEPAN counter (z 2.2,
      // pola sama seperti adegan 3/4/6/8/9). Sebelumnya ia di balik counter
      // x 0.95, hanya 0,35 dari Tini (x 0,6) di kedalaman sama — kedua kepala
      // (jari-jari ~0,5-0,57) menyatu jadi satu massa bermata tiga di detik
      // 40-47 render #2. Jarak pusat kepala kini ~2,53 unit.
      chars: [
        { key: "slamet", x: -0.2, z: 2.2, ry: 0.2, expr: "suspicious", action: "leanIn" },
        { key: "tini", x: 0.6, y: 0.5, expr: "worried", action: "leanIn" },
      ],
      prop: "sendok", propState: "segar", digitalTime: null, clockTime: "12:15",
      cam: { pos: [0, 1.8, 5.2], target: [0.75, 1.35, 0.5], push: 0.06 },
      shots: [
        { pos: [0, 1.8, 5.2], target: [0.75, 1.35, 0.5], push: 0.06 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [-1.3, 1.85, 4.9], target: [0.8, 1.4, 0.5], push: 0.06 },
      ],
    },
    {
      id: 6, name: "paku tak lagi menempel, Bu Tini sedih", light: "siang",
      chars: [
        { key: "tini", x: 0.7, y: 0.5, expr: "sad", action: "leanIn" },
        { key: "slamet", x: 0.1, z: 2.2, expr: "worried", action: "lookClock" },
      ],
      prop: "sendok", propState: "gagal", digitalTime: null, clockTime: "12:15",
      cam: { pos: [0, 1.7, 6.8], target: [0.3, 1.3, 1.2], push: 0.05 },
      shots: [
        { pos: [0, 1.7, 6.8], target: [0.3, 1.3, 1.2], push: 0.05 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [0, 1.6, 5.0], target: [0.7, 1.35, 0], push: 0.05 },
        { pos: [0, 2.3, 6.4], target: [0.3, 1.2, 1.2], push: 0.04 },
      ],
    },
    {
      id: 7, name: "penjelasan: magnet tapal kuda suami Bu Tini", light: "siang",
      // ANTI-TEMBUS 28 Nov 2026: Fajar dipindah ke DEPAN counter (z 2.2,
      // pola sama seperti adegan 3/4/5). Sebelumnya ia di balik counter
      // x 1.0, hanya 0,35 dari Tini (x 0,65) di kedalaman sama — kedua kepala
      // menyatu jadi satu massa bermata tiga di detik 60-70 render #2.
      // Percobaan pertama x 0.2 di depan counter masih menutupi Tini dari
      // kamera depan (dx hanya 0,45), jadi Fajar digeser ke x -0.2 seperti
      // Slamet di adegan 3/4/5 — Tini terlihat utuh di kanan, Fajar di kiri.
      // Jarak pusat kepala kini ~2,55 unit.
      chars: [
        { key: "tini", x: 0.65, y: 0.5, expr: "smile", action: "nod" },
        { key: "fajar", x: -0.2, z: 2.2, ry: 0.2, expr: "smile", action: "nod" },
      ],
      prop: "sendok", propState: "gagal", digitalTime: null, clockTime: "12:15",
      cam: { pos: [0, 1.8, 5.6], target: [0.8, 1.4, 0.2], push: 0.06 },
      shots: [
        { pos: [0, 1.8, 5.6], target: [0.8, 1.4, 0.2], push: 0.06 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [-1.5, 1.85, 4.9], target: [0.8, 1.42, 0.2], push: 0.06 },
      ],
    },
    {
      id: 8, name: "Slamet minta maaf, kembalikan magnet", light: "siang",
      chars: [
        { key: "slamet", x: 0, z: 2.2, expr: "calm", action: "leanIn" },
        { key: "tini", x: 0.7, y: 0.5, expr: "smile", action: "nod" },
      ],
      prop: "sendok", propState: "gagal", digitalTime: null, clockTime: "12:15",
      cam: { pos: [0, 1.85, 5.5], target: [0.3, 1.42, 1.0], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [0.3, 1.42, 1.0], push: 0.08 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [0.7, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 9, name: "warung damai, paku menempel lagi", light: "siang",
      chars: [
        { key: "tini", x: 0.7, y: 0.5, expr: "smile", action: "nod" },
        { key: "slamet", x: 0.3, z: 2.2, expr: "smile", action: "wave" },
      ],
      prop: "sendok", propState: "segar", digitalTime: null, clockTime: "12:15",
      cam: { pos: [0, 2.2, 8.0], target: [0.3, 1.45, 0.8], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 8.0], target: [0.3, 1.45, 0.8], push: 0.05 },
        { pos: [0, 1.9, 6.4], target: [0.3, 1.4, 0.8], push: 0.05 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENES.length * SCENE_FRAMES; // 2700 frames = 90 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
