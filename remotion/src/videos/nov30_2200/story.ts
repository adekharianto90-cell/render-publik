// Nov30_2200 — Bambu Pak Darno (pati rendah saat purnama), slot 22:00 Senin 30 Nov 2026.
// Varian BuTiniShort: dunia three.js kebun bambu (butini.ts) + komposisi
// (Nov30_2200.tsx) disalin dari folder butini0700/; yang berbeda hanya
// STORY + captions + VO ini. Dunia: kebun bambu malam hari di bawah bulan
// purnama, papan nama "KEBUN BAMBU PAK DARNO", prop bambu (utuh vs
// berlubang dimakan bubuk). Karakter: darno (kind slamet + ikat kepala)
// & joko (kind fajar). SEMUA adegan light "malam" (cahaya bulan).
// 7 beat naskah dipecah jadi 10 adegan x 10 dtk (TOTAL 3000 frame = 100 dtk).
// ANTI-TEMBUS: pasangan karakter selalu beda kedalaman — darno di belakang
// (z=-0.15) vs joko di depan (z=2.2), dx=1.4 -> jarak kepala 3D ~2.73.
// Kamera: tiap adegan membawa `shots` (shots[0] = cam) — butini.ts memotong
// keras antar shot di tiap jeda VO, jadi framing/angle berubah di tiap beat.
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export type PropKind = "bambu";
export type PropState = "utuh" | "berlubang";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // darno | joko
  x: number;
  y?: number; // lift (tidak dipakai di kebun — karakter berdiri di tanah)
  z?: number; // default -0.15 (belakang); 2.2 = depan
  ry?: number;
  expr?: Expr;
  action?: string; // idle | point | nod | shakeHead | armsCrossed | lookClock | wave | leanIn | tebang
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
  clockTime?: string | null; // tidak dipakai di dunia kebun (tanpa jam dinding)
  hand?: "in" | "take" | null; // tidak dipakai di dunia kebun
  handX?: number;
  handShot?: number;
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Penebang Bambu Ini Hanya Menebang Saat Bulan Purnama, Padahal Siang Lebih Terang? #viral",
  voFile: "vo-nov30-2200.mp3",
  scenes: [
    {
      id: 1, name: "bulan purnama di atas kebun bambu", light: "malam", chars: [],
      prop: "bambu", propState: "utuh", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.4, 8.5], target: [0, 1.8, -1], push: 0.05 },
      shots: [
        { pos: [0, 2.4, 8.5], target: [0, 1.8, -1], push: 0.05 },
        // Shot bulan 28 Nov 2026 (revisi): kamera mundur z 5,5 -> 10,0
        // dan target digeser ke (0, 3,2, -4) — dari posisi lama, papan
        // "KEBUN BAMBU PAK DARNO" (3,8 m) terpotong kanan di f200 karena
        // bulan (kiri-atas) dan tepi kanan papan terpaut 20 deg, melebihi
        // setengah FOV horizontal. Dari z=10, bulan + seluruh papan muat
        // (sudut ~9 deg dari sumbu pandang, push-in pun tetap < 13,4 deg).
        { pos: [0, 2.2, 10.0], target: [0, 3.2, -4], push: 0.04 },
        { pos: [-1.5, 1.2, 6.0], target: [0, 2.0, -2], push: 0.05 },
      ],
    },
    {
      id: 2, name: "Darno menebang di tengah malam", light: "malam",
      // Darno di x=-0,6 (dulu 0,3): dulu tepat di belakang bambu prop
      // (0,3, 0,95) dari kamera — bambu menutupi wajahnya (f500: hanya
      // puncak kepala + lengan terlihat). Kini di samping kiri bambu,
      // wajah + ayunan tebang terbaca.
      chars: [{ key: "darno", x: -0.6, expr: "calm", action: "tebang" }],
      prop: "bambu", propState: "utuh", digitalTime: null, clockTime: null,
      // Wide adegan 2: kamera mundur z 5,2 -> 6,5 (28 Nov 2026) — papan
      // "KEBUN BAMBU PAK DARNO" 3,8 m butuh visible width ~4,0 m; dari
      // z=5,2 hanya ~3,5 m sehingga papan terpotong kiri di f350.
      // Dari z=6,5 papan muat utuh; Darno + bambu tetap terbaca jelas.
      cam: { pos: [0, 1.8, 6.5], target: [0.3, 1.35, 0.3], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 6.5], target: [0.3, 1.35, 0.3], push: 0.08 },
        // shots[1] 28 Nov 2026 (revisi): medium tebang (bukan close-up
        // pangkal bambu) — kamera (0,9, 1,3, 4,2) -> (0, 1,0, 0,95):
        // Darno (x=-0,6) + bambu (0,3, 0,95) SAMA-SAMA dalam frame, wajah
        // Darno terbaca. Versi lama (0,3, 1,1, 3,4) -> (0,3, 0,75, 0,95)
        // terlalu dekat/sempit: Darno di x=-0,6 terpotong tepi kiri frame
        // (f500: hanya separuh wajah terlihat).
        { pos: [0.9, 1.3, 4.2], target: [0, 1.0, 0.95], push: 0.05 },
        { pos: [2.2, 1.7, 4.6], target: [0.3, 1.3, 0.3], push: 0.06 },
      ],
    },
    {
      id: 3, name: "bambu harus ditebang saat tidur", light: "malam",
      chars: [{ key: "darno", x: 0, expr: "calm", action: "point" }],
      prop: "bambu", propState: "utuh", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 6.5], target: [0, 1.4, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 6.5], target: [0, 1.4, 0], push: 0.08 },
        { pos: [0.2, 1.65, 4.0], target: [0, 1.35, 0.1], push: 0.05 },
        { pos: [-1.8, 1.9, 4.8], target: [0, 1.42, 0], push: 0.06 },
      ],
    },
    {
      id: 4, name: "Joko menebang siang, lebih cepat", light: "malam",
      chars: [{ key: "joko", x: 0, expr: "smile", action: "tebang" }],
      prop: "bambu", propState: "utuh", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 6.5], target: [0, 1.4, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 6.5], target: [0, 1.4, 0], push: 0.08 },
        // shots[1] 28 Nov 2026 (revisi): medium Joko + bambu (bukan close-up
        // pangkal bambu). Versi lama (0,3, 1,1, 3,4) -> (0,3, 0,75, 0,95)
        // menempatkan batang bambu (0,3, 0,95) tepat di depan Joko
        // (x=0, z=0) — f1100: batang menutupi separuh kanan wajah Joko.
        // Medium (0,2, 1,65, 4,0) -> (0, 1,35, 0,1) sudah terbukti di
        // adegan 3 (f800): karakter di x=0 terbaca utuh, bambu di samping.
        { pos: [0.2, 1.65, 4.0], target: [0, 1.35, 0.1], push: 0.05 },
        { pos: [-1.6, 1.3, 4.8], target: [0, 1.45, 0], push: 0.06 },
      ],
    },
    {
      id: 5, name: "sebulan kemudian, bambu Joko berlubang", light: "malam",
      chars: [{ key: "joko", x: 0, z: 2.2, expr: "worried", action: "shakeHead" }],
      prop: "bambu", propState: "berlubang", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 6.5], target: [0, 1.3, 1.6], push: 0.06 },
      shots: [
        { pos: [0, 1.8, 6.5], target: [0, 1.3, 1.6], push: 0.06 },
        { pos: [2.2, 1.3, 3.2], target: [0.3, 0.8, 0.95], push: 0.05 },
        { pos: [-2.0, 1.7, 5.0], target: [0, 1.3, 1.2], push: 0.06 },
      ],
    },
    {
      id: 6, name: "bambu Darno tetap keras utuh", light: "malam",
      chars: [
        { key: "darno", x: -0.7, expr: "smile", action: "nod" },
        { key: "joko", x: 0.7, z: 2.2, expr: "calm", action: "leanIn" },
      ],
      prop: "bambu", propState: "utuh", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.35, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.35, 1], push: 0.05 },
        { pos: [0.3, 1.35, 5.0], target: [0.3, 0.8, 0.95], push: 0.05 },
        { pos: [-1.8, 1.9, 5.2], target: [0, 1.4, 1.0], push: 0.06 },
      ],
    },
    {
      id: 7, name: "pati rendah saat purnama", light: "malam",
      chars: [
        { key: "darno", x: -0.7, expr: "calm", action: "point" },
        { key: "joko", x: 0.7, z: 2.2, expr: "calm", action: "nod" },
      ],
      prop: "bambu", propState: "utuh", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.35, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.35, 1], push: 0.05 },
        { pos: [-1.5, 1.7, 4.6], target: [-0.7, 1.4, -0.15], push: 0.05 },
        { pos: [0.3, 1.35, 5.0], target: [0.3, 0.8, 0.95], push: 0.05 },
      ],
    },
    {
      id: 8, name: "siang penuh pati, bubuk berpesta", light: "malam",
      chars: [
        { key: "darno", x: -0.7, expr: "calm", action: "leanIn" },
        { key: "joko", x: 0.7, z: 2.2, expr: "worried", action: "shakeHead" },
      ],
      prop: "bambu", propState: "berlubang", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.35, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.35, 1], push: 0.05 },
        { pos: [0.3, 1.35, 5.0], target: [0.3, 0.8, 0.95], push: 0.05 },
        { pos: [1.9, 1.7, 4.8], target: [0, 1.4, 1.0], push: 0.06 },
      ],
    },
    {
      id: 9, name: "Darno menunggu purnama, kejar awet", light: "malam",
      chars: [{ key: "darno", x: 0, expr: "smile", action: "nod" }],
      prop: "bambu", propState: "utuh", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 6.5], target: [0, 1.4, 0], push: 0.08 },
      // shots[1] lama (close-up bulan [0,8, 2,2, 5,5] -> bulan) DIHAPUS
      // 28 Nov 2026: target bulan di langit membuat Darno (di tanah)
      // terpotong di tepi bawah frame, hanya puncak kepala terlihat
      // (f2600). Adegan ini tentang Darno menunggu — medium Darno yang
      // dipakai; bulan sudah tampil di adegan 1, 2, dan 10.
      shots: [
        { pos: [0, 1.8, 6.5], target: [0, 1.4, 0], push: 0.08 },
        { pos: [1.7, 1.9, 4.8], target: [0, 1.42, 0], push: 0.06 },
      ],
    },
    {
      id: 10, name: "Joko menebang pertama di bawah bulan", light: "malam",
      chars: [
        { key: "darno", x: -0.7, expr: "smile", action: "nod" },
        { key: "joko", x: 0.7, z: 2.2, expr: "smile", action: "tebang" },
      ],
      prop: "bambu", propState: "utuh", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.2, 8.4], target: [0, 1.5, 0.5], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 8.4], target: [0, 1.5, 0.5], push: 0.05 },
        { pos: [0, 1.8, 8.4], target: [0.3, 1.35, 1], push: 0.05 },
        { pos: [0.8, 2.2, 5.5], target: [-2.4, 4.6, -7], push: 0.04 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENES.length * SCENE_FRAMES; // 3000 frames = 100 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
