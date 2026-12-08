// Nov30_0700 — Tambal Ban Pak Dedi (gelembung udara), slot 07:00 Senin 30 Nov 2026.
// Varian BuTiniShort: dunia three.js (butini.ts — BENGKEL, bukan warung)
// + komposisi (Nov30_0700.tsx) disalin dari folder butini0700/; yang berbeda
// hanya STORY + captions + VO ini.
// 7 beat naskah dipecah jadi 10 adegan x 10 dtk (TOTAL 3000 frame = 100 dtk).
// VO Fikri 98,08 dtk, jangkar kata: Rian 30,7 dtk — gelembung 52,3 dtk —
// kapur 75,3 dtk — dicelupkan lagi 79,7 dtk — besok 91,6 dtk.
// Prop: bakAir (bak + ban motor di dalam air). State "gelembung" = gelembung
// naik dari satu titik (twist, adegan 6-7); "tenang" = tidak ada gelembung
// (sebelum ketahuan + sesudah ditambal, tanda kapur + tambalan terlihat).
// Karakter: dedi (kind slamet: rambut putih + kumis, baju mekanik gelap +
// celemek) di belakang bak (z=-0,15); rian (kind fajar: kaos putih) sebagai
// pelanggan di depan bak (z=2,2) — pasangan depan/belakang, jarak kepala
// 3D >= 2,7, TIDAK PERNAH berdampingan di kedalaman sama (anti-tembus).
// Tidak ada jam dinding di dunia ini. Light semua adegan: "pagi".
// Kamera: tiap adegan membawa `shots` (shots[0] = cam) — butini.ts memotong
// keras antar shot di tiap jeda VO, jadi framing/angle berubah di tiap beat.
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export type PropKind = "bakAir";
export type PropState = "gelembung" | "tenang";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // dedi | rian
  x: number;
  y?: number; // lift (tidak dipakai di bengkel — bak hanya 0,9 tinggi, mulut terlihat)
  z?: number; // default -0.15 (di belakang bak); 2.2 = di depan bak (pelanggan)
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
  digitalTime?: string | null; // tidak dipakai di dunia bengkel
  clockTime?: string | null; // tidak dipakai di dunia bengkel (tanpa jam dinding)
  hand?: "in" | "take" | null; // tidak dipakai di dunia bengkel
  handX?: number;
  handShot?: number;
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Tukang Tambal Ban Ini Selalu Mencelupkan Ban ke Dalam Air, Padahal Bannya Tidak Bocor? #viral",
  voFile: "vo-nov30-0700.mp3",
  scenes: [
    {
      id: 1, name: "close-up bak air biru, ban dicelup", light: "pagi", chars: [],
      prop: "bakAir", propState: "tenang", digitalTime: null, clockTime: null,
      cam: { pos: [0.3, 1.5, 3.2], target: [0.3, 0.85, 0.95], push: 0.06 },
      shots: [
        { pos: [0.3, 1.5, 3.2], target: [0.3, 0.85, 0.95], push: 0.06 },
        { pos: [0.6, 1.3, 3.5], target: [0.3, 0.9, 0.95], push: 0.04 },
        { pos: [0.0, 1.7, 3.0], target: [0.3, 0.8, 0.95], push: 0.05 },
      ],
    },
    {
      id: 2, name: "bengkel pagi, Pak Dedi mencelupkan ban", light: "pagi",
      chars: [{ key: "dedi", x: -0.2, expr: "calm", action: "celup" }],
      prop: "bakAir", propState: "tenang", digitalTime: null, clockTime: null,
      // Wide adegan 2: kamera mundur z 7,5 -> 8,5 (28 Nov 2026) — papan
      // "TAMBAL BAN PAK DEDI" 2,9 m butuh visible width ~3,1 m di akhir
      // push-in; dari z=7,5 hanya ~3,0 m (terpotong), dari z=8,5 ~3,4 m.
      cam: { pos: [0, 2.0, 8.5], target: [0, 1.3, 0], push: 0.05 },
      shots: [
        { pos: [0, 2.0, 8.5], target: [0, 1.3, 0], push: 0.05 },
        { pos: [-0.2, 1.8, 5.0], target: [-0.2, 1.3, -0.15], push: 0.06 },
        { pos: [0.3, 1.5, 3.4], target: [0.3, 0.85, 0.95], push: 0.05 },
      ],
    },
    {
      id: 3, name: "Pak Dedi: ban itu harus mandi dulu", light: "pagi",
      chars: [{ key: "dedi", x: 0, expr: "smile", action: "nod" }],
      prop: "bakAir", propState: "tenang", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 5.2], target: [0, 1.4, -0.15], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.2], target: [0, 1.4, -0.15], push: 0.08 },
        { pos: [1.7, 1.9, 4.8], target: [0, 1.45, -0.15], push: 0.06 },
        { pos: [0.3, 1.5, 3.4], target: [0.3, 0.85, 0.95], push: 0.05 },
      ],
    },
    {
      id: 4, name: "Rian tertawa: tambal ban bukan mandi", light: "pagi",
      chars: [{ key: "rian", x: 0, z: 2.2, expr: "smile", action: "armsCrossed" }],
      prop: "bakAir", propState: "tenang", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 5.6], target: [0, 1.4, 2.2], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.6], target: [0, 1.4, 2.2], push: 0.08 },
        { pos: [0, 1.65, 4.4], target: [0, 1.35, 2.2], push: 0.05 },
        { pos: [-1.6, 1.85, 4.8], target: [0, 1.42, 2.2], push: 0.06 },
      ],
    },
    {
      id: 5, name: "Rian memperhatikan, Dedi memutar ban di air", light: "pagi",
      chars: [
        { key: "dedi", x: -0.7, z: -0.15, expr: "calm", action: "celup" },
        { key: "rian", x: 0.7, z: 2.2, expr: "suspicious", action: "leanIn" },
      ],
      prop: "bakAir", propState: "tenang", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.3, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.3, 1], push: 0.05 },
        { pos: [0.3, 1.5, 3.3], target: [0.3, 0.85, 0.95], push: 0.05 },
        { pos: [-0.7, 1.75, 4.6], target: [-0.7, 1.3, -0.15], push: 0.06 },
      ],
    },
    {
      id: 6, name: "gelembung-gelembung halus naik ke permukaan", light: "pagi",
      chars: [{ key: "rian", x: -1.3, z: 2.2, expr: "shock", action: "leanIn" }],
      prop: "bakAir", propState: "gelembung", digitalTime: null, clockTime: null,
      cam: { pos: [0.3, 1.45, 3.2], target: [0.3, 0.85, 0.95], push: 0.06 },
      shots: [
        { pos: [0.3, 1.45, 3.2], target: [0.3, 0.85, 0.95], push: 0.06 },
        { pos: [-1.0, 1.7, 5.0], target: [-1.3, 1.4, 2.2], push: 0.05 },
        { pos: [1.6, 1.5, 3.4], target: [0.3, 0.85, 0.95], push: 0.05 },
      ],
    },
    {
      id: 7, name: "twist: lubang sebesar ujung jarum", light: "pagi",
      chars: [
        { key: "dedi", x: -0.7, z: -0.15, expr: "smile", action: "point" },
        { key: "rian", x: 0.7, z: 2.2, expr: "shock", action: "leanIn" },
      ],
      prop: "bakAir", propState: "gelembung", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.3, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.3, 1], push: 0.05 },
        { pos: [0.3, 1.5, 3.3], target: [0.3, 0.85, 0.95], push: 0.05 },
        { pos: [0.7, 1.7, 4.6], target: [0.7, 1.4, 2.2], push: 0.06 },
      ],
    },
    {
      id: 8, name: "tandai kapur, tambal, celup lagi", light: "pagi",
      chars: [{ key: "dedi", x: 0, z: -0.15, expr: "smile", action: "celup" }],
      prop: "bakAir", propState: "tenang", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 5.2], target: [0, 1.35, -0.15], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.2], target: [0, 1.35, -0.15], push: 0.08 },
        { pos: [0.3, 1.5, 3.3], target: [0.3, 0.9, 0.95], push: 0.05 },
        { pos: [1.6, 1.85, 4.7], target: [0, 1.4, -0.15], push: 0.06 },
      ],
    },
    {
      id: 9, name: "tidak ada gelembung, Rian lega", light: "pagi",
      chars: [
        { key: "dedi", x: -0.7, z: -0.15, expr: "smile", action: "nod" },
        { key: "rian", x: 0.7, z: 2.2, expr: "smile", action: "nod" },
      ],
      prop: "bakAir", propState: "tenang", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.85, 8.4], target: [0, 1.35, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.85, 8.4], target: [0, 1.35, 1], push: 0.05 },
        { pos: [-0.7, 1.75, 4.6], target: [-0.7, 1.35, -0.15], push: 0.05 },
        { pos: [0.7, 1.75, 4.9], target: [0.7, 1.35, 2.2], push: 0.05 },
      ],
    },
    {
      id: 10, name: "besok pagi: mandiin juga yang ini", light: "pagi",
      chars: [
        { key: "dedi", x: -0.7, z: -0.15, expr: "smile", action: "wave" },
        { key: "rian", x: 0.7, z: 2.2, expr: "smile", action: "nod" },
      ],
      prop: "bakAir", propState: "tenang", digitalTime: null, clockTime: null,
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
