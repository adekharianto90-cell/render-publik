// RibutRobloxShort — "Semua Dapat Kekuatan Hebat, Aku Cuma Bisa
// Mengulang 10 Detik #viral" — VIDEO TEST gaya RibutApaSih.
// 98 dtk = 2940 frame, 1080x1920, 30 fps. VO Bodi (vo-bodi.wav, 95,71
// dtk, 196 kata) — di repo hanya placeholder bisu public/vo-ribut-roblox.mp3;
// VO asli di-mux belakangan.
// Dunia: desa Indonesia siang (palet RibutApaSih, pengguna 30 Nov 14:31:
// langit biru cerah, rumput hijau terang jenuh ~#5e8c23, atap genteng
// merah terakota, dinding krem/putih ~#f5d6aa, jalan bata cokelat muda,
// papan nama merah teks putih, aksen kuning/oranye). Rumah kotak atap
// miring genteng merah; pohon kanopi bulat di batang lurus.
// Tekstur PBR Poly Haven (CC0): leafy_grass (rumput), brick_pavement_02
// (jalan bata + alun-alun), clay_roof_tiles ASLI (genteng — POLES-2),
// brown_planks_05 (kayu), clay_plaster (dinding) — masing-masing diffuse +
// normal + roughness (+ AO tanah/jalan). HDRI kloppenheim_06_puresky_1k
// (siang) + the_sky_is_on_fire_1k (beat 6) sebagai environment PMREM.
// Dunia dasar dari tes-dunia terverifikasi (koperasi, menara jam 8 m,
// alun-alun bata, gerobak oranye atap kuning, palet hex eksak).
// Pohon island_tree_01 TIDAK dipakai (realistis + berat + palet salah) —
// pohon prosedural bola. Model glTF: meja + bangku kayu warung.
// Karakter: BLOCKY ala Roblox (kepala kotak besar, badan balok, warna
// flat, outline hitam) — BUKAN kartu RianChar bean-head.
// ANTI-OVERLAP: jarak kepala 3D antar karakter >= 1,40 (posisi di bawah
// sudah dicek). TIDAK ADA over-shoulder shot.
// KAMERA PER KATA (aturan tetap 30 Nov 14:30): SHOTS di bawah memotong
// framing pada tiap kelompok kata ke objek yang disebut kata itu —
// hard cut antar shot, push-in kecil di dalam shot, tanpa drift lambat.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt, timerAt, inRewind, BEAT_TEXTS } from "./captions";

export const FPS = 30;
export const TOTAL = 2940; // 98 dtk
export const RIBUT_ROBLOX_FRAMES = TOTAL;

export type V3 = [number, number, number];
export type Shot = { start: number; end: number; pos: V3; target: V3 };
export type CharSpot = { x: number; y?: number; z?: number; ry?: number; expr?: string; action?: string };
export type BeatDef = {
  id: number; start: number; end: number; light: "siang" | "api";
  chars: Record<string, CharSpot>;
  shots: Shot[];
};

export const BEATS: BeatDef[] = [
  {
    id: 1, start: 0, end: 12.7, light: "siang",
    chars: {
      aldi: { x: 0, z: 2, ry: 0, expr: "calm", action: "idle" },
      dito: { x: 2.5, y: 2.3, z: -1, ry: 0, expr: "smile", action: "fly" },
      sari: { x: -2.5, z: 1, ry: 0.3, expr: "smile", action: "lift" },
    },
    shots: [
      { start: 0, end: 3.0, pos: [-1.8, 5, 18], target: [-1.8, 2, -2] }, // desaku — wide desa (tengah antara Dito dan papan warung — keduanya muat, r6)
      { start: 3.0, end: 6.0, pos: [2.5, 2.8, 8], target: [2.5, 2.2, -1] }, // Dito terbang
      { start: 6.0, end: 9.0, pos: [-2.5, 2.0, 8.5], target: [-2.5, 1.4, 1] }, // Sari + motor
      { start: 9.0, end: 12.7, pos: [0, 1.8, 7.5], target: [0, 1.1, 2] }, // Aku + sepuluh detik (HUD)
    ],
  },
  {
    id: 2, start: 12.7, end: 22.5, light: "siang",
    chars: {
      aldi: { x: 0, z: 2, ry: 0, expr: "sad", action: "idle" },
      dito: { x: 2, z: 0.5, ry: -0.5, expr: "laugh", action: "point" },
      sari: { x: -2, z: 0.5, ry: 0.5, expr: "laugh", action: "point" },
    },
    shots: [
      { start: 12.7, end: 15.5, pos: [0, 3.2, 12], target: [0, 1.2, 1] }, // lapangan — wide
      { start: 15.5, end: 18.5, pos: [0, 1.6, 7], target: [0, 1.1, 2] }, // Kekuatanmu — Aldi
      { start: 18.5, end: 22.5, pos: [0, 3.4, 10.5], target: [0, 0.9, 0.8] }, // tertawa — Dito+Sari (kepala di atas keyword)
    ],
  },
  {
    id: 3, start: 22.5, end: 35.7, light: "siang",
    chars: {
      aldi: { x: -1, z: 1.5, ry: 0, expr: "calm", action: "ride" },
    },
    shots: [
      { start: 22.5, end: 25.5, pos: [0, 2.2, 9], target: [-1, 1, 1.5] }, // sepeda di jalan batu
      { start: 25.5, end: 28.5, pos: [-1, 1.8, 7], target: [-1.2, 0.6, 1.5] }, // jatuh
      { start: 28.5, end: 31.5, pos: [-1, 1.3, 6.8], target: [-1, 0.5, 1.5] }, // lutut berdarah
      { start: 31.5, end: 35.7, pos: [0, 1.8, 7.5], target: [0, 1.1, 1.5] }, // BRUK! tegak di sepeda
    ],
  },
  {
    id: 4, start: 35.7, end: 46.4, light: "siang",
    chars: {
      aldi: { x: -3.2, z: -1.8, ry: -0.4, expr: "calm", action: "idle" },
      mira: { x: -5, z: -3.4, ry: 0, expr: "calm", action: "idle" },
    },
    shots: [
      { start: 35.7, end: 38.5, pos: [-5, 3.5, 10], target: [-5, 1.8, -3] }, // warung — wide + papan nama (lurus ke utara — papan koperasi keluar frame, r5)
      { start: 38.5, end: 41.0, pos: [-1.0, 2.4, -0.2], target: [-3.6, 0.9, -2.5] }, // mangkuk seblak di meja (dari timur-atas — Aldi di tepi kanan, r5)
      { start: 41.0, end: 43.5, pos: [-3.2, 1.6, 2.5], target: [-3.2, 1.0, -1.8] }, // tanganku — Panas!
      { start: 43.5, end: 46.4, pos: [-3.9, 2.6, 9.5], target: [-4.7, 1.4, -3.4] }, // Tante Mira melongo (POLES-2: kamera geser timur + mundur — atap gerobak tidak lagi menutupi huruf W papan "WARUNG TANTE MIRA", r6)
    ],
  },
  {
    id: 5, start: 46.4, end: 57.2, light: "siang",
    chars: {
      aldi: { x: 5, z: 4, ry: -1.2, expr: "worried", action: "run" },
    },
    shots: [
      { start: 46.4, end: 49.0, pos: [2.7, 1.6, 9], target: [3.0, 0.6, 4] }, // soang close-up (soang subjek, Aldi di kanan)
      { start: 49.0, end: 52.0, pos: [5, 3.2, 12], target: [5, 1, 3.5] }, // kebun wide + paruh
      { start: 52.0, end: 57.2, pos: [5.5, 2.5, 12], target: [6.5, 1, 4] }, // Aldi lari duluan (soang 2 m di belakang, sama-sama di frame; kamera geser barat + pohon kebun digeser timur, r4)
    ],
  },
  {
    id: 6, start: 57.2, end: 76.7, light: "api",
    chars: {
      aldi: { x: 0, z: 2, ry: 0, expr: "worried", action: "idle" },
      mira: { x: -5, z: -3.6, ry: 0, expr: "shock", action: "idle" },
      warga1: { x: 1.5, z: 0.5, ry: 0.4, expr: "worried", action: "point" },
      warga2: { x: 3, z: 1.5, ry: 0.6, expr: "worried", action: "idle" },
      pakrt: { x: -1.5, z: 0.5, ry: -0.4, expr: "worried", action: "point" },
    },
    shots: [
      { start: 57.2, end: 60.5, pos: [-5.5, 3.8, 11], target: [-5.5, 2, -3.5] }, // warung terbakar — wide (lurus ke utara — papan koperasi keluar frame, r5)
      { start: 60.5, end: 63.5, pos: [-6, 2.8, 7], target: [-5, 1.6, -3.5] }, // Api close-up (geser barat — papan koperasi keluar frame, r5)
      { start: 63.5, end: 66.5, pos: [-6, 4.8, 7], target: [-5, 3.2, -3.5] }, // atap terbakar
      { start: 66.5, end: 69.5, pos: [-5, 1.9, 1.5], target: [-5, 1.5, -3.5] }, // Tante Mira di dalam
      { start: 69.5, end: 72.5, pos: [0, 1.8, 7], target: [0, 1.2, 2] }, // pengulangan terakhir — Aldi
      { start: 72.5, end: 76.7, pos: [4, 5.5, 16], target: [-1, 1.5, -3.5] }, // masuk + menarik + runtuh (POLES-2: wide tinggi ditarik jauh mundur — papan "DESA MERAH PUTIH" koperasi muat utuh di kanan atas, Aldi+Mira tetap terbaca di tengah)
    ],
  },
  {
    id: 7, start: 76.7, end: 95.7, light: "siang",
    chars: {
      aldi: { x: 0, y: 1.3, z: 1, ry: 0, expr: "smile", action: "lifted" },
      warga1: { x: -1.9, z: 1, ry: 0.3, expr: "smile", action: "liftUp" },
      warga2: { x: 1.9, z: 1, ry: -0.3, expr: "smile", action: "liftUp" },
      dito: { x: 2.5, z: 0.5, ry: -0.4, expr: "smile", action: "thumb" },
      sari: { x: -3, z: 1.5, ry: 0.4, expr: "smile", action: "wave" },
    },
    shots: [
      { start: 76.7, end: 80.0, pos: [2.5, 3.8, 17], target: [0.5, 1.5, 1] }, // desa — pahlawan diangkat (ditarik mundur — Sari muat, warung keluar frame, r5)
      { start: 80.0, end: 83.0, pos: [2.5, 1.8, 6], target: [2.5, 1.3, 0.5] }, // Dito jempol
      { start: 83.0, end: 88.0, pos: [0.5, 1.3, 7.5], target: [0, 0.2, 3] }, // bayangan di tanah
      { start: 88.0, end: 95.7, pos: [1, 2.1, 9], target: [1, 1, 2.5] }, // bayangan tertinggal
    ],
  },
];

export const STORY = {
  title: "Semua Dapat Kekuatan Hebat, Aku Cuma Bisa Mengulang 10 Detik #viral",
  voFile: "vo-ribut-roblox.mp3",
};

export const beatAt = (t: number): number => {
  for (let i = 0; i < BEATS.length; i++) if (t >= BEATS[i].start && t < BEATS[i].end) return i + 1;
  return 7;
};

export const shotAt = (t: number): Shot => {
  const b = BEATS[beatAt(t) - 1];
  for (const s of b.shots) if (t >= s.start && t < s.end) return s;
  return b.shots[b.shots.length - 1];
};

export { CAPTIONS, captionAt, KEYWORDS, keywordAt, timerAt, inRewind, BEAT_TEXTS };
