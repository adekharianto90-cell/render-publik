// BuTini1600 — Tape Bu Tini Manis Tanpa Gula (fermentasi), slot 16:00 Minggu 29 Nov 2026.
// Varian BuTiniShort: dunia three.js (butini.ts) + komposisi (BuTini1600.tsx)
// disalin dari folder butini/; yang berbeda hanya STORY + captions + VO ini.
// 7 beat naskah dipecah jadi 10 adegan x 10 dtk (TOTAL 3000 frame = 100 dtk).
// Jam dinding: 16:00 di semua adegan. Prop: tape (segar = potongan pucat
// lembut + daun pisang terbuka, gagal = potongan gelap keras + daun tertutup).
// Light: "sore" di semua adegan (butini.ts: hemi 1.05 hangat 0xffd9a0,
// sun 1.3 0xffc878, lampu gantung 1.8).
// ATURAN POSISI KHUSUS TAPE (cek frame 2250/2850 + buildTape):
// daun pisang prop tape adalah penghalang mulut: puncaknya y≈1.57
// (world x≈-0.12..0.64), hanya 0.09 di bawah mulut (y=1.16+lift=1.66)
// — karakter di x≈0.25-0.3 (tepat di belakang prop) mulutnya tidak
// terlihat karena menempel tepi daun. Keranjangnya rendah (puncak 1.32)
// dan bukan penghalang. Jadi karakter di balik counter HARUS y: 0.5 DAN
// berdiri di x ≥ 0.8 (kanan daun) atau x ≤ -0.9 (kiri daun). Adegan dua
// karakter (8, 10) memakai Tini x=-0.9 + Fajar x=0.9 (bentang 1.8,
// kamera target x=0).
// Karakter di depan counter (z: 2.2) pakai y default (tanpa lift).
// Kamera: tiap adegan membawa `shots` (shots[0] = cam) — butini.ts memotong
// keras antar shot di tiap jeda VO, jadi framing/angle berubah di tiap beat.
// Pemetaan beat -> adegan (awal VO asli: b1 0.00, b2 13.42, b3 25.66,
// b4 35.06, b5 47.02, b6 65.26, b7 78.38):
//   b1 hook tape manis .......... adegan 1 + 2
//   b2 rutinitas ragi semalaman . adegan 2 + 3
//   b3 Fajar curiga gula ........ adegan 3 + 4
//   b4 Fajar buat tape sendiri .. adegan 4 + 5
//   b5 tape Fajar gagal ......... adegan 5 + 6 + 7
//   b6 penjelasan ragi .......... adegan 7 + 8
//   b7 Fajar diajari, warung ramai adegan 8 + 9 + 10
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
  title: "Kenapa Tape Bu Tini Selalu Manis, Padahal Tidak Pernah Diberi Gula? #viral",
  voFile: "vo-butini-1600.mp3",
  scenes: [
    {
      id: 1, name: "close-up bungkusan tape dibuka", light: "sore", chars: [],
      prop: "tape", propState: "segar", digitalTime: null, clockTime: "16:00",
      cam: { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
      shots: [
        { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
        { pos: [0.15, 1.7, 3.45], target: [0.28, 1.22, 0.95], push: 0.04 },
        { pos: [0.3, 1.25, 3.8], target: [0.3, 1.35, 0.95], push: 0.05 },
      ],
    },
    {
      id: 2, name: "Bu Tini buka tape, jam 16:00", light: "sore",
      chars: [{ key: "tini", x: 0.9, y: 0.5, expr: "smile", action: "lookClock" }],
      prop: "tape", propState: "segar", digitalTime: null, clockTime: "16:00",
      cam: { pos: [0.8, 1.85, 5.5], target: [0.8, 1.42, 0], push: 0.08 },
      shots: [
        { pos: [0.8, 1.85, 5.5], target: [0.8, 1.42, 0], push: 0.08 },
        { pos: [0.6, 2.3, 4.2], target: [2.0, 2.85, -2.4], push: 0.04 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [0.8, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 3, name: "Fajar mengintip dari balik rak", light: "sore",
      chars: [{ key: "fajar", x: 0.9, y: 0.5, expr: "suspicious", action: "leanIn" }],
      prop: "tape", propState: "segar", digitalTime: null, clockTime: "16:00",
      cam: { pos: [0.8, 1.8, 5.0], target: [0.8, 1.4, 0], push: 0.08 },
      shots: [
        { pos: [0.8, 1.8, 5.0], target: [0.8, 1.4, 0], push: 0.08 },
        { pos: [0.8, 1.65, 3.9], target: [0.8, 1.35, 0.2], push: 0.05 },
        { pos: [-1.6, 1.85, 4.6], target: [0.8, 1.42, 0], push: 0.06 },
      ],
    },
    {
      id: 4, name: "Fajar yakin gula diam-diam", light: "sore",
      chars: [{ key: "fajar", x: 0.9, y: 0.5, expr: "suspicious", action: "point" }],
      prop: "tape", propState: "segar", digitalTime: null, clockTime: "16:00",
      cam: { pos: [0.8, 1.8, 5.0], target: [0.8, 1.4, 0], push: 0.08 },
      shots: [
        { pos: [0.8, 1.8, 5.0], target: [0.8, 1.4, 0], push: 0.08 },
        { pos: [0.9, 1.65, 4.1], target: [0.8, 1.3, 0.7], push: 0.05 },
        { pos: [-1.4, 1.3, 4.6], target: [0.8, 1.5, 0], push: 0.06 },
      ],
    },
    {
      id: 5, name: "Fajar buat tape sendiri tanpa ragi", light: "sore",
      chars: [{ key: "fajar", x: 0.9, y: 0.5, expr: "calm", action: "leanIn" }],
      prop: "tape", propState: "gagal", digitalTime: null, clockTime: "16:00",
      cam: { pos: [0.8, 1.8, 5.2], target: [0.8, 1.35, 0.5], push: 0.06 },
      shots: [
        { pos: [0.8, 1.8, 5.2], target: [0.8, 1.35, 0.5], push: 0.06 },
        { pos: [0.8, 1.75, 4.7], target: [0.8, 1.32, 0.6], push: 0.05 },
        { pos: [-1.3, 1.85, 4.9], target: [0.8, 1.4, 0.5], push: 0.06 },
      ],
    },
    {
      id: 6, name: "tape Fajar keras, pembeli ragu", light: "sore",
      chars: [
        { key: "wati", x: -0.95, z: 2.2, ry: 0.3, expr: "worried", action: "leanIn" },
        { key: "sari", x: 0, z: 2.2, expr: "calm", action: "nod" },
        { key: "tini", x: 0.9, y: 0.5, expr: "worried", action: "shakeHead" },
      ],
      prop: "tape", propState: "gagal", digitalTime: null, clockTime: "16:00",
      cam: { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
      shots: [
        { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
        { pos: [0, 1.6, 5.6], target: [-0.5, 1.25, 1.9], push: 0.05 },
        { pos: [0, 1.7, 5.0], target: [-0.45, 1.35, 2.2], push: 0.05 },
        { pos: [0, 2.3, 6.4], target: [0, 1.2, 1.8], push: 0.04 },
      ],
    },
    {
      id: 7, name: "Bu Tini tersenyum, rahasia sederhana", light: "sore",
      chars: [{ key: "tini", x: 0.9, y: 0.5, expr: "smile", action: "nod" }],
      prop: "tape", propState: "gagal", digitalTime: null, clockTime: "16:00",
      cam: { pos: [0.8, 1.8, 5.1], target: [0.8, 1.35, 0.2], push: 0.08 },
      shots: [
        { pos: [0.8, 1.8, 5.1], target: [0.8, 1.35, 0.2], push: 0.08 },
        { pos: [0.8, 1.65, 4.0], target: [0.8, 1.3, 0.3], push: 0.05 },
        { pos: [1.6, 1.85, 4.7], target: [0.8, 1.4, 0.2], push: 0.06 },
      ],
    },
    {
      id: 8, name: "penjelasan: ragi ubah pati jadi gula", light: "sore",
      chars: [
        { key: "tini", x: -0.9, y: 0.5, expr: "smile", action: "nod" },
        { key: "fajar", x: 0.9, y: 0.5, expr: "smile", action: "nod" },
      ],
      prop: "tape", propState: "segar", digitalTime: null, clockTime: "16:00",
      cam: { pos: [0, 1.8, 6.0], target: [0, 1.4, 0.2], push: 0.06 },
      shots: [
        { pos: [0, 1.8, 6.0], target: [0, 1.4, 0.2], push: 0.06 },
        { pos: [0.3, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [-1.5, 1.85, 4.9], target: [0, 1.42, 0.2], push: 0.06 },
      ],
    },
    {
      id: 9, name: "Fajar menabur ragi, membungkus sendiri", light: "sore",
      chars: [
        { key: "fajar", x: 0.9, y: 0.5, expr: "smile", action: "leanIn" },
      ],
      prop: "tape", propState: "segar", digitalTime: null, clockTime: "16:00",
      cam: { pos: [0.8, 1.85, 5.5], target: [0.8, 1.42, 0], push: 0.08 },
      shots: [
        { pos: [0.8, 1.85, 5.5], target: [0.8, 1.42, 0], push: 0.08 },
        { pos: [0.25, 1.62, 4.25], target: [0.3, 1.28, 0.9], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [0.8, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 10, name: "warung damai, tape manis lagi", light: "sore",
      chars: [
        { key: "tini", x: -0.9, y: 0.5, expr: "smile", action: "nod" },
        { key: "fajar", x: 0.9, y: 0.5, expr: "smile", action: "nod" },
      ],
      prop: "tape", propState: "segar", digitalTime: null, clockTime: "16:00",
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
