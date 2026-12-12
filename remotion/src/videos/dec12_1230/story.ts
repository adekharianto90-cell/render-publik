// Dec12_1230 — "Kenapa Burung Makan Cabai Tidak Kepedasan, Padahal
// Manusia Sampai Berkeringat? #viral"
// Slot 12:30 Sabtu 12 Desember 2026, channel @qennanmusic.
// FINAL — TOTAL 3075 frame = 102.5 dtk (VO Bodi asli 98.80 dtk, span kata 0.00-98.80 dtk).
// VO di repo hanya placeholder bisu public/vo-dec12-1230.mp3; VO asli
// di-mux belakangan. Karakter flat RianChar; kebun cabai berbedeng
// bertekstur fg/mg/bg; kamera multi-shot hard cut + push-in pelan;
// caption dua lapis maks 28 karakter + kata kunci kinetik BESAR.
// Karakter: BU SARI (kebaya hijau, pemilik kebun) + PAK HADI (kemeja
// biru, caping) + ANAK 1 & 2 + GURU SAINS (kemeja putih, papan reseptor).
// Dunia: POHON CABAI RAWIT UTAMA tetap di (-0,5, 0, -2,0) — daun hijau
// runcing + buah cabai merah memanjang menggantung; burung kutilang
// (badan, sayap, ekor panjang, jambul) mematuk cabai; bedeng cabai,
// rumah kampung, pagar bambu, jalan batu, pohon mangga/jambu, rumput
// helai. Cahaya: pagi (S1-2, S6 matahari terbit) -> siang terik
// (S3-4, S7-9) -> sore keemasan (S5, S10-11) -> malam tidak dipakai
// karena cerita siang; S6 fajar keemasan spektakuler 20 burung.
// SPEKTAKULER: zoom reseptor — capsaicin menyala di reseptor manusia,
// memantul di reseptor burung (S8-9) + biji tersebar tumbuh (S9-10).
// ANTI-TEMBUS >= 1,40 m (scripts/audit-dec12-1230.ts). Tanpa over-shoulder.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 3075;
export const DEC12_1230_FRAMES = TOTAL;

// start_frame tiap adegan dari vo_words_12des_1230.json (FINAL):
// adegan 1: 1: 0, 2: 301, 3: 517, 4: 660,
// 5: 1005, 6: 1164, 7: 1393, 8: 1548,
// 9: 1951, 10: 2291, 11: 2498.
export const SCENE_STARTS = [0, 301, 517, 660, 1005, 1164, 1393, 1548, 1951, 2291, 2498];
export const SCENE_FRAMES = [279, 191, 117, 319, 138, 204, 141, 387, 323, 182, 577];

export type PropKind = "none" | "papan" | "jaring" | "tes" | "tumbuk";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string;
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string;
  scale?: number;
  sit?: boolean;
};
export type CamDef = { pos: [number, number, number]; target: [number, number, number]; push?: number; noPush?: boolean };
export type SceneDef = {
  id: number;
  name: string;
  light: LightKind;
  chars: CharSpec[];
  prop: PropKind;
  propState: PropState;
  cam: CamDef;
  shots?: CamDef[];
  multi?: boolean;
};

const WIDE: CamDef = { pos: [-0.2, 2.6, 11.8], target: [-0.8, 1.35, -2.0], push: 0.05 };
const WIDE_L: CamDef = { pos: [-0.9, 2.6, 11.5], target: [-0.9, 1.35, -2.0], push: 0.05 };
const CLOSE_BIRD: CamDef = { pos: [-2.0, 1.9, 0.8], target: [-0.5, 1.25, -2.0], push: 0.06 };
const CLOSE_BIRD2: CamDef = { pos: [-2.0, 1.85, 0.35], target: [-0.4, 1.4, -2.0], push: 0.06 };
const MED_HADI: CamDef = { pos: [2.4, 1.8, 4.9], target: [0.8, 1.05, 0.5], push: 0.05 };
const MED_SARI: CamDef = { pos: [-4.2, 1.9, 5.2], target: [-2.8, 1.1, 1.0], push: 0.05 };
const MED_GURU: CamDef = { pos: [3.4, 1.9, 4.4], target: [2.7, 1.15, -0.8], push: 0.05 };
const CLOSE_BOARD: CamDef = { pos: [6.0, 1.7, 2.7], target: [3.7, 1.25, -0.9], push: 0.06 };
const MED_ANAK: CamDef = { pos: [-0.8, 2.2, 10.8], target: [-0.8, 1.0, 0.8], push: 0.05 };

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Burung Makan Cabai Tidak Kepedasan, Padahal Manusia Sampai Berkeringat? #viral",
  voFile: "vo-dec12-1230.mp3",
  scenes: [
    {
      id: 1, name: "pagi: Kampung Tegalrejo; kutilang hinggap mematuk cabai merah Bu Sari", light: "pagi",
      chars: [
        { key: "sari", x: -2.8, z: 1.0, ry: 0, expr: "shock", action: "point" },
        { key: "hadi", x: 0.8, z: 0.5, ry: 0, expr: "calm", action: "idle" },
        { key: "anak1", x: -1.6, z: 1.8, ry: 0, expr: "calm", action: "idle", scale: 0.7 },
      ],
      prop: "none", propState: "tampil", cam: WIDE_L, multi: true,
      shots: [
        WIDE_L, // WIDE kebun cabai pagi, warga geleng-geleng
        CLOSE_BIRD, // CLOSE kutilang hinggap di pohon cabai utama
        CLOSE_BIRD2, // EXTREME CLOSE paruh mematuk cabai merah
        MED_SARI, // MEDIUM Bu Sari menunjuk pohonnya
      ],
    },
    {
      id: 2, name: "pagi: satu burung lima cabai; manusia satu saja berkeringat", light: "pagi",
      chars: [
        { key: "hadi", x: 0.8, z: 0.5, ry: 0, expr: "shock", action: "leanIn" },
        { key: "sari", x: -2.8, z: 1.0, ry: 0, expr: "worried", action: "idle" },
      ],
      prop: "none", propState: "tampil", cam: CLOSE_BIRD, multi: true,
      shots: [
        CLOSE_BIRD, // CLOSE burung makan — kata kunci LIMA CABAI (f346-436), tanpa wajah
        CLOSE_BIRD2, // CLOSE paruh + cabai merah (masih jendela keyword)
        { pos: [0.9, 1.9, 0.6], target: [-0.5, 1.3, -2.0], push: 0.06 }, // CLOSE kanan lima cabai di ranting
      ],
    },
    {
      id: 3, name: "siang terik: Pak Hadi mencoba cabai yang sama, mencari air minum", light: "siang",
      chars: [
        { key: "hadi", x: 0.8, z: 0.5, ry: 0, expr: "shock", action: "wave" },
        { key: "sari", x: -2.8, z: 1.0, ry: 0, expr: "smile", action: "idle" },
      ],
      prop: "none", propState: "tampil", cam: MED_HADI, multi: true,
      shots: [
        MED_HADI, // MEDIUM Pak Hadi kepedasan, gelas air di meja tes (117f = 1 shot)
      ],
    },
    {
      id: 4, name: "siang: anak-anak tes cabai hijau vs merah; cabai tumbuk + biji jagung", light: "siang",
      chars: [
        { key: "anak1", x: -2.5, z: 1.1, ry: 0, expr: "smile", action: "point", scale: 0.7 },
        { key: "anak2", x: 0.9, z: 1.3, ry: 0, expr: "smile", action: "idle", scale: 0.7 },
      ],
      prop: "tes", propState: "tampil", cam: MED_ANAK, multi: true,
      shots: [
        MED_ANAK, // MEDIUM anak-anak menaruh dua mangkuk cabai
        { pos: [0.7, 1.8, 3.3], target: [-0.9, 0.7, 0.6], push: 0.06 }, // CLOSE mangkuk hijau vs merah
        CLOSE_BIRD, // CLOSE burung memilih yang merah
        { pos: [0.7, 1.8, 3.3], target: [-0.9, 0.7, 0.6], push: 0.06 }, // CLOSE lumpang cabai tumbuk + jagung
        CLOSE_BIRD2, // CLOSE burung makan tenang
      ],
    },
    {
      id: 5, name: "sore: Bu Sari ingin menebang; panen seminggu berkurang separuh", light: "sore",
      chars: [
        { key: "sari", x: -2.8, z: 1.0, ry: 0, expr: "sad", action: "armsCrossed" },
        { key: "hadi", x: 0.8, z: 0.5, ry: 0, expr: "worried", action: "shakeHead" },
      ],
      prop: "none", propState: "tampil", cam: MED_SARI, multi: true,
      shots: [
        MED_SARI, // MEDIUM Bu Sari sedih, keranjang panen separuh
        { pos: [-0.6, 2.6, 11.0], target: [-0.9, 1.35, -1.5], push: 0.05 }, // WIDE pohon cabai sore
      ],
    },
    {
      id: 6, name: "fajar SPEKTAKULER: dua puluh burung datang saat matahari terbit, pohon bergoyang", light: "pagi",
      chars: [
        { key: "sari", x: -2.8, z: 1.0, ry: 0, expr: "shock", action: "point" },
        { key: "hadi", x: 0.8, z: 0.5, ry: 0, expr: "shock", action: "leanIn" },
        { key: "anak1", x: -1.6, z: 1.8, ry: 0, expr: "shock", action: "point", scale: 0.7 },
        { key: "anak2", x: -0.2, z: 2.2, ry: 0, expr: "shock", action: "wave", scale: 0.7 },
      ],
      prop: "none", propState: "tampil", cam: CLOSE_BIRD, multi: true,
      shots: [
        CLOSE_BIRD, // CLOSE kawanan di pohon utama — kata kunci DUA PULUH BURUNG, tanpa wajah
        { pos: [-0.4, 2.7, 11.5], target: [-0.6, 2.1, -0.5], push: 0.05 }, // WIDE fajar, 20 burung + warga
        CLOSE_BIRD2, // CLOSE pohon bergoyang diguncang kawanan
      ],
    },
    {
      id: 7, name: "siang: warga mengira lidah burung mati rasa atau kebal", light: "siang",
      chars: [
        { key: "hadi", x: 0.8, z: 0.5, ry: 0, expr: "suspicious", action: "armsCrossed" },
        { key: "sari", x: -2.8, z: 1.0, ry: 0, expr: "worried", action: "idle" },
        { key: "anak1", x: -1.6, z: 1.8, ry: 0, expr: "calm", action: "idle", scale: 0.7 },
      ],
      prop: "none", propState: "tampil", cam: WIDE, multi: true,
      shots: [
        WIDE, // WIDE warga berkumpul menatap pohon cabai
        MED_HADI, // MEDIUM Pak Hadi curiga lidah burung mati rasa (141f = 2 shot)
      ],
    },
    {
      id: 8, name: "siang SPEKTAKULER: guru sains, sinyal panas palsu, capsaicin menyalakan reseptor manusia", light: "siang",
      chars: [
        { key: "guru", x: 2.2, z: -0.6, ry: 0, expr: "calm", action: "point" },
        { key: "hadi", x: 0.8, z: 0.5, ry: 0, expr: "calm", action: "nod" },
        { key: "sari", x: -2.8, z: 1.0, ry: 0, expr: "calm", action: "idle" },
      ],
      prop: "papan", propState: "tampil", cam: MED_GURU, multi: true,
      shots: [
        MED_GURU, // MEDIUM guru sains datang menunjuk papan reseptor
        { pos: [1.5, 2.0, 7.8], target: [1.5, 0.75, -0.2], push: 0.05 }, // TWO-SHOT guru + Hadi
        CLOSE_BOARD, // CLOSE papan: reseptor manusia menyala — kata kunci SINYAL PANAS PALSU
        CLOSE_BOARD, // CLOSE molekul capsaicin menempel (push lebih dalam via shot sama)
        MED_HADI, // MEDIUM otak merasa terbakar — Pak Hadi kipas-kipas
      ],
    },
    {
      id: 9, name: "siang SPEKTAKULER: reseptor burung berbeda, capsaicin memantul; biji dibuang jauh", light: "siang",
      chars: [
        { key: "guru", x: 2.2, z: -0.6, ry: 0, expr: "smile", action: "point" },
        { key: "hadi", x: 0.8, z: 0.5, ry: 0, expr: "smile", action: "nod" },
        { key: "sari", x: -2.8, z: 1.0, ry: 0, expr: "smile", action: "idle" },
      ],
      prop: "papan", propState: "tampil", cam: CLOSE_BOARD, multi: true,
      shots: [
        CLOSE_BOARD, // CLOSE reseptor burung di papan, molekul memantul
        CLOSE_BIRD2, // CLOSE burung menelan biji utuh
        { pos: [0.4, 2.7, 12.2], target: [0.0, 1.4, -2.0], push: 0.05 }, // WIDE biji tersebar jauh, tunas baru
        CLOSE_BIRD, // CLOSE burung terbang membawa biji
      ],
    },
    {
      id: 10, name: "sore: mamalia menghancurkan biji; cabai memilih burung sebagai kurir", light: "sore",
      chars: [
        { key: "guru", x: 2.2, z: -0.6, ry: 0, expr: "smile", action: "point" },
        { key: "sari", x: -2.8, z: 1.0, ry: 0, expr: "smile", action: "nod" },
        { key: "hadi", x: 0.8, z: 0.5, ry: 0, expr: "smile", action: "idle" },
      ],
      prop: "papan", propState: "tampil", cam: MED_GURU, multi: true,
      shots: [
        MED_GURU, // MEDIUM guru menjelaskan mamalia vs burung
        { pos: [0.7, 1.8, 3.3], target: [-0.9, 0.7, 0.6], push: 0.06 }, // CLOSE biji hancur vs biji utuh di mangkuk
        CLOSE_BIRD, // CLOSE burung kurir terbang — kata kunci BURUNG JADI KURIR, tanpa wajah
      ],
    },
    {
      id: 11, name: "penutup sore: jaring sebagian pohon, sisanya untuk burung; moral + pertanyaan", light: "sore",
      chars: [
        { key: "sari", x: -2.8, z: 1.0, ry: 0, expr: "smile", action: "petik" },
        { key: "hadi", x: 0.8, z: 0.5, ry: 0, expr: "smile", action: "wave" },
        { key: "anak1", x: -1.6, z: 1.8, ry: 0, expr: "smile", action: "wave", scale: 0.7 },
        { key: "anak2", x: -0.2, z: 2.2, ry: 0, expr: "smile", action: "wave", scale: 0.7 },
      ],
      prop: "jaring", propState: "tampil", cam: MED_SARI, multi: true,
      shots: [
        { pos: [-0.6, 2.7, 12.5], target: [-0.9, 2.15, -1.0], push: 0.05 }, // WIDE jaring sebagian pohon (keyword berlanjut, kepala di bawah pita)
        MED_SARI, // MEDIUM Bu Sari memasang jaring
        CLOSE_BIRD, // CLOSE burung makan di bagian bebas
        { pos: [2.6, 1.8, 4.0], target: [0.8, 1.1, 0.5], push: 0.05 }, // MEDIUM Pak Hadi menyapa penonton (pertanyaan)
        WIDE, // WIDE penutup semua melambai
        CLOSE_BIRD2, // CLOSE kutilang + cabai merah penutup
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
