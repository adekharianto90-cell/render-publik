// Dec02_0700 — "Kenapa Daun Putri Malu Menutup Saat Disentuh, Padahal
// Tidak Ada yang Menyuruhnya? #viral"
// Slot Rabu 2 Desember 2026, 07:00 WIB, channel @qennanmusic.
// VO Bodi 107,38 dtk (vo_2des_0700_bodi.wav) — di repo hanya placeholder
// bisu public/vo-dec02-0700.mp3; VO asli di-mux belakangan.
// 111 dtk = 3330 frame, 1080x1920, 30 fps. Gaya hibrida 2 Des:
// karakter flat RianShort (kepala bulat besar, badan kecil, mata titik,
// outline hitam tebal, warna flat, mulut tertutup tanpa lip-sync);
// lingkungan lebih realistis bertekstur + depth fg/mg/bg (panduan
// RibutApaSih); kamera ganti tiap beat; hard cut; caption dua lapis.
// Adegan BERVARIASI panjangnya mengikuti beats_0700.json (BUKAN 300
// frame seragam): SCENE_STARTS kumulatif, SCENE_FRAMES per adegan.
// Karakter: MBAH WIJI (nenek, kebaya cokelat, sanggul) + RAKA (pemuda,
// kaos putih). Dunia: halaman rumah Mbah Wiji — kebun kecil di tepi
// jalan desa; RUMPUN PUTRI MALU prop utama di (0, 0, -1.2).
// Cahaya: pagi cerah (adegan 1-3) -> sore keemasan (adegan 4-10),
// dip 8 frame di batas adegan 4 (frame 730).
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-dec02-0700-heads.mjs). TIDAK ADA over-shoulder shot.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 3330;
export const DEC02_0700_FRAMES = TOTAL;

// start_frame tiap beat dari beats_0700.json:
// beat 1: 0, 2: 286, 3: 499, 4: 730, 5: 1088, 6: 1570, 7: 1805,
// 8: 2501, 9: 2708, 10: 3098. Jeda antar beat (akhir beat ke awal
// beat berikut) adalah jeda narasi — masuk ke adegan BERIKUTNYA,
// visual berganti saat jeda, sebelum kata berikutnya.
export const SCENE_STARTS = [0, 286, 499, 730, 1088, 1570, 1805, 2501, 2708, 3098];
export const SCENE_FRAMES = [286, 213, 231, 358, 482, 235, 696, 207, 390, 232];

export type PropKind = "none" | "diagram" | "siram" | "papan";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "pagi" | "sore";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // raka | wiji
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | siram | petik
};
export type CamDef = { pos: [number, number, number]; target: [number, number, number]; push?: number; noPush?: boolean };
export type SceneDef = {
  id: number;
  name: string;
  light: LightKind;
  chars: CharSpec[];
  prop: PropKind;
  propState: PropState;
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // shots[0] harus sama dengan cam; planShots hanya memakai 2 shot
};

// Rumpun putri malu di (0, 0, -1.2). Raka berdiri di kiri tanaman
// (x ~ -1), Mbah Wiji di kanan dekat teras rumah (x ~ +2.8).
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Daun Putri Malu Menutup Saat Disentuh, Padahal Tidak Ada yang Menyuruhnya? #viral",
  voFile: "vo-dec02-0700.mp3",
  scenes: [
    {
      id: 1, name: "hook: halaman rumah Mbah Wiji, rumpun putri malu pagi", light: "pagi",
      chars: [
        { key: "raka", x: -1.9, z: 0.9, ry: -0.4, expr: "calm", action: "idle" },
        { key: "wiji", x: 2.3, z: -2.6, ry: 0.5, expr: "smile", action: "idle" },
      ],
      prop: "papan", propState: "tampil",
      cam: { pos: [0, 2.4, 12.5], target: [0, 1.2, -1.5], push: 0.05 },
      shots: [
        { pos: [0, 2.4, 12.5], target: [0, 1.2, -1.5], push: 0.05 },
        { pos: [-1.8, 2.0, 9.0], target: [0.0, 1.1, -1.5], push: 0.05, noPush: true },
        { pos: [-3.8, 1.5, 6.0], target: [0.4, 1.1, -1.4], push: 0.05, noPush: true },
      ],
    },
    {
      id: 2, name: "Raka sentuh ujung daun, close-up daun menguncup", light: "pagi",
      chars: [{ key: "raka", x: -0.7, z: -0.1, ry: -0.3, expr: "calm", action: "leanIn" }],
      prop: "none", propState: "tampil",
      cam: { pos: [0.6, 1.3, 5.0], target: [-0.35, 0.9, -0.7], push: 0.05 },
      shots: [
        { pos: [0.6, 1.3, 5.0], target: [-0.35, 0.9, -0.7], push: 0.05 },
        { pos: [0.4, 0.9, 2.0], target: [-0.2, 0.7, -1.0], push: 0.05, noPush: true },
        { pos: [-0.6, 0.8, 1.6], target: [0.1, 0.6, -1.1], push: 0.05, noPush: true },
      ],
    },
    {
      id: 3, name: "kaki menyenggol batang, seluruh tangkai terkulai", light: "pagi",
      chars: [{ key: "raka", x: 0.7, z: 0.5, ry: 0.6, expr: "worried", action: "leanIn" }],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 1.6, 6.0], target: [0.2, 0.8, -0.8], push: 0.05 },
      shots: [
        { pos: [0, 1.6, 6.0], target: [0.2, 0.8, -0.8], push: 0.05 },
        { pos: [2.4, 1.3, 3.4], target: [0.7, 1.0, 0.5], push: 0.05, noPush: true },
        { pos: [0, 2.6, 7.0], target: [0, 0.6, -1.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 4, name: "angin kencang sore, daun menutup sendiri + hujan rintik", light: "sore",
      chars: [
        { key: "raka", x: -1.9, z: 0.9, ry: -0.5, expr: "worried", action: "idle" },
        { key: "wiji", x: 2.3, z: -2.8, ry: 0.4, expr: "calm", action: "nod" },
      ],
      prop: "papan", propState: "tampil",
      cam: { pos: [0, 2.8, 12.5], target: [0, 1.3, -1.5], push: 0.05 },
      shots: [
        { pos: [0, 2.8, 12.5], target: [0, 1.3, -1.5], push: 0.05, noPush: true },
        { pos: [-4.2, 1.8, 5.6], target: [0, 1.0, -1.2], push: 0.05, noPush: true },
        { pos: [4.4, 1.9, 5.8], target: [-0.4, 1.0, -1.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 5, name: "Raka mencoba: sentuh pelan lalu keras, close-up jari dan daun", light: "sore",
      chars: [{ key: "raka", x: -0.7, z: -0.1, ry: -0.3, expr: "suspicious", action: "leanIn" }],
      prop: "none", propState: "tampil",
      cam: { pos: [0.8, 1.2, 4.6], target: [-0.3, 0.8, -0.8], push: 0.05 },
      shots: [
        { pos: [0.8, 1.2, 4.6], target: [-0.3, 0.8, -0.8], push: 0.05 },
        // shot 2 = close-up detail daun (Raka di luar frame — sah: daun
        // adalah subjek beat ini; kamera lama (1.9,1.0,2.2) memotong
        // Raka setengah di tepi kiri + pohon memenuhi pojok, f1360 r1)
        { pos: [1.4, 0.7, 1.6], target: [0.1, 0.6, -1.2], push: 0.05, noPush: true },
        { pos: [0.4, 1.6, 4.4], target: [0, 0.8, -1.1], push: 0.05, noPush: true },
      ],
    },
    {
      id: 6, name: "satu anak daun disentuh, rangsangan menyebar berurutan", light: "sore",
      chars: [{ key: "raka", x: -0.7, z: -0.1, ry: -0.3, expr: "calm", action: "point" }],
      prop: "none", propState: "tampil",
      cam: { pos: [0.6, 1.3, 4.8], target: [-0.3, 0.85, -0.8], push: 0.05 },
      shots: [
        { pos: [0.6, 1.3, 4.8], target: [-0.3, 0.85, -0.8], push: 0.05 },
        { pos: [-2.2, 1.0, 2.6], target: [0, 0.7, -1.1], push: 0.05, noPush: true },
        { pos: [0.6, 0.9, 2.4], target: [-0.1, 0.6, -1.1], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "TWIST: diagram makro pulvinus, air keluar, daun melipat seperti payung", light: "sore",
      chars: [{ key: "raka", x: -1.3, z: 0.2, ry: -0.4, expr: "worried", action: "point" }],
      prop: "diagram", propState: "tampil",
      cam: { pos: [0.2, 1.9, 9.0], target: [0.2, 1.1, -1.2], push: 0.05, noPush: true },
      shots: [
        // noPush: shot 1 berlangsung 383 frame — push-in eksponensial
        // akan menggeser Raka dan tepi kanan papan keluar frame (f2060 r1)
        { pos: [0.2, 1.9, 9.0], target: [0.2, 1.1, -1.2], push: 0.05, noPush: true },
        { pos: [2.6, 1.4, 2.6], target: [1.2, 1.2, -1.8], push: 0.05, noPush: true },
        { pos: [-1.6, 1.2, 3.0], target: [0.4, 0.9, -1.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 8, name: "serangga hinggap, daun menutup, serangga pergi, daun membuka lagi", light: "sore",
      chars: [{ key: "raka", x: -1.2, z: 0.3, ry: -0.5, expr: "calm", action: "leanIn" }],
      prop: "none", propState: "tampil",
      cam: { pos: [0.0, 1.4, 5.6], target: [-0.4, 0.85, -0.7], push: 0.05, noPush: true },
      shots: [
        // noPush + adegan < 240 frame (planShots hanya memakai shot 0):
        // push-in menggeser Raka keluar frame kiri di akhir adegan (f2640 r1)
        { pos: [0.0, 1.4, 5.6], target: [-0.4, 0.85, -0.7], push: 0.05, noPush: true },
        { pos: [-2.6, 1.5, 4.6], target: [-0.2, 0.85, -0.9], push: 0.05, noPush: true },
        { pos: [0.4, 0.8, 2.2], target: [0, 0.6, -1.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 9, name: "payoff: Raka menyiram dan menjaga tanaman, Mbah Wiji mengangguk dari teras", light: "sore",
      chars: [
        { key: "raka", x: -1.0, z: 0.4, ry: -0.3, expr: "smile", action: "siram" },
        { key: "wiji", x: 2.3, z: -3.4, ry: 0.4, expr: "smile", action: "nod" },
      ],
      prop: "siram", propState: "tampil",
      cam: { pos: [0, 2.2, 11.0], target: [0.6, 1.1, -1.6], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 11.0], target: [0.6, 1.1, -1.6], push: 0.05 },
        { pos: [3.4, 1.7, 5.0], target: [1.2, 1.1, -2.2], push: 0.05, noPush: true },
        { pos: [-3.4, 1.6, 5.2], target: [-0.6, 0.9, -1.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 10, name: "penutup: Raka menoleh ke kamera, ajakan komentar", light: "sore",
      chars: [{ key: "raka", x: 0.1, z: 0.6, ry: 0, expr: "smile", action: "wave" }],
      prop: "none", propState: "tampil",
      cam: { pos: [0.1, 1.5, 5.6], target: [0.1, 1.2, 0.4], push: 0.05 },
      shots: [
        { pos: [0.1, 1.5, 5.6], target: [0.1, 1.2, 0.4], push: 0.05 },
        { pos: [2.2, 1.3, 4.2], target: [0, 1.1, 0.4], push: 0.05, noPush: true },
        { pos: [-2.0, 1.6, 4.6], target: [0.1, 1.1, 0.4], push: 0.05, noPush: true },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const sceneAt = (f: number): number => {
  let id = 1;
  for (let i = 0; i < SCENE_STARTS.length; i++) if (f >= SCENE_STARTS[i]) id = i + 1;
  return id;
};
export { CAPTIONS, captionAt, KEYWORDS, keywordAt };
