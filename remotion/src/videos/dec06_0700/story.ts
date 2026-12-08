// Dec06_0700 — "Kenapa Bayanganmu Pagi Ini Panjang Sekali, Padahal Siang Nanti Jadi Pendek? #viral"
// Slot Minggu 6 Desember 2026, 07:00 WIB, channel @qennanmusic (KV ID 58).
// FINAL — TOTAL 105 dtk = 3150 frame, 1080x1920, 30 fps.
// VO Bodi asli: vo_0700.wav 102,57 dtk, span kata 0,00-102,16 dtk,
// ekor senyap 2,84 dtk. SCENE_STARTS + captions + beats dari word
// timings ASLI (vo_words_6des_0700_corrected.json, 221 kata).
// VO di repo hanya placeholder bisu public/vo-dec06-0700.mp3; VO asli
// di-mux belakangan.
// Gaya hibrida 2 Des: karakter flat RianShort (kepala bulat besar, badan
// kecil, mata titik, outline hitam tebal, warna flat, mulut tertutup tanpa
// lip-sync); lingkungan lebih realistis bertekstur + depth fg/mg/bg
// (panduan RibutApaSih); kamera live-action multi-shot (SEMUA shot
// non-risky, potong tiap ~2-4 dtk, hard cut); caption dua lapis (narasi
// bawah di kotak hitam semi-transparan, maks 28 karakter; kata kunci
// kinetik BESAR 3,0 dtk).
// Karakter: NARA (anak 10 thn, kaos putih, skala 0,75) +
// KAKEK KARSO (pensiunan guru 66 thn, kemeja batik cokelat, sarung,
// caping). Dunia: lapangan desa berumput, pagar bambu, pohon kelapa,
// matahari terbit di timur — BAYANGAN PANJANG Nara di tanah adalah
// prop kunci (menempel di tanah, tersambung dengan kaki; pagi membentang
// ke barat, siang menempel pendek, sore memanjang ke timur).
// Cahaya berubah per babak: pagi keemasan (1) -> siang terang tegak (2)
// -> pagi (3-4) -> siang lalu sore di tengah adegan (5) -> pagi (6) ->
// pagi lalu siang di tengah adegan (7) -> emas (8) -> emas lalu sore di
// tengah adegan (9) -> terik matahari terbit (10, spektakuler) ->
// hangat (11), dip 8 frame di tiap batas pergantian cahaya.
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-dec06-0700-heads.mjs). TIDAK ADA over-shoulder shot.
// Momen spektakuler adegan 10: matahari terbit besar rendah di timur,
// bayangan raksasa Nara membentang ~9 m di lapangan (ujungnya masih di
// dalam pagar, ~7x tinggi tubuhnya).
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 3150;
export const DEC06_0700_FRAMES = TOTAL;

// start_frame tiap adegan dari beats_0700.json (FINAL, timings VO asli):
// adegan 1: 0, 2: 332, 3: 659, 4: 804, 5: 995, 6: 1370, 7: 1609,
// 8: 2012, 9: 2425, 10: 2593, 11: 2978.
export const SCENE_STARTS = [0, 332, 659, 804, 995, 1370, 1609, 2012, 2425, 2593, 2978];
export const SCENE_FRAMES = [332, 327, 145, 191, 375, 239, 403, 413, 168, 385, 172];

export type PropKind = "none" | "papan" | "panah" | "pensil" | "diagram" | "sundial" | "arah";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "pagi" | "siang" | "sore" | "emas" | "terik" | "hangat";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // nara | karso
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | celup | petik
  scale?: number; // Nara anak 10 thn -> 0,75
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
  shots?: CamDef[]; // shots[0] harus sama dengan cam
  multi?: boolean; // live-action: pakai SEMUA shot non-risky, potong tiap ~2-4 dtk
};

// Nara di kiri lapangan (x ~ -1), Kakek Karso di kanan (x ~ +2) — kecuali
// adegan bayangan panjang (1, 4, 6, 10): Nara digeser ke timur (x ~ +1)
// supaya bayangannya yang jatuh ke barat membentang jauh melintasi frame.
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Bayanganmu Pagi Ini Panjang Sekali, Padahal Siang Nanti Jadi Pendek? #viral",
  voFile: "vo-dec06-0700.mp3",
  scenes: [
    {
      id: 1, name: "hook: pagi di lapangan desa; Nara terkejut, bayangan raksasa", light: "pagi",
      chars: [
        { key: "nara", x: 1.2, z: 0.6, ry: -0.3, expr: "shock", action: "point", scale: 0.75 },
        { key: "karso", x: 3.6, z: -0.9, ry: 0.4, expr: "smile", action: "idle" },
      ],
      prop: "papan", propState: "tampil",
      cam: { pos: [0, 3.0, 13.0], target: [0, 1.2, -2.5], push: 0.05, noPush: true },
      multi: true, // 332f -> 5 shot (potong tiap ~66f / 2,2 dtk)
      shots: [
        { pos: [0, 3.0, 13.0], target: [0, 1.2, -2.5], push: 0.05, noPush: true },
        // shot 2 (mulai f66, "berlari ke lapangan desa dan langsung
        // berhenti terkejut" 2.2-4.4 dtk): medium Nara berhenti terkejut.
        // r2: kamera dari timur (Karso di belakang kamera) — di r2 Karso
        // masih mengintip di sudut kanan atas (diagonal FOV).
        { pos: [3.5, 1.5, 3.5], target: [1.2, 1.0, 0.6], push: 0.05, noPush: true },
        // shot 3 (mulai f133, "Bayangannya membentang jauh di atas tanah"
        // 4.4-6.6 dtk): low wide — bayangan panjang melintasi frame.
        // r2: kamera digeser ke timur supaya papan LAPANGAN DESA tidak
        // terpotong di tepi kiri ("AN DESA" di r2).
        { pos: [2.0, 1.6, 5.5], target: [1.8, 0.7, 0.6], push: 0.05, noPush: true },
        // shot 4 (mulai f200, "panjang sekali, seperti bayangan raksasa"
        // 6.6-8.9 dtk): close-up ujung bayangan (kepala bayangan di tanah).
        // r2: kamera dari sisi utara — di r2 batang pisang (-5.6, 1.0)
        // menutupi kepala bayangan.
        { pos: [-3.0, 1.0, -2.0], target: [-5.8, 0.1, 0.6], push: 0.05, noPush: true },
        // shot 5 (mulai f266, "bayangan raksasa" 8.9-11.1 dtk, kata kunci
        // RAKSASA 9.7-12.7): medium-wide Nara + bayangan raksasa, target
        // y -1.2 supaya kepala naik jauh di atas pita kata kunci (r2:
        // wajah lolos tapi margin tipis; kw-check konservatif).
        { pos: [0, 4.5, 10.0], target: [0.5, -1.2, -0.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 2, name: "bayangan siang pendek; Nara kira badannya tumbuh tiap pagi", light: "siang",
      chars: [
        { key: "nara", x: -1.3, z: 0.6, ry: -0.2, expr: "suspicious", action: "leanIn", scale: 0.75 },
        { key: "karso", x: 1.8, z: -0.8, ry: 0.4, expr: "smile", action: "nod" },
      ],
      prop: "none", propState: "tampil",
      // shot 0 menampung puncak RAKSASA (f336, 11.2 dtk): target y -1.2
      // supaya kepala naik jauh di atas pita kata kunci (r2: wajah lolos
      // tapi margin tipis; kw-check konservatif).
      cam: { pos: [0, 4.5, 11.0], target: [0, -1.2, -1.0], push: 0.05, noPush: true },
      multi: true, // 327f -> 5 shot (potong tiap ~65f / 2,2 dtk)
      shots: [
        { pos: [0, 4.5, 11.0], target: [0, -1.2, -1.0], push: 0.05, noPush: true },
        // shot 2 (mulai f397, "Padahal kemarin siang, bayangan yang sama"
        // 13.2-15.4 dtk): medium Nara, bayangan pendek di bawah kaki.
        { pos: [-0.5, 1.6, 4.0], target: [-1.3, 0.9, 0.6], push: 0.05, noPush: true },
        // shot 3 (mulai f463, "hanya menempel pendek di bawah kakinya"
        // 15.4-17.6 dtk): close-up kaki + bayangan pendek menempel.
        { pos: [-2.8, 0.9, 2.6], target: [-1.3, 0.15, 0.6], push: 0.05, noPush: true },
        // shot 4 (mulai f528, "Nara mengira badannya tumbuh lebih tinggi"
        // 17.6-19.8 dtk): medium Nara (curiga, menunjuk kakinya).
        { pos: [0.8, 1.7, 3.6], target: [-1.3, 1.0, 0.6], push: 0.05, noPush: true },
        // shot 5 (mulai f594, "lalu menyusut lagi saat siang" 19.8-22 dtk):
        // two-shot Nara + Karso.
        { pos: [0.4, 2.2, 9.5], target: [0.2, 1.0, -0.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 3, name: "Kakek Karso tertawa; coba perhatikan baik-baik", light: "pagi",
      chars: [
        { key: "nara", x: -0.6, z: 0.4, ry: -0.2, expr: "calm", action: "leanIn", scale: 0.75 },
        { key: "karso", x: 1.8, z: -0.8, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [1.0, 1.7, 3.0], target: [1.8, 1.1, -0.8], push: 0.05, noPush: true },
      multi: true, // 145f -> 2 shot (potong f731, ~2,4 dtk)
      shots: [
        { pos: [1.0, 1.7, 3.0], target: [1.8, 1.1, -0.8], push: 0.05, noPush: true },
        // shot 2 (mulai f731, "Katanya, coba perhatikan baik-baik"
        // 24.4-26.8 dtk): two-shot, Karso menunjuk, Nara mendengarkan.
        { pos: [0.6, 2.2, 9.0], target: [0.6, 1.0, -0.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 4, name: "Pertama: bayangan pagi jatuh ke arah barat", light: "pagi",
      chars: [
        { key: "nara", x: 1.2, z: 0.6, ry: -0.3, expr: "smile", action: "point", scale: 0.75 },
        { key: "karso", x: 3.4, z: -0.9, ry: 0.4, expr: "smile", action: "nod" },
      ],
      prop: "none", propState: "tampil", // r2: panah "← BARAT" dihapus —
      // tidak terlihat dari kamera S4 manapun (32-38° di luar sumbu); arah
      // sudah dibawa kata kunci KE BARAT + bayangan ke barat + narasi.
      cam: { pos: [0.5, 2.6, 9.5], target: [1.8, 1.0, -0.5], push: 0.05, noPush: true },
      multi: true, // 191f -> 3 shot (potong tiap ~64f / 2,1 dtk)
      shots: [
        { pos: [0.5, 2.6, 9.5], target: [1.8, 1.0, -0.5], push: 0.05, noPush: true },
        // shot 2 (mulai f868, "bayangan pagi selalu jatuh ke arah barat"
        // 28.9-31.1 dtk, kata kunci KE BARAT 29.7-32.7): medium Nara +
        // bayangan ke barat. r2: target ke Nara langsung — di r2 frame
        // kosong (Nara 21° di luar sumbu). r3: wajah Nara tertutup "KE"
        // selama kata kunci aktif di shot ini (f910) — target y 0,3
        // supaya kepala naik di atas pita.
        { pos: [-0.5, 1.6, 4.0], target: [1.2, 0.3, 0.6], push: 0.05, noPush: true },
        // shot 3 (mulai f931, "berlawanan dengan matahari yang baru
        // terbit di timur" 31.1-33.2 dtk, puncak KE BARAT f936): medium
        // Nara + matahari pagi di kanan atas, target y -1.2 supaya
        // kepala naik jauh di atas pita kata kunci (r2: wajah Nara di
        // balik "KE" — pita 2 baris ±0,175 NDC, bukan ±0,087).
        { pos: [0.5, 4.5, 10.0], target: [1.2, -1.2, -1.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 5, name: "Kedua + Ketiga: makin siang memendek; sore memanjang ke timur", light: "siang",
      chars: [
        { key: "nara", x: -1.0, z: 0.5, ry: -0.2, expr: "worried", action: "leanIn", scale: 0.75 },
        { key: "karso", x: 1.9, z: -0.9, ry: 0.4, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // Cahaya beralih di tengah adegan (u 0,54, tepat di awal kalimat 9
      // "Ketiga" f1197): siang -> sore; bayangan menyusut lalu memanjang
      // ke timur — lihat butini.ts.
      cam: { pos: [0, 3.0, 12.0], target: [0, 0.8, -1.5], push: 0.05, noPush: true },
      multi: true, // 375f -> 5 shot (potong tiap 75f / 2,5 dtk)
      shots: [
        { pos: [0, 3.0, 12.0], target: [0, 0.8, -1.5], push: 0.05, noPush: true },
        // shot 2 (mulai f1070, "semakin siang, bayangan itu makin
        // memendek" 35.7-37.9 dtk): close-up kaki + bayangan menyusut.
        { pos: [-0.5, 1.5, 5.0], target: [-1.0, 0.1, 0.5], push: 0.05, noPush: true },
        // shot 3 (mulai f1145, "dan bergeser, seolah merayap mendekati
        // kaki" 38.2-40.3 dtk): medium Nara memperhatikan bayangannya.
        { pos: [0.6, 1.7, 3.8], target: [-1.0, 0.9, 0.5], push: 0.05, noPush: true },
        // shot 4 (mulai f1220, "Ketiga, sore nanti bayangan akan
        // memanjang lagi" 40.7-42.9 dtk): wide sore, bayangan ke timur.
        { pos: [0, 3.0, 12.0], target: [0, 0.8, -1.5], push: 0.05, noPush: true },
        // shot 5 (mulai f1295, "tapi jatuh ke arah timur" 43.2-45.7 dtk):
        // medium Nara + bayangan panjang ke timur + matahari sore.
        { pos: [2.5, 1.8, 4.5], target: [-1.5, 0.3, 0.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 6, name: "Ternyata bukan badan berubah; matahari bergerak semu, Bumi berputar", light: "pagi",
      chars: [
        { key: "nara", x: 1.0, z: 0.6, ry: -0.3, expr: "suspicious", action: "leanIn", scale: 0.75 },
        { key: "karso", x: 3.2, z: -0.9, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "pensil", propState: "tampil",
      cam: { pos: [0.2, 1.6, 4.0], target: [1.0, 0.7, 0.6], push: 0.05, noPush: true },
      multi: true, // 239f -> 3 shot (potong tiap ~80f / 2,7 dtk)
      shots: [
        { pos: [0.2, 1.6, 4.0], target: [1.0, 0.7, 0.6], push: 0.05, noPush: true },
        // shot 2 (mulai f1450, "Ternyata, bukan badan Nara yang berubah"
        // 48.3-51.0 dtk): close-up pensil penanda di ujung bayangan +
        // jejak langkah kaki Nara.
        { pos: [-3.0, 1.2, 3.0], target: [-5.5, 0.2, 0.6], push: 0.05, noPush: true },
        // shot 3 (mulai f1529, "Mataharilah yang bergerak semu di langit,
        // karena Bumi berputar pada porosnya" 51.0-53.6 dtk, kata kunci
        // BUMI BERPUTAR 51.76-54.76, puncak f1598): medium-wide Karso
        // menunjuk matahari terbit, target y -1.2 supaya kepala naik
        // jauh di atas pita kata kunci (r2: wajah Nara di balik "BUMI").
        { pos: [0.5, 4.5, 10.0], target: [1.5, -1.2, -1.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "TWIST: pagi sinar miring, siang tegak lurus", light: "pagi",
      chars: [
        { key: "nara", x: -1.6, z: 0.2, ry: -0.2, expr: "smile", action: "point", scale: 0.75 },
        { key: "karso", x: 1.9, z: -0.9, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "diagram", propState: "tampil",
      // Cahaya beralih di tengah adegan (u 0,52, tepat di awal kalimat 13
      // "Siang hari" f1819): pagi -> siang; bayangan memendek — lihat
      // butini.ts.
      cam: { pos: [0, 2.8, 9.5], target: [0, 1.3, -3.0], push: 0.05, noPush: true },
      multi: true, // 403f -> 6 shot (potong tiap ~67f / 2,2 dtk)
      shots: [
        { pos: [0, 2.8, 9.5], target: [0, 1.3, -3.0], push: 0.05, noPush: true },
        // shot 2 (mulai f1676, "Pagi hari matahari masih rendah di dekat
        // cakrawala" 55.9-58.1 dtk): close-up papan diagram (SINAR MIRING).
        { pos: [0, 2.0, 5.0], target: [0, 1.5, -3.0], push: 0.05, noPush: true },
        // shot 3 (mulai f1743, "sinarnya datang miring, sehingga bayangan
        // membentang jauh" 58.1-60.3 dtk, kata kunci SINAR MIRING
        // 57.76-60.76, puncak f1778): medium Nara + bayangan panjang
        // pagi, target y -1.2 supaya kepala naik jauh di atas pita kata
        // kunci (r2: wajah lolos tapi margin tipis ~20 px).
        { pos: [-0.5, 4.5, 10.0], target: [-1.6, -1.2, -0.5], push: 0.05, noPush: true },
        // shot 4 (mulai f1810, "Siang hari matahari naik tinggi" 60.3-62.5 dtk):
        // wide siang — bayangan kini pendek.
        { pos: [0, 3.0, 12.0], target: [0, 0.6, -1.5], push: 0.05, noPush: true },
        // shot 5 (mulai f1878, "sinarnya jatuh hampir tegak lurus"
        // 62.6-64.8 dtk): close-up kaki + bayangan pendek tegak.
        { pos: [-0.5, 0.9, 2.8], target: [-1.6, 0.15, 0.2], push: 0.05, noPush: true },
        // shot 6 (mulai f1945, "bayangan pun memendek" 64.8-67.1 dtk):
        // two-shot Nara + Karso.
        { pos: [0.2, 2.4, 10.0], target: [0.2, 1.0, -0.4], push: 0.05, noPush: true },
      ],
    },
    {
      id: 8, name: "pelaut dan petani baca bayangan; jam matahari kuno", light: "emas",
      chars: [
        { key: "nara", x: -0.7, z: 0.5, ry: -0.3, expr: "smile", action: "point", scale: 0.75 },
        { key: "karso", x: 3.0, z: -2.0, ry: 0.4, expr: "smile", action: "wave" },
      ],
      prop: "sundial", propState: "tampil",
      cam: { pos: [0, 2.8, 9.0], target: [0.6, 0.8, -1.5], push: 0.05, noPush: true },
      multi: true, // 413f -> 6 shot (potong tiap ~69f / 2,3 dtk)
      shots: [
        { pos: [0, 2.8, 9.0], target: [0.6, 0.8, -1.5], push: 0.05, noPush: true },
        // shot 2 (mulai f2081, "para pelaut dan petani zaman dulu membaca
        // bayangan untuk tahu jam berapa" 69.4-71.7 dtk): medium Nara +
        // Karso di dekat jam matahari.
        { pos: [-1.5, 1.8, 4.5], target: [0.3, 0.9, -0.8], push: 0.05, noPush: true },
        // shot 3 (mulai f2150, "jauh sebelum ada jam tangan" 71.7-74.0 dtk):
        // close-up jam matahari (dial + bayangan gnomon sebagai jarum).
        { pos: [1.8, 1.6, 1.5], target: [1.2, 0.3, -1.5], push: 0.05, noPush: true },
        // shot 4 (mulai f2218, "Bahkan jam matahari kuno bekerja dengan
        // cara yang sama" 73.9-76.2 dtk): medium Karso menunjuk jam.
        { pos: [3.8, 1.9, 1.2], target: [3.0, 1.0, -2.0], push: 0.05, noPush: true },
        // shot 5 (mulai f2287, "memakai bayangan sebagai jarum jamnya"
        // 76.2-78.5 dtk, kata kunci JAM MATAHARI 75.66-78.66, puncak
        // f2315): close-up dial dari sisi lain — tanpa wajah di frame,
        // kata kunci aman.
        { pos: [2.8, 1.8, 1.8], target: [1.2, 0.3, -1.5], push: 0.05, noPush: true },
        // shot 6 (mulai f2356, "Bayangan juga penanda arah" 78.5-80.8 dtk):
        // wide — karakter + jam matahari + lapangan.
        { pos: [0.8, 3.2, 9.0], target: [1.0, 0.8, -1.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 9, name: "penanda arah: pagi barat, sore timur", light: "emas",
      chars: [
        { key: "nara", x: -1.0, z: 0.5, ry: -0.2, expr: "smile", action: "point", scale: 0.75 },
        { key: "karso", x: 1.9, z: -0.9, ry: 0.4, expr: "smile", action: "nod" },
      ],
      prop: "arah", propState: "tampil",
      // Cahaya beralih di tengah adegan (u 0,39, tepat di awal kalimat 17
      // "pagi menghadap barat, sore menghadap timur" f2490): emas -> sore.
      cam: { pos: [0, 3.0, 11.0], target: [0, 1.0, -2.0], push: 0.05, noPush: true },
      multi: true, // 168f -> 2 shot (potong f2509, ~2,8 dtk)
      shots: [
        { pos: [0, 3.0, 11.0], target: [0, 1.0, -2.0], push: 0.05, noPush: true },
        // shot 2 (mulai f2509, "pagi menghadap barat, sore menghadap
        // timur" 83.6-86.4 dtk): medium Nara + Karso + papan arah.
        { pos: [-1.0, 2.2, 7.5], target: [0.2, 0.9, -0.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 10, name: "SPEKTAKULER: bukan sulap, Bumi berputar; bayangan raksasa membentang", light: "terik",
      chars: [
        { key: "nara", x: 1.0, z: -0.6, ry: -0.3, expr: "shock", action: "leanIn", scale: 0.75 },
        { key: "karso", x: 3.2, z: -1.2, ry: 0.4, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      // shot 0 + shot 2 menunduk ke bayangan (target y rendah) supaya
      // kepala karakter naik di atas pita kata kunci BUKAN SULAP
      // (puncak f2715, shot 1) — pelajaran dari Dec04/Dec05.
      cam: { pos: [-1.0, 3.0, 9.5], target: [1.8, 0.5, -1.0], push: 0.05, noPush: true }, // r2: kamera geser kiri + target kanan — di r2 Karso terpotong di tepi kanan
      multi: true, // 385f -> 5 shot (potong tiap 77f / 2,6 dtk)
      shots: [
        { pos: [-1.0, 3.0, 9.5], target: [1.8, 0.5, -1.0], push: 0.05, noPush: true },
        // shot 2 (mulai f2670, "Jadi, bayangan pagi yang panjang itu
        // bukan sulap" 89.0-91.3 dtk, kata kunci BUKAN SULAP 89.0-92.0,
        // puncak f2715): wide tinggi dari selatan — Nara + Karso +
        // bayangan raksasa + matahari terbit, target y -1.2 supaya
        // kepala naik jauh di atas pita kata kunci. r3: kamera rendah
        // dari barat (-4.5,1.2,4.5) hanya menampilkan bukit + pagar
        // (koordinator) — kamera naik + mundur ke pola jauh+tinggi.
        { pos: [0, 3.4, 10.5], target: [1.2, -1.2, -1.0], push: 0.05, noPush: true },
        // shot 3 (mulai f2747, "Itu tanda Bumi sedang berputar,
        // pelan-pelan, tanpa terasa" 91.6-93.9 dtk): medium Nara + Karso,
        // target y rendah (kata kunci masih aktif sampai f2760).
        { pos: [0.5, 2.8, 9.0], target: [1.6, 0.2, -0.9], push: 0.05, noPush: true },
        // shot 4 (mulai f2824, "Dan pagi ini, bayangan Nara membentang
        // seperti raksasa" 94.1-96.4 dtk): low wide menyusuri bayangan
        // dari selatan.
        { pos: [3.5, 1.6, 3.5], target: [0.0, 0.5, -0.6], push: 0.05, noPush: true },
        // shot 5 (mulai f2901, "raksasa di lapangan desa" 96.7-99.3 dtk):
        // wide penutup spektakuler — matahari terbit + bayangan raksasa
        // + kedua karakter.
        { pos: [0.5, 4.2, 10.0], target: [1.2, 0.4, -0.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 11, name: "pertanyaan komentar: jam berapa bayanganmu paling panjang?", light: "hangat",
      chars: [
        { key: "nara", x: 0.2, z: 0.6, ry: 0, expr: "smile", action: "wave", scale: 0.75 },
        { key: "karso", x: 2.0, z: -0.8, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // kamera dinaikkan + target y -1.2 supaya wajah naik jauh di atas
      // pita PALING PANJANG? (jendela 101.8-104.8 dtk, f3054-3144, puncak
      // f3099 di shot 2; r2: wajah lolos tapi margin tipis).
      cam: { pos: [0.6, 4.5, 9.0], target: [1.1, -1.2, 0.0], push: 0.05, noPush: true },
      multi: true, // 172f -> 2 shot (potong f3064, ~2,9 dtk)
      shots: [
        { pos: [0.6, 4.5, 9.0], target: [1.1, -1.2, 0.0], push: 0.05, noPush: true },
        // shot 2 (mulai f3064, "jam berapa bayanganmu paling panjang?"
        // 102.1-105 dtk): medium dari kiri — Nara + Karso lebih dekat,
        // wajah di atas pita kata kunci.
        { pos: [-1.5, 4.5, 9.0], target: [1.0, -1.2, 0.0], push: 0.05, noPush: true },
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
