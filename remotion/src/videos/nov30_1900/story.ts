// Nov30_1900 — Kentongan Pak Slamet (sandi kentongan), slot 19:00 Sabtu 30 Nov 2026.
// Varian BuTiniShort: dunia three.js gardu ronda (butini.ts) + komposisi (Nov30_1900.tsx)
// disalin dari folder butini0700/; yang berbeda hanya STORY + captions + VO ini.
// 7 beat naskah dipecah jadi 9 adegan x 10 dtk (TOTAL 2700 frame = 90 dtk).
// VO: vo_1900_builtin.mp3, 87,62 dtk, span kata 0–87,3 dtk (ekor sunyi ~2,7 dtk).
// KODE KENTONGAN (BENAR, tradisional Jawa — ikuti naskah): 1=kematian, 2=maling,
// 3=kebakaran, 4=banjir, 5=hewan hilang, dara muluk=aman. Papan sandi di gardu
// memakai kode benar ini. JANGAN pakai daftar salah di analisis-konon-katanya.md 6.4.
// Jam dinding: 21:00 di adegan rutin, 02:00 di adegan kebakaran (scene 7).
// Prop: kentongan (diam = tenang, pukul = bergoyang + pemukul mengayun).
// Api kecil di ujung kampung hanya muncul di scene 7 (butini.ts: fire.visible = id 7).
// Kamera: tiap adegan membawa `shots` (shots[0] = cam) — butini.ts memotong
// keras antar shot di tiap jeda VO, jadi framing/angle berubah di tiap beat.
// ANTI-TEMBUS: pasangan karakter selalu satu di depan (z=2.2) dan satu di
// belakang (z=-0.15), atau satu karakter saja; jarak 3D kepala >= 1,40.
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export type PropKind = "kentongan";
export type PropState = "diam" | "pukul";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // slamet | agus | kromo
  x: number;
  y?: number;
  z?: number; // default -0.15 (inside the gardu); 2.2 = in front of the gardu
  ry?: number;
  expr?: Expr;
  action?: string; // idle | point | nod | shakeHead | armsCrossed | lookClock | wave | leanIn | pukul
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
  clockTime?: string | null; // analog wall clock (21:00 routine, 02:00 fire night)
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Penjaga Ronda Selalu Memukul Kentongan Tiga Kali, Padahal Tidak Ada Kebakaran? #viral",
  voFile: "vo-nov30-1900.mp3",
  scenes: [
    {
      id: 1, name: "hook: kentongan dipukul tiga kali", light: "malam",
      chars: [{ key: "slamet", x: -0.35, z: -0.5, expr: "calm", action: "pukul" }],
      prop: "kentongan", propState: "pukul", digitalTime: null, clockTime: "21:00",
      cam: { pos: [0.35, 1.9, 2.6], target: [0.35, 1.6, -0.5], push: 0.06 },
      shots: [
        { pos: [0.35, 1.9, 2.6], target: [0.35, 1.6, -0.5], push: 0.06 },
        { pos: [0, 1.8, 5.2], target: [-0.1, 1.4, -0.2], push: 0.06 },
        { pos: [-1.6, 1.3, 4.6], target: [0.35, 1.6, -0.5], push: 0.05 },
      ],
    },
    {
      id: 2, name: "gardu tenang, Slamet lihat jam 21:00", light: "malam",
      chars: [{ key: "slamet", x: 0, expr: "calm", action: "lookClock" }],
      prop: "kentongan", propState: "diam", digitalTime: null, clockTime: "21:00",
      cam: { pos: [0, 2.2, 8.0], target: [0, 1.6, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 8.0], target: [0, 1.6, -0.5], push: 0.05 },
        { pos: [1.8, 2.9, 0.6], target: [1.8, 2.9, -2.55], push: 0.04 },
        { pos: [0, 1.8, 5.0], target: [0, 1.4, -0.15], push: 0.06 },
      ],
    },
    {
      id: 3, name: "Agus peragu, Slamet diam", light: "malam",
      // Kromo ADA di adegan ini (28 Nov 2026): VO menyebut "Mbah Kromo"
      // pertama kali di detik 27,76 — saat adegan 3 masih berjalan — jadi
      // ia harus sudah terlihat di visual, bukan baru muncul di adegan 4.
      // Ia berdiri di kiri (x=-1,4, di dalam gardu, tiang di x=-2,4),
      // mendengarkan; jarak kepala ke Agus 2,45 dan ke Slamet 2,10.
      chars: [
        { key: "kromo", x: -1.4, z: -0.15, expr: "calm", action: "nod" },
        { key: "agus", x: -0.7, z: 2.2, ry: 0.3, expr: "suspicious", action: "shakeHead" },
        { key: "slamet", x: 0.7, z: -0.15, expr: "calm", action: "nod" },
      ],
      prop: "kentongan", propState: "diam", digitalTime: null, clockTime: "21:00",
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
        { pos: [-0.7, 1.7, 4.6], target: [-0.7, 1.4, 2.2], push: 0.05 },
        { pos: [2.2, 1.9, 4.8], target: [0, 1.4, 0.5], push: 0.06 },
      ],
    },
    {
      id: 4, name: "Mbah Kromo menyanyikan lagu lama", light: "malam",
      chars: [
        { key: "kromo", x: -0.7, z: -0.15, expr: "smile", action: "point" },
        { key: "agus", x: 0.7, z: 2.2, expr: "calm", action: "leanIn" },
      ],
      prop: "kentongan", propState: "diam", digitalTime: null, clockTime: "21:00",
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.4, 0.5], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.4, 0.5], push: 0.05 },
        { pos: [-0.7, 1.65, 3.9], target: [-0.7, 1.4, -0.15], push: 0.05 },
        { pos: [0, 2, 8.4], target: [0, 1.4, 0.5], push: 0.05 },
      ],
    },
    {
      id: 5, name: "daftar sandi kentongan", light: "malam",
      chars: [
        { key: "kromo", x: -0.7, z: -0.15, expr: "smile", action: "point" },
        { key: "agus", x: 0.7, z: 2.2, expr: "calm", action: "nod" },
      ],
      prop: "kentongan", propState: "diam", digitalTime: null, clockTime: "21:00",
      // Close-up papan sandi — papan dipindah ke (-1,15, 2,55) 28 Nov 2026
      // (dulu -1,45, 2,15): tepi bawah papan kini 1,80, di atas kepala
      // karakter (puncak ~1,68), jadi baris "5 = HEWAN HILANG" dan
      // "DARA MULUK = AMAN" tidak pernah tertutup kepala lagi.
      // Kamera 28 Nov 2026 (revisi): (-1,15, 2,55, 1,6) — DI DALAM gardu,
      // melewati papan tanda "GARDU RONDA" (z=0,55) yang dari z=3,2
      // memenuhi separuh atas frame dan menutupi papan (f1300). Jarak
      // 4,15 m + pull-back 12% = 4,65 m: papan 2,0 m mengisi 90% lebar.
      // noPush: push-in Rian (26%) akan memotong tepi papan di akhir shot.
      cam: { pos: [-1.15, 2.55, 1.6], target: [-1.15, 2.55, -2.55], push: 0.04, noPush: true },
      shots: [
        { pos: [-1.15, 2.55, 1.6], target: [-1.15, 2.55, -2.55], push: 0.04, noPush: true },
        { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
        { pos: [-1.2, 1.7, 3.6], target: [-0.7, 1.4, -0.15], push: 0.05 },
      ],
    },
    {
      id: 6, name: "tiga pukulan itu uji kentongan", light: "malam",
      chars: [
        { key: "kromo", x: -0.7, z: 2.2, expr: "smile", action: "nod" },
        { key: "slamet", x: 0.7, z: -0.5, expr: "calm", action: "pukul" },
      ],
      prop: "kentongan", propState: "pukul", digitalTime: null, clockTime: "21:00",
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.4, 0.3], push: 0.05 },
      // shots[1] lama ([0.35,1.9,2.6] -> [0.35,1.6,-0.5]) DIHAPUS 28 Nov 2026:
      // Kromo berdiri di z=2,2, tepat di depan kamera itu — over-shoulder.
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.4, 0.3], push: 0.05 },
        { pos: [-0.7, 1.7, 4.4], target: [-0.7, 1.4, 2.2], push: 0.05 },
      ],
    },
    {
      id: 7, name: "pukul dua, kentongan berbunyi sungguhan, kebakaran", light: "malam",
      chars: [
        { key: "slamet", x: -0.7, z: -0.15, expr: "shock", action: "point" },
        { key: "agus", x: 0.7, z: 2.2, expr: "shock", action: "point" },
      ],
      prop: "kentongan", propState: "pukul", digitalTime: null, clockTime: "02:00",
      cam: { pos: [0, 2.2, 8.6], target: [0.6, 1.3, -1.0], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 8.6], target: [0.6, 1.3, -1.0], push: 0.05 },
        { pos: [3.4, 1.5, 0.5], target: [3.6, 0.8, -3.5], push: 0.05 },
        { pos: [-0.5, 1.8, 5.0], target: [-0.7, 1.4, -0.15], push: 0.06 },
      ],
    },
    {
      id: 8, name: "ternyata tiga pukulan itu ujian", light: "malam",
      chars: [
        { key: "slamet", x: -0.7, z: -0.15, expr: "smile", action: "nod" },
        { key: "agus", x: 0.7, z: 2.2, expr: "smile", action: "nod" },
      ],
      prop: "kentongan", propState: "diam", digitalTime: null, clockTime: "21:00",
      cam: { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 8.4], target: [0, 1.4, 1], push: 0.05 },
        { pos: [-0.7, 1.65, 3.9], target: [-0.7, 1.4, -0.15], push: 0.05 },
        { pos: [0, 2.2, 7.6], target: [0, 1.5, -0.5], push: 0.05 },
      ],
    },
    {
      id: 9, name: "Agus memukul kentongan, malam aman", light: "malam",
      chars: [
        { key: "agus", x: -0.35, z: -0.5, expr: "smile", action: "pukul" },
        { key: "slamet", x: 0.7, z: 2.2, expr: "smile", action: "wave" },
      ],
      prop: "kentongan", propState: "pukul", digitalTime: null, clockTime: "21:00",
      cam: { pos: [0, 1.8, 8.4], target: [0.2, 1.4, -0.3], push: 0.05 },
      // shots[1] lama ([0.35,1.9,2.6] -> [0.35,1.6,-0.5]) DIHAPUS 28 Nov 2026:
      // Slamet berdiri di z=2,2, tepat di depan kamera itu — over-shoulder
      // ekstrem (pecinya memenuhi separuh kanan frame, wajah Agus terpotong
      // tepi kiri) di detik ~85 video gaya lama. Tanpa over-shoulder.
      shots: [
        { pos: [0, 1.8, 8.4], target: [0.2, 1.4, -0.3], push: 0.05 },
        { pos: [0, 2.4, 8.2], target: [0, 1.5, -0.5], push: 0.05 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENES.length * SCENE_FRAMES; // 2700 frames = 90 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
