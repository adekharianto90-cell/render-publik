// Nov30_1230 — Sayur Mbok Darmi (turgor), slot 12:30 Sabtu 30 Nov 2026.
// Varian BuTiniShort: dunia three.js (butini.ts, los pasar) + komposisi
// (Nov30_1230.tsx) disalin dari folder butini0700/; yang berbeda hanya
// STORY + captions + VO ini. 7 beat naskah dipecah jadi 10 adegan
// (TOTAL 2850 frame = 95 dtk: adegan 1–9 masing-masing 300 frame,
// adegan 10 hanya 150 frame = 5 dtk penutup).
// Prop: sawi (segar = tegak berembun, layu = terkulai pucat). Tidak ada
// jam dinding di dunia ini. Karakter di belakang meja HARUS y: 0.5 supaya
// mulut TERLIHAT di atas prop sawi (prop puncaknya ~y=1.56, mulut di
// y=1.16+lift — lift 0.5 mengangkat mulut ke 1.66, aman; pola yang sama
// dengan semua video 29 Nov).
// Kamera: tiap adegan membawa `shots` (shots[0] = cam) — butini.ts memotong
// keras antar shot di tiap jeda VO, jadi framing/angle berubah di tiap beat.
// ANTI-TEMBUS: pasangan karakter di kedalaman sama berjarak 3D >= 1,40;
// dua karakter berdampingan memakai pola depan (z=2.2) vs belakang (z=-0.15).
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export type PropKind = "sawi";
export type PropState = "segar" | "layu";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // darmi | sinta | yuni
  x: number;
  y?: number; // lift behind the table so the mouth clears the prop
  z?: number; // default -0.15 (behind the table); 2.2 = in front of the los
  ry?: number;
  expr?: Expr;
  action?: string; // idle | point | nod | shakeHead | armsCrossed | lookClock | wave | leanIn | siram
};
export type CamDef = { pos: [number, number, number]; target: [number, number, number]; push?: number; noPush?: boolean };
export type SceneDef = {
  id: number;
  name: string;
  light: LightKind;
  chars: CharSpec[];
  prop: PropKind;
  propState: PropState;
  digitalTime?: string | null; // unused in this world (no clock)
  clockTime?: string | null; // unused in this world (no wall clock)
  hand?: "in" | "take" | null; // hand entering from the top of frame
  handX?: number;
  handShot?: number; // shot index during which the hand descends; optional
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Pedagang Sayur Ini Selalu Menyiram Dagangannya, Padahal Baru Saja Hujan? #viral",
  voFile: "vo-nov30-1230.mp3",
  scenes: [
    {
      id: 1, name: "hook: Mbok Darmi menyiram sawi", light: "siang",
      chars: [{ key: "darmi", x: 0, y: 0.5, expr: "smile", action: "siram" }],
      prop: "sawi", propState: "segar", digitalTime: null, clockTime: null,
      cam: { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
      shots: [
        { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
        { pos: [0.15, 1.7, 3.45], target: [0.28, 1.22, 0.95], push: 0.04 },
        { pos: [0.3, 1.25, 3.8], target: [0.3, 1.35, 0.95], push: 0.05 },
        { pos: [0, 1.85, 5.5], target: [0, 1.42, 0], push: 0.08 },
      ],
    },
    {
      id: 2, name: "Mbok Darmi: sayur itu harus minum", light: "siang",
      chars: [{ key: "darmi", x: 0, y: 0.5, expr: "smile", action: "nod" }],
      prop: "sawi", propState: "segar", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.85, 5.5], target: [-0.1, 1.42, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [-0.1, 1.42, 0], push: 0.08 },
        { pos: [0.6, 2.3, 4.2], target: [0, 3.3, -0.6], push: 0.04 },
        { pos: [0.25, 1.62, 4.25], target: [0.25, 1.28, 0.9], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [-0.1, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 3, name: "Sinta heran: disiram terus malah busuk", light: "siang",
      chars: [
        { key: "sinta", x: 0, z: 2.2, ry: 0.2, expr: "suspicious", action: "armsCrossed" },
        { key: "darmi", x: 0.7, y: 0.5, expr: "calm", action: "idle" },
      ],
      prop: "sawi", propState: "segar", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
      shots: [
        { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
        { pos: [0, 1.7, 7.4], target: [-0.45, 1.3, 2.0], push: 0.05 },
        { pos: [0, 1.7, 5.0], target: [-0.45, 1.35, 2.2], push: 0.05 },
        { pos: [0, 2.3, 6.4], target: [0, 1.2, 1.8], push: 0.04 },
      ],
    },
    {
      id: 4, name: "Sinta memperhatikan, datang lagi", light: "siang",
      chars: [
        { key: "sinta", x: -0.7, z: 2.2, ry: -0.2, expr: "calm", action: "leanIn" },
        { key: "darmi", x: 0.7, y: 0.5, expr: "smile", action: "nod" },
      ],
      prop: "sawi", propState: "segar", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 9], target: [0, 1.4, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 9], target: [0, 1.4, 1], push: 0.05 },
        { pos: [0.3, 1.6, 3.6], target: [0.3, 1.25, 0.95], push: 0.05 },
        { pos: [-1.5, 1.85, 4.9], target: [0, 1.42, 0.5], push: 0.06 },
      ],
    },
    {
      id: 5, name: "perbandingan: sawi Yuni sudah layu", light: "siang",
      chars: [
        { key: "yuni", x: -0.8, y: 0.5, expr: "sad", action: "shakeHead" },
        { key: "sinta", x: 0.7, z: 2.2, ry: -0.2, expr: "worried", action: "leanIn" },
      ],
      prop: "sawi", propState: "layu", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 9], target: [0, 1.4, 0.5], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 9], target: [0, 1.4, 0.5], push: 0.05 },
        { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.05 },
        { pos: [1.6, 1.85, 4.8], target: [-0.8, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 6, name: "twist: sayur tak punya akar lagi", light: "siang",
      chars: [{ key: "darmi", x: 0, y: 0.5, expr: "calm", action: "point" }],
      prop: "sawi", propState: "layu", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 5.1], target: [0, 1.35, 0.2], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.1], target: [0, 1.35, 0.2], push: 0.08 },
        { pos: [0, 1.65, 4.0], target: [0, 1.3, 0.3], push: 0.05 },
        { pos: [1.6, 1.85, 4.7], target: [0, 1.4, 0.2], push: 0.06 },
      ],
    },
    {
      id: 7, name: "twist: air diserap, sel tegang, sawi tegak", light: "siang",
      chars: [{ key: "darmi", x: 0, y: 0.5, expr: "smile", action: "siram" }],
      prop: "sawi", propState: "segar", digitalTime: null, clockTime: null,
      cam: { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
      shots: [
        { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
        { pos: [0.15, 1.7, 3.45], target: [0.28, 1.22, 0.95], push: 0.04 },
        { pos: [0, 1.85, 5.5], target: [0, 1.42, 0], push: 0.08 },
      ],
    },
    {
      id: 8, name: "penjelasan: hujan basahi tanah, bukan sayur", light: "siang",
      chars: [
        { key: "darmi", x: -0.8, y: 0.5, expr: "smile", action: "nod" },
        { key: "sinta", x: 0.7, z: 2.2, ry: -0.2, expr: "smile", action: "nod" },
      ],
      prop: "sawi", propState: "segar", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 9], target: [0, 1.4, 0.8], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 9], target: [0, 1.4, 0.8], push: 0.05 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [-1.5, 1.85, 4.9], target: [0, 1.42, 0.8], push: 0.06 },
      ],
    },
    {
      id: 9, name: "Sinta pulang bawa sawi dan sebotol air", light: "siang",
      chars: [
        { key: "sinta", x: 0.7, z: 2.2, ry: -0.2, expr: "smile", action: "wave" },
        { key: "darmi", x: -0.8, y: 0.5, expr: "smile", action: "wave" },
      ],
      prop: "sawi", propState: "segar", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.85, 9], target: [0.2, 1.42, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.85, 9], target: [0.2, 1.42, 1], push: 0.05 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [0, 1.45, 0.5], push: 0.06 },
      ],
    },
    {
      id: 10, name: "los pasar damai, sawi tetap segar", light: "siang",
      chars: [
        { key: "darmi", x: -0.8, y: 0.5, expr: "smile", action: "nod" },
        { key: "sinta", x: 0.7, z: 2.2, ry: -0.2, expr: "smile", action: "wave" },
      ],
      prop: "sawi", propState: "segar", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.2, 8.8], target: [0, 1.45, 0], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 8.8], target: [0, 1.45, 0], push: 0.05 },
        { pos: [0, 1.9, 6.4], target: [0, 1.4, 0], push: 0.05 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
// 9 adegan x 300 frame + adegan 10 x 150 frame = 2850 frame = 95 dtk
export const TOTAL = (SCENES.length - 1) * SCENE_FRAMES + 150;
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
