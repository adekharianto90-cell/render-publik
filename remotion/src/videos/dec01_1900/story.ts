// Dec01_1900 — Teras Pak Somad, sekuel Budi (1 Des 2026, slot 19:00).
// Varian Nov30_1600: dunia three.js (butini.ts) + komposisi
// (Dec01_1900.tsx) mengikuti pola nov30_1600; yang berbeda hanya STORY +
// captions + VO ini. Dunia: teras + depan rumah Pak Somad subuh — rumah
// kampung, pagar, jalan, jendela, langit subuh biru gelap perlahan ke
// fajar keemasan, lampu teras kuning redup, ember + kain lap.
// Karakter: budi (pemuda kaos putih, outfit RIAN), somad (Pak Somad,
// outfit ELDER — rambut/kumis putih), anak (Budi kecil 12 tahun di
// flashback, outfit KID). Prop misteri: sepeda ontel hijau tua — state
// "bersih" (mengkilap, tetesan air, teras basah) vs "berdebu".
// 9 adegan x 10 dtk (TOTAL 2700 frame = 90 dtk), mengikuti
// id28_videonotes.md hampir 1:1.
// ANTI-TEMBUS: dua karakter berdampingan SELALU pola depan (z=2.2) vs
// belakang (z=-0.15) dengan dx=1.4 — jarak 3D kepala ~2,73 (>= 1,40).
// Karakter berdiri di tanah (y=0); tidak ada jam dinding (jam 03.30 /
// 04.05 / 04.20 dibacakan narator + caption, bukan prop jam).
// Kamera: tiap adegan membawa `shots` (shots[0] = cam) — butini.ts
// memakai planShots/driveCam gaya RianShort (shot panjang ~7 dtk,
// reframe di 55%, kick 7 frame). Shot medium karakter belakang SELALU
// dari sisi berlawanan dengan karakter depan (kalau tidak, karakter
// depan masuk garis bidik = over-shoulder). Close-up sepeda SELALU dari
// sisi kiri (kamera x negatif) bila karakter depan di x=+0,7 — dari
// tengah, torso karakter depan masuk garis bidik (terukur 28 Nov 2026).
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export type PropKind = "sepeda";
export type PropState = "bersih" | "berdebu";
export type LightKind = "subuh" | "fajar" | "pagi" | "siang" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // budi | somad | anak
  x: number;
  y?: number;
  z?: number; // default -0.15 (belakang); 2.2 = depan
  ry?: number;
  expr?: Expr;
  action?: string; // idle | point | nod | shakeHead | armsCrossed | lookClock | wave | leanIn | celup | siram | petik
};
export type CamDef = { pos: [number, number, number]; target: [number, number, number]; push?: number; noPush?: boolean };
export type SceneDef = {
  id: number;
  name: string;
  light: LightKind;
  chars: CharSpec[];
  prop: PropKind;
  propState: PropState;
  digitalTime?: string | null;
  clockTime?: string | null;
  hand?: "in" | "take" | null;
  handX?: number;
  handShot?: number;
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Siapa yang Mencuci Sepeda Pak Somad Setiap Subuh? Ternyata Orang Ini...",
  voFile: "vo-dec01-1900.mp3",
  scenes: [
    {
      id: 1, name: "hook: sepeda bersih tanpa penjelasan", light: "subuh",
      chars: [
        { key: "budi", x: -0.7, z: 2.2, expr: "calm", action: "point" },
        { key: "somad", x: 0.7, z: -0.15, expr: "suspicious", action: "leanIn" },
      ],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      // Adegan 1 shot 1 DIPERBAIKI 1 Des 2026: kamera lama [0.3,1.0,3.3]
      // terlalu dekat+gelap (sepeda siluet hitam, kepala Somad terpotong
      // di tepi atas). Mundur ke medium [0.35,1.6,5.2] — kepala Somad utuh,
      // segitiga rangka + kedua roda terbaca.
      cam: { pos: [0.35, 1.6, 5.2], target: [0.3, 0.9, 0.9], push: 0.05 },
      shots: [
        { pos: [0.35, 1.6, 5.2], target: [0.3, 0.9, 0.9], push: 0.05 },
        { pos: [0, 2.3, 8.8], target: [0, 1.5, -0.5], push: 0.05 },
        { pos: [2.6, 1.9, 4.4], target: [0.7, 1.45, -0.15], push: 0.06 },
      ],
    },
    {
      id: 2, name: "Budi pulang shift malam, mencuci 04.05", light: "subuh",
      chars: [{ key: "budi", x: -0.7, z: -0.15, expr: "calm", action: "siram" }],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 5.2], target: [-0.2, 1.2, 0.4], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.2], target: [-0.2, 1.2, 0.4], push: 0.08 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [-1.3,1.2,3.6] menembak
        // dari balik pagar — tiang pagar mendominasi, Budi+sepeda tak ada.
        // Baru: Budi mencuci sepeda + ember/kain lap dari depan-kiri.
        { pos: [-1.2, 1.8, 5.8], target: [-0.3, 1.0, 0.9], push: 0.05 },
        { pos: [1.3, 1.1, 2.9], target: [0.9, 0.55, 0.95], push: 0.05 },
      ],
    },
    {
      id: 3, name: "lutut kanan sakit, sulit jongkok", light: "subuh",
      chars: [{ key: "somad", x: 0, z: -0.15, expr: "sad", action: "leanIn" }],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.2, 8.4], target: [0, 1.4, 0], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 8.4], target: [0, 1.4, 0], push: 0.05 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [0.2,1.0,3.4] terlalu
        // rendah+dekat — kepala Somad keluar frame atas. Mundur+naik supaya
        // kepala Somad utuh, sepeda tetap subjek.
        { pos: [0.3, 1.5, 4.6], target: [0.3, 0.9, 0.6], push: 0.05 },
        { pos: [0, 1.85, 5.0], target: [0, 1.42, -0.15], push: 0.08 },
      ],
    },
    {
      id: 4, name: "Jangan repot-repot Nak + 15 tahun lalu", light: "subuh",
      chars: [{ key: "somad", x: 0, z: -0.15, expr: "smile", action: "point" }],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.85, 5.2], target: [0, 1.42, -0.15], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.2], target: [0, 1.42, -0.15], push: 0.08 },
        { pos: [0.3, 1.0, 3.3], target: [0.3, 0.55, 0.95], push: 0.05 },
        { pos: [0, 2.4, 8.6], target: [0, 1.5, -0.5], push: 0.05 },
      ],
    },
    {
      id: 5, name: "flashback: sepeda antar Budi kecil ke sekolah", light: "siang",
      chars: [
        { key: "somad", x: -0.7, z: -0.15, expr: "smile", action: "point" },
        { key: "anak", x: 0.7, z: 2.2, expr: "smile", action: "nod" },
      ],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.3, 8.8], target: [0, 1.5, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 2.3, 8.8], target: [0, 1.5, -0.5], push: 0.05 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [0,1.8,5.6] memotong
        // separuh wajah anak (topi merah) di tepi kanan. Wide on-axis dari
        // jauh: anak utuh, Somad di dekat jendela, sepeda utuh.
        { pos: [-0.2, 2.0, 7.6], target: [-0.2, 1.3, 0.3], push: 0.05 },
        { pos: [-2.4, 1.9, 4.6], target: [0, 1.4, 1.0], push: 0.05 },
      ],
    },
    {
      id: 6, name: "pagi ketahuan: Somad di balik jendela", light: "pagi",
      chars: [
        { key: "budi", x: 0.9, z: -0.15, expr: "shock", action: "leanIn" },
        { key: "somad", x: -0.7, z: 2.2, expr: "smile", action: "nod" },
      ],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [-2.6, 1.9, 1.0], target: [-1.4, 1.7, -3.2], push: 0.05 },
      shots: [
        { pos: [-2.6, 1.9, 1.0], target: [-1.4, 1.7, -3.2], push: 0.05 },
        { pos: [2.4, 1.8, 3.6], target: [0.9, 1.4, -0.15], push: 0.06 },
        { pos: [0, 1.9, 8.4], target: [0, 1.4, 1.0], push: 0.05 },
      ],
    },
    {
      id: 7, name: "teh hangat + sudah tahu sejak hari kesepuluh", light: "pagi",
      chars: [
        { key: "somad", x: -0.7, z: -0.15, expr: "smile", action: "point" },
        { key: "budi", x: 0.7, z: 2.2, expr: "smile", action: "nod" },
      ],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.9, 8.4], target: [0, 1.4, 1.0], push: 0.05 },
      shots: [
        { pos: [0, 1.9, 8.4], target: [0, 1.4, 1.0], push: 0.05 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [2.3,1.5,3.3] hanya
        // meja teh tanpa karakter. Baru: Somad + Budi + teras basah/jejak
        // air ("dari jejak air di teras") + sepeda, dari depan.
        { pos: [0.3, 1.9, 7.2], target: [-0.2, 1.1, 0.6], push: 0.05 },
        { pos: [0, 2.2, 4.6], target: [-0.3, 0.05, 1.9], push: 0.05 },
      ],
    },
    {
      id: 8, name: "sepeda menyimpan cerita lebih panjang", light: "pagi",
      chars: [
        { key: "somad", x: -0.7, z: -0.15, expr: "smile", action: "nod" },
        { key: "budi", x: 0.7, z: 2.2, expr: "calm", action: "point" },
      ],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.3, 8.8], target: [0, 1.5, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 2.3, 8.8], target: [0, 1.5, -0.5], push: 0.05 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [-1.6,1.0,2.6] identik
        // dengan adegan 9 + semak hijau di dalam rangka. Baru: wide tinggi
        // dari kiri — seluruh teras, papan nama, jendela, Somad+Budi+sepeda.
        { pos: [-1.5, 2.6, 7.5], target: [0.2, 1.0, 0.5], push: 0.05 },
        { pos: [2.2, 1.8, 4.6], target: [0.7, 1.4, 2.2], push: 0.05 },
      ],
    },
    {
      id: 9, name: "penutup: haruskah Pak Somad membalas?", light: "pagi",
      chars: [
        { key: "somad", x: -0.7, z: -0.15, expr: "smile", action: "wave" },
        { key: "budi", x: 0.7, z: 2.2, expr: "smile", action: "wave" },
      ],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.3, 8.8], target: [0, 1.5, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 2.3, 8.8], target: [0, 1.5, -0.5], push: 0.05 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [-1.6,1.0,2.6] identik
        // dengan adegan 8 + semak hijau di dalam rangka. Baru: medium depan
        // penutup — Somad + Budi melambai + sepeda (beda jelas dari adegan 8).
        { pos: [0.3, 1.7, 5.6], target: [0.3, 1.25, 1.6], push: 0.05 },
        { pos: [0, 1.9, 8.4], target: [0, 1.4, 1.0], push: 0.05 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENES.length * SCENE_FRAMES; // 2700 frames = 90 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
