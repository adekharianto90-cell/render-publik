// MataAirShort — "Kenapa Mata Air di Lereng Gunung Tidak Pernah Kering,
// Padahal Kemarau Sudah 8 Bulan? #viral" — VIDEO BARU gaya cartoon 3D
// (karakter FLAT 2D di dunia 3D, three.js + Remotion), slot 9 Des 2026
// 07:00 WIB, channel @qennanmusic.
// 92,92 dtk VO Bodi = 2790 frame, 1080x1920, 30 fps. Di repo hanya
// placeholder bisu public/vo-mata-air.mp3 (workflow membuatnya sendiri);
// VO asli di-mux belakangan.
// Dunia: desa kering (tanah retak, sumur kering, rumah atap terakota) +
// lereng bambu (2.000 rumpun) + kolam mata air BERISI (ikan, riak, daun
// mengambang, cahaya). Palet vivid RibutApaSih.
// TIGA PELAJARAN MINA PADI (struktural):
//  1. ONE-TAKE 38,00–61,04 dtk: satu jalur kamera kontinu tanpa hard cut
//     (ONE_TAKE_KEYS di bawah, spline/lerp di world.ts update()).
//  2. Caption SATU KATA per beat selama one-take (captions.ts KEYWORDS).
//  3. Air BERISI: ikan berenang + riak + daun mengambang + gelembung +
//     cahaya menembus air; sepertiga bawah frame selalu terisi foreground.
// KAMERA di luar one-take: hard cut tiap ~2,5–3,5 dtk + push-in 1,00→~1,06,
// kamera mengikuti objek yang disebut narasi per kata (pola shotAt).
// ANTI-OVERLAP: jarak kepala 3D antar karakter >= 1,40 m (posisi di bawah
// sudah dicek: pasangan terdekat 1,5 m). Karakter FLAT billboard selalu
// menghadap kamera (faceCamera SETELAH kamera di-set di world.ts).
// Gerak pose-to-pose CEPAT dan tegas, mulut tertutup, tanpa lip-sync.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt, PAYOFF_CARD, payoffCardAt } from "./captions";

export const FPS = 30;
export const TOTAL = 2790; // 93,0 dtk (VO 92,92 dtk)
export const MATA_AIR_FRAMES = TOTAL;

// Layout dunia (meter, +z = selatan/menghadap kamera, -z = utara/lereng):
// desa kering z -2..10 | jalan setapak x -1..1 naik lereng | rumpun bambu
// x -8..8, z -10..-22 | Wiryo menyiram (1.5, -13) | kolam mata air
// pusat (-2, -16), r 3,2 | pompa + tangki Darso (3.5, -14) | sumur kering
// (-3, 1) | rumah (-7, 2), (6, 3), (-9, 7).
// Lereng: groundY(z) = 0 untuk z >= -2, lalu naik 0,32/m ke utara.
export const SLOPE_Z0 = -2;
export const SLOPE = 0.32;
export const groundY = (z: number): number =>
  z >= SLOPE_Z0 ? 0 : Math.min(7.5, (SLOPE_Z0 - z) * SLOPE);
export const POOL = { x: -2, z: -16, r: 3.2, waterY: groundY(-16) + 0.2 };

export type V3 = [number, number, number];
export type Shot = { start: number; end: number; pos: V3; target: V3 };
export type CharSpot = { x: number; z: number; expr?: string; action?: string };
export type BeatDef = {
  id: number; start: number; end: number; light: "siang" | "golden" | "flashback";
  chars: Record<string, CharSpot>;
  shots: Shot[];
};

export const BEATS: BeatDef[] = [
  {
    id: 1, start: 0, end: 6.48, light: "siang",
    chars: {
      aku: { x: -1.5, z: 2.5, expr: "calm", action: "point" },
      warga1: { x: -4.5, z: 2, expr: "sad", action: "idle" },
      warga2: { x: 1.5, z: 3, expr: "sad", action: "idle" },
    },
    shots: [
      { start: 0, end: 3.6, pos: [8, 4.2, 12], target: [-3, 1.0, 0.5] }, // wide diagonal desa kering: rumah + sumur + warga
      { start: 3.6, end: 6.48, pos: [-2, 6.2, -9], target: [-2, 4.6, -16] }, // kolam mata air mengalir di lereng (kamera di atas air)
    ],
  },
  {
    id: 2, start: 6.48, end: 15.6, light: "siang",
    chars: {
      wiryo: { x: 0.5, z: -8, expr: "calm", action: "walk" },
      aku: { x: -1.5, z: -6, expr: "calm", action: "walk" },
    },
    shots: [
      { start: 6.48, end: 9.2, pos: [0, 4.6, 1.5], target: [0.5, 2.8, -8] }, // Wiryo naik lereng subuh, 2 ember (ditarik mundur — kepala UTUH)
      { start: 9.2, end: 11.68, pos: [2.2, 3.6, -4.0], target: [0.5, 2.8, -8] }, // close-up Wiryo + ember
      { start: 11.68, end: 13.6, pos: [-1.2, 3.4, -3.0], target: [0.5, 2.6, -8] }, // Wiryo 70 tahun, langkah mantap
      { start: 13.6, end: 15.6, pos: [0, 4.2, -0.5], target: [-0.5, 2.4, -7] }, // Aku + Wiryo di jalan setapak
    ],
  },
  {
    id: 3, start: 15.6, end: 26.56, light: "siang",
    chars: {
      warga1: { x: -4, z: 1, expr: "calm", action: "point" },
      warga2: { x: -2.5, z: 0.5, expr: "calm", action: "idle" },
      darso: { x: 1.5, z: -13, expr: "calm", action: "point" },
    },
    shots: [
      { start: 15.6, end: 18.48, pos: [-3, 2.2, 6], target: [-3.2, 1.2, 0.8] }, // warga berbisik di sumur kering
      { start: 18.48, end: 21.52, pos: [0.5, 5.8, -9.0], target: [2.2, 4.4, -13.5] }, // Darso di kolam (r4: sudut dari barat-daya — koridor bambu bersih, selang tidak menembus Darso)
      { start: 21.52, end: 24, pos: [5.0, 5.4, -10], target: [3.0, 4.4, -14] }, // pompa + tangki close-up
      { start: 24, end: 26.56, pos: [1.0, 6.0, -8.5], target: [2.6, 4.4, -13.5] }, // Darso mau menguras untuk dijual
    ],
  },
  {
    id: 4, start: 26.56, end: 38, light: "siang",
    chars: {
      warga1: { x: -4, z: 1.5, expr: "shock", action: "point" },
      warga2: { x: -2, z: 2, expr: "shock", action: "idle" },
      wiryo: { x: 0.5, z: -9, expr: "calm", action: "walk" },
      aku: { x: -1.5, z: -7, expr: "calm", action: "walk" },
    },
    shots: [
      { start: 26.56, end: 28.72, pos: [-2, 6.5, -6], target: [-2, 4.4, -16] }, // aliran melambat: kolam surut (ditarik mundur — ikan tidak memenuhi frame)
      { start: 28.72, end: 30.56, pos: [-2, 6.0, -7], target: [-2, 4.5, -16] }, // permukaan kolam tenang, riak hilang
      { start: 30.56, end: 31.84, pos: [-3, 2.4, 6.5], target: [-3, 1.2, 1.2] }, // warga panik di sumur
      { start: 31.84, end: 34.4, pos: [0, 3.0, -2], target: [-0.5, 1.8, -8] }, // Aku ikut Wiryo sebelum subuh
      { start: 34.4, end: 38, pos: [0.5, 3.4, -3.5], target: [0.5, 2.0, -9] }, // mengikuti Wiryo naik lereng
    ],
  },
  {
    id: 5, start: 38, end: 61.04, light: "siang",
    chars: {
      wiryo: { x: 1.5, z: -13, expr: "calm", action: "water" },
      aku: { x: -0.5, z: -11, expr: "calm", action: "idle" },
    },
    // ONE-TAKE: shots di sini TIDAK dipakai (kamera = ONE_TAKE_KEYS di
    // world.ts). Diisi satu shot placeholder supaya shotAt tetap valid.
    shots: [
      { start: 38, end: 61.04, pos: [0, 3.2, 11], target: [0, 1.2, -6] },
    ],
  },
  {
    id: 6, start: 61.04, end: 71.04, light: "flashback",
    chars: {
      wiryo: { x: 0.8, z: -11.5, expr: "calm", action: "plant" },
      warti: { x: -0.8, z: -11.5, expr: "smile", action: "plant" },
    },
    shots: [
      { start: 61.04, end: 65.04, pos: [0, 3.6, -5], target: [0, 2.8, -11.5] }, // kilas balik 1998: Wiryo + Warti menanam bambu
      { start: 65.04, end: 67.04, pos: [-0.8, 3.4, -7.0], target: [-0.8, 3.6, -11.5] }, // Warti tersenyum menanam (r4: kamera dinaikkan — r3 wajah Warti terpotong tepi atas, kepala y 4,7 di luar frame)
      { start: 67.04, end: 69.04, pos: [0.8, 3.4, -7.0], target: [0.8, 3.6, -11.5] }, // Wiryo terus menanam (r4: sama — geometri identik, wajah Wiryo juga terpotong di r3)
      { start: 69.04, end: 71.04, pos: [0, 4.2, -4], target: [0, 3.0, -11.5] }, // rumpun muda tumbuh di lereng
    ],
  },
  {
    id: 7, start: 71.04, end: 81.04, light: "siang",
    chars: {
      wiryo: { x: 1.4, z: -12.5, expr: "smile", action: "idle" },
      aku: { x: -1.6, z: -12, expr: "calm", action: "point" },
      warga1: { x: -3.5, z: -11, expr: "smile", action: "idle" },
    },
    shots: [
      { start: 71.04, end: 76.04, pos: [-1, 8.5, -1.5], target: [0, 4.2, -14.5] }, // kolam + kartu payoff (r4: ditarik JAUH mundur — r3 Aku & Wiryo terpotong kedua tepi)
      { start: 76.04, end: 78.04, pos: [0, 6.2, -4.5], target: [0, 4.3, -13] }, // Wiryo + Aku di kolam (dilebarkan juga)
      { start: 78.04, end: 81.04, pos: [-2, 7.0, -5], target: [-2, 4.4, -16] }, // wide kolam mengalir 8 bulan
    ],
  },
  {
    id: 8, start: 81.04, end: 88.04, light: "siang",
    chars: {
      darso: { x: 3, z: -13, expr: "smile", action: "plant" },
      wiryo: { x: 1, z: -12, expr: "smile", action: "idle" },
      warga1: { x: -2, z: -11, expr: "smile", action: "plant" },
      warga2: { x: -3.5, z: -11.5, expr: "smile", action: "plant" },
    },
    shots: [
      { start: 81.04, end: 84.04, pos: [3, 4.8, -9], target: [3, 4.4, -13] }, // Darso kembalikan pompa
      { start: 84.04, end: 86.04, pos: [2, 4.6, -8.5], target: [2.5, 4.2, -12.5] }, // Darso bawa bibit bambu
      { start: 86.04, end: 88.04, pos: [0, 5.2, -5], target: [0, 3.6, -12] }, // seluruh desa ikut menanam
    ],
  },
  {
    id: 9, start: 88.04, end: 92.92, light: "golden",
    chars: {
      wiryo: { x: 1.5, z: -13, expr: "smile", action: "idle" },
      aku: { x: -1, z: -12, expr: "calm", action: "idle" },
    },
    shots: [
      { start: 88.04, end: 90.04, pos: [-2, 6.0, -6], target: [-2, 4.4, -16] }, // mata air mengalir, matahari terbit
      { start: 90.04, end: 92.92, pos: [0, 5.2, -4.5], target: [0.2, 4.0, -13] }, // Wiryo tersenyum: "dijaga kenangan" (ditarik mundur — Aku UTUH)
    ],
  },
];

// ONE-TAKE 38,00–61,04 dtk (frame 1140–1831): SATU jalur kamera kontinu,
// TANPA hard cut di dalamnya. Kunci (t detik, pos, target); world.ts
// menginterpolasi dengan smootherstep antar kunci. Jalur: wide desa kering
// → naik menyusuri lereng → menembus rumpun bambu (batang lewat foreground)
// → close-up Wiryo menyiram bambu → turun ke permukaan kolam → MASUK ke
// dalam air (ikan, cahaya, gelembung) → keluar wide mata air + lereng +
// desa di bawah.
export type OneTakeKey = { t: number; pos: V3; target: V3 };
export const ONE_TAKE_START = 38;
export const ONE_TAKE_END = 61.04;
export const ONE_TAKE_KEYS: OneTakeKey[] = [
  { t: 38.0, pos: [0, 3.2, 11], target: [0, 1.2, -6] }, // wide desa kering + Aku & Wiryo di setapak (r2 diagonal terlalu sempit — karakter hilang)
  { t: 41.0, pos: [0, 4.0, 4], target: [0, 2.5, -11] }, // naik menyusuri lereng
  { t: 44.5, pos: [-2, 5.0, -4], target: [1, 3.8, -13] }, // menembus rumpun bambu
  { t: 48.0, pos: [0.2, 5.2, -9.5], target: [1.5, 4.0, -13] }, // close-up Wiryo menyiram
  { t: 51.5, pos: [-0.5, 5.6, -11.5], target: [1.5, 4.0, -13] }, // tahan di Wiryo
  { t: 54.5, pos: [-1.5, 7.5, -11], target: [-2, 4.6, -16] }, // turun ke kolam (dinaikkan lagi — r2 air masih memenuhi frame)
  { t: 56.5, pos: [-2, 7.0, -12.5], target: [-2, 4.6, -16] }, // permukaan kolam (kolam UTUH + ikan kelihatan)
  { t: 58.0, pos: [-2, 4.55, -15.5], target: [-1, 4.35, -17.5] }, // DI DALAM AIR (r4: dinaikkan + menunduk — r3 kamera menempel dasar kolam, langit cokelat)
  { t: 59.8, pos: [-2, 4.5, -14.5], target: [-2, 4.7, -16] }, // naik keluar air
  { t: 61.04, pos: [-2, 9.5, -4], target: [0, 3.8, -16] }, // wide mata air + lereng + desa (target digeser — r2 Wiryo keluar frame kanan)
];
// Jendela kamera di bawah permukaan air (untuk tint biru DOM di .tsx).
export const UNDERWATER = { start: 57.2, end: 59.4 };

export const STORY = {
  title: "Kenapa Mata Air di Lereng Gunung Tidak Pernah Kering, Padahal Kemarau Sudah 8 Bulan? #viral",
  voFile: "vo-mata-air.mp3",
};

export const beatAt = (t: number): number => {
  for (let i = 0; i < BEATS.length; i++) if (t >= BEATS[i].start && t < BEATS[i].end) return i + 1;
  return 9;
};

export const shotAt = (t: number): Shot => {
  const b = BEATS[beatAt(t) - 1];
  for (const s of b.shots) if (t >= s.start && t < s.end) return s;
  return b.shots[b.shots.length - 1];
};

export const isOneTake = (t: number): boolean => t >= ONE_TAKE_START && t < ONE_TAKE_END;

export { CAPTIONS, captionAt, KEYWORDS, keywordAt, PAYOFF_CARD, payoffCardAt };
