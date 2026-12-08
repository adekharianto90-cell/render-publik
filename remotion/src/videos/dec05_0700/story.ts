// Dec05_0700 — "Kenapa Embun Pagi Selalu Muncul di Daun, Padahal Semalam Tidak Hujan? #viral"
// Slot Sabtu 5 Desember 2026, 07:00 WIB, channel @qennanmusic (KV ID 55).
// FINAL — TOTAL 103 dtk = 3090 frame, 1080x1920, 30 fps.
// VO Bodi asli: vo_0700.wav 100,79 dtk, span kata 0,00-100,44 dtk,
// ekor senyap 2,56 dtk. SCENE_STARTS + captions + beats dari word
// timings ASLI (vo_words_5des_0700_corrected.json, 221 kata).
// VO di repo hanya placeholder bisu public/vo-dec05-0700.mp3; VO asli
// di-mux belakangan.
// Gaya hibrida 2 Des: karakter flat RianShort (kepala bulat besar, badan
// kecil, mata titik, outline hitam tebal, warna flat, mulut tertutup tanpa
// lip-sync); lingkungan lebih realistis bertekstur + depth fg/mg/bg
// (panduan RibutApaSih); kamera ganti tiap beat; hard cut; caption dua
// lapis (narasi bawah di kotak hitam semi-transparan, maks 28 karakter;
// kata kunci kinetik BESAR 3,0 dtk).
// Karakter: SINTA (anak 9 thn, kaos pink, skala 0,75) +
// PAK TARNO (petani cabai 58 thn, kemeja hijau, caping). Dunia: kebun
// cabai di tepi sawah, pagi setelah malam cerah — bedengan cabai +
// DAUN CABAI HERO (pusat cerita) di (0.3, 1.0, -1.8), rumput berembun,
// tanah kering di bawahnya, saung, papan nama "KEBUN CABAI PAK TARNO",
// sawah + pohon kelapa + pisang, langit malam berbintang (adegan 5),
// diagram kondensasi (adegan 7), mobil + jendela berembun (adegan 8),
// matahari terbit (adegan 9, spektakuler).
// Cahaya pagi terang hangat berubah per babak: embun dingin (adegan 1-2)
// -> cerah (3-4) -> malam berbintang lalu cerah (5) -> cerah (6) ->
// emas (7-8) -> terik berkilau (9, spektakuler) -> hangat (10),
// dip 8 frame di tiap batas pergantian.
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-dec05-0700-heads.mjs). TIDAK ADA over-shoulder shot.
// Momen spektakuler adegan 9: matahari terbit, ~80 tetesan embun +
// ~80 kilau berkilauan serempak di seluruh kebun.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 3090;
export const DEC05_0700_FRAMES = TOTAL;

// start_frame tiap adegan dari beats_0700.json (FINAL, timings VO asli):
// adegan 1: 0, 2: 337, 3: 670, 4: 826, 5: 1007, 6: 1426, 7: 1849,
// 8: 2081, 9: 2518, 10: 2914.
export const SCENE_STARTS = [0, 337, 670, 826, 1007, 1426, 1849, 2081, 2518, 2914];
export const SCENE_FRAMES = [337, 333, 156, 181, 419, 423, 232, 437, 396, 176];

export type PropKind = "none" | "papan" | "diagram" | "ember";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "embun" | "cerah" | "emas" | "terik" | "hangat" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // sinta | tarno
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | celup | petik
  scale?: number; // Sinta anak 9 thn -> 0,75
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

// Daun cabai hero di (0.3, 1.0, -1.8), miring ~20 derajat ke arah kamera;
// tetesan embun menempel di permukaannya.
// Sinta di kiri kebun (x ~ -1), Pak Tarno di kanan dekat saung (x ~ +2).
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Embun Pagi Selalu Muncul di Daun, Padahal Semalam Tidak Hujan? #viral",
  voFile: "vo-dec05-0700.mp3",
  scenes: [
    {
      id: 1, name: "hook: pagi di kebun cabai; Sinta heran, daun basah berkilau", light: "embun",
      chars: [
        { key: "sinta", x: -1.3, z: 0.6, ry: -0.3, expr: "worried", action: "point", scale: 0.75 },
        { key: "tarno", x: 1.8, z: -0.8, ry: 0.4, expr: "smile", action: "idle" },
      ],
      prop: "papan", propState: "tampil",
      cam: { pos: [0, 3.0, 13.0], target: [0, 1.2, -2.5], push: 0.05, noPush: true },
      shots: [
        { pos: [0, 3.0, 13.0], target: [0, 1.2, -2.5], push: 0.05, noPush: true },
        { pos: [-4.5, 2.2, 8.0], target: [0.3, 1.0, -1.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 2, name: "daun cabai basah titik-titik air seperti kaca; Sinta kira ada yang menyiram", light: "embun",
      chars: [
        { key: "sinta", x: -0.9, z: 0.2, ry: -0.2, expr: "suspicious", action: "leanIn", scale: 0.75 },
        { key: "tarno", x: 1.9, z: -0.9, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.6, 1.6, 2.6], target: [0.3, 1.0, -1.8], push: 0.05 },
      shots: [
        { pos: [0.6, 1.6, 2.6], target: [0.3, 1.0, -1.8], push: 0.05 },
        { pos: [0.2, 1.5, 4.2], target: [-0.5, 1.0, -0.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 3, name: "Pak Tarno tersenyum; coba perhatikan baik-baik", light: "cerah",
      chars: [
        { key: "sinta", x: -0.6, z: 0.4, ry: -0.2, expr: "calm", action: "leanIn", scale: 0.75 },
        { key: "tarno", x: 1.8, z: -0.8, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // r1: Tarno keluar frame kanan di shot 0, Sinta terlalu besar;
      // shot 2 Tarno tersembunyi di balik daun hero -> kamera ditarik
      // mundur + shot 2 dipindah ke kiri depan
      cam: { pos: [-1.2, 2.0, 6.0], target: [0.6, 1.0, -0.4], push: 0.05, noPush: true },
      shots: [
        { pos: [-1.2, 2.0, 6.0], target: [0.6, 1.0, -0.4], push: 0.05, noPush: true },
        { pos: [-3.2, 2.4, 6.8], target: [0.8, 1.0, -0.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 4, name: "Pertama: air hanya di daun dan rumput, tanah tetap kering", light: "cerah",
      chars: [
        { key: "sinta", x: -0.5, z: 0.5, ry: -0.2, expr: "smile", action: "point", scale: 0.75 },
        { key: "tarno", x: 2.0, z: -0.9, ry: 0.4, expr: "smile", action: "nod" },
      ],
      prop: "none", propState: "tampil",
      // r1: kedua shot close-up daun saja, karakter tidak terlihat ->
      // kamera ditarik mundur jadi medium (Sinta + daun + tanah kering).
      // r2: Tarno tidak pernah muncul di adegan 4 (single shot, 181f) ->
      // kamera ditarik mundur lagi supaya Tarno masuk frame kanan
      cam: { pos: [0.2, 2.2, 6.5], target: [0.6, 0.9, -0.6], push: 0.05, noPush: true },
      shots: [
        { pos: [0.2, 2.2, 6.5], target: [0.6, 0.9, -0.6], push: 0.05, noPush: true },
        { pos: [3.6, 2.0, 5.0], target: [0.3, 0.9, -0.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 5, name: "Kedua + Ketiga: malam cerah tenang berbintang; matahari naik, embun menghilang", light: "malam",
      chars: [
        { key: "sinta", x: -0.7, z: 0.3, ry: -0.2, expr: "worried", action: "leanIn", scale: 0.75 },
        // Tarno digeser kiri (r1: caping mepet huruf DIJEMPUT CAHAYA f1380)
        { key: "tarno", x: 1.7, z: -0.9, ry: 0.4, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // shot 0 = malam berbintang (wide, bulan + bintang); shot 1 =
      // pagi cerah (embun menguap). Cahaya beralih di tengah adegan
      // (u 0,44, tepat di awal kalimat 9 "Ketiga") — lihat butini.ts.
      cam: { pos: [0, 2.8, 9.5], target: [0, 1.5, -3.0], push: 0.05, noPush: true },
      shots: [
        { pos: [0, 2.8, 9.5], target: [0, 1.5, -3.0], push: 0.05, noPush: true },
        { pos: [-1.8, 1.5, 2.5], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 6, name: "Sinta menyentuh daun, tetesan jatuh; daun melepas panas, uap mengembun", light: "cerah",
      chars: [
        { key: "sinta", x: -0.8, z: 0.3, ry: -0.2, expr: "suspicious", action: "celup", scale: 0.75 },
        { key: "tarno", x: 1.9, z: -0.9, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // r1: kedua shot close-up daun saja, Sinta tidak terlihat menyentuh
      // daun -> kamera ditarik mundur jadi medium (Sinta + daun).
      // r2: Sinta terpotong di tepi kiri shot 2 -> shot 2 dipindah ke
      // depan (lebih frontal, Sinta masuk frame)
      cam: { pos: [0.8, 1.9, 4.6], target: [-0.2, 1.0, -1.2], push: 0.05, noPush: true },
      shots: [
        { pos: [0.8, 1.9, 4.6], target: [-0.2, 1.0, -1.2], push: 0.05, noPush: true },
        { pos: [2.2, 2.0, 5.2], target: [-0.3, 1.0, -1.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "TWIST: kondensasi + titik embun (diagram papan)", light: "emas",
      chars: [
        { key: "sinta", x: -1.6, z: 0.2, ry: -0.2, expr: "smile", action: "point", scale: 0.75 },
        { key: "tarno", x: 1.9, z: -0.9, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "diagram", propState: "tampil",
      // papan diagram harus TERBACA UTUH di shot lebar: kamera mundur
      // + noPush supaya tepi papan tidak terpotong di akhir shot
      cam: { pos: [0, 2.8, 9.5], target: [0, 1.3, -3.0], push: 0.05, noPush: true },
      shots: [
        { pos: [0, 2.8, 9.5], target: [0, 1.3, -3.0], push: 0.05, noPush: true },
        { pos: [-2.6, 1.8, 5.5], target: [0, 1.2, -2.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 8, name: "embun di kaca mobil dan jendela; memberi minum tanaman kecil", light: "emas",
      chars: [
        { key: "sinta", x: -0.7, z: 0.5, ry: -0.3, expr: "smile", action: "point", scale: 0.75 },
        { key: "tarno", x: 1.4, z: -1.2, ry: 0.4, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      // r1: mobil terpotong di tepi kanan shot 0, jendela tertutup daun
      // hero; shot 2 tidak menampilkan satu pun prop -> kamera shot 0
      // ditarik mundur + target ke mobil; shot 2 membidik dinding/jendela
      // (dinding dipindah ke kiri, lihat butini.ts)
      cam: { pos: [1.2, 3.2, 12.0], target: [1.6, 0.5, 0.8], push: 0.05, noPush: true },
      shots: [
        { pos: [1.2, 3.2, 12.0], target: [1.6, 0.5, 0.8], push: 0.05, noPush: true },
        // r2: dinding dipindah ke (-2,6,-3,2) -> target ikut ke jendela
        { pos: [-2.6, 2.0, 5.5], target: [-2.4, 1.0, -3.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 9, name: "SPEKTAKULER: matahari terbit, kebun berkilau seperti ditaburi permata", light: "terik",
      chars: [
        // Sinta digeser mundur + kiri supaya kepala naik jelas di atas
        // pita kata kunci PERMATA (puncak f2870, shot 1); Tarno kiri
        // supaya caping tidak terpotong di tepi kanan — pelajaran Dec04.
        // r1: PERMATA menutupi wajah Sinta + caping Tarno -> Sinta geser
        // lagi ke kiri + kamera shot 2 lebih menunduk (target y -0,6)
        { key: "sinta", x: -1.3, z: -1.3, ry: -0.3, expr: "shock", action: "leanIn", scale: 0.75 },
        { key: "tarno", x: 1.6, z: -0.9, ry: 0.4, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      // shot 0 + shot 1 menunduk ke daun (target y rendah) supaya kepala
      // karakter naik di atas pita kata kunci PERMATA — pelajaran Dec04.
      cam: { pos: [0, 4.6, 7.5], target: [0.3, 0.2, -1.5], push: 0.05, noPush: true },
      shots: [
        { pos: [0, 4.6, 7.5], target: [0.3, 0.2, -1.5], push: 0.05, noPush: true },
        { pos: [0.5, 5.6, 6.0], target: [0.3, -0.6, -1.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 10, name: "pertanyaan komentar: daun apa yang paling banyak embunnya?", light: "hangat",
      chars: [
        { key: "sinta", x: 0.2, z: 0.6, ry: 0, expr: "smile", action: "wave", scale: 0.75 },
        { key: "tarno", x: 2.0, z: -0.8, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // kamera dinaikkan supaya wajah naik di atas pita KOMENTAR
      // (jendela 97.12-100.12 dtk, f2914-3004, seluruhnya shot 0).
      // r1: wajah Sinta mepet tepi atas huruf KOMENTAR -> target y -0,3
      cam: { pos: [0.6, 3.0, 6.0], target: [1.1, -0.3, 0.0], push: 0.05, noPush: true },
      shots: [
        { pos: [0.6, 3.0, 6.0], target: [1.1, -0.3, 0.0], push: 0.05, noPush: true },
        { pos: [-2.4, 1.8, 5.0], target: [0.8, 0.9, -0.2], push: 0.05, noPush: true },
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
