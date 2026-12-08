// Dec01_2200 — Teras Pak Somad, Dimas (1 Des 2026, slot 22:00).
// REBUILD gaya 30 Nov dari video 28 Nov (sepeda/story.ts + captions.ts
// lama): struktur 9 beat-nya dipakai, diterjemahkan ke gaya RianShort —
// karakter berdiri di tanah, RianChar + kamera RianShort. Dunia dipakai
// ulang dari dec01_1900 (teras yang sama); yang berbeda hanya STORY +
// captions + VO ini. Karakter: somad (Pak Somad, outfit ELDER), dimas
// (anak kecil, outfit KID), warga (townsfolk). Prop misteri: sepeda
// ontel hijau tua — state "bersih" (mengkilap, tetesan air, teras basah)
// vs "berdebu" (kusam, debu cokelat) vs "rusak" (roda depan miring,
// rantai hilang, sadel miring — sepeda Dimas dulu).
// 9 adegan x 10 dtk (TOTAL 2700 frame = 90 dtk).
// ANTI-TEMBUS: dua karakter berdampingan SELALU pola depan (z=2.2) vs
// belakang (z=-0.15) dengan dx=1.4 — jarak 3D kepala ~2,73 (>= 1,40).
// Karakter berdiri di tanah (y=0); tidak ada jam dinding.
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
export type PropState = "bersih" | "berdebu" | "rusak";
export type LightKind = "subuh" | "fajar" | "pagi" | "siang" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // somad | dimas | warga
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
  title: "Kenapa Sepeda Pak Somad Selalu Bersih Setiap Pagi, Padahal Ia Tidak Pernah Mencucinya? #viral",
  voFile: "vo-dec01-2200.mp3",
  scenes: [
    {
      id: 1, name: "sepeda bersih mengkilap di pagi hari", light: "pagi",
      chars: [{ key: "somad", x: 0, z: -0.15, expr: "suspicious", action: "leanIn" }],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      // Adegan 1 shot 1 DIPERBAIKI 1 Des 2026: kamera lama [0.3,1.0,3.3]
      // memotong kepala Somad di tepi atas. Mundur ke medium [0.3,1.6,5.2]
      // — kepala Somad utuh, sepeda terbaca.
      cam: { pos: [0.3, 1.6, 5.2], target: [0.3, 0.9, 0.9], push: 0.05 },
      shots: [
        { pos: [0.3, 1.6, 5.2], target: [0.3, 0.9, 0.9], push: 0.05 },
        { pos: [0, 2.3, 8.8], target: [0, 1.5, -0.5], push: 0.05 },
        { pos: [0, 1.85, 5.2], target: [0, 1.42, -0.15], push: 0.08 },
      ],
    },
    {
      id: 2, name: "warga heran, sepeda lain berdebu", light: "pagi",
      chars: [
        { key: "somad", x: -0.7, z: -0.15, expr: "suspicious", action: "armsCrossed" },
        { key: "warga", x: 0.7, z: 2.2, expr: "suspicious", action: "point" },
      ],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.9, 8.4], target: [0, 1.4, 1.0], push: 0.05 },
      shots: [
        { pos: [0, 1.9, 8.4], target: [0, 1.4, 1.0], push: 0.05 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [-2.7,1.1,4.6] menembak
        // dari balik pagar — tiang pagar mendominasi, sepeda kedua setengah
        // tersembunyi + blob hijau. Baru: Somad + warga + sepeda + teras
        // dari depan, pagar tidak menghalangi.
        { pos: [0.1, 1.9, 7.0], target: [-0.1, 1.15, 1.0], push: 0.05 },
        { pos: [-1.6, 1.0, 2.6], target: [0.3, 0.55, 0.95], push: 0.05 },
      ],
    },
    {
      id: 3, name: "Pak Somad berjaga sampai subuh", light: "malam",
      chars: [{ key: "somad", x: 1.2, z: -0.15, expr: "worried", action: "lookClock" }],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [1.2, 1.8, 4.8], target: [1.2, 1.4, -0.15], push: 0.06 },
      shots: [
        { pos: [1.2, 1.8, 4.8], target: [1.2, 1.4, -0.15], push: 0.06 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [-1.3,1.2,3.6] hanya
        // pagar gelap — ember+kain lap hampir tak terlihat. Baru: close-up
        // ember + kain lap dari DALAM pagar (kamera z=2.6, pagar di belakang
        // kamera), kain kotak-kotak + ember biru terbaca.
        // ember pindah ke (-1.05, 1.35) — retarget close-up mengikuti ember.
        { pos: [-1.05, 1.1, 2.6], target: [-1.05, 0.2, 1.35], push: 0.05 },
        { pos: [0, 2.2, 8.6], target: [0, 1.5, -0.5], push: 0.05 },
      ],
    },
    {
      id: 4, name: "warga berbisik, tangan tak terlihat", light: "subuh",
      chars: [
        { key: "somad", x: -0.7, z: -0.15, expr: "worried", action: "leanIn" },
        { key: "warga", x: 0.7, z: 2.2, expr: "suspicious", action: "leanIn" },
        // Dimas DITAMBAH 1 Des 2026: narasi ~36,7 dtk menyebut "Anak" yang
        // mengintip/mengawasi — sebelumnya adegan ini tanpa Dimas. Posisi
        // (-1.8, 2.2) mengintip dari balik pagar kiri; jarak kepala ke
        // somad 2,59 / ke warga 2,50 (aman, >= 1,40).
        { key: "dimas", x: -1.8, z: 2.2, expr: "worried", action: "leanIn" },
      ],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.9, 8.4], target: [0, 1.4, 1.0], push: 0.05 },
      shots: [
        { pos: [0, 1.9, 8.4], target: [0, 1.4, 1.0], push: 0.05 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [-1.6,1.0,2.6] hanya
        // sepeda + blob hijau, tanpa Dimas. Baru: wide dari kiri-jauh —
        // Dimas mengintip (kiri) + Somad + warga + sepeda.
        // shot 2 DIPERBAIKI 1 Des 2026 (iterasi 2): kamera mundur z 8.0->9.2
        // — di z=8.0 wajah Dimas terpotong setengah di tepi kiri; kini
        // Dimas + warga + Somad + sepeda utuh dalam satu frame.
        { pos: [-1.8, 2.0, 9.2], target: [-0.3, 1.1, 0.8], push: 0.05 },
        { pos: [2.2, 1.8, 4.6], target: [0.7, 1.4, 2.2], push: 0.05 },
      ],
    },
    {
      id: 5, name: "Dimas mengintip di balik pagar", light: "subuh",
      // Dimas DIPINDAH 1 Des 2026 dari (-1.8, 2.2) ke (-0.5, 2.4): di posisi
      // lama ia di luar frame / menabrak tiang pagar dari kamera depan;
      // di gerbang (celah pagar x -0.9..0.9) ia mengintip + terlihat utuh.
      chars: [{ key: "dimas", x: -0.5, z: 2.4, expr: "worried", action: "leanIn" }],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [-0.5, 1.9, 6.8], target: [-1.5, 1.2, 2.3], push: 0.05 },
      shots: [
        { pos: [-0.5, 1.9, 6.8], target: [-1.5, 1.2, 2.3], push: 0.05 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [0.3,1.0,3.3] close-up
        // sepeda SANGAT GELAP tanpa karakter. Baru: Dimas (subjek, di
        // gerbang) + sepeda + ember di belakangnya, lewat celah pagar.
        { pos: [-0.5, 1.6, 5.2], target: [-0.5, 1.2, 2.4], push: 0.05 },
        { pos: [-1.8, 1.7, 4.8], target: [-1.8, 1.25, 2.2], push: 0.05 },
      ],
    },
    {
      id: 6, name: "anak kecil mencuci sepeda", light: "fajar",
      chars: [{ key: "dimas", x: -0.7, z: -0.15, expr: "smile", action: "siram" }],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 5.2], target: [-0.2, 1.2, 0.4], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.2], target: [-0.2, 1.2, 0.4], push: 0.08 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [-1.3,1.2,3.6] hanya
        // pagar + ember, tanpa Dimas/sepeda. Baru: Dimas mencuci sepeda +
        // ember/kain lap dari depan-kiri (sama pola dengan 1900 adegan 2).
        { pos: [-1.2, 1.8, 5.8], target: [-0.3, 1.0, 0.9], push: 0.05 },
        { pos: [0.3, 1.0, 3.3], target: [0.3, 0.55, 0.95], push: 0.05 },
      ],
    },
    {
      id: 7, name: "kilas balik: Somad memperbaiki sepeda rusak", light: "siang",
      chars: [
        { key: "somad", x: -0.7, z: -0.15, expr: "smile", action: "point" },
        { key: "dimas", x: 0.7, z: 2.2, expr: "sad", action: "leanIn" },
      ],
      prop: "sepeda", propState: "rusak", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.3, 8.8], target: [0, 1.5, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 2.3, 8.8], target: [0, 1.5, -0.5], push: 0.05 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [-1.6,1.0,2.6] hanya
        // sepeda rusak + blob hijau + debu melayang, tanpa karakter. Baru:
        // wide depan — Somad menangkap Dimas + sepeda rusak (debu kini
        // menempel di rangka). Gumpalan cokelat = debu state "rusak".
        { pos: [0, 2.0, 7.6], target: [0, 1.2, 0.6], push: 0.05 },
        { pos: [-2.6, 1.9, 4.4], target: [-0.7, 1.45, -0.15], push: 0.06 },
      ],
    },
    {
      id: 8, name: "Somad mengajari anak memperbaiki sepeda", light: "pagi",
      chars: [
        { key: "somad", x: -0.7, z: -0.15, expr: "smile", action: "point" },
        { key: "dimas", x: 0.7, z: 2.2, expr: "smile", action: "nod" },
      ],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.9, 8.4], target: [0, 1.4, 1.0], push: 0.05 },
      shots: [
        { pos: [0, 1.9, 8.4], target: [0, 1.4, 1.0], push: 0.05 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [-1.6,1.1,2.9] 0,5 m
        // dari tiang gerbang (-1.2, 2.8) — tiang krem raksasa menutupi
        // foreground + tubuh Somad terpotong. Baru: wide depan — Somad +
        // Dimas + sepeda, jauh dari pagar.
        { pos: [0, 1.9, 6.8], target: [0, 1.2, 1.0], push: 0.05 },
        { pos: [2.2, 1.8, 4.6], target: [0.7, 1.4, 2.2], push: 0.05 },
      ],
    },
    {
      id: 9, name: "montir kecil kampung", light: "pagi",
      chars: [
        { key: "somad", x: -0.7, z: -0.15, expr: "smile", action: "nod" },
        { key: "dimas", x: 0.7, z: 2.2, expr: "smile", action: "wave" },
      ],
      prop: "sepeda", propState: "bersih", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.3, 8.8], target: [0, 1.5, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 2.3, 8.8], target: [0, 1.5, -0.5], push: 0.05 },
        // shot 2 DIPERBAIKI 1 Des 2026: kamera lama [-1.6,1.0,2.6] hanya
        // sepeda + blob hijau, identik dengan adegan 8. Baru: medium depan
        // penutup — Somad + Dimas melambai + sepeda (beda jelas dari adegan 8).
        { pos: [0.35, 1.7, 5.6], target: [0.35, 1.25, 1.6], push: 0.05 },
        { pos: [2.2, 1.8, 4.6], target: [0.7, 1.35, 2.2], push: 0.05 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENES.length * SCENE_FRAMES; // 2700 frames = 90 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
