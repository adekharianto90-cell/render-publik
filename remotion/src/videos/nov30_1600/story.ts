// Nov30_1600 — Kopi Mbah Wiryo (petik merah), slot 16:00 Minggu 30 Nov 2026.
// Varian BuTiniShort: dunia three.js (butini.ts) + komposisi (Nov30_1600.tsx)
// disalin dari folder butini/; yang berbeda hanya STORY + captions + VO ini.
// 7 beat naskah dipecah jadi 10 adegan x 10 dtk (TOTAL 3000 frame = 100 dtk).
// Dunia: kebun kopi di lereng (bukan warung). Karakter: wiryo (Mbah Wiryo,
// petani tua: rambut putih + kumis + caping + sarung) dan doni (anak muda,
// kaos). Prop: kopi — keranjang bambu berisi buah kopi; state "merah"
// (matang, padat) vs "hijau" (belum matang, kisut, ringan).
// ANTI-TEMBUS: dua karakter berdampingan SELALU pola depan (z=2.2) vs
// belakang (z=-0.15) dengan dx=1.4 — jarak 3D kepala ~2,73 (>= 1,40).
// Karakter berdiri di tanah (y=0, tanpa counter); tidak ada jam dinding.
// Kamera: tiap adegan membawa `shots` (shots[0] = cam) — butini.ts memotong
// keras antar shot di tiap jeda VO, jadi framing/angle berubah di tiap beat.
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export type PropKind = "kopi";
export type PropState = "merah" | "hijau";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // wiryo | doni
  x: number;
  y?: number; // lift (tidak dipakai di kebun — karakter berdiri di tanah)
  z?: number; // default -0.15 (belakang); 2.2 = depan
  ry?: number;
  expr?: Expr;
  action?: string; // idle | point | nod | shakeHead | armsCrossed | lookClock | wave | leanIn | petik
};
export type CamDef = { pos: [number, number, number]; target: [number, number, number]; push?: number; noPush?: boolean };
export type SceneDef = {
  id: number;
  name: string;
  light: LightKind;
  chars: CharSpec[];
  prop: PropKind;
  propState: PropState;
  digitalTime?: string | null; // tidak dipakai di dunia kebun
  clockTime?: string | null; // tidak ada jam dinding di dunia kebun
  hand?: "in" | "take" | null; // tidak dipakai di dunia kebun
  handX?: number;
  handShot?: number;
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Petani Kopi Ini Hanya Memetik Buah yang Merah, Padahal yang Hijau Lebih Banyak? #viral",
  voFile: "vo-nov30-1600.mp3",
  scenes: [
    {
      id: 1, name: "hook: Wiryo memetik hanya yang merah", light: "sore",
      chars: [{ key: "wiryo", x: 0, expr: "smile", action: "petik" }],
      prop: "kopi", propState: "merah", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 5.2], target: [0, 1.35, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.2], target: [0, 1.35, 0], push: 0.08 },
        { pos: [0.3, 1.0, 3.0], target: [0.3, 0.45, 0.95], push: 0.05 },
        { pos: [2.2, 1.7, 4.6], target: [0, 1.3, 0], push: 0.06 },
      ],
    },
    {
      id: 2, name: "penjaga aturan: 40 tahun, kopi tersenyum", light: "sore",
      chars: [{ key: "wiryo", x: 0, expr: "smile", action: "point" }],
      prop: "kopi", propState: "merah", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.85, 5.5], target: [0, 1.42, -0.15], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [0, 1.42, -0.15], push: 0.08 },
        { pos: [0, 2.4, 8.5], target: [0, 1.6, -1.0], push: 0.05 },
        { pos: [0.4, 1.7, 3.8], target: [0, 1.45, -0.15], push: 0.05 },
        { pos: [-1.7, 1.9, 4.8], target: [0, 1.45, -0.15], push: 0.06 },
      ],
    },
    {
      id: 3, name: "Doni menggerutu, Wiryo tersenyum", light: "sore",
      chars: [
        { key: "wiryo", x: -0.7, z: -0.15, expr: "smile", action: "nod" },
        { key: "doni", x: 0.7, z: 2.2, expr: "suspicious", action: "armsCrossed" },
      ],
      prop: "kopi", propState: "merah", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
        { pos: [0.7, 1.7, 4.6], target: [0.7, 1.4, 2.2], push: 0.05 },
        { pos: [-1.8, 1.8, 4.4], target: [-0.7, 1.45, -0.15], push: 0.06 },
      ],
    },
    {
      id: 4, name: "Doni yakin hijau bisa, lalu mencoba", light: "sore",
      chars: [{ key: "doni", x: 0, expr: "suspicious", action: "point" }],
      prop: "kopi", propState: "hijau", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
        { pos: [0.3, 1.0, 3.0], target: [0.3, 0.45, 0.95], push: 0.05 },
        { pos: [-1.6, 1.85, 4.6], target: [0, 1.42, 0], push: 0.06 },
      ],
    },
    {
      id: 5, name: "Doni menjemur hijau di samping merah", light: "sore",
      chars: [{ key: "doni", x: 0, expr: "calm", action: "leanIn" }],
      prop: "kopi", propState: "hijau", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.0, 6.5], target: [0, 0.6, 1.4], push: 0.05 },
      shots: [
        { pos: [0, 2.0, 6.5], target: [0, 0.6, 1.4], push: 0.05 },
        { pos: [1.4, 1.2, 3.6], target: [1.4, 0.15, 1.7], push: 0.05 },
        { pos: [0, 1.8, 5.2], target: [0, 1.35, 0], push: 0.06 },
        { pos: [-1.4, 1.2, 3.6], target: [-1.4, 0.15, 1.7], push: 0.05 },
      ],
    },
    {
      id: 6, name: "seminggu kemudian: hijau kisut, merah padat", light: "sore",
      chars: [
        { key: "wiryo", x: -0.7, z: -0.15, expr: "smile", action: "nod" },
        { key: "doni", x: 0.7, z: 2.2, expr: "shock", action: "shakeHead" },
      ],
      prop: "kopi", propState: "hijau", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
        { pos: [-1.4, 1.1, 3.2], target: [0.3, 0.45, 0.95], push: 0.05 },
        { pos: [0.7, 1.7, 4.6], target: [0.7, 1.4, 2.2], push: 0.05 },
        { pos: [-1.8, 1.8, 4.4], target: [-0.7, 1.45, -0.15], push: 0.06 },
      ],
    },
    {
      id: 7, name: "twist: merah sudah matang, gula penuh", light: "sore",
      chars: [{ key: "wiryo", x: 0, expr: "smile", action: "point" }],
      prop: "kopi", propState: "merah", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 5.5], target: [0, 1.42, -0.15], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.5], target: [0, 1.42, -0.15], push: 0.08 },
        { pos: [0.3, 1.0, 3.0], target: [0.3, 0.45, 0.95], push: 0.05 },
        { pos: [0, 2.4, 8.5], target: [0, 1.6, -1.0], push: 0.05 },
      ],
    },
    {
      id: 8, name: "hijau belum matang, merah tanda gula", light: "sore",
      chars: [
        { key: "wiryo", x: -0.7, z: -0.15, expr: "smile", action: "point" },
        { key: "doni", x: 0.7, z: 2.2, expr: "calm", action: "nod" },
      ],
      prop: "kopi", propState: "merah", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
      // shots[1] lama (close-up keranjang [0.3,1.0,3.0]) DIHAPUS 28 Nov 2026:
      // Doni berdiri di z=2,2, tepat di depan kamera itu — over-shoulder
      // (punggung Doni memenuhi frame, wajah Wiryo terpotong) di detik 75–79
      // video gaya lama. Perangkat seduh kini terlihat di adegan ini.
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
        { pos: [0.7, 1.7, 4.6], target: [0.7, 1.4, 2.2], push: 0.05 },
      ],
    },
    {
      id: 9, name: "Doni menyeduh: pahit hilang, manis keluar", light: "sore",
      chars: [{ key: "doni", x: 0, expr: "smile", action: "nod" }],
      prop: "kopi", propState: "merah", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.85, 5.5], target: [0, 1.42, 0], push: 0.08 },
      // shots[1] BARU 28 Nov 2026 (revisi): close-up SEDUH di atas meja
      // bambu (1,15, 0, 0,5) — kamera (1,7, 1,4, 2,6) -> perangkat seduh
      // (1,15, 0,75, 0,5); Doni (0, -0,15) 3,23 m dari kamera di latar
      // kiri, wajah + teko + cangkir + uap terlihat jelas. Versi lama
      // (1,1, 1,5, 3,4) -> (0,3, 0,95, 0,7) GAGAL: perangkat di tanah
      // tertutup keranjang merah (f2600).
      shots: [
        { pos: [0, 1.85, 5.5], target: [0, 1.42, 0], push: 0.08 },
        { pos: [1.7, 1.4, 2.6], target: [1.15, 0.75, 0.5], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [0, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 10, name: "besoknya: memetik hanya yang merah", light: "sore",
      chars: [
        { key: "wiryo", x: -0.7, z: -0.15, expr: "smile", action: "petik" },
        { key: "doni", x: 0.7, z: 2.2, expr: "smile", action: "petik" },
      ],
      prop: "kopi", propState: "merah", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.6, 9.0], target: [0, 1.4, 0], push: 0.05 },
      shots: [
        { pos: [0, 2.6, 9.0], target: [0, 1.4, 0], push: 0.05 },
        { pos: [0, 1.9, 8.4], target: [0, 1.4, 1], push: 0.05 },
        { pos: [0.7, 1.7, 4.6], target: [0.7, 1.4, 2.2], push: 0.05 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENES.length * SCENE_FRAMES; // 3000 frames = 100 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
