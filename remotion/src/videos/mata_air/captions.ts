// Captions MataAirShort — VO Bodi 92,92 dtk, 218 kata.
// Timing per SEGMEN dari vo-timings.md (transkripsi whisper-tiny ±0,5 dtk);
// kata di dalam segmen dibagi proporsional panjang huruf (tidak ada
// words.json per kata untuk video ini).
// Lapis 1: caption narasi bawah, maks 28 karakter per kelompok, tidak
// menyeberang batas beat atau jeda > 0,6 dtk. Kata kunci kuning.
// Lapis 2: KEYWORDS kinetik besar di tengah. Selama ONE-TAKE (38,00–
// 61,04 dtk) SATU kata per beat sesuai tabel vo-timings.md (MATA AIR /
// BAMBU / 2.000 / SUNGAI / SPONS / SETETES / KEMARAU). Di luar one-take,
// frasa kata kunci singkat per shot (pola AngkotRoblox).
// Beat 7: angka tampil sebagai kartu payoff DOM (PAYOFF_CARD), bukan keyword.
export type CapSeg = { text: string; yellow: boolean };
export type Caption = { start: number; end: number; segs: CapSeg[] };
export type Word = { w: string; t0: number; t1: number };

// Segmen narasi (awal–akhir detik) — persis vo-timings.md.
const SEGMENTS: [number, number, string][] = [
  [0.0, 3.6, "Delapan bulan tidak hujan, semua sumur di desa kering,"],
  [3.6, 6.48, "tapi mata air di lereng gunung itu masih mengalir."],
  [6.48, 7.88, "Jadi begini,"],
  [7.88, 9.2, "tiap subuh,"],
  [9.2, 11.68, "Pak Wiryo naik ke lereng membawa dua ember,"],
  [11.68, 13.6, "umurnya tujuh puluh tahun,"],
  [13.6, 15.6, "tapi langkahnya tidak pernah meleset."],
  [15.6, 18.48, "Warga bilang mata air itu dijaga penunggu."],
  [18.48, 21.52, "Juragan Darso bilang itu cuma kebetulan."],
  [21.52, 24.0, "Lalu ia membawa pompa dan tangki,"],
  [24.0, 26.56, "mau menguras mata air itu untuk dijual."],
  [27.52, 28.72, "Seminggu kemudian,"],
  [28.72, 30.56, "aliran mata air itu melambat."],
  [30.56, 31.84, "Warga panik."],
  [31.84, 34.4, "Aku ikut Pak Wiryo naik ke lereng sebelum subuh,"],
  [34.4, 38.0, "mau lihat apa yang sebenarnya ia lakukan di sana."],
  [38.0, 40.8, "Ternyata Pak Wiryo tidak menjaga mata air."],
  [40.8, 42.64, "Ia menyiram bambu."],
  [42.64, 46.16, "Dua ribu rumpun bambu yang menutupi lereng itu ia tanam sendiri,"],
  [46.16, 47.6, "tiga puluh tahun lalu,"],
  [47.6, 49.84, "bersama istrinya Bu Warti."],
  [49.84, 52.4, "Di bawah bambu itu ada sungai bawah tanah."],
  [52.4, 55.04, "Akar bambu menahan air hujan seperti spons,"],
  [55.04, 57.2, "lalu melepaskannya pelan-pelan ke mata air,"],
  [57.2, 59.04, "setetes demi setetes,"],
  [59.04, 61.04, "bahkan di musim kemarau."],
  [61.04, 65.04, "Tahun sembilan delapan, kemarau membunuh mata air desa."],
  [65.04, 67.04, "Istri Pak Wiryo meninggal kehausan."],
  [67.04, 69.04, "Sejak itu ia menanam bambu."],
  [69.04, 71.04, "Supaya air tidak pernah pergi lagi."],
  [71.04, 76.04, "Hari ini, satu mata air itu memberi air untuk empat puluh keluarga."],
  [76.04, 78.04, "Seribu dua ratus liter sehari,"],
  [78.04, 81.04, "selama delapan bulan, tanpa pernah berhenti."],
  [81.04, 84.04, "Juragan Darso mengembalikan pompanya."],
  [84.04, 86.04, "Ia membawa bibit bambu,"],
  [86.04, 88.04, "dan seluruh desa ikut menanam di lereng."],
  [88.04, 90.04, "Airnya tidak dijaga hantu."],
  [90.04, 92.04, "Airnya dijaga kenangan."],
];

function buildWords(): Word[] {
  const out: Word[] = [];
  for (const [t0, t1, text] of SEGMENTS) {
    const ws = text.split(" ");
    const total = ws.reduce((a, w) => a + w.length, 0);
    let cur = t0;
    ws.forEach((w, i) => {
      const dur = ((t1 - t0) * w.length) / total;
      out.push({ w, t0: cur, t1: i === ws.length - 1 ? t1 : cur + dur });
      cur += dur;
    });
  }
  return out;
}
export const WORDS: Word[] = buildWords();

const YELLOW = new Set([
  "Delapan", "bulan", "kering,", "mengalir.", "subuh,", "Wiryo", "ember,",
  "tujuh", "puluh", "penunggu.", "Darso", "pompa", "tangki,", "melambat.",
  "bambu.", "ribu", "spons,", "setetes", "sembilan", "delapan,", "Warti.",
  "empat", "puluh", "keluarga.", "Seribu", "dua", "ratus", "liter", "bibit",
  "bambu,", "hantu.", "kenangan.", "air", "mata", "sungai", "kemarau.",
]);

// Batas beat (untuk story.ts) — caption tidak menyeberang beat.
const BEAT_BOUNDS: [number, number][] = [
  [0, 6.48], [6.48, 15.6], [15.6, 26.56], [26.56, 38], [38, 61.04],
  [61.04, 71.04], [71.04, 81.04], [81.04, 88.04], [88.04, 92.92],
];
const beatOf = (t: number): number => {
  for (let i = 0; i < BEAT_BOUNDS.length; i++) if (t >= BEAT_BOUNDS[i][0] && t < BEAT_BOUNDS[i][1]) return i;
  return 8;
};

function buildCaptions(): Caption[] {
  const out: Caption[] = [];
  let i = 0;
  while (i < WORDS.length) {
    const b = beatOf(WORDS[i].t0);
    let j = i; let len = 0;
    while (j < WORDS.length) {
      const w = WORDS[j];
      if (beatOf(w.t0) !== b) break;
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
export const KEYWORDS: Keyword[] = [
  // Di luar one-take: frasa kata kunci singkat per shot.
  { start: 3.6, end: 6.48, text: "MENGALIR" },
  { start: 7.88, end: 9.2, text: "SUBUH" },
  { start: 15.6, end: 18.48, text: "PENUNGGU" },
  { start: 21.52, end: 24.0, text: "POMPA" },
  { start: 28.72, end: 30.56, text: "MELAMBAT" },
  // ONE-TAKE: satu kata per beat, sinkron kata terucap (vo-timings.md).
  { start: 38.0, end: 40.8, text: "MATA AIR" },
  { start: 40.8, end: 42.64, text: "BAMBU" },
  { start: 42.64, end: 46.16, text: "2.000", top: 0.25 }, // r3: top default 0,42 menutupi caping Aku (still f1350 r2) — naik ke atas kepala
  { start: 49.84, end: 52.4, text: "SUNGAI" },
  { start: 52.4, end: 55.04, text: "SPONS" },
  { start: 57.2, end: 59.04, text: "SETETES" },
  { start: 59.04, end: 61.04, text: "KEMARAU" },
  // Kilas balik + pembalikan + penutup.
  { start: 65.04, end: 67.04, text: "KENANGAN" },
  { start: 84.04, end: 86.04, text: "BIBIT BAMBU", top: 0.06 }, // r4: dua baris, top 0,15 masih menutupi dahi/peci Darso (f2550 r3) — naik ke 0,06 supaya kedua baris di atas kepala
  { start: 90.04, end: 92.04, text: "KENANGAN", top: 0.2 }, // r3: top default 0,42 menutupi wajah Aku + Wiryo (still f2750 r2) — naik ke atas caping
];

export const keywordAt = (t: number): Keyword | null => {
  for (const k of KEYWORDS) if (t >= k.start && t < k.end) return k;
  return null;
};

// Kartu payoff beat 7 — tiga baris angka besar, muncul 71,04–81,04 dtk.
export const PAYOFF_CARD = {
  start: 71.04, end: 81.04,
  lines: ["40 KELUARGA", "1.200 LITER SEHARI", "8 BULAN"],
};
export const payoffCardAt = (t: number): boolean =>
  t >= PAYOFF_CARD.start && t < PAYOFF_CARD.end;
