// AngkotRobloxShort — "Kenapa Ada Sopir Angkot yang Kelamaan Nunggu
// Penumpang? #viral" — VIDEO BARU gaya Roblox-blocky (three.js +
// Remotion), perintah pengguna 7 Des 12:43 WIB "Langsung buatkan
// videonya saja". BUKAN remake video Angkot Opuscar (yang sudah
// terjadwal 8 Des 12:30 WIB, tidak disentuh).
// 98,22 dtk = 2947 frame, 1080x1920, 30 fps. VO Bodi asli (audio.wav,
// 98,22 dtk) — di repo hanya placeholder bisu public/vo-angkot-roblox.mp3;
// VO asli di-mux belakangan.
// Dunia: terminal siang + pinggir jalan malam + gerbang PABRIK malam
// (palet RibutApaSih; acuan layout 6 stills Blender terverifikasi di
// ~/workspace/angkot-dunia-3d/out/). Dunia .rbxmx (angkot-dunia-roblox/)
// BELUM ADA saat file ini ditulis — layout mengikuti stills Blender +
// plan.md + world-cartoon.ts (lihat BUILD_LOG).
// Karakter: BLOCKY ala Roblox (kepala kotak besar, badan balok, warna
// flat, outline hitam) — pola builder dari template ribut_roblox.
// ANTI-OVERLAP: jarak kepala 3D antar karakter >= 1,40 (posisi di bawah
// sudah dicek: karyawan gerbang 1,5 m, scene 7 1,5 m). TIDAK ADA
// over-shoulder shot.
// KAMERA (aturan 7 Des, mengikat): hard cut tiap ~2,5–3,5 dtk (satu
// kalimat narasi = satu shot), push-in 1.00→~1.06 di SETIAP shot
// (world.ts), kamera mengikuti objek yang disebut kata itu, potong 0–2
// dtk SEBELUM kata objek. Karakter bergerak pose-to-pose CEPAT dan
// tegas, tahan pose akhir; mulut tertutup, tanpa lip-sync; SEMUA
// karakter bergerak di tiap scene.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt, STAT_CARD, statCardAt } from "./captions";

export const FPS = 30;
export const TOTAL = 2947; // 98,22 dtk
export const ANGKOT_ROBLOX_FRAMES = TOTAL;

export type V3 = [number, number, number];
export type Shot = { start: number; end: number; pos: V3; target: V3 };
export type CharSpot = { x: number; y?: number; z?: number; ry?: number; expr?: string; action?: string };
export type BeatDef = {
  id: number; start: number; end: number; light: "siang" | "malam" | "golden";
  chars: Record<string, CharSpot>;
  shots: Shot[];
};

// Layout dunia (meter, +z = selatan/menghadap kamera, -z = utara):
// gedung TERMINAL x -11..-1, z -15..-12 | papan JUMLAH JALAN (-0,2, -11)
// | papan JAM 10 (1,7, -11) | angkot 3 (3,0, -7,5) | angkot Asep #7
// (8,5, -7,5) | gerbang PABRIK x 4..20, z -13 (pintu x 9..15) |
// jalan aspal z -1..3,5 | lampu jalan (3,5, -0,4) & (-7, -0,4).
export const BEATS: BeatDef[] = [
  {
    id: 1, start: 0, end: 8.35, light: "siang",
    chars: {
      udin: { x: 1.2, z: -6.0, ry: 0.3, expr: "calm", action: "point" },
      aku: { x: -1.6, z: -9.4, ry: 0.5, expr: "calm", action: "point" },
    },
    shots: [
      { start: 0, end: 2.5, pos: [1.0, 4.2, 3.5], target: [0.5, 1.6, -8.5] }, // wide terminal: papan + angkot 3 + gedung
      { start: 2.5, end: 4.8, pos: [-0.2, 2.0, -4.6], target: [-0.2, 1.9, -11] }, // papan medium (baris 9/9)
      { start: 4.8, end: 6.4, pos: [-0.2, 1.7, -4.2], target: [-0.2, 1.7, -11] }, // dolly baris 3 Udin 8 MERAH (ditarik mundur — papan UTUH)
      { start: 6.4, end: 8.35, pos: [0.8, 1.8, -4.5], target: [-0.2, 0.8, -11] }, // baris bawah: Asep 10
    ],
  },
  {
    id: 2, start: 8.35, end: 16.71, light: "siang",
    chars: {
      asep: { x: 7.0, z: -6.0, ry: -0.3, expr: "calm", action: "idle" },
      aku: { x: 6.0, z: -5.5, ry: -0.4, expr: "calm", action: "point" },
    },
    shots: [
      { start: 8.35, end: 11.5, pos: [8.5, 2.4, -1.5], target: [8.5, 1.5, -7.5] }, // angkot Asep medium
      { start: 11.5, end: 14.2, pos: [8.5, 2.0, -2.8], target: [8.6, 1.2, -6.75] }, // surat close-up (ditarik mundur)
      { start: 14.2, end: 16.71, pos: [7.0, 2.0, -2.5], target: [8.5, 1.35, -6.75] }, // surat + Asep
    ],
  },
  {
    id: 3, start: 16.71, end: 27.73, light: "malam",
    chars: {
      udin: { x: 1.6, z: -6.3, ry: 0, expr: "calm", action: "idle" },
      karya1: { x: 3.2, z: -5.8, ry: 0.3, expr: "calm", action: "idle" },
    },
    shots: [
      { start: 16.71, end: 19.8, pos: [2.5, 1.9, -1.5], target: [1.8, 1.2, -6.5] }, // Udin di kemudi
      { start: 19.8, end: 22.1, pos: [3.6, 1.7, -4.0], target: [4.15, 1.4, -6.72] }, // foto anak di dasbor/kaca (ditarik mundur)
      { start: 22.1, end: 26.06, pos: [2.2, 1.9, -1.0], target: [2.4, 1.2, -6.2] }, // Udin + penumpang bertanya
      { start: 26.06, end: 27.73, pos: [2.4, 1.7, -2.5], target: [1.8, 1.3, -6.3] }, // "Nunggu empat orang lagi"
    ],
  },
  {
    id: 4, start: 27.73, end: 39.59, light: "malam",
    chars: {
      udin: { x: 1.0, z: -6.3, ry: 0, expr: "sad", action: "idle" },
      pemilik: { x: -0.6, z: -5.8, ry: -0.3, expr: "stern", action: "point" },
      karya1: { x: 2.5, z: -6.5, ry: -1.2, expr: "calm", action: "walk" },
      karya2: { x: 4.0, z: -6.5, ry: -1.2, expr: "calm", action: "walk" },
      asep: { x: 7.0, z: -6.0, ry: 0.3, expr: "calm", action: "idle" },
    },
    shots: [
      { start: 27.73, end: 30.5, pos: [0.5, 2.0, -1.0], target: [2.0, 1.2, -6.5] }, // penumpang pindah ke Asep
      { start: 30.5, end: 33.7, pos: [0.8, 1.7, -3.2], target: [1.5, 1.3, -6.75] }, // kaca "SIPUT" close-up
      { start: 33.7, end: 36.8, pos: [-0.5, 1.8, -2.0], target: [0.2, 1.2, -6.2] }, // pemilik marah + Udin
      { start: 36.8, end: 39.59, pos: [1.5, 2.2, -1.0], target: [1.0, 1.2, -6.3] }, // Udin diberhentikan
    ],
  },
  {
    id: 5, start: 39.59, end: 44.41, light: "malam",
    chars: {
      udin: { x: 3.5, z: 0.6, ry: 0, expr: "sad", action: "idle" },
    },
    shots: [
      { start: 39.59, end: 42.2, pos: [-3.5, 3.2, 6.5], target: [5.0, 1.0, 0.5] }, // wide: Udin sendiri di bawah lampu, angkot 3 di pinggir jalan
      { start: 42.2, end: 44.41, pos: [3.5, 2.2, 5.5], target: [3.6, 1.6, 0.2] }, // Udin + lampu jalan TERLIHAT + glow
    ],
  },
  {
    id: 6, start: 44.41, end: 53.58, light: "malam",
    chars: {
      baru: { x: 3.0, z: -6.3, ry: 0, expr: "calm", action: "walk" },
      karya1: { x: 10.0, z: -11.5, ry: 0, expr: "calm", action: "idle" },
      karya2: { x: 11.5, z: -11.5, ry: 0, expr: "calm", action: "idle" },
      karya3: { x: 13.0, z: -11.5, ry: 0, expr: "calm", action: "idle" },
      karya4: { x: 14.5, z: -11.5, ry: 0, expr: "calm", action: "idle" },
    },
    shots: [
      { start: 44.41, end: 47.3, pos: [3.0, 2.0, -1.5], target: [3.0, 1.2, -6.5] }, // sopir baru di angkot 3
      { start: 47.3, end: 49.5, pos: [4.5, 2.5, 0.5], target: [4.0, 1.0, -6.3] }, // sopir baru pulang jam 9
      { start: 49.5, end: 53.58, pos: [11.0, 7.5, 0.5], target: [12.0, 1.2, -11.5] }, // high-angle gerbang: 4 karyawan menunggu, PABRIK UTUH
    ],
  },
  {
    id: 7, start: 53.58, end: 58.95, light: "malam",
    chars: {
      asep: { x: 9.2, z: -7.2, ry: 0.3, expr: "stern", action: "idle" },
      karya1: { x: 3.8, z: -6.0, ry: -0.4, expr: "shock", action: "point" },
      karya2: { x: 5.2, z: -6.6, ry: -0.3, expr: "shock", action: "idle" },
      karya3: { x: 6.6, z: -6.0, ry: -0.4, expr: "shock", action: "idle" },
      karya4: { x: 7.9, z: -6.6, ry: -0.3, expr: "shock", action: "idle" },
    },
    shots: [
      { start: 53.58, end: 56.1, pos: [6.0, 2.2, -0.2], target: [6.0, 1.2, -6.6] }, // karyawan bertanya ke Asep (arc zig-zag)
      { start: 56.1, end: 58.95, pos: [8.6, 1.8, -3.5], target: [9.2, 1.3, -7.2] }, // Asep: "Bukan saya, Pak"
    ],
  },
  {
    id: 8, start: 58.95, end: 71.85, light: "malam",
    chars: {
      baru: { x: 1.0, z: -6.0, ry: 0.3, expr: "shock", action: "wipe" },
    },
    shots: [
      { start: 58.95, end: 62.0, pos: [2.5, 1.6, -2.5], target: [1.8, 1.0, -6.5] }, // sopir baru membersihkan bangku
      { start: 62.0, end: 66.0, pos: [2.5, 1.2, -2.6], target: [2.5, 0.85, -6.6] }, // tulisan spidol close-up
      { start: 66.0, end: 71.85, pos: [2.5, 1.5, -3.5], target: [2.5, 0.9, -6.6] }, // 400 garis tally (panel UTUH)
    ],
  },
  {
    id: 9, start: 71.85, end: 81.48, light: "malam",
    chars: {
      anak: { x: -6, z: 1.5, ry: -1.2, expr: "calm", action: "walk" },
      udin: { x: 3.0, z: 0.6, ry: 0, expr: "sad", action: "idle" },
    },
    shots: [
      { start: 71.85, end: 75.2, pos: [-4.7, 1.2, 7.5], target: [-4.7, 1.0, 1.5] }, // low-angle tracking lebar: anak jalan kaki
      { start: 75.2, end: 78.3, pos: [-2.0, 1.2, 7.5], target: [-2.0, 1.0, 1.5] }, // tracking lebar: "2 km dalam gelap"
      { start: 78.3, end: 81.48, pos: [1.5, 1.4, 7.0], target: [1.8, 1.0, 1.0] }, // anak + Udin menunggu di ujung
    ],
  },
  {
    id: 10, start: 81.48, end: 89.47, light: "malam",
    chars: {
      udin: { x: 4.0, z: -6.3, ry: 0, expr: "sad", action: "idle" },
    },
    shots: [
      { start: 81.48, end: 84.4, pos: [2.0, 1.6, -2.0], target: [3.5, 1.2, -6.3] }, // Udin di kemudi, low-angle
      { start: 84.4, end: 87.0, pos: [3.5, 1.8, -2.5], target: [4.0, 1.3, -6.3] }, // kartu stat muncul (85,44)
      { start: 87.0, end: 89.47, pos: [3.0, 2.0, -3.0], target: [4.0, 1.4, -6.3] }, // kartu "Rp12.000.000" UTUH
    ],
  },
  {
    id: 11, start: 89.47, end: 98.22, light: "golden",
    chars: {
      udin: { x: 2.0, z: 4.2, ry: 0.3, expr: "smile", action: "wave" },
      aku: { x: -1.2, z: 4.2, ry: -0.3, expr: "calm", action: "idle" },
    },
    shots: [
      { start: 89.47, end: 93.0, pos: [0.5, 4.5, 12.0], target: [0.5, 1.0, 0.5] }, // golden wide: angkot 3 jalan di fajar (ditarik mundur)
      { start: 93.0, end: 95.6, pos: [8.5, 1.9, -2.0], target: [8.5, 1.1, -7.5] }, // bookend: surat masih di kaca Asep
      { start: 95.6, end: 98.22, pos: [12.0, 4.5, 3.0], target: [12.0, 3.0, -12.5] }, // penutup: PABRIK UTUH + gerbang
    ],
  },
];

export const STORY = {
  title: "Kenapa Ada Sopir Angkot yang Kelamaan Nunggu Penumpang? #viral",
  voFile: "vo-angkot-roblox.mp3",
};

export const beatAt = (t: number): number => {
  for (let i = 0; i < BEATS.length; i++) if (t >= BEATS[i].start && t < BEATS[i].end) return i + 1;
  return 11;
};

export const shotAt = (t: number): Shot => {
  const b = BEATS[beatAt(t) - 1];
  for (const s of b.shots) if (t >= s.start && t < s.end) return s;
  return b.shots[b.shots.length - 1];
};

export { CAPTIONS, captionAt, KEYWORDS, keywordAt, STAT_CARD, statCardAt };
