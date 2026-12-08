// BuTini2200 — Kain Basah Merambat ke Atas (kapilaritas), slot 22:00 Minggu 29 Nov 2026.
// Varian BuTiniShort: dunia three.js (butini.ts) + komposisi (BuTini2200.tsx)
// disalin dari folder butini/; yang berbeda hanya STORY + captions + VO ini.
// 7 beat naskah dipecah jadi 10 adegan x 10 dtk (TOTAL 3000 frame = 100 dtk).
// Beat VO asli: b1 0.00, b2 18.80, b3 34.58, b4 44.88, b5 56.78, b6 70.14, b7 83.12.
// Jam dinding: 21:45 di semua adegan. Prop: kain (segar = gradasi basah,
// ujung tercelup mangkuk; gagal = kering + terangkat, tidak menyentuh air).
// Karakter di balik counter HARUS y: 0.5 supaya mulut TERLIHAT di atas prop
// (mangkuk kain puncaknya y=1.34, mulut di y=1.16+lift — lift 0.3
// menyembunyikan mulut, lift 0.5 mengangkat mulut ke 1.66, aman).
// Berlaku konsisten untuk SEMUA video 29 Nov.
// Light "malam": langit biru gelap + lampu gantung menyala (bulb 3.2).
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
  title: "Kenapa Kain di Warung Bu Tini Selalu Basah Sampai ke Atas, Padahal Tidak Kena Air? #viral",
  voFile: "vo-butini-2200.mp3",
  scenes: [
    {
      id: 1, name: "close-up kain basah merambat", light: "malam", chars: [],
      prop: "kain", propState: "segar", digitalTime: null, clockTime: "21:45",
      cam: { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
      shots: [
        { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
        { pos: [0.15, 1.7, 3.45], target: [0.28, 1.22, 0.95], push: 0.04 },
        { pos: [0.3, 1.25, 3.8], target: [0.3, 1.35, 0.95], push: 0.05 },
      ],
    },
    {
      id: 2, name: "Bu Tini gantung kain, jam 21:45", light: "malam",
      chars: [{ key: "tini", x: -0.1, y: 0.5, expr: "smile", action: "lookClock" }],
      prop: "kain", propState: "segar", digitalTime: null, clockTime: "21:45",
      cam: { pos: [0, 1.85, 5.5], target: [-0.1, 1.42, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [-0.1, 1.42, 0], push: 0.08 },
        { pos: [0.6, 2.3, 4.2], target: [2.0, 2.85, -2.4], push: 0.04 },
        { pos: [0.25, 1.62, 4.25], target: [0.25, 1.28, 0.9], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [-0.1, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 3, name: "Bu Tini gantung kain tiap malam, counter sejuk", light: "malam",
      chars: [{ key: "tini", x: 0, y: 0.5, expr: "smile", action: "leanIn" }],
      prop: "kain", propState: "segar", digitalTime: null, clockTime: "21:45",
      cam: { pos: [0, 1.8, 5.2], target: [0.1, 1.35, 0.5], push: 0.06 },
      shots: [
        { pos: [0, 1.8, 5.2], target: [0.1, 1.35, 0.5], push: 0.06 },
        { pos: [0.15, 1.75, 4.7], target: [0.15, 1.32, 0.6], push: 0.05 },
        { pos: [-1.3, 1.85, 4.9], target: [0, 1.4, 0.5], push: 0.06 },
      ],
    },
    {
      id: 4, name: "Fajar curiga ada yang menyiram diam-diam", light: "malam",
      chars: [{ key: "fajar", x: 0, y: 0.5, expr: "suspicious", action: "armsCrossed" }],
      prop: "kain", propState: "segar", digitalTime: null, clockTime: "21:45",
      cam: { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
        { pos: [0, 1.65, 3.9], target: [0, 1.35, 0.2], push: 0.05 },
        { pos: [-1.6, 1.85, 4.6], target: [0, 1.42, 0], push: 0.06 },
      ],
    },
    {
      id: 5, name: "Fajar mengintip dari balik rak, ganti kain plastik", light: "malam",
      chars: [{ key: "fajar", x: 0, y: 0.5, expr: "suspicious", action: "leanIn" }],
      prop: "kain", propState: "segar", digitalTime: null, clockTime: "21:45",
      cam: { pos: [0, 1.8, 5.2], target: [0.1, 1.35, 0.5], push: 0.06 },
      shots: [
        { pos: [0, 1.8, 5.2], target: [0.1, 1.35, 0.5], push: 0.06 },
        { pos: [0.15, 1.75, 4.7], target: [0.15, 1.32, 0.6], push: 0.05 },
        { pos: [-1.6, 1.3, 4.6], target: [0, 1.5, 0], push: 0.06 },
      ],
    },
    {
      id: 6, name: "kain plastik tetap kering, pembeli kecewa", light: "malam",
      chars: [
        // ANTI-TEMBUS (28 Nov 2026): wati x=-0.95 + sari x=0 = jarak 0.95,
        // padahal dua hood ibu-ibu butuh >=1.44 (0.72+0.72) -> kepala
        // berdempetan di render #2 (detik 65). Lebarkan ke jarak 1.4,
        // pola yang sama dengan adegan 8/9/10 (terverifikasi bersih).
        { key: "wati", x: -1.2, z: 2.2, ry: 0.3, expr: "worried", action: "leanIn" },
        { key: "sari", x: 0.2, z: 2.2, expr: "worried", action: "nod" },
        { key: "tini", x: 0.7, y: 0.5, expr: "sad", action: "shakeHead" },
      ],
      prop: "kain", propState: "gagal", digitalTime: null, clockTime: "21:45",
      cam: { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
      // FRAMING (28 Nov 2026): target close-up shot 1/2 digeser kiri 0.25
      // (-0.5/-0.45 -> -0.75/-0.7) — setelah pelebaran anti-tembus adegan 6/7,
      // wajah kiri terpotong tepi frame (~15% terlihat di frame 1950); geser ini
      // mengembalikannya ke ~50% tanpa mengubah jarak antar kepala (1.4).
      shots: [
        { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
        { pos: [0, 1.6, 5.6], target: [-0.75, 1.25, 1.9], push: 0.05 },
        { pos: [0, 1.7, 5.0], target: [-0.7, 1.35, 2.2], push: 0.05 },
        { pos: [0, 2.3, 6.4], target: [0, 1.2, 1.8], push: 0.04 },
      ],
    },
    {
      id: 7, name: "Bu Sari dan Bu Ninik rindu kain lama", light: "malam",
      chars: [
        // ANTI-TEMBUS (28 Nov 2026): sama seperti adegan 6 — sari x=-0.95 +
        // ninik x=0 = jarak 0.95 < 1.44 yang dibutuhkan dua hood. Lebarkan
        // ke jarak 1.4 (pola adegan 8/9/10, terverifikasi bersih).
        { key: "sari", x: -1.2, z: 2.2, ry: 0.3, expr: "sad", action: "leanIn" },
        { key: "ninik", x: 0.2, z: 2.2, expr: "sad", action: "nod" },
        { key: "tini", x: 0.7, y: 0.5, expr: "smile", action: "nod" },
      ],
      prop: "kain", propState: "gagal", digitalTime: null, clockTime: "21:45",
      cam: { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
      // FRAMING (28 Nov 2026): target close-up shot 1/2 digeser kiri 0.25
      // (-0.5/-0.45 -> -0.75/-0.7) — setelah pelebaran anti-tembus adegan 6/7,
      // wajah kiri terpotong tepi frame (~15% terlihat di frame 1950); geser ini
      // mengembalikannya ke ~50% tanpa mengubah jarak antar kepala (1.4).
      shots: [
        { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
        { pos: [0, 1.6, 5.6], target: [-0.75, 1.25, 1.9], push: 0.05 },
        { pos: [0, 1.7, 5.0], target: [-0.7, 1.35, 2.2], push: 0.05 },
        { pos: [0, 2.3, 6.4], target: [0, 1.2, 1.8], push: 0.04 },
      ],
    },
    {
      id: 8, name: "penjelasan: air naik lewat serat, kapilaritas", light: "malam",
      chars: [
        { key: "tini", x: -0.7, y: 0.5, expr: "smile", action: "nod" },
        { key: "fajar", x: 0.7, y: 0.5, expr: "smile", action: "point" },
      ],
      prop: "kain", propState: "segar", digitalTime: null, clockTime: "21:45",
      cam: { pos: [0, 1.8, 5.6], target: [0, 1.4, 0.2], push: 0.06 },
      shots: [
        { pos: [0, 1.8, 5.6], target: [0, 1.4, 0.2], push: 0.06 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [-1.5, 1.85, 4.9], target: [0, 1.42, 0.2], push: 0.06 },
      ],
    },
    {
      id: 9, name: "Fajar gantung kain katun baru, lembap lagi", light: "malam",
      chars: [
        // ANTI-TEMBUS (28 Nov 2026): fajar x=0 + tini x=-0.7 = jarak 0.7,
        // padahal siluet kepala butuh >=1.22 (hood Tini 0.72 + muka Fajar 0.5)
        // -> kepala bertumpuk di render #2 (detik 85). Samakan dengan adegan
        // 8/10 (tini -0.7 / fajar +0.7 = jarak 1.4, terverifikasi bersih).
        { key: "fajar", x: 0.7, y: 0.5, expr: "smile", action: "point" },
        { key: "tini", x: -0.7, y: 0.5, expr: "smile", action: "nod" },
      ],
      prop: "kain", propState: "segar", digitalTime: null, clockTime: "21:45",
      cam: { pos: [0, 1.85, 5.5], target: [0, 1.42, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [0, 1.42, 0], push: 0.08 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [0, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 10, name: "warung damai, Fajar kini gantung kain tiap malam", light: "malam",
      chars: [
        { key: "tini", x: -0.7, y: 0.5, expr: "smile", action: "nod" },
        { key: "fajar", x: 0.7, y: 0.5, expr: "smile", action: "wave" },
      ],
      prop: "kain", propState: "segar", digitalTime: null, clockTime: "21:45",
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
