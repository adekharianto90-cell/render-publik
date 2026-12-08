// Captions RibutRobloxShort — "Semua Dapat Kekuatan Hebat, Aku Cuma
// Bisa Mengulang 10 Detik #viral" (196 kata, VO Bodi 95,71 dtk).
// Timing kata = estimasi seragam per kata di dalam beat (batas beat dari
// brief; tidak ada faster-whisper untuk VO ini). Lapis 1: caption narasi
// bawah, maks 28 karakter per kelompok. Lapis 2: KEYWORDS kinetik besar.
// HUD timer: "0:10" normal, hitung mundur saat mengulang, merah "0:01"
// di beat 6 (pengulangan terakhir).
export type CapSeg = { text: string; yellow: boolean };
export type Caption = { start: number; end: number; segs: CapSeg[] };

// Teks narasi per beat (harus sama persis dengan naskah.txt).
export const BEAT_TEXTS: { start: number; end: number; text: string }[] = [
  { start: 0.0, end: 12.7, text: "Di desaku, semua anak dapat kekuatan super pas ulang tahun kesepuluh. Dito bisa terbang. Sari bisa mengangkat motor. Aku? Aku cuma bisa mengulang sepuluh detik terakhir." },
  { start: 12.7, end: 22.5, text: "Mereka menertawakanku di lapangan. Kekuatanmu cuma buat ngulang jatuh dari sepeda, kata mereka. Aku diam saja. Biar mereka tertawa dulu." },
  { start: 22.5, end: 35.7, text: "Hari pertama, aku jatuh dari sepeda di jalan batu. Lututku berdarah. Aku menarik napas. Sepuluh, sembilan... dan BRUK! Aku kembali ke atas sepeda. Tidak ada yang lihat." },
  { start: 35.7, end: 46.4, text: "Siangnya, mangkuk seblak Tante Mira tumpah ke tanganku. Panas! Aku mengulang sepuluh detik, dan menangkap mangkuk itu sebelum jatuh. Tante Mira melongo." },
  { start: 46.4, end: 57.2, text: "Sorenya, soang Pak RT mengejarku sampai ke kebun. Paruhnya sudah dekat. Aku mengulang lagi. Kali ini aku lari duluan, sebelum dia datang." },
  { start: 57.2, end: 76.7, text: "Malamnya, warung Tante Mira terbakar. Api sudah sampai ke atap. Semua orang berteriak. Tapi Tante Mira masih di dalam! Tinggal satu pengulangan terakhir. Aku menutup mata. Sepuluh detik. Aku berlari masuk, menarik tangannya, dan kami keluar sebelum atap itu runtuh." },
  { start: 76.7, end: 95.7, text: "Besoknya, seluruh desa memanggilku pahlawan. Dito yang bisa terbang saja kalah cepat dariku... sepuluh detik. Tapi ada satu yang aneh. Sejak malam itu, bayanganku selalu tertinggal sepuluh detik di belakangku. Ke mana pun aku pergi, dia baru menyusul kemudian." },
];

export const BEAT_WORDS: string[][] = BEAT_TEXTS.map((b) => b.text.split(" "));
// Waktu mulai kata ke-i di beat b (seragam per kata di dalam beat).
export const wordStart = (beat: number, wi: number): number => {
  const b = BEAT_TEXTS[beat];
  const n = BEAT_WORDS[beat].length;
  return b.start + ((b.end - b.start) * wi) / n;
};
export const wordEnd = (beat: number, wi: number): number => {
  const b = BEAT_TEXTS[beat];
  const n = BEAT_WORDS[beat].length;
  return b.start + ((b.end - b.start) * (wi + 1)) / n;
};

const YELLOW = new Set([
  "desaku,", "kekuatan", "super", "terbang.", "motor.", "sepuluh", "detik",
  "lapangan.", "Kekuatanmu", "sepeda,", "tertawa", "sepeda", "batu.",
  "Lututku", "BRUK!", "seblak", "Mira", "Panas!", "melongo.", "soang",
  "kebun.", "Paruhnya", "lari", "terbakar.", "Api", "atap.", "dalam!",
  "terakhir.", "runtuh.", "pahlawan.", "Dito", "bayanganku", "tertinggal",
]);

function buildCaptions(): Caption[] {
  const out: Caption[] = [];
  BEAT_TEXTS.forEach((b, bi) => {
    const words = BEAT_WORDS[bi];
    const n = words.length;
    let i = 0;
    while (i < n) {
      // Kelompok kata berurutan, total <= 28 karakter (termasuk spasi).
      let j = i;
      let len = 0;
      while (j < n) {
        const add = (j === i ? 0 : 1) + words[j].length;
        if (len + add > 28) break;
        len += add;
        j++;
      }
      if (j === i) j = i + 1; // satu kata > 28 karakter (tidak terjadi)
      const segs: CapSeg[] = words.slice(i, j).map((w, k) => ({
        text: (k === 0 ? "" : " ") + w,
        yellow: YELLOW.has(w),
      }));
      out.push({ start: wordStart(bi, i), end: wordEnd(bi, j - 1), segs });
      i = j;
    }
  });
  return out;
}

export const CAPTIONS: Caption[] = buildCaptions();

export const captionAt = (t: number): Caption | null => {
  for (const c of CAPTIONS) if (t >= c.start && t < c.end) return c;
  return null;
};

export type Keyword = { start: number; end: number; text: string; top?: number };
// top = posisi vertikal keyword (fraksi tinggi layar, default 0,42 =
// tengah). TERTAWA / PANAS! / PAHLAWAN di 0,24 (di atas kepala — keyword
// tengah menutupi wajah Aldi, r2/r4).
export const KEYWORDS: Keyword[] = [
  { start: 9.7, end: 12.7, text: "SEPULUH DETIK" },
  { start: 19.5, end: 22.5, text: "TERTAWA", top: 0.24 },
  { start: 31.5, end: 34.5, text: "BRUK!" },
  { start: 39.1, end: 42.1, text: "PANAS!", top: 0.24 },
  { start: 46.9, end: 49.9, text: "SOANG!" },
  { start: 59.2, end: 62.2, text: "TERBAKAR!" },
  { start: 78.6, end: 81.6, text: "PAHLAWAN", top: 0.24 },
];

export const keywordAt = (t: number): Keyword | null => {
  for (const k of KEYWORDS) if (t >= k.start && t < k.end) return k;
  return null;
};

// Jendela kilau biru (pengulangan): [mulai, selesai] detik.
export const REWIND_WINDOWS: [number, number][] = [
  [30.8, 32.4], // beat 3: kembali ke atas sepeda
  [41.6, 43.2], // beat 4: menangkap mangkuk
  [54.4, 56.0], // beat 5: lari duluan
  [74.0, 76.7], // beat 6: keluar sebelum atap runtuh (kilau besar)
];
export const inRewind = (t: number): number => {
  for (const [s, e] of REWIND_WINDOWS) {
    if (t >= s && t < e) {
      const u = (t - s) / (e - s);
      return u < 0.25 ? u / 0.25 : 1 - (u - 0.25) / 0.75; // naik cepat, turun pelan
    }
  }
  return 0;
};

// HUD timer kiri atas. Hitung mundur 0:10 -> 0:00 selama jendela ulang
// beat 3/4/5; merah "0:01" sepanjang beat 6.
export const timerAt = (t: number): { text: string; red: boolean } => {
  if (t >= 57.2 && t < 76.7) return { text: "0:01", red: true };
  const counts: [number, number][] = [[29.5, 32.5], [41.0, 44.0], [53.0, 56.0]];
  for (const [s, e] of counts) {
    if (t >= s && t < e) {
      const left = Math.max(0, Math.ceil(10 - ((t - s) / (e - s)) * 10));
      return { text: `0:${String(left).padStart(2, "0")}`, red: false };
    }
  }
  return { text: "0:10", red: false };
};
