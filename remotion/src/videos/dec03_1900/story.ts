// Dec03_1900 — "Kenapa Pohon Kelapa di Pantai Selalu Miring ke Laut? #viral".
// Kamis 3 Desember 2026, 19:00 WIB, channel @qennanmusic.
// Gaya 2 Des (panduan-gaya-ributapasih.md): karakter tetap RianShort
// (kepala bulat besar, badan kecil, mata titik, outline hitam tebal,
// warna flat, mulut tertutup tanpa lip-sync); lingkungan pantai bertekstur
// + depth fg/mg/bg; kamera ganti tiap beat; hard cut; pencahayaan ikut
// waktu (sore keemasan -> senja jingga -> malam awal); caption dua lapis
// (narasi bawah + kata kunci kinetik besar).
// PROVISIONAL (29 Nov 2026): VO Bodi asli belum ada (kuota Gemini 429,
// retry koordinator tiap 20 menit). TOTAL 3150 frame = 105 dtk, SCENE_STARTS
// / SCENE_FRAMES dari model laju kata seragam (216 kata, VO 0,70-103,00
// dtk, ~0,474 dtk/kata) — AKAN DIGANTI dari word timings VO asli saat
// follow-up tiba (lihat beats_1900.json + log_1900_baru.md).
// FINAL (29 Nov 2026, ~09:15 WIB): VO Bodi asli 89,54 dtk, 216/216 kata,
// span 0,00-89,36 dtk, ekor 2,46 dtk. TOTAL 2760 frame = 92 dtk.
// SCENE_STARTS / SCENE_FRAMES dari word timings ASLI
// (vo_words_3des_1900_corrected.json, beats_1900.json FINAL).
// ADEGAN BERVARIASI: batas adegan = start_frame tiap beat / sub-beat;
// jeda antar beat masuk ke adegan BERIKUTNYA.
//   S1  0-411    hook: deretan kelapa miring ke laut, senja keemasan
//   S2  411-594  Dito bertanya apa mau tumbang; Pak Darma menggeleng
//   S3  594-826  sebab 1: pasir pantai tidak stabil (tunjuk pasir)
//   S4  826-1196 sebab 2: angin searah, batang melengkung seperti busur
//   S5  1196-1621 TWIST: fototropisme — mengejar cahaya dari laut terbuka
//   S6  1621-1799 rahasia: kelapa jatuh ke laut, tidak tenggelam (splash)
//   S7  1799-2131 kelapa mengapung, hanyut pelan mengikuti arus
//   S8  2131-2335 SPEKTAKULER: kelapa di ombak senja, arus membawanya pergi
//   S9  2335-2468 montase ZONA 2 (x=48): pantai lain, tunas baru
//   S10 2468-2621 penutup: minum air kelapa muda di bawah pohon paling miring
//   S11 2621-2760 Dito menoleh ke kamera: "Di pantaimu, miring juga?"
// DUA ZONA (dip 8 frame di batas S9, frame 2335): pantai desa (x=0,
// S1-S8, S10-S11) -> pantai lain (x=48, S9).
// Karakter: PAK DARMA (45 th, nelayan, baju biru + topi) + DITO (anak 11
// tahun, kaos kuning-oranye, skala grup 0,72 — kepala y = 1,44 x 0,72 = 1,04).
// Semua karakter HARUS BERGERAK di tiap adegan (pose-to-pose tegas dan
// cepat, tahan di pose akhir; HINDARI sway/drift sinus lambat — aturan
// pengguna 28 Nov 2026). TIDAK ADA over-shoulder shot (planShots menolak
// shot berisiko). ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40
// (scan: scripts/scan-dec03-1900-heads.mjs — kepala Dito y=1,04 r=0,19;
// kepala Darma y=1,44 r=0,26).
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export type PropKind = "coconut" | "young" | "sprout" | "none";
export type PropState = "tampil" | "sembunyi" | "muncul";
export type LightKind = "sore" | "senja" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // darma | dito
  x: number;
  y?: number;
  z?: number; // default -0.15 (belakang); 2.6-3.0 = depan (pasir, dekat kamera)
  ry?: number; // RianChar: diabaikan (billboard faceCamera); dipakai scan saja
  scale?: number; // dito = 0.72 (anak kecil); kepala y = 1.44 x skala
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | celup | lookClock
};
export type CamDef = { pos: [number, number, number]; target: [number, number, number]; push?: number; noPush?: boolean };
export type SceneDef = {
  id: number;
  name: string;
  light: LightKind;
  chars: CharSpec[];
  prop: PropKind;
  propState: PropState;
  digitalTime?: string | null;
  clockTime?: string | null;
  hand?: "in" | "take" | null;
  handX?: number;
  handShot?: number;
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

// Batas adegan (FINAL, dari beats_1900.json). Adegan terakhir
// sampai frame 2760 (TOTAL).
export const SCENE_STARTS = [0, 411, 594, 826, 1196, 1621, 1799, 2131, 2335, 2468, 2621];
export const SCENE_FRAMES = [411, 183, 232, 370, 425, 178, 332, 204, 133, 153, 139];

// Zona dunia (absolut, sumbu x): pantai desa x=0, pantai lain x=48.
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Pohon Kelapa di Pantai Selalu Miring ke Laut? #viral",
  voFile: "vo-dec03-1900.mp3",
  scenes: [
    {
      id: 1, name: "hook: deretan kelapa miring ke laut, senja keemasan", light: "sore",
      chars: [
        { key: "darma", x: -1.8, z: 2.8, expr: "calm", action: "idle" },
        { key: "dito", x: 1.6, z: 3.0, expr: "calm", action: "idle" },
      ],
      prop: "coconut", propState: "tampil", digitalTime: null, clockTime: null,
      // wide pantai: deretan kelapa miring + laut + matahari senja.
      // Kamera DITARIK ke 14,5 m + naik ke y 3,0 (dari 13,5 m mahkota
      // pohon 6-7 m terpotong di tepi atas — still f180 r2).
      cam: { pos: [0, 3.0, 14.5], target: [0, 2.0, -1.0], push: 0.05 },
      shots: [
        { pos: [0, 3.0, 14.5], target: [0, 2.0, -1.0], push: 0.05, noPush: true },
        // medium mahkota-mahkota miring + matahari: dari (2,5, 2,0,
        // 9,0) membidik mahkota P5 (3,5, 5,4, -2,1) + matahari —
        // mahkota di tengah-atas, laut di bawah, tanpa karakter di
        // tepi bawah (di (1,0, 2,6, 10,0) mahkota P5 14 deg off-axis
        // dan keluar frame — hanya langit + laut, still f380 r3).
        { pos: [2.5, 2.0, 9.0], target: [3.0, 5.0, -2.5], push: 0.05 },
      ],
    },
    {
      id: 2, name: "Dito bertanya apa mau tumbang; Pak Darma menggeleng", light: "sore",
      chars: [
        { key: "dito", x: -0.6, z: 2.6, expr: "worried", action: "point" },
        { key: "darma", x: 1.8, z: 2.9, expr: "calm", action: "shakeHead" },
      ],
      prop: "coconut", propState: "tampil", digitalTime: null, clockTime: null,
      // FINALISASI (timings asli): S2 hanya 183 frame (< 240) -> planShots
      // memberi SATU shot, jadi close-up Darma (shot-2) tidak pernah jalan
      // dan Darma tak tampak selama "Pak Darma menggeleng" (f450/f580 r1).
      // Shot-0 DILEBARKAN jadi two-shot: kamera ditarik ke 10,5 m +
      // target x ke 0,6 (tengah Dito -0,6 / Darma 1,8) supaya keduanya
      // muat — Dito bertanya sambil menunjuk, Darma menggeleng.
      cam: { pos: [0.6, 1.9, 10.5], target: [0.6, 1.1, 2.7], push: 0.05 },
      shots: [
        { pos: [0.6, 1.9, 10.5], target: [0.6, 1.1, 2.7], push: 0.05, noPush: true },
        { pos: [1.2, 1.6, 5.5], target: [1.8, 1.2, 2.8], push: 0.05 },
      ],
    },
    {
      id: 3, name: "sebab 1: pasir pantai tidak stabil, pohon ikut tanah bergeser", light: "sore",
      chars: [
        { key: "darma", x: -1.2, z: 2.6, expr: "calm", action: "leanIn" },
        { key: "dito", x: 1.6, z: 2.9, expr: "suspicious", action: "leanIn" },
      ],
      prop: "coconut", propState: "tampil", digitalTime: null, clockTime: null,
      // medium Darma menunjuk pasir di bawah pohon, lalu close-up pasir
      // (gundukan + jejak kaki) dengan Darma di atas frame.
      cam: { pos: [-0.2, 2.0, 10.0], target: [-0.5, 0.6, 2.2], push: 0.05 },
      shots: [
        { pos: [-0.2, 2.0, 10.0], target: [-0.5, 0.6, 2.2], push: 0.05, noPush: true },
        // close-up pasir dari sisi KIRI: shot lama (-1,8, 1,0, 5,0)
        // DITOLAK planShots (torso Darma 0,49 m dari garis pandang —
        // still f900 r1 identik dengan f700, reframe tidak jalan).
        // Dari kiri, torso Darma di luar koridor (s = 0,92 > 0,9).
        // Kamera DINAIKKAN ke (-3,8, 1,3, 5,2) + target y 0,55: di
        // (-3,5, 1,0, 4,5) topi Darma terpotong tepi atas (still f900 r2).
        { pos: [-3.8, 1.3, 5.2], target: [-1.2, 0.55, 2.4], push: 0.05, noPush: true },
      ],
    },
    {
      id: 4, name: "sebab 2: angin searah, batang melengkung seperti busur", light: "sore",
      chars: [
        { key: "darma", x: -1.6, z: 2.8, expr: "calm", action: "point" },
        { key: "dito", x: 1.4, z: 3.0, expr: "calm", action: "leanIn" },
      ],
      prop: "coconut", propState: "tampil", digitalTime: null, clockTime: null,
      // wide deretan kelapa + garis angin, lalu close-up batang P3 yang
      // melengkung seperti busur (garis angin bergerak di depannya).
      cam: { pos: [0, 2.4, 12.0], target: [0, 2.0, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 2.4, 12.0], target: [0, 2.0, -0.5], push: 0.05, noPush: true },
        // close-up batang P3 dari sisi TENGGARA (profil lengkung):
        // shot lama (-4,5, 1,8, 6,5) menatap batang dari depan sehingga
        // lengkung tak terbaca — hanya tiang vertikal (still f1200 r1).
        // Kamera DIGESER ke (-1,6, 2,2, 5,0): di (-1,0, 2,2, 5,5)
        // setengah wajah Darma mengintip di pojok kanan-bawah (f1200 r2).
        { pos: [-1.6, 2.2, 5.0], target: [-4.2, 2.6, -0.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 5, name: "TWIST: fototropisme — pohon mengejar cahaya dari laut terbuka", light: "senja",
      chars: [
        { key: "darma", x: -1.5, z: 2.8, expr: "smile", action: "point" },
        { key: "dito", x: 1.5, z: 3.0, expr: "shock", action: "point" },
      ],
      prop: "coconut", propState: "tampil", digitalTime: null, clockTime: null,
      // wide laut terbuka + matahari rendah + pohon menjangkau cahaya,
      // lalu close-up mahkota kelapa + matahari (sinar keemasan).
      cam: { pos: [0, 2.6, 12.5], target: [0, 2.2, -3.0], push: 0.05 },
      shots: [
        { pos: [0, 2.6, 12.5], target: [0, 2.2, -3.0], push: 0.05, noPush: true },
        // close-up mahkota + matahari: shot lama (1,5, 2,0, 6,0) tepat
        // di belakang batang P5 — hanya tiang + matahari (still f1650
        // r1). Dari (-0,5, 2,4, 9,0) mahkota P4/P5 + matahari muat dan
        // Darma utuh di kiri (di (0, 2,4, 9,0) ia terpotong setengah —
        // still f1650 r2).
        { pos: [-0.5, 2.4, 9.0], target: [-0.8, 3.4, -4.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 6, name: "rahasia: kelapa jatuh ke laut, tidak tenggelam (splash)", light: "senja",
      chars: [
        { key: "dito", x: -1.2, z: 2.6, expr: "shock", action: "leanIn" },
        { key: "darma", x: 1.6, z: 2.9, expr: "calm", action: "point" },
      ],
      prop: "coconut", propState: "tampil", digitalTime: null, clockTime: null,
      // medium kelapa + ombak + kedua karakter, lalu close-up zona jatuh
      // (kelapa turun dari mahkota P5 (3,5, 5,4, -2,1) ke air + cincin
      // cipratan di (3,5, -2,3)).
      cam: { pos: [2.0, 2.2, 10.0], target: [3.0, 1.0, -1.5], push: 0.05 },
      shots: [
        { pos: [2.0, 2.2, 10.0], target: [3.0, 1.0, -1.5], push: 0.05, noPush: true },
        { pos: [5.0, 2.0, 3.0], target: [3.5, 1.5, -2.1], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "kelapa mengapung, hanyut pelan mengikuti arus", light: "senja",
      chars: [
        { key: "darma", x: -1.5, z: 2.8, expr: "calm", action: "idle" },
        { key: "dito", x: 1.5, z: 3.0, expr: "calm", action: "leanIn" },
      ],
      prop: "coconut", propState: "tampil", digitalTime: null, clockTime: null,
      // medium kelapa mengapung di ombak (kamera rendah dari selatan),
      // lalu low close-up: kubah kelapa di atas air + garis arus.
      // Jalur hanyut BARU ke barat (x 3,5 -> 1,0): shot-1/2 mengikuti.
      // Shot-1 lama (3,0, 1,8, 8,0): Dito terpotong setengah di tepi
      // kiri + rangka jaring mengintip di kanan (still f2120 r4).
      // Dari (3,5, 1,6, 6,0) kelapa di tengah, Dito + jaring keluar frame.
      cam: { pos: [3.5, 1.6, 6.0], target: [3.0, 0.3, -2.5], push: 0.05 },
      shots: [
        { pos: [3.5, 1.6, 6.0], target: [3.0, 0.3, -2.5], push: 0.05, noPush: true },
        { pos: [0.0, 0.9, 2.0], target: [1.6, 0.25, -3.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 8, name: "SPEKTAKULER: kelapa di ombak senja, arus membawanya pergi", light: "senja",
      chars: [],
      prop: "coconut", propState: "tampil", digitalTime: null, clockTime: null,
      // TANPA karakter: bird's-eye ATAS laut senja (kelapa di jalur kilau
      // matahari + garis arus). SATU SHOT SAJA (8 dtk): shot-2 low-angle
      // selalu menabrak batang miring — dari timur batang P7 (f2400 r3),
      // dari barat batang P4 (f2500 r5, tiang memenuhi 90% frame).
      // Kamera diam (noPush) tapi SUBJEK bergerak: kelapa hanyut
      // melintasi jalur kilau + garis arus + buih berdenyut — sesuai
      // grammar Rian (long shot ~7 dtk). S8 dibuat 240 frame.
      cam: { pos: [0, 7.0, 4.0], target: [0, 0.0, -3.5], push: 0.05, noPush: true },
    },
    {
      id: 9, name: "montase ZONA 2: pantai lain, kelapa terdampar, tunas baru", light: "senja",
      chars: [
        { key: "darma", x: 46.6, z: 2.8, expr: "smile", action: "point" },
        { key: "dito", x: 49.4, z: 3.0, expr: "shock", action: "leanIn" },
      ],
      prop: "sprout", propState: "tampil", digitalTime: null, clockTime: null,
      // ZONA PANTAI LAIN (x=48): wide pantai lain + pulau jauh + tunas,
      // lalu close-up tunas kelapa + kelapa terdampar di pasir.
      // S9 hanya 186 frame (< 240) -> planShots memberi SATU shot; karena
      // itu noPush DILEPAS di shot-1 supaya push-in memberi gerak kamera
      // (ronde 1: f2620 == f2720, kamera diam total). Karakter tetap di
      // dalam frame di akhir push-in (sudut Darma 12,4 deg < 13,4 deg).
      cam: { pos: [48, 2.6, 13.0], target: [48, 1.4, -0.5], push: 0.05 },
      shots: [
        { pos: [48, 2.6, 13.0], target: [48, 1.4, -0.5], push: 0.05 },
        // close-up tunas dari sisi KIRI: shot lama (49,5, 1,2, 5,0)
        // DITOLAK planShots (kepala Dito 0,45 m dari garis pandang —
        // Dito berdiri di antara kamera dan tunas).
        { pos: [47.0, 1.2, 5.0], target: [48.5, 0.5, 1.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 10, name: "penutup: minum air kelapa muda di bawah pohon paling miring", light: "malam",
      chars: [
        { key: "darma", x: -2.2, z: 2.6, expr: "smile", action: "leanIn" },
        { key: "dito", x: 0.2, z: 2.8, expr: "smile", action: "leanIn" },
      ],
      prop: "young", propState: "tampil", digitalTime: null, clockTime: null,
      // medium di bawah pohon paling miring (P4, 68 derajat) — dua kelapa
      // muda hijau + sedotan di pasir di antara mereka; lalu close-up
      // kelapa muda (sedotan bambu, air berkilau).
      cam: { pos: [-1.0, 2.2, 10.5], target: [-1.0, 1.1, 1.5], push: 0.05 },
      shots: [
        { pos: [-1.0, 2.2, 10.5], target: [-1.0, 1.1, 1.5], push: 0.05, noPush: true },
        { pos: [-1.0, 1.4, 5.5], target: [-1.0, 0.5, 2.4], push: 0.05, noPush: true },
      ],
    },
    {
      id: 11, name: "Dito menoleh ke kamera: di pantaimu, miring juga?", light: "malam",
      chars: [
        { key: "dito", x: 0.3, z: 2.6, expr: "smile", action: "wave" },
        { key: "darma", x: -1.5, z: 2.9, expr: "smile", action: "nod" },
      ],
      prop: "none", propState: "tampil", digitalTime: null, clockTime: null,
      // medium Dito + Darma di bawah langit malam awal, lalu close-up
      // Dito melambai ke kamera (keyword MIRING JUGA? di jendela ini).
      // S11 hanya 150 frame -> SATU shot; noPush DILEPAS supaya push-in
      // memberi gerak kamera. Darma DIGESER ke -1,5 dan kamera DITARIK ke
      // 11,5 m: di (0, 1,8, 8,0) Darma 23 deg off-axis dan keluar frame
      // (still f3030 r1 — hanya Dito yang tampak). Target y DINAIKKAN ke
      // 1,5 supaya kepala turun di frame dan tidak menyentuh kata kunci
      // "MIRING JUGA?" (di target 1,2 topi Darma menyentuh teks — f3030 r2).
      cam: { pos: [0, 2.0, 11.5], target: [-0.6, 1.5, 2.6], push: 0.05 },
      shots: [
        { pos: [0, 2.0, 11.5], target: [-0.6, 1.5, 2.6], push: 0.05 },
        { pos: [0.3, 1.5, 4.2], target: [0.3, 1.1, 2.6], push: 0.05, noPush: true },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENE_STARTS[SCENE_STARTS.length - 1] + SCENE_FRAMES[SCENE_FRAMES.length - 1]; // 2760 frame = 92 dtk (FINAL)
export const sceneAt = (f: number): number => {
  let s = 1;
  for (let i = 0; i < SCENE_STARTS.length; i++) if (f >= SCENE_STARTS[i]) s = i + 1;
  return Math.min(SCENES.length, s);
};
export { CAPTIONS, captionAt, KEYWORDS, keywordAt };
