// BuTini1900 — Tanaman Menghadap Lampu (fototropisme), slot 19:00 Minggu 29 Nov 2026.
// Varian BuTiniShort: dunia three.js (butini.ts) + komposisi (BuTini1900.tsx)
// disalin dari folder butini/; yang berbeda hanya STORY + captions + VO ini.
// 7 beat naskah dipecah jadi 9 adegan x 10 dtk (TOTAL 2700 frame = 90 dtk).
// Jam dinding: 19:00 di semua adegan. Prop: tanaman (segar = kecambah tegak
// hijau menghadap lampu, gagal = kecambah miring 0.75 rad + daun pucat).
// CATATAN: butini.ts buildTanaman() hanya membedakan "gagal" vs bukan-gagal,
// jadi adegan layu memakai propState "gagal" (BUKAN "layu").
// Karakter di balik counter HARUS y: 0.5 supaya mulut TERLIHAT di atas prop
// (pot tanaman puncaknya y=1.53, mulut di y=1.16+lift — lift 0.3 menyembunyikan
// mulut, lift 0.5 mengangkat mulut ke 1.66, aman; batang kecambah tipis jadi
// tidak menghalangi). Berlaku untuk SEMUA video 29 Nov.
// Light: "malam" di SEMUA adegan (slot 19:00, langit biru gelap, lampu
// gantung menyala terang — bulbLight 3.2 di butini.ts).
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
  title: "Kenapa Tanaman di Warung Bu Tini Selalu Menghadap Lampu, Padahal Tidak Ada Matahari? #viral",
  voFile: "vo-butini-1900.mp3",
  scenes: [
    {
      id: 1, name: "close-up kecambah menghadap lampu", light: "malam", chars: [],
      prop: "tanaman", propState: "segar", digitalTime: null, clockTime: "19:00",
      cam: { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
      shots: [
        { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
        { pos: [0.15, 1.7, 3.45], target: [0.28, 1.22, 0.95], push: 0.04 },
        { pos: [0.3, 1.25, 3.8], target: [0.3, 1.35, 0.95], push: 0.05 },
      ],
    },
    {
      id: 2, name: "Bu Tini putar pot, jam 19:00", light: "malam",
      chars: [{ key: "tini", x: -0.1, y: 0.5, expr: "smile", action: "lookClock" }],
      prop: "tanaman", propState: "segar", digitalTime: null, clockTime: "19:00",
      cam: { pos: [0, 1.85, 5.5], target: [-0.1, 1.42, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [-0.1, 1.42, 0], push: 0.08 },
        { pos: [0.6, 2.3, 4.2], target: [2.0, 2.85, -2.4], push: 0.04 },
        { pos: [0.25, 1.62, 4.25], target: [0.25, 1.28, 0.9], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [-0.1, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 3, name: "lampu digeser, daun ikut — Bu Wati curiga", light: "malam",
      chars: [
        { key: "wati", x: -0.95, z: 2.2, ry: 0.3, expr: "suspicious", action: "shakeHead" },
        { key: "tini", x: 0.7, y: 0.5, expr: "smile", action: "point" },
      ],
      prop: "tanaman", propState: "segar", digitalTime: null, clockTime: "19:00",
      cam: { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
      shots: [
        { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
        { pos: [0, 1.6, 5.6], target: [-0.5, 1.25, 1.9], push: 0.05 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [0, 2.3, 6.4], target: [0, 1.2, 1.8], push: 0.04 },
      ],
    },
    {
      id: 4, name: "Bu Wati tuduh Bu Tini memutar pot", light: "malam",
      chars: [
        { key: "wati", x: 0, z: 2.2, expr: "suspicious", action: "point" },
        { key: "tini", x: -0.7, y: 0.5, expr: "calm", action: "shakeHead" },
      ],
      prop: "tanaman", propState: "segar", digitalTime: null, clockTime: "19:00",
      cam: { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
        { pos: [0, 1.65, 3.9], target: [0, 1.35, 0.2], push: 0.05 },
        { pos: [-1.6, 1.85, 4.6], target: [0, 1.42, 0], push: 0.06 },
      ],
    },
    {
      id: 5, name: "Bu Wati taruh pot di pojok gelap, matikan lampu", light: "malam",
      chars: [{ key: "wati", x: 0.3, z: 2.2, expr: "suspicious", action: "leanIn" }],
      prop: "tanaman", propState: "gagal", digitalTime: null, clockTime: "19:00",
      cam: { pos: [0, 1.8, 5.2], target: [0.1, 1.35, 0.5], push: 0.06 },
      shots: [
        { pos: [0, 1.8, 5.2], target: [0.1, 1.35, 0.5], push: 0.06 },
        { pos: [0.15, 1.75, 4.7], target: [0.15, 1.32, 0.6], push: 0.05 },
        { pos: [-1.3, 1.85, 4.9], target: [0.3, 1.4, 0.5], push: 0.06 },
      ],
    },
    {
      id: 6, name: "pagi harinya tanaman layu, Bu Tini sedih", light: "malam",
      chars: [
        { key: "tini", x: -0.7, y: 0.5, expr: "sad", action: "leanIn" },
        { key: "fajar", x: 0.7, y: 0.5, expr: "calm", action: "idle" },
      ],
      prop: "tanaman", propState: "gagal", digitalTime: null, clockTime: "19:00",
      cam: { pos: [0, 1.8, 5.6], target: [0, 1.4, 0.2], push: 0.06 },
      shots: [
        { pos: [0, 1.8, 5.6], target: [0, 1.4, 0.2], push: 0.06 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [-1.5, 1.85, 4.9], target: [0, 1.42, 0.2], push: 0.06 },
      ],
    },
    {
      id: 7, name: "penjelasan: tanaman mengikuti cahaya", light: "malam",
      chars: [
        { key: "tini", x: -0.7, y: 0.5, expr: "smile", action: "point" },
        { key: "fajar", x: 0.7, y: 0.5, expr: "smile", action: "nod" },
      ],
      prop: "tanaman", propState: "gagal", digitalTime: null, clockTime: "19:00",
      cam: { pos: [0, 1.8, 5.1], target: [0, 1.35, 0.2], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.1], target: [0, 1.35, 0.2], push: 0.08 },
        { pos: [0, 1.65, 4.0], target: [0, 1.3, 0.3], push: 0.05 },
        { pos: [1.6, 1.85, 4.7], target: [0, 1.4, 0.2], push: 0.06 },
      ],
    },
    {
      id: 8, name: "Bu Wati minta maaf, kembalikan pot, siram sendiri", light: "malam",
      chars: [
        { key: "wati", x: -0.95, z: 2.2, ry: 0.3, expr: "smile", action: "leanIn" },
        { key: "tini", x: 0.7, y: 0.5, expr: "smile", action: "nod" },
      ],
      prop: "tanaman", propState: "segar", digitalTime: null, clockTime: "19:00",
      cam: { pos: [0, 1.85, 5.5], target: [0, 1.42, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [0, 1.42, 0], push: 0.08 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [0, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 9, name: "warung damai, tanaman segar menghadap lampu", light: "malam",
      chars: [
        { key: "tini", x: -0.7, y: 0.5, expr: "smile", action: "nod" },
        { key: "wati", x: 0.7, y: 0.5, expr: "smile", action: "wave" },
      ],
      prop: "tanaman", propState: "segar", digitalTime: null, clockTime: "19:00",
      cam: { pos: [0, 2.2, 8.0], target: [0, 1.45, 0], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 8.0], target: [0, 1.45, 0], push: 0.05 },
        { pos: [0, 1.9, 6.4], target: [0, 1.4, 0], push: 0.05 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENES.length * SCENE_FRAMES; // 2700 frames = 90 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
