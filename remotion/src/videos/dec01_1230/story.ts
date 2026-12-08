// Dec01_1230 — Kenapa Gelas Bu Tini Selalu Berembun Setiap Pagi, Padahal Tidak
// Ada Esnya? slot 12:30 Senin 1 Des 2026. REBUILD gaya 30 Nov dari video 29 Nov
// (butini0700): struktur beat 10 adegan dipakai, diterjemahkan ke gaya RianShort
// — karakter berdiri di tanah (y=0, tanpa lift counter), RianChar + kamera
// RianShort, dunia DAPUR (bukan warung): meja dapur menggantikan counter,
// gentong air dingin, rak hangat, jam dinding 06:30. VO 0-93,94 dtk (220 kata).
// Dunia: dapur rumah Bu Tini (sama dengan dec01_1600). Karakter: Bu Tini
// (daster oranye hangat + kerudung), Fajar (pegawai muda, kaos putih),
// Bu Wati + Bu Sari (pembeli). Prop: gelas kaca — "berembun" vs "bening".
// ANTI-TEMBUS: dua karakter berdampingan SELALU pola depan (z=2.2) vs
// belakang (z=-0.15) dengan dx=1.4 — jarak 3D kepala ~2,73 (>= 1,40).
// Adegan 6 (tiga karakter): tini belakang-tengah, wati depan-kiri,
// sari depan-kanan — semua pasangan >= 2,73.
// Kamera: tiap adegan membawa `shots` (shots[0] = cam) — planShots memilih
// reframe aman di 55% adegan, jadi framing/angle berubah di tiap beat.
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export type PropKind = "gelas";
export type PropState = "berembun" | "bening";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // tini | fajar | wati | sari
  x: number;
  y?: number; // lift (tidak dipakai di dapur — karakter berdiri di tanah)
  z?: number; // default -0.15 (belakang); 2.2 = depan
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
  digitalTime?: string | null; // tidak dipakai di dunia dapur
  clockTime?: string | null; // jam dinding analog 06.30 (adegan pagi)
  hand?: "in" | "take" | null; // tidak dipakai di dunia dapur
  handX?: number;
  handShot?: number;
  filled?: boolean; // gelas diisi air — tidak dipakai di video ini (gelas kosong)
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Gelas Bu Tini Selalu Berembun Setiap Pagi, Padahal Tidak Ada Esnya? #viral",
  voFile: "vo-dec01-1230.mp3",
  scenes: [
    {
      id: 1, name: "hook: gelas kaca kosong selalu berembun", light: "pagi", chars: [],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
      shots: [
        { pos: [0.3, 1.6, 3.4], target: [0.3, 1.2, 0.95], push: 0.06 },
        { pos: [0.15, 1.7, 3.45], target: [0.28, 1.22, 0.95], push: 0.04 },
        { pos: [0.3, 1.25, 3.8], target: [0.3, 1.35, 0.95], push: 0.05 },
      ],
    },
    {
      id: 2, name: "jam 06.30: Bu Tini letakkan gelas, semalaman di gentong", light: "pagi",
      chars: [{ key: "tini", x: -0.1, expr: "smile", action: "lookClock" }],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.85, 5.5], target: [-0.1, 1.42, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [-0.1, 1.42, 0], push: 0.08 },
        { pos: [1.6, 2.5, 0.6], target: [2.2, 2.55, -2.55], push: 0.05 },
        { pos: [-1.3, 1.5, 2.6], target: [-1.3, 0.6, 0.2], push: 0.05 },
      ],
    },
    {
      id: 3, name: "Fajar curiga: es batu disembunyikan", light: "pagi",
      chars: [{ key: "fajar", x: 0, expr: "suspicious", action: "armsCrossed" }],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
        { pos: [0, 1.65, 3.9], target: [0, 1.35, 0.2], push: 0.05 },
        { pos: [-1.6, 1.85, 4.6], target: [0, 1.42, 0], push: 0.06 },
      ],
    },
    {
      id: 4, name: "malam: Fajar cuci gelas, simpan di rak hangat", light: "malam",
      chars: [{ key: "fajar", x: -1.9, z: 0.9, expr: "calm", action: "celup" }],
      prop: "gelas", propState: "bening", digitalTime: null, clockTime: null,
      cam: { pos: [-0.6, 1.8, 4.6], target: [-1.9, 1.2, 0.2], push: 0.06 },
      shots: [
        { pos: [-0.6, 1.8, 4.6], target: [-1.9, 1.2, 0.2], push: 0.06 },
        { pos: [1.9, 1.6, 2.4], target: [2.7, 1.5, 0.4], push: 0.05 },
        { pos: [-1.2, 1.6, 2.9], target: [-2.2, 1.0, 0.9], push: 0.05 },
      ],
    },
    {
      id: 5, name: "pagi: gelas bening kering, pembeli kecewa", light: "pagi",
      chars: [
        { key: "wati", x: -0.7, z: -0.15, expr: "worried", action: "leanIn" },
        { key: "sari", x: 0.7, z: 2.2, expr: "calm", action: "nod" },
      ],
      prop: "gelas", propState: "bening", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
        { pos: [0, 1.9, 6.4], target: [0, 1.4, 1.0], push: 0.05 },
        { pos: [-0.7, 1.7, 4.6], target: [-0.7, 1.4, -0.15], push: 0.05 },
      ],
    },
    {
      id: 6, name: "Bu Wati dan Bu Sari bertanya, Bu Tini tersenyum", light: "pagi",
      chars: [
        { key: "tini", x: -0.7, z: -0.15, expr: "smile", action: "nod" },
        { key: "wati", x: -2.1, z: 2.2, expr: "worried", action: "leanIn" },
        { key: "sari", x: 0.7, z: 2.2, expr: "calm", action: "nod" },
      ],
      prop: "gelas", propState: "bening", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.9, 8.6], target: [-0.7, 1.35, 1.0], push: 0.05 },
      shots: [
        { pos: [0, 1.9, 8.6], target: [-0.7, 1.35, 1.0], push: 0.05 },
        { pos: [-0.7, 1.8, 6.2], target: [-0.7, 1.4, 2.2], push: 0.05 },
        { pos: [-0.7, 1.8, 4.4], target: [-0.7, 1.42, -0.15], push: 0.05 },
      ],
    },
    {
      id: 7, name: "twist: gelas dingin + udara lembap jadi embun", light: "pagi",
      chars: [
        { key: "tini", x: -0.7, z: -0.15, expr: "smile", action: "point" },
        { key: "fajar", x: 0.7, z: 2.2, expr: "smile", action: "nod" },
      ],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
        // FIX 28 Nov (cacat f2000): dulu menarget gentong (-1.3,0.6,0.2) — gentong
        // memenuhi frame, wajah Tini terpotong. Kini medium Fajar (0.7,2.2) +
        // gelas berembun di meja (0.3,1.07,0.95); Tini sepenuhnya di luar frame
        // kiri (kepala NDC x -1.50). noPush: push-in akan mendorong kepala
        // Fajar ke tepi / Tini kembali masuk frame.
        { pos: [-0.7, 1.8, 5.2], target: [0.75, 1.2, 1.5], push: 0.05, noPush: true },
        { pos: [-1.7, 1.9, 4.6], target: [-0.7, 1.45, -0.15], push: 0.06 },
      ],
    },
    {
      id: 8, name: "Fajar merendam gelas di gentong setiap malam", light: "pagi",
      chars: [{ key: "fajar", x: -0.9, z: 0.3, expr: "smile", action: "celup" }],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "06:30",
      cam: { pos: [-0.5, 1.8, 5.0], target: [-1.0, 1.2, 0.25], push: 0.06 },
      shots: [
        { pos: [-0.5, 1.8, 5.0], target: [-1.0, 1.2, 0.25], push: 0.06 },
        // FIX 28 Nov (cacat f2300): dulu close-up gentong (-1.2,0.7,0.2) — gelas
        // berembun (objek kunci beat) tidak terlihat. Kini medium Fajar
        // (-0.9,0.3) + gelas berembun di meja (0.3,1.07,0.95); gentong tetap
        // tampak sebagian di tepi kiri. noPush: push-in akan mendorong piring
        // gelas keluar tepi kanan.
        { pos: [0.1, 1.75, 4.8], target: [-0.3, 1.2, 0.6], push: 0.05, noPush: true },
        { pos: [0.3, 1.5, 3.0], target: [0.3, 1.05, 0.95], push: 0.06 },
      ],
    },
    {
      id: 9, name: "pagi berikutnya: gelas berembun lagi, Fajar bangga", light: "pagi",
      chars: [
        { key: "tini", x: -0.7, z: -0.15, expr: "smile", action: "nod" },
        { key: "fajar", x: 0.7, z: 2.2, expr: "smile", action: "leanIn" },
      ],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
        { pos: [0, 1.9, 6.4], target: [0, 1.4, 1.0], push: 0.05 },
        { pos: [0.7, 1.7, 4.6], target: [0.7, 1.4, 2.2], push: 0.05 },
      ],
    },
    {
      id: 10, name: "dapur kembali biasa, gelas berembun menyambut pagi", light: "pagi",
      chars: [
        { key: "tini", x: -0.7, z: -0.15, expr: "smile", action: "wave" },
        { key: "fajar", x: 0.7, z: 2.2, expr: "smile", action: "nod" },
      ],
      prop: "gelas", propState: "berembun", digitalTime: null, clockTime: "06:30",
      cam: { pos: [0, 2.3, 8.2], target: [0, 1.5, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 2.3, 8.2], target: [0, 1.5, -0.5], push: 0.05 },
        { pos: [0, 1.9, 6.4], target: [0, 1.4, 1.0], push: 0.05 },
        { pos: [-1.8, 1.9, 5.0], target: [0, 1.4, 1.0], push: 0.05 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENES.length * SCENE_FRAMES; // 3000 frames = 100 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
