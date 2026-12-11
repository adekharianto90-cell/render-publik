// Dec11_1230 — "Kenapa Air Sumur Ini Naik Saat Laut Pasang, Padahal
// Pantainya 30 Kilometer Jauhnya? #viral"
// Slot 12:30 Jumat 11 Desember 2026, channel @qennanmusic.
// FINAL — TOTAL 2910 frame = 97.0 dtk (VO Bodi asli 93.34 dtk, span kata 0.00-93.34 dtk).
// VO di repo hanya placeholder bisu public/vo-dec11-1230.mp3; VO asli
// di-mux belakangan.
// Gaya hibrida 2 Des: karakter flat RianChar (kepala bulat besar, badan
// kecil, mata titik, outline hitam tebal, warna flat, mulut tertutup tanpa
// lip-sync); lingkungan lebih realistis bertekstur + depth fg/mg/bg
// (panduan RibutApaSih); kamera live-action multi-shot (SEMUA shot
// non-risky, potong tiap ~2-4 dtk, hard cut) + push-in pelan di SETIAP
// shot (driveCam default); caption dua lapis (narasi bawah di kotak hitam
// semi-transparan, maks 28 karakter; kata kunci kinetik BESAR 3,0 dtk).
// Karakter: PAK SLAMET (pemilik sumur, kemeja cokelat, caping, stout) +
// BU RATNA (kebaya pink, rambut hitam) + ANAK 1 & 2 (anak desa, skala 0,7)
// + MAHASISWA (geologi, kemeja putih, rambut hitam pendek, peta tanah).
// Dunia: halaman kampung bertekstur — SUMUR BATU BATA pusat cerita
// (posisi TETAP (-0,5, 0, -2,0), air di dalamnya NAIK-TURUN mengikuti
// adegan + meluap saat pasang), timba + tali, ember, rumah kayu, pohon
// mangga + jambu, bedeng bunga, pagar bambu, jalan batu, laut di kejauhan
// (bidang biru di horizon), POTONGAN TANAH akuifer (diorama lapisan pasir
// + gelombang tekanan biru, adegan 9-10), RUMPUT HELAI (bilah individu,
// bukan kerucut). Cahaya: pagi hangat (S1-3) -> siang terik (S4, S8-9)
// -> sore keemasan (S5, S10-11, SPEKTAKULER: air meluap + kilau) ->
// malam biru + bulan purnama (S6-7).
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (cek:
// scripts/audit-dec11-1230.ts). TIDAK ADA over-shoulder shot.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 2910;
export const DEC11_1230_FRAMES = TOTAL;

// start_frame tiap adegan dari vo_words_11des_1230.json (FINAL):
// adegan 1: 0, 2: 156, 3: 286, 4: 382,
// 5: 586, 6: 782, 7: 1181, 8: 1397,
// 9: 1543, 10: 1994, 11: 2263.
export const SCENE_STARTS = [0, 156, 286, 382, 586, 782, 1181, 1397, 1543, 1994, 2263];
export const SCENE_FRAMES = [138, 113, 71, 184, 173, 376, 196, 146, 435, 255, 647];

export type PropKind = "none" | "peta" | "sesajen";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // slamet | ratna | anak1 | anak2 | mahasiswa
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | celup | siram
  scale?: number; // anak kecil -> 0,7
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
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // shots[0] harus sama dengan cam; multi: pakai SEMUA shot non-risky berurutan
  multi?: boolean; // live-action: pakai SEMUA shot non-risky, potong tiap ~2-4 dtk
};

// SUMUR TETAP di (-0,5, 0, -2,0); bibir sumur y 1,1; air naik-turun per adegan.
// Rumah kayu di (-9, -6). Jalan batu di z ~4,2. Pagar bambu di z 7,6.
// Diorama potongan tanah (akuifer) di (3,2, 0, -2,5). Laut di horizon z -17.
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Air Sumur Ini Naik Saat Laut Pasang, Padahal Pantainya 30 Kilometer Jauhnya? #viral",
  voFile: "vo-dec11-1230.mp3",
  scenes: [
    {
      id: 1, name: "hook: pagi di Kampung Karangtengah; aturan tak tertulis soal sumur", light: "pagi",
      chars: [
        { key: "slamet", x: 0.8, z: 0.5, ry: 0, expr: "calm", action: "point" },
        { key: "ratna", x: -2.8, z: 1.0, ry: 0, expr: "calm", action: "idle" },
        { key: "anak1", x: -2.0, z: 2.8, ry: 0, expr: "calm", action: "idle", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [-1.3, 2.8, 12.0], target: [-1.3, 1.5, -2.0], push: 0.05 },
      multi: true, // 138f -> 2 shot (potong tiap ~69f / 2,3 dtk)
      shots: [
        // shot 1: WIDE halaman pagi — sumur batu bata + halaman
        // ("Di Kampung Karangtengah, ada aturan tak tertulis yang
        // ditaati semua warga" 0,0-4,6 dtk) — kamera ditarik ke z 12 +
        // anak1 digeser ke tengah (still r1 f35: Slamet terpotong kanan,
        // Ratna selipan kiri).
        { pos: [-1.3, 2.8, 12.0], target: [-1.3, 1.5, -2.0], push: 0.05 },
        // shot 2 (mulai f69): MEDIUM Pak Slamet menunjuk sumur —
        // target ke Slamet (subjek, exempt shotRisky; kamera lama
        // menaruh Slamet di garis pandang ke sumur — audit r1).
        // Kamera ditarik mundur (still r1 f104: Slamet memenuhi frame).
        { pos: [3.2, 1.9, 4.2], target: [0.8, 1.1, 0.5], push: 0.05 },
      ],
    },
    {
      id: 2, name: "pagi: jangan menimba saat laut pasang", light: "pagi",
      chars: [
        { key: "slamet", x: 0.8, z: 0.5, ry: 0, expr: "calm", action: "celup" },
        { key: "ratna", x: -2.8, z: 1.0, ry: 0, expr: "worried", action: "shakeHead" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [-1.0, 2.8, 12.0], target: [-1.0, 1.2, -1.0], push: 0.05 },
      multi: true, // 113f -> 1 shot (adegan <120f, single-shot)
      shots: [
        // shot 1: WIDE Slamet menimba di sumur, Bu Ratna menggeleng
        // memberi peringatan ("Jangan menimba air dari sumur Pak Slamet
        // saat laut sedang pasang" 5,2-9,0 dtk) — kamera ditarik jauh ke
        // z 12 (still r1 f212: TIDAK ADA karakter di frame; kamera kiri
        // dekat menaruh sumur memenuhi frame, Slamet di luar kanan).
        // Anak2 dikeluarkan dari adegan ini (di luar frame wide).
        { pos: [-1.0, 2.8, 12.0], target: [-1.0, 1.2, -1.0], push: 0.05 },
      ],
    },
    {
      id: 3, name: "pagi: bukan larangan, airnya naik sendiri", light: "pagi",
      chars: [
        { key: "slamet", x: 0.8, z: 0.5, ry: 0, expr: "shock", action: "leanIn" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [-0.5, 1.9, 0.8], target: [-0.5, 0.8, -2.0], push: 0.05 },
      multi: true, // 71f -> 1 shot (adegan <120f, single-shot)
      shots: [
        // shot 1: CLOSE-UP air sumur mulai naik di dalam sumur —
        // TANPA wajah di frame (jendela keyword AIR SUMUR NAIK
        // f340-430 mulai di adegan ini; puncak aman).
        { pos: [-0.5, 1.9, 0.8], target: [-0.5, 0.8, -2.0], push: 0.05 },
      ],
    },
    {
      id: 4, name: "siang: air naik hampir menyentuh bibir sumur; pantai 30 km jauhnya", light: "siang",
      chars: [
        { key: "slamet", x: 0.8, z: 0.5, ry: 0, expr: "shock", action: "point" },
        { key: "ratna", x: -2.8, z: 1.0, ry: 0, expr: "worried", action: "leanIn" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [-2.0, 1.9, 0.8], target: [-0.5, 0.9, -2.0], push: 0.05 },
      multi: true, // 184f -> 3 shot (potong tiap ~61f / 2,0 dtk)
      shots: [
        // shot 1: CLOSE-UP air sumur hampir menyentuh bibir —
        // TANPA wajah di frame (jendela keyword AIR SUMUR NAIK
        // f340-430 berlanjut ke shot ini; puncak aman) — kamera dari
        // kiri (kamera lama tepat di atas kepala Slamet: busur hitam
        // kepala masuk tepi bawah frame — still r1 f385/f412).
        { pos: [-2.0, 1.9, 0.8], target: [-0.5, 0.9, -2.0], push: 0.05 },
        // shot 2 (mulai f443): CLOSE-UP CURAM permukaan air sumur
        // yang sudah tinggi ("air sumur naik hampir menyentuh
        // bibirnya") — sudut datar lama menyembunyikan air di balik
        // dinding sumur (still r1 f474: hanya bata, tanpa air).
        { pos: [-1.6, 2.4, 1.2], target: [-0.5, 0.75, -2.0], push: 0.05 },
        // shot 3 (mulai f505, kata kunci TIGA PULUH KILOMETER jendela
        // f520-610): WIDE sumur + halaman + jalan — target y dinaikkan
        // supaya kepala Slamet + Ratna duduk di bawah pita kata kunci.
        { pos: [0.5, 2.8, 10.0], target: [-0.8, 2.3, -2.0], push: 0.05 },
      ],
    },
    {
      id: 5, name: "sore: pagi setengah ember, sore air meluap tumpah ke halaman", light: "sore",
      chars: [
        { key: "slamet", x: 0.8, z: 0.5, ry: 0, expr: "worried", action: "celup" },
        { key: "ratna", x: -2.8, z: 1.0, ry: 0, expr: "worried", action: "point" },
        { key: "anak2", x: 3.0, z: 1.0, ry: 0, expr: "shock", action: "idle", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [3.2, 1.9, 4.2], target: [0.8, 1.1, 0.5], push: 0.05 },
      multi: true, // 173f -> 2 shot (potong tiap ~87f / 2,9 dtk)
      shots: [
        // shot 1: MEDIUM Pak Slamet menimba, ember hanya setengah
        // ("Pagi hari Pak Slamet hanya mendapat setengah ember"
        // 19,6-22,4 dtk) — target ke Slamet (subjek). KOREKSI: kamera
        // kiri dekat ([-2,2, 1,7, 2,6]) SALAH — terbukti di f212 tidak
        // memuat karakter (Slamet 35° di luar FOV horizontal).
        { pos: [3.2, 1.9, 4.2], target: [0.8, 1.1, 0.5], push: 0.05 },
        // shot 2 (mulai f673): WIDE air MELUAP tumpah ke halaman —
        // genangan biru di kaki sumur + kilau sore (momen SPEKTAKULER
        // 1: "sore harinya air meluap sampai tumpah ke halaman") —
        // r2: target x digeser ke 0,0 — lengan kanan Slamet terpotong
        // tepi kanan di r1 f716.
        { pos: [0.5, 2.4, 8.0], target: [0.0, 1.0, -2.0], push: 0.05 },
      ],
    },
    {
      id: 6, name: "malam: tali timba mengendur; anak-anak hafal jadwal bulan purnama", light: "malam",
      chars: [
        { key: "ratna", x: -2.8, z: 1.0, ry: 0, expr: "shock", action: "leanIn" },
        { key: "slamet", x: 0.8, z: 0.5, ry: 0, expr: "calm", action: "idle" },
        // r2: anak-anak DIGESER ke tengah — rentang lama 7,2 m tidak muat
        // FOV sempit (r1 f970: anak-anak terpotong + terlalu kecil).
        // Anti-tembus tetap lolos: Ratna↔Anak1 1,62 m, Slamet↔Anak2 1,69 m.
        { key: "anak1", x: -1.6, z: 2.0, ry: 0, expr: "smile", action: "point", scale: 0.7 },
        { key: "anak2", x: 1.8, z: 1.8, ry: 0, expr: "smile", action: "wave", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [-4.2, 1.9, 5.2], target: [-2.8, 1.1, 1.0], push: 0.05 },
      multi: true, // 376f -> 5 shot (potong tiap ~75f / 2,5 dtk)
      shots: [
        // shot 1: MEDIUM Bu Ratna menatap tali timba yang mengendur
        // ("Bu Ratna melihat tali timbanya tiba-tiba mengendur"
        // 26,1-29,0 dtk) — target ke Ratna (subjek; kamera lama menaruh
        // Ratna di garis pandang ke sumur — audit r1).
        // r2: kamera DITARIK MUNDUR ke [-4,2, 1,9, 5,2] — Ratna terlalu
        // besar, kepala terpotong tepi atas di r1 f819.
        { pos: [-4.2, 1.9, 5.2], target: [-2.8, 1.1, 1.0], push: 0.05 },
        // shot 2 (mulai f857): CLOSE-UP tali + timba mengapung di air
        // sumur yang tinggi — TANPA wajah di frame — kamera dari kiri
        // (kamera lama di atas kepala Slamet — lihat S4 shot1).
        { pos: [-2.0, 1.9, 0.8], target: [-0.5, 0.9, -2.0], push: 0.05 },
        // shot 3 (mulai f932): WIDE anak-anak berlari ke sumur di
        // bawah bulan purnama — r2: kamera ditarik ke z 14,5 + target
        // x -0,5 supaya kedua anak (kini di tengah) + Ratna + Slamet
        // muat frame (r1 f970: anak-anak terpotong + terlalu kecil).
        { pos: [-0.1, 2.8, 14.5], target: [-0.5, 1.2, -0.5], push: 0.05 },
        // shot 4 (mulai f1008): MEDIUM anak menunjuk bulan purnama —
        // r2: BULAN PINDAH ke kanan (7, 8, -13) — bulan lama (-7, 8,
        // -13) tertutup tajuk jambu, tidak ada karakter di frame
        // (r1 f1045 GAGAL TOTAL). Kamera diarahkan ke bulan baru,
        // Anak2 di bawah frame menunjuk.
        { pos: [0.5, 2.2, 6.5], target: [4.0, 3.5, -9], push: 0.05 },
        // shot 5 (mulai f1083): WIDE malam penutup babak — sumur +
        // anak-anak ("airnya pasti naik paling tinggi") — r2: kamera
        // ditarik ke z 11,0 + target x -0,1 supaya kedua anak muat
        // (bulan tidak masuk frame lebar ini — komentar diperbaiki).
        { pos: [0.5, 2.8, 11.0], target: [-0.1, 1.8, -2.5], push: 0.05 },
      ],
    },
    {
      id: 7, name: "malam: warga percaya hubungan gaib; sesajen di bibir sumur", light: "malam",
      chars: [
        { key: "slamet", x: 0.8, z: 0.5, ry: 0, expr: "worried", action: "armsCrossed" },
        { key: "ratna", x: -2.8, z: 1.0, ry: 0, expr: "worried", action: "idle" },
        { key: "anak1", x: -4.2, z: 2.2, ry: 0, expr: "calm", action: "idle", scale: 0.7 },
      ],
      prop: "sesajen", propState: "tampil",
      cam: { pos: [0.5, 2.4, 8.5], target: [-0.8, 1.2, -1.5], push: 0.05 },
      multi: true, // 196f -> 3 shot (potong tiap ~65f / 2,2 dtk)
      shots: [
        // shot 1: WIDE warga berkumpul malam di sumur ("Warga mulai
        // percaya sumur itu punya hubungan gaib dengan laut" 39,4-42,3 dtk)
        // — r2: target x digeser ke 0,0 — Slamet terpotong tepi kanan
        // di r1 f1213.
        { pos: [0.5, 2.4, 8.5], target: [0.0, 1.2, -1.5], push: 0.05 },
        // shot 2 (mulai f1246): CLOSE-UP sesajen di bibir sumur —
        // daun + bunga + dupa — TANPA wajah di frame — kamera dari kiri
        // (kamera lama di atas kepala Slamet — lihat S4 shot1).
        { pos: [-2.0, 1.8, 0.8], target: [-0.2, 1.1, -1.8], push: 0.05 },
        // shot 3 (mulai f1312): MEDIUM Slamet + Ratna berbisik cemas —
        // r2: kamera LAMA [2,4, 1,7, 3,4] tidak memuat keduanya (keduanya
        // >17° di luar FOV — r1 f1344 GAGAL: hanya tembok rumah). Kamera
        // ditarik jauh ke depan z 11,0, target di tengah keduanya.
        { pos: [-1.0, 2.4, 11.0], target: [-1.0, 1.1, 0.5], push: 0.05 },
      ],
    },
    {
      id: 8, name: "siang: mahasiswa geologi datang membawa peta tanah dan alat pengukur", light: "siang",
      chars: [
        { key: "mahasiswa", x: 2.2, z: -0.6, ry: 0, expr: "calm", action: "point" },
        { key: "slamet", x: 0.8, z: 0.5, ry: 0, expr: "smile", action: "wave" },
        { key: "ratna", x: -2.8, z: 1.0, ry: 0, expr: "smile", action: "idle" },
      ],
      prop: "peta", propState: "tampil",
      cam: { pos: [3.2, 2.2, 7.0], target: [1.5, 1.1, -0.4], push: 0.05 },
      multi: true, // 146f -> 2 shot (potong tiap ~73f / 2,4 dtk)
      shots: [
        // shot 1: MEDIUM mahasiswa datang dari jalan desa, peta tanah
        // di tangan ("Sampai suatu hari, seorang mahasiswa geologi
        // datang membawa peta tanah dan alat pengukur" 46,6-51,4 dtk)
        // — r2: kamera ditarik ke z 7,0 + target x 1,5 — Slamet
        // terpotong setengah di tepi kiri di r1 f1433.
        { pos: [3.2, 2.2, 7.0], target: [1.5, 1.1, -0.4], push: 0.05 },
        // shot 2 (mulai f1470): TWO-SHOT mahasiswa + Slamet di depan
        // papan peta — r2: kamera ditarik ke z 6,0 — Slamet terpotong
        // tepi kiri di r1 f1506.
        { pos: [1.0, 2.0, 6.0], target: [1.8, 1.2, -0.6], push: 0.05 },
      ],
    },
    {
      id: 9, name: "SIANG SPEKTAKULER: lapisan pasir + tekanan laut merambat 30 km ke sumur", light: "siang",
      chars: [
        { key: "mahasiswa", x: 2.2, z: -0.6, ry: 0, expr: "calm", action: "point" },
        { key: "slamet", x: 0.8, z: 0.5, ry: 0, expr: "calm", action: "nod" },
        { key: "ratna", x: -2.8, z: 1.0, ry: 0, expr: "calm", action: "idle" },
      ],
      prop: "peta", propState: "tampil",
      cam: { pos: [3.0, 1.9, 3.4], target: [2.4, 1.2, -0.8], push: 0.05 },
      multi: true, // 435f -> 5 shot (potong tiap ~87f / 2,9 dtk)
      shots: [
        // shot 1: MEDIUM mahasiswa menjelaskan sambil menunjuk peta
        // ("Ia menjelaskan, di bawah kampung kami ada lapisan pasir
        // yang menyimpan air" 51,4-55,0 dtk).
        { pos: [3.0, 1.9, 3.4], target: [2.4, 1.2, -0.8], push: 0.05 },
        // shot 2 (mulai f1630): CLOSE-UP potongan tanah (diorama
        // akuifer): lapisan pasir kuning + air biru + laut di ujung —
        // TANPA wajah di frame — kamera disesuaikan ke diorama baru
        // (skala 0,55 di (4,2, -3,2)).
        { pos: [5.6, 1.5, 0.6], target: [4.2, 0.6, -3.2], push: 0.05 },
        // shot 3 (mulai f1717): WIDE kampung + laut biru di horizon
        // ("lapisan itu terhubung sampai ke bawah laut" 55,0-59,3 dtk).
        { pos: [0, 2.8, 9.5], target: [3.0, 1.5, -8], push: 0.05 },
        // shot 4 (mulai f1804): TWO-SHOT Slamet + mahasiswa, air sumur
        // mulai naik ("Saat air laut pasang, tekanan laut mendorong
        // air tanah itu" 59,9-63,0 dtk) — kamera depan jauh (kamera kiri
        // lama tidak memuat karakter: keduanya >19° di luar FOV).
        // r3: target y DITURUNKAN ke 0,6 — kata kunci TEKANAN AIR LAUT
        // (jendela f1846-1936) menutupi MATA kedua karakter di r2 f1847.
        // Kepala kini di ~36% tinggi frame, di ATAS pita kata kunci.
        { pos: [1.8, 2.0, 6.5], target: [1.8, 0.6, -0.2], push: 0.05 },
        // shot 5 (mulai f1891, kata kunci TEKANAN AIR LAUT jendela
        // f1846-1936 — mulai di shot 4, berlanjut ke shot 5): CLOSE-UP
        // air sumur naik + titik-titik tekanan biru berkilau —
        // TANPA wajah di frame (puncak aman) — kamera dari kiri
        // (kamera lama di atas kepala Slamet — lihat S4 shot1).
        { pos: [-2.0, 1.9, 0.8], target: [-0.5, 0.9, -2.0], push: 0.05 },
      ],
    },
    {
      id: 10, name: "sore: bukan sihir, melainkan tekanan air; warga tidak lagi takut", light: "sore",
      chars: [
        { key: "mahasiswa", x: 2.2, z: -0.6, ry: 0, expr: "smile", action: "point" },
        { key: "slamet", x: 0.8, z: 0.5, ry: 0, expr: "smile", action: "nod" },
        { key: "ratna", x: -2.8, z: 1.0, ry: 0, expr: "smile", action: "idle" },
      ],
      prop: "peta", propState: "tampil",
      cam: { pos: [3.0, 1.8, 3.4], target: [2.2, 1.2, -0.6], push: 0.05 },
      multi: true, // 255f -> 4 shot (potong tiap ~64f / 2,1 dtk)
      shots: [
        // shot 1: MEDIUM mahasiswa tersenyum menjelaskan ("Bukan sihir,
        // melainkan tekanan air yang merambat sejauh tiga puluh
        // kilometer lewat lapisan pasir" 66,5-70,0 dtk).
        { pos: [3.0, 1.8, 3.4], target: [2.2, 1.2, -0.6], push: 0.05 },
        // shot 2 (mulai f2058): CLOSE-UP potongan tanah, gelombang
        // tekanan biru bergerak di lapisan pasir — TANPA wajah —
        // kamera disesuaikan ke diorama baru (skala 0,55 di (4,2, -3,2)).
        { pos: [5.6, 1.5, 0.6], target: [4.2, 0.6, -3.2], push: 0.05 },
        // shot 3 (mulai f2122): WIDE warga lega di halaman sore —
        // r2: target x digeser ke 0,0 — Slamet terpotong tepi kanan
        // di r1 f2153. r3: target x ke -0,3 — selipan mahasiswa ~20px
        // di tepi kanan r2 f2153; Slamet tetap di dalam (73% x).
        { pos: [0.5, 2.4, 8.5], target: [-0.3, 1.3, -1.0], push: 0.05 },
        // shot 4 (mulai f2185): MEDIUM Slamet tersenyum, tidak takut
        // ("Sejak hari itu, warga tidak lagi takut" 72,7-75,0 dtk).
        { pos: [2.0, 1.7, 3.2], target: [0.8, 1.1, 0.5], push: 0.05 },
      ],
    },
    {
      id: 11, name: "penutup sore: jadwal pasang untuk menimba; bumi yang bekerja + pertanyaan", light: "sore",
      chars: [
        { key: "slamet", x: 0.8, z: 0.5, ry: 0, expr: "smile", action: "celup" },
        { key: "ratna", x: -2.8, z: 1.0, ry: 0, expr: "smile", action: "idle" },
        // r2: anak-anak DIGESER ke tengah-kiri — rentang lama 7,2 m
        // tidak muat FOV sempit; di wide penutup r1 f2845 keduanya di
        // luar frame, Ratna terpotong tepi kiri. KOREKSI r2b: Anak2 TIDAK
        // boleh di (1,8, 1,8) — tepat di garis pandang kamera kanan →
        // Slamet (audit: kepala Anak2 s=0,63, lateral 0,14 m, shot 1+4
        // RISKY). Keduanya kini di kiri sumur, jauh dari garis pandang.
        { key: "anak1", x: -1.6, z: 1.8, ry: 0, expr: "smile", action: "wave", scale: 0.7 },
        { key: "anak2", x: -0.2, z: 2.2, ry: 0, expr: "smile", action: "wave", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [3.2, 1.9, 4.2], target: [0.8, 1.1, 0.5], push: 0.05 },
      multi: true, // 647f -> 5 shot (potong tiap ~129f / 4,3 dtk — adegan panjang, potong di jeda kalimat)
      shots: [
        // shot 1: MEDIUM Slamet menimba saat pasang, air jernih
        // ("Mereka justru memakai jadwal pasang untuk menimba air"
        // 75,5-78,5 dtk) — target ke Slamet (subjek). KOREKSI: kamera
        // kiri dekat SALAH — lihat S5 shot1.
        { pos: [3.2, 1.9, 4.2], target: [0.8, 1.1, 0.5], push: 0.05 },
        // shot 2 (mulai f2392): WIDE warga menimba bersama di sore
        // keemasan — r2: kamera ditarik ke z 11,5 + target x 0,0
        // supaya Slamet + kedua anak muat (r1 f2457: Slamet terpotong
        // tepi kanan, anak-anak di luar frame).
        { pos: [0.5, 2.6, 11.5], target: [0.0, 1.2, -1.0], push: 0.05 },
        // shot 3 (mulai f2522, kata kunci BUMI YANG BEKERJA jendela
        // f2557-2647): CLOSE-UP air sumur jernih berkilau — TANPA
        // wajah di frame (puncak aman) — kamera dari kiri (kamera lama
        // di atas kepala Slamet — lihat S4 shot1).
        { pos: [-2.0, 1.9, 0.8], target: [-0.5, 0.9, -2.0], push: 0.05 },
        // shot 4 (mulai f2651): MEDIUM Slamet tersenyum menyapa penonton
        // ("Pernahkah kamu melihat sumur yang airnya naik mengikuti
        // laut di kampungmu?" 88,2-91,7 dtk) — r2: kamera LAMA [1,6, 1,7,
        // 3,6] menaruh Slamet di 88% x, wajah terpotong tepi kanan
        // (r1 f2716). Jadi MEDIUM Slamet dari depan-kanan; anak-anak
        // melambai di wide penutup (shot 5).
        { pos: [2.6, 1.8, 4.0], target: [0.8, 1.1, 0.5], push: 0.05 },
        // shot 5 (mulai f2781): WIDE penutup — kampung sore, sumur,
        // semua melambai ("Ceritakan di kolom komentar" 92,3-93,3 dtk
        // + ekor) — r2: kamera ditarik ke z 12,0 + target x 0,0 supaya
        // Slamet + kedua anak muat (r1 f2845: Ratna terpotong kiri,
        // anak-anak di luar frame).
        { pos: [0.5, 2.8, 12.0], target: [0.0, 1.5, -2.0], push: 0.05 },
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
