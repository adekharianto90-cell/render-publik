// Captions AngkotRobloxShort — "Kenapa Ada Sopir Angkot yang Kelamaan
// Nunggu Penumpang? #viral" (237 kata, VO Bodi 98,22 dtk).
// TIMING KATA ASLI dari words.json (faster-whisper) yang diselaraskan
// ke naskah.txt (237 kata, 0 mismatch — lihat BUILD_LOG): token whisper
// yang digabung/dibelah ("Pak Asep,", "Pak Udin", "di berhentikan",
// angka "50"->"lima puluh", dsb.) waktunya dibagi/digabung proporsional.
// Lapis 1: caption narasi bawah, maks 28 karakter per kelompok, tidak
// menyeberang batas scene atau jeda > 0,6 dtk. Lapis 2: KEYWORDS kinetik
// besar di tengah. TIDAK ada HUD timer, TIDAK ada efek rewind, TIDAK ada
// SFX burst komik (nada video ini HARU). Kartu stat scene 10 (Rp12.000.000)
// di-render sebagai overlay DOM di AngkotRoblox.tsx (STAT_CARD).
export type CapSeg = { text: string; yellow: boolean };
export type Caption = { start: number; end: number; segs: CapSeg[] };

export type Word = { w: string; t0: number; t1: number };
export const WORDS: Word[] = [
  { w: "Di", t0: 0.0, t1: 0.12 },
  { w: "terminal,", t0: 0.12, t1: 0.52 },
  { w: "ada", t0: 0.82, t1: 1.0 },
  { w: "papan", t0: 1.0, t1: 1.3 },
  { w: "jumlah", t0: 1.3, t1: 1.7 },
  { w: "jalan.", t0: 1.7, t1: 2.06 },
  { w: "Angkot", t0: 2.58, t1: 2.86 },
  { w: "lain", t0: 2.86, t1: 3.14 },
  { w: "sembilan", t0: 3.14, t1: 3.46 },
  { w: "kali", t0: 3.46, t1: 3.82 },
  { w: "sehari,", t0: 3.82, t1: 4.26 },
  { w: "nomor", t0: 4.54, t1: 4.76 },
  { w: "tiga", t0: 4.76, t1: 4.96 },
  { w: "selalu", t0: 4.96, t1: 5.32 },
  { w: "delapan.", t0: 5.32, t1: 5.64 },
  { w: "Yang", t0: 6.06, t1: 6.26 },
  { w: "paling", t0: 6.26, t1: 6.46 },
  { w: "rajin,", t0: 6.46, t1: 6.78 },
  { w: "Pak", t0: 6.78, t1: 6.986 },
  { w: "Asep,", t0: 6.986, t1: 7.26 },
  { w: "sepuluh", t0: 7.48, t1: 7.68 },
  { w: "kali.", t0: 7.68, t1: 8.0 },
  { w: "Pabrik", t0: 8.6, t1: 8.92 },
  { w: "mengirim", t0: 8.92, t1: 9.24 },
  { w: "surat", t0: 9.24, t1: 9.62 },
  { w: "terima", t0: 9.62, t1: 9.82 },
  { w: "kasih,", t0: 9.82, t1: 10.22 },
  { w: "karena", t0: 10.22, t1: 10.68 },
  { w: "karyawan", t0: 10.68, t1: 11.12 },
  { w: "yang", t0: 11.12, t1: 11.3 },
  { w: "pulang", t0: 11.3, t1: 11.5 },
  { w: "malam", t0: 11.5, t1: 11.84 },
  { w: "selalu", t0: 11.84, t1: 12.24 },
  { w: "dapat", t0: 12.24, t1: 12.44 },
  { w: "angkot.", t0: 12.44, t1: 12.84 },
  { w: "Semua", t0: 13.32, t1: 13.64 },
  { w: "mengira", t0: 13.64, t1: 13.94 },
  { w: "itu", t0: 13.94, t1: 14.12 },
  { w: "Asep,", t0: 14.12, t1: 14.48 },
  { w: "suratnya", t0: 14.8, t1: 15.12 },
  { w: "ditempel", t0: 15.12, t1: 15.56 },
  { w: "di", t0: 15.56, t1: 15.74 },
  { w: "kaca", t0: 15.74, t1: 15.88 },
  { w: "angkotnya.", t0: 15.88, t1: 16.38 },
  { w: "Sopir", t0: 16.96, t1: 17.36 },
  { w: "nomor", t0: 17.36, t1: 17.58 },
  { w: "tiga,", t0: 17.58, t1: 17.82 },
  { w: "Pak", t0: 18.2, t1: 18.406 },
  { w: "Udin.", t0: 18.406, t1: 18.68 },
  { w: "Di", t0: 19.14, t1: 19.28 },
  { w: "angkotnya", t0: 19.28, t1: 19.64 },
  { w: "ada", t0: 19.64, t1: 19.8 },
  { w: "foto", t0: 19.8, t1: 20.0 },
  { w: "anaknya", t0: 20.0, t1: 20.54 },
  { w: "berseragam", t0: 20.54, t1: 21.08 },
  { w: "biru.", t0: 21.08, t1: 21.36 },
  { w: "Jam", t0: 21.9, t1: 22.12 },
  { w: "sembilan", t0: 22.12, t1: 22.38 },
  { w: "malam,", t0: 22.38, t1: 22.9 },
  { w: "dia", t0: 23.1, t1: 23.2 },
  { w: "berhenti", t0: 23.2, t1: 23.54 },
  { w: "di", t0: 23.54, t1: 23.72 },
  { w: "pinggir", t0: 23.72, t1: 23.94 },
  { w: "jalan.", t0: 23.94, t1: 24.22 },
  { w: "Kok", t0: 24.22, t1: 24.88 },
  { w: "tidak", t0: 24.88, t1: 24.98 },
  { w: "jalan,", t0: 24.98, t1: 25.3 },
  { w: "Pak?", t0: 25.44, t1: 25.52 },
  { w: "Nunggu", t0: 26.06, t1: 26.28 },
  { w: "empat", t0: 26.28, t1: 26.5 },
  { w: "orang", t0: 26.5, t1: 26.74 },
  { w: "lagi,", t0: 26.74, t1: 26.98 },
  { w: "Bu.", t0: 26.98, t1: 27.54 },
  { w: "Penumpang", t0: 27.98, t1: 28.42 },
  { w: "kesal,", t0: 28.42, t1: 28.82 },
  { w: "pindah", t0: 29.12, t1: 29.46 },
  { w: "ke", t0: 29.46, t1: 29.54 },
  { w: "angkot", t0: 29.54, t1: 29.78 },
  { w: "Asep.", t0: 29.78, t1: 30.1 },
  { w: "Besoknya,", t0: 30.48, t1: 30.98 },
  { w: "kaca", t0: 31.28, t1: 31.44 },
  { w: "belakang", t0: 31.44, t1: 31.8 },
  { w: "angkotnya", t0: 31.8, t1: 32.24 },
  { w: "ditulis", t0: 32.24, t1: 32.62 },
  { w: "siput.", t0: 32.84, t1: 33.16 },
  { w: "Pemiliknya", t0: 33.74, t1: 34.08 },
  { w: "marah,", t0: 34.08, t1: 34.5 },
  { w: "angkot", t0: 34.74, t1: 35.08 },
  { w: "itu", t0: 35.08, t1: 35.26 },
  { w: "buat", t0: 35.26, t1: 35.44 },
  { w: "jalan,", t0: 35.44, t1: 35.82 },
  { w: "bukan", t0: 36.08, t1: 36.26 },
  { w: "buat", t0: 36.26, t1: 36.48 },
  { w: "nunggu.", t0: 36.48, t1: 36.82 },
  { w: "Akhir", t0: 37.44, t1: 37.8 },
  { w: "bulan,", t0: 37.8, t1: 38.16 },
  { w: "Pak", t0: 38.4, t1: 38.503 },
  { w: "Udin", t0: 38.503, t1: 38.64 },
  { w: "diberhentikan.", t0: 38.64, t1: 39.18 },
  { w: "Malam", t0: 39.84, t1: 40.12 },
  { w: "terakhirnya,", t0: 40.12, t1: 40.66 },
  { w: "angkot", t0: 40.86, t1: 41.12 },
  { w: "lain", t0: 41.12, t1: 41.28 },
  { w: "sudah", t0: 41.28, t1: 41.48 },
  { w: "pulang.", t0: 41.48, t1: 41.86 },
  { w: "Dia", t0: 42.22, t1: 42.34 },
  { w: "masih", t0: 42.34, t1: 42.54 },
  { w: "menunggu", t0: 42.54, t1: 42.92 },
  { w: "di", t0: 42.92, t1: 43.06 },
  { w: "pinggir", t0: 43.06, t1: 43.3 },
  { w: "jalan.", t0: 43.3, t1: 43.56 },
  { w: "Senin,", t0: 44.66, t1: 45.3 },
  { w: "sopirnya", t0: 45.66, t1: 46.06 },
  { w: "baru.", t0: 46.06, t1: 46.28 },
  { w: "Jam", t0: 46.86, t1: 46.98 },
  { w: "sembilan,", t0: 46.98, t1: 47.32 },
  { w: "dia", t0: 47.7, t1: 47.78 },
  { w: "langsung", t0: 47.78, t1: 48.12 },
  { w: "pulang.", t0: 48.12, t1: 48.5 },
  { w: "Jam", t0: 49.0, t1: 49.22 },
  { w: "sepuluh,", t0: 49.22, t1: 49.5 },
  { w: "karyawan", t0: 49.92, t1: 50.36 },
  { w: "keluar,", t0: 50.36, t1: 50.68 },
  { w: "empat", t0: 51.2, t1: 51.42 },
  { w: "orang", t0: 51.42, t1: 51.74 },
  { w: "menunggu,", t0: 51.74, t1: 52.18 },
  { w: "angkotnya", t0: 52.6, t1: 53.1 },
  { w: "tidak", t0: 53.1, t1: 53.28 },
  { w: "ada.", t0: 53.28, t1: 53.54 },
  { w: "Asep,", t0: 53.54, t1: 54.44 },
  { w: "angkot", t0: 54.76, t1: 55.1 },
  { w: "malamnya", t0: 55.1, t1: 55.42 },
  { w: "mana?", t0: 55.42, t1: 55.58 },
  { w: "Bukan", t0: 56.08, t1: 56.4 },
  { w: "saya,", t0: 56.4, t1: 56.66 },
  { w: "Pak.", t0: 56.82, t1: 56.88 },
  { w: "Jam", t0: 57.32, t1: 57.44 },
  { w: "sembilan", t0: 57.44, t1: 57.72 },
  { w: "saya", t0: 57.88, t1: 57.96 },
  { w: "sudah", t0: 57.96, t1: 58.14 },
  { w: "pulang.", t0: 58.14, t1: 58.52 },
  { w: "Sopir", t0: 59.2, t1: 59.6 },
  { w: "baru", t0: 59.6, t1: 59.86 },
  { w: "membersihkan", t0: 59.86, t1: 60.48 },
  { w: "bangku", t0: 60.48, t1: 60.78 },
  { w: "belakang.", t0: 60.78, t1: 61.18 },
  { w: "Ada", t0: 61.52, t1: 61.72 },
  { w: "tulisan", t0: 61.72, t1: 62.02 },
  { w: "spidol.", t0: 62.02, t1: 62.5 },
  { w: "Jam", t0: 63.02, t1: 63.18 },
  { w: "sepuluh,", t0: 63.18, t1: 63.48 },
  { w: "Rini,", t0: 63.92, t1: 64.3 },
  { w: "Sari,", t0: 64.72, t1: 64.94 },
  { w: "Dewi,", t0: 65.32, t1: 65.66 },
  { w: "Yuni.", t0: 65.94, t1: 66.14 },
  { w: "Di", t0: 66.72, t1: 66.9 },
  { w: "bawahnya", t0: 66.9, t1: 67.24 },
  { w: "garis", t0: 67.24, t1: 67.46 },
  { w: "kecil,", t0: 67.46, t1: 67.82 },
  { w: "satu", t0: 68.18, t1: 68.42 },
  { w: "malam", t0: 68.42, t1: 68.78 },
  { w: "satu", t0: 68.86, t1: 69.0 },
  { w: "garis,", t0: 69.0, t1: 69.4 },
  { w: "semuanya", t0: 69.82, t1: 70.34 },
  { w: "empat", t0: 70.34, t1: 70.63 },
  { w: "ratus.", t0: 70.63, t1: 70.92 },
  { w: "Dulu", t0: 72.1, t1: 72.46 },
  { w: "anak", t0: 72.46, t1: 72.7 },
  { w: "Pak", t0: 72.7, t1: 72.88 },
  { w: "Udin", t0: 72.88, t1: 73.12 },
  { w: "kerja", t0: 73.12, t1: 73.5 },
  { w: "di", t0: 73.5, t1: 73.58 },
  { w: "pabrik", t0: 73.58, t1: 73.8 },
  { w: "itu,", t0: 73.8, t1: 74.12 },
  { w: "pulang", t0: 74.44, t1: 74.68 },
  { w: "jalan", t0: 74.68, t1: 74.9 },
  { w: "kaki", t0: 74.9, t1: 75.2 },
  { w: "dua", t0: 75.2, t1: 75.5 },
  { w: "kilometer", t0: 75.5, t1: 75.88 },
  { w: "dalam", t0: 75.88, t1: 76.32 },
  { w: "gelap.", t0: 76.32, t1: 76.64 },
  { w: "Makanya", t0: 77.06, t1: 77.38 },
  { w: "Pak", t0: 77.38, t1: 77.543 },
  { w: "Udin", t0: 77.543, t1: 77.76 },
  { w: "menunggunya.", t0: 77.76, t1: 78.24 },
  { w: "Sekarang", t0: 78.86, t1: 79.24 },
  { w: "anaknya", t0: 79.24, t1: 79.52 },
  { w: "sudah", t0: 79.52, t1: 79.68 },
  { w: "pindah,", t0: 79.68, t1: 80.1 },
  { w: "empat", t0: 80.52, t1: 80.8 },
  { w: "temannya", t0: 80.8, t1: 81.16 },
  { w: "belum.", t0: 81.16, t1: 81.44 },
  { w: "Sekali", t0: 81.44, t1: 82.5 },
  { w: "jalan", t0: 82.5, t1: 82.88 },
  { w: "lima", t0: 82.88, t1: 83.031 },
  { w: "puluh", t0: 83.031, t1: 83.22 },
  { w: "ribu,", t0: 83.22, t1: 83.76 },
  { w: "empat", t0: 83.96, t1: 84.12 },
  { w: "orang", t0: 84.12, t1: 84.38 },
  { w: "dua", t0: 84.38, t1: 84.477 },
  { w: "puluh", t0: 84.477, t1: 84.64 },
  { w: "ribu,", t0: 84.64, t1: 85.26 },
  { w: "rugi", t0: 85.44, t1: 85.68 },
  { w: "tiga", t0: 85.68, t1: 85.831 },
  { w: "puluh", t0: 85.831, t1: 86.02 },
  { w: "ribu.", t0: 86.02, t1: 86.48 },
  { w: "Empat", t0: 86.8, t1: 86.96 },
  { w: "ratus", t0: 86.96, t1: 87.12 },
  { w: "malam,", t0: 87.12, t1: 87.8 },
  { w: "dua", t0: 88.04, t1: 88.16 },
  { w: "belas", t0: 88.16, t1: 88.36 },
  { w: "juta", t0: 88.36, t1: 88.66 },
  { w: "rupiah.", t0: 88.66, t1: 89.04 },
  { w: "Pak", t0: 89.72, t1: 89.909 },
  { w: "Udin", t0: 89.909, t1: 90.16 },
  { w: "memang", t0: 90.16, t1: 90.32 },
  { w: "paling", t0: 90.32, t1: 90.6 },
  { w: "lama", t0: 90.6, t1: 90.86 },
  { w: "menunggu.", t0: 90.86, t1: 91.36 },
  { w: "Yang", t0: 91.88, t1: 92.06 },
  { w: "dia", t0: 92.06, t1: 92.22 },
  { w: "tunggu,", t0: 92.22, t1: 92.6 },
  { w: "belum", t0: 92.8, t1: 92.96 },
  { w: "pulang.", t0: 92.96, t1: 93.34 },
  { w: "Sekarang", t0: 94.04, t1: 94.46 },
  { w: "nomor", t0: 94.46, t1: 94.66 },
  { w: "tiga", t0: 94.66, t1: 94.82 },
  { w: "jalan", t0: 94.82, t1: 95.12 },
  { w: "sembilan", t0: 95.12, t1: 95.4 },
  { w: "kali,", t0: 95.4, t1: 95.74 },
  { w: "surat", t0: 96.14, t1: 96.42 },
  { w: "terima", t0: 96.42, t1: 96.6 },
  { w: "kasihnya", t0: 96.6, t1: 97.1 },
  { w: "masih", t0: 97.1, t1: 97.28 },
  { w: "di", t0: 97.28, t1: 97.393 },
  { w: "kaca", t0: 97.393, t1: 97.62 },
  { w: "Asep.", t0: 97.62, t1: 97.92 },
];

const YELLOW = new Set([
  "Asep", "Asep,", "Dewi,", "Nunggu", "Rini,", "Sari,",
  "Udin", "Udin.", "Yuni.", "baru.", "belas", "biru.",
  "delapan", "delapan.", "dua", "empat", "foto", "garis",
  "gelap.", "juta", "kasihnya", "kilometer", "marah,", "menunggu",
  "pulang.", "ratus.", "rugi", "rupiah.", "sembilan", "sepuluh",
  "sepuluh,", "siput.", "spidol.", "surat", "tiga",
]);

const SCENES: [number, number][] = [
  [0, 8.35],
  [8.35, 16.71],
  [16.71, 27.73],
  [27.73, 39.59],
  [39.59, 44.41],
  [44.41, 53.58],
  [53.58, 58.95],
  [58.95, 71.85],
  [71.85, 81.48],
  [81.48, 89.47],
  [89.47, 98.22],
];
const sceneOf = (t: number): number => {
  for (let i = 0; i < SCENES.length; i++) if (t >= SCENES[i][0] && t < SCENES[i][1]) return i;
  return 10;
};

function buildCaptions(): Caption[] {
  const out: Caption[] = [];
  let i = 0;
  while (i < WORDS.length) {
    const sc = sceneOf(WORDS[i].t0);
    let j = i; let len = 0;
    while (j < WORDS.length) {
      const w = WORDS[j];
      if (sceneOf(w.t0) !== sc) break;
      if (j > i && w.t0 - WORDS[j - 1].t1 > 0.6) break;
      const add = (j === i ? 0 : 1) + w.w.length;
      if (len + add > 28) break;
      len += add; j++;
    }
    if (j === i) j = i + 1;
    const segs: CapSeg[] = WORDS.slice(i, j).map((w, k) => ({
      text: (k === 0 ? "" : " ") + w.w,
      yellow: YELLOW.has(w.w),
    }));
    out.push({ start: WORDS[i].t0, end: WORDS[j - 1].t1, segs });
    i = j;
  }
  return out;
}

export const CAPTIONS: Caption[] = buildCaptions();

export const captionAt = (t: number): Caption | null => {
  for (const c of CAPTIONS) if (t >= c.start && t < c.end) return c;
  return null;
};

export type Keyword = { start: number; end: number; text: string; top?: number };
// Jendela keyword mulai tepat di kata kuncinya (timing kata asli).
export const KEYWORDS: Keyword[] = [
  { start: 5.32, end: 8.32, text: "DELAPAN" },
  { start: 9.24, end: 12.24, text: "SURAT" },
  { start: 26.06, end: 27.73, text: "NUNGGU" },
  { start: 32.84, end: 35.84, text: "SIPUT" },
  { start: 42.54, end: 44.41, text: "MENUNGGU" },
  { start: 46.06, end: 49.06, text: "BARU" },
  { start: 55.42, end: 58.42, text: "MANA?" },
  { start: 62.02, end: 65.02, text: "SPIDOL" },
  { start: 75.2, end: 78.2, text: "2 KM" },
  // Scene 10: angka tampil sebagai kartu stat (STAT_CARD), bukan keyword.
  { start: 92.8, end: 95.8, text: "BELUM PULANG" },
];

export const keywordAt = (t: number): Keyword | null => {
  for (const k of KEYWORDS) if (t >= k.start && t < k.end) return k;
  return null;
};

// Kartu stat scene 10 — muncul saat kata "rugi" (85,44) sampai akhir scene.
export const STAT_CARD = { start: 85.44, end: 89.47, value: "Rp12.000.000", text: "rugi 30 rb \u00d7 400 malam" };
export const statCardAt = (t: number): boolean => t >= STAT_CARD.start && t < STAT_CARD.end;
