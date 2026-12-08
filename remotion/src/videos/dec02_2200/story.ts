// Dec02_2200 — "Kenapa Bunga Wijaya Kusuma Hanya Mekar Tengah Malam,
// Padahal Semua Bunga Mekar Siang? #viral" — slot 22:00 Rabu 2 Des 2026.
// Gaya 2 Des (hibrida RianShort + @RibutApaSih): karakter flat RianShort,
// lingkungan bertekstur (teras kayu, pot tanah liat, kelopak putih),
// pencahayaan ikut waktu (siang cerah -> malam lampu teras + bulan).
// VO Bodi 111,67 dtk (vo_2des_2200_bodi.wav) — di repo hanya placeholder
// bisu public/vo-dec02-2200.mp3; VO asli di-mux belakangan.
// ADEGAN = BEAT (dari beats_2200.json): batas adegan = start_frame tiap
// beat; jeda antar beat masuk ke adegan BERIKUTNYA, jadi panjang adegan =
// start beat berikut - start beat ini; adegan terakhir sampai frame 3450.
//   S1  0-363    (363f) malam: teras, kuncup tertutup, lampu hangat
//   S2  363-653  (290f) siang kuncup rapat -> 22.00 kelopak membuka, jam 22.00
//   S3  653-784  (131f) close-up mekar penuh, layu sebelum subuh
//   S4  784-1406 (622f) Ardi pikir sakit; Bu Lastri tersenyum dari pintu
//   S5  1406-1663(257f) Ardi berjaga, ngengat besar datang
//   S6  1663-1829(166f) pagi: tak ada ngengat, bunga menutup
//   S7  1829-2268(439f) TWIST: ratu malam, penyerbuk malam
//   S8  2268-2738(470f) mekar siang sia-sia, panas merusak kelopak
//   S9  2738-3259(521f) Ardi berjanji bawa adiknya; bunga dan bulan
//   S10 3259-3450(191f) Ardi menoleh ke kamera, ajakan komentar
// Dunia: SATU teras rumah Bu Lastri (x=0). Prop utama: wijaya kusuma di
// pot tanah liat (kuncup -> mekar -> layu, dianimasikan per adegan),
// JAM DIGITAL "22.00" di dinding (harus terbaca utuh di wide beat 2),
// ngengat (beat 5, 7), kelelawar siluet (beat 5, 7, opsional),
// bulan + bintang (malam).
// Karakter: Bu Lastri (kebaya hijau, sanggul) + Ardi (kaos biru).
// ANTI-TEMBUS: jarak kepala 3D >= 1,40 (scan: scripts/scan-dec02-2200-heads.mjs).
// TIDAK ADA over-shoulder shot (planShots menolak shot berisiko).
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_STARTS = [0, 363, 653, 784, 1406, 1663, 1829, 2268, 2738, 3259];
export const SCENE_FRAMES = [363, 290, 131, 622, 257, 166, 439, 470, 521, 191];
export const TOTAL = 3450;
export type PropKind = "bunga";
export type PropState = "kuncup" | "mekar" | "layu";
export type LightKind = "malam" | "siang" | "pagi";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // lastri | ardi
  x: number;
  y?: number;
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
  digitalTime?: string | null; // jam digital "22.00" (adegan 2)
  clockTime?: string | null; // tidak dipakai (jam digital, bukan analog)
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Bunga Wijaya Kusuma Hanya Mekar Tengah Malam, Padahal Semua Bunga Mekar Siang? #viral",
  voFile: "vo-dec02-2200.mp3",
  scenes: [
    {
      id: 1, name: "hook: teras malam, kuncup wijaya kusuma tertutup, lampu hangat", light: "malam",
      chars: [{ key: "lastri", x: -1.35, z: -0.6, expr: "calm", action: "leanIn" }],
      prop: "bunga", propState: "kuncup", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.3, 9.5], target: [0, 1.4, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 2.3, 9.5], target: [0, 1.4, -0.5], push: 0.05 },
        { pos: [-2.6, 1.6, 4.6], target: [0.2, 1.0, 1.0], push: 0.05 },
        { pos: [0.2, 1.3, 3.2], target: [0.2, 1.05, 1.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 2, name: "siang kuncup rapat, pukul 22.00 kelopak mulai membuka, jam terbaca", light: "siang",
      chars: [{ key: "lastri", x: -1.35, z: -0.6, expr: "calm", action: "lookClock" }],
      prop: "bunga", propState: "mekar", digitalTime: "22.00", clockTime: null,
      // shot 1 noPush — jam digital "22.00" harus tetap utuh selama wide
      cam: { pos: [0, 2.4, 10.0], target: [0.3, 1.5, -0.5], push: 0.05, noPush: true },
      shots: [
        { pos: [0, 2.4, 10.0], target: [0.3, 1.5, -0.5], push: 0.05, noPush: true },
        { pos: [2.8, 1.7, 5.0], target: [0.4, 1.3, 0.2], push: 0.05 },
        { pos: [0.2, 1.3, 3.0], target: [0.2, 1.05, 1.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 3, name: "close-up bunga mekar penuh sebesar piring, layu sebelum subuh", light: "malam",
      chars: [],
      prop: "bunga", propState: "mekar", digitalTime: null, clockTime: null,
      // adegan pendek (131f) — satu shot saja (planShots otomatis begitu)
      cam: { pos: [0.2, 1.35, 3.0], target: [0.2, 1.05, 1.0], push: 0.05, noPush: true },
      shots: [
        { pos: [0.2, 1.35, 3.0], target: [0.2, 1.05, 1.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 4, name: "Ardi pikir sakit/kurang matahari; Bu Lastri tersenyum dari pintu", light: "malam",
      chars: [
        { key: "ardi", x: 1.35, z: 0.2, expr: "worried", action: "shakeHead" },
        { key: "lastri", x: -1.35, z: -0.6, expr: "smile", action: "nod" },
      ],
      prop: "bunga", propState: "kuncup", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.3, 9.8], target: [0, 1.4, -0.3], push: 0.05 },
      shots: [
        { pos: [0, 2.3, 9.8], target: [0, 1.4, -0.3], push: 0.05 },
        { pos: [-3.2, 1.7, 4.8], target: [0.4, 1.3, -0.2], push: 0.05 },
        { pos: [1.2, 1.6, 3.4], target: [1.35, 1.3, 0.2], push: 0.05 },
      ],
    },
    {
      id: 5, name: "Ardi berjaga semalaman, ngengat besar datang menghisap madu", light: "malam",
      chars: [{ key: "ardi", x: 1.35, z: 0.2, expr: "calm", action: "leanIn" }],
      prop: "bunga", propState: "mekar", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.0, 7.5], target: [0.8, 1.2, 0.6], push: 0.05 },
      shots: [
        { pos: [0, 2.0, 7.5], target: [0.8, 1.2, 0.6], push: 0.05 },
        { pos: [-1.6, 1.4, 3.4], target: [0.2, 1.0, 1.0], push: 0.05 },
        { pos: [2.6, 1.6, 3.6], target: [1.35, 1.3, 0.2], push: 0.05 },
      ],
    },
    {
      id: 6, name: "pagi: tidak ada ngengat, bunga sudah menutup", light: "pagi",
      chars: [{ key: "ardi", x: 1.35, z: 0.2, expr: "sad", action: "idle" }],
      prop: "bunga", propState: "kuncup", digitalTime: null, clockTime: null,
      // adegan pendek (166f) — satu shot saja
      cam: { pos: [0, 2.3, 9.5], target: [0, 1.4, -0.5], push: 0.05, noPush: true },
      shots: [
        { pos: [0, 2.3, 9.5], target: [0, 1.4, -0.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "TWIST: ratu malam — kelopak putih terlihat dalam gelap, wangi memanggil penyerbuk malam", light: "malam",
      chars: [
        { key: "lastri", x: -1.35, z: -0.6, expr: "smile", action: "point" },
        { key: "ardi", x: 1.35, z: 0.2, expr: "calm", action: "nod" },
      ],
      prop: "bunga", propState: "mekar", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.4, 10.2], target: [0, 1.4, -0.4], push: 0.05 },
      shots: [
        { pos: [0, 2.4, 10.2], target: [0, 1.4, -0.4], push: 0.05 },
        { pos: [-2.2, 1.5, 4.0], target: [0.2, 1.0, 1.0], push: 0.05 },
        { pos: [2.4, 1.6, 4.2], target: [1.35, 1.3, 0.2], push: 0.05 },
      ],
    },
    {
      id: 8, name: "mekar siang sia-sia: panas merusak kelopak, penyerbuk siang sibuk", light: "siang",
      chars: [
        { key: "ardi", x: 1.35, z: 0.2, expr: "worried", action: "shakeHead" },
        { key: "lastri", x: -1.35, z: -0.6, expr: "calm", action: "point" },
      ],
      prop: "bunga", propState: "layu", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.3, 9.8], target: [0, 1.4, -0.4], push: 0.05 },
      shots: [
        { pos: [0, 2.3, 9.8], target: [0, 1.4, -0.4], push: 0.05 },
        { pos: [1.8, 1.3, 3.2], target: [0.2, 1.0, 1.0], push: 0.05 },
        { pos: [-2.6, 1.7, 4.6], target: [0.2, 1.0, 1.0], push: 0.05 },
      ],
    },
    {
      id: 9, name: "Ardi berjanji membawa adiknya melihat bunga mekar; bunga dan bulan", light: "malam",
      chars: [
        { key: "ardi", x: 1.35, z: 0.2, expr: "smile", action: "point" },
        { key: "lastri", x: -1.35, z: -0.6, expr: "smile", action: "nod" },
      ],
      prop: "bunga", propState: "mekar", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.6, 10.5], target: [0, 1.6, -0.8], push: 0.05 },
      shots: [
        { pos: [0, 2.6, 10.5], target: [0, 1.6, -0.8], push: 0.05 },
        { pos: [-2.8, 1.7, 5.0], target: [1.2, 1.3, 0.0], push: 0.05 },
        { pos: [0.2, 1.4, 3.4], target: [0.2, 1.05, 1.0], push: 0.05 },
      ],
    },
    {
      id: 10, name: "penutup: Ardi menoleh ke kamera, ajakan berkomentar", light: "malam",
      chars: [
        { key: "ardi", x: 1.35, z: 0.2, expr: "smile", action: "wave" },
        { key: "lastri", x: -1.35, z: -0.6, expr: "smile", action: "nod" },
      ],
      prop: "bunga", propState: "mekar", digitalTime: null, clockTime: null,
      // adegan pendek (191f) — satu shot saja
      cam: { pos: [1.2, 1.7, 4.6], target: [1.35, 1.35, 0.2], push: 0.05, noPush: true },
      shots: [
        { pos: [1.2, 1.7, 4.6], target: [1.35, 1.35, 0.2], push: 0.05, noPush: true },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const sceneAt = (f: number): number => {
  let s = 1;
  for (let i = 0; i < SCENE_STARTS.length; i++) {
    if (f >= SCENE_STARTS[i]) s = i + 1;
  }
  return s;
};
export { CAPTIONS, captionAt };
