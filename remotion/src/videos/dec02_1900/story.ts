// Dec02_1900 — "Kenapa Batu Ini Mengapung di Sungai, Padahal Batu
// Seharusnya Tenggelam? #viral". Rabu 2 Desember 2026, 19:00 WIB.
// Gaya 2 Des (panduan-gaya-ributapasih.md): karakter tetap RianShort
// (kepala bulat besar, badan kecil, mata titik, outline hitam tebal,
// warna flat, mulut tertutup tanpa lip-sync); lingkungan lebih realistis
// bertekstur + depth fg/mg/bg; kamera ganti tiap beat; hard cut;
// pencahayaan ikut waktu (siang terik di sungai -> sore hangat di
// halaman); caption dua lapis (narasi bawah + kata kunci kinetik besar).
// VO Bodi 111,33 dtk (vo_2des_1900_bodi.wav) — word timings +
// captions dibangun dari VO itu (vo_words_2des_1900_corrected.json).
// ADEGAN BERVARIASI (bukan 300 frame seragam): batas adegan = start_frame
// tiap beat di beats_1900.json; jeda antar beat masuk ke adegan BERIKUTNYA.
//   S1  0-286    hook: Kali Jernih, batu mengapung seperti gabus
//   S2  286-815  Gilang lempar batu biasa (tenggelam) vs batu putih (mengapung)
//   S3  815-1010 Gilang tekan batu ke dasar dengan kayu, dilepas naik lagi
//   S4  1010-1286 kayu dicat? pecahkan serpihan: lubang seperti spons
//   S5  1286-1513 timbangan: batu putih jauh lebih ringan
//   S6  1513-1949 ember: mengapung; seminggu kemudian turun sedikit
//   S7  1949-2475 TWIST: letusan gunung berapi, lava berbusa, gelembung gas
//   S8  2475-2843 air meresap, batu akhirnya tenggelam; Krakatau 20 tahun
//   S9  2843-3208 batu di rak kamar Gilang, ia tersenyum bangga
//   S10 3208-3450 penutup: Gilang menoleh ke kamera, ajakan berkomentar
// DUA ZONA (dip 8 frame di batas beat 6, frame 1513): sungai Kali Jernih
// (x=0, S1-S5) -> halaman/rumah Mbah Harjo (x=48, S6-S10).
// Karakter: MBAH HARJO (kakek, peci hitam, baju putih) + GILANG (anak 10
// tahun, kaos merah, skala grup 0,72 — kepala y = 1,44 x 0,72 = 1,04).
// Semua karakter HARUS BERGERAK di tiap adegan (pose-to-pose tegas dan
// cepat, tahan di pose akhir; HINDARI sway/drift sinus lambat — aturan
// pengguna 28 Nov 2026). TIDAK ADA over-shoulder shot (planShots menolak
// shot berisiko). ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40
// (scan: scripts/scan-dec02-1900-heads.mjs — kepala Gilang y=1,04 r=0,19).
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export type PropKind = "neraca" | "ember" | "chunk" | "volcano" | "oceanmap" | "diagram" | "rak" | "tongkat" | "none";
export type PropState = "tampil" | "sembunyi" | "muncul";
export type LightKind = "siang" | "sore" | "warm";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // mbah | gilang
  x: number;
  y?: number;
  z?: number; // default -0.15 (belakang); 2.2 = depan
  ry?: number; // RianChar: diabaikan (billboard faceCamera); dipakai scan badak saja
  scale?: number; // gilang = 0.72 (anak kecil); kepala y = 1.44 x skala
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

// Batas adegan = start_frame tiap beat (beats_1900.json). Adegan terakhir
// sampai frame 3450 (TOTAL).
export const SCENE_STARTS = [0, 286, 815, 1010, 1286, 1513, 1949, 2475, 2843, 3208];
export const SCENE_FRAMES = [286, 529, 195, 276, 227, 436, 526, 368, 365, 242];

// Zona dunia (absolut, sumbu x): sungai Kali Jernih x=0, halaman/rumah x=48.
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Batu Ini Mengapung di Sungai, Padahal Batu Seharusnya Tenggelam? #viral",
  voFile: "vo-dec02-1900.mp3",
  scenes: [
    {
      id: 1, name: "hook: Kali Jernih siang, batu putih mengapung seperti gabus", light: "siang",
      chars: [
        { key: "gilang", x: -1.5, z: 2.8, expr: "calm", action: "idle" },
        { key: "mbah", x: 1.5, z: 3.0, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil", digitalTime: null, clockTime: null,
      // wide sungai: batu apung di tengah arus (x 0.3, z 0.2), dua
      // karakter di tepi selatan — kamera ditarik ke 13,5 m + noPush,
      // karena FOV horizontal portrait sempit (27 deg): dari 11,8 m
      // kedua karakter terpotong di tepi (still f60 ronde 1).
      cam: { pos: [0, 2.5, 13.5], target: [0, 1.0, 0.2], push: 0.05 },
      shots: [
        { pos: [0, 2.5, 13.5], target: [0, 1.0, 0.2], push: 0.05, noPush: true },
        // close-up batu mengapung — kamera dari SELATAN (depan), rendah:
        // dari kiri Gilang tepat di garis pandang (f220 ronde 2 masih
        // close-up Gilang); dari selatan kedua karakter keluar frame dan
        // batu jadi subjek utama.
        { pos: [0.5, 1.2, 5.5], target: [0.7, 0.25, 0.0], push: 0.05 },
      ],
    },
    {
      id: 2, name: "lempar: batu biasa tenggelam, batu putih mengapung hanyut", light: "siang",
      chars: [
        { key: "gilang", x: -1.5, z: 2.8, expr: "smile", action: "point" },
        { key: "mbah", x: 1.8, z: 3.0, expr: "calm", action: "nod" },
      ],
      prop: "none", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.5, 13.5], target: [0, 1.0, 0.3], push: 0.05 },
      shots: [
        { pos: [0, 2.5, 13.5], target: [0, 1.0, 0.3], push: 0.05, noPush: true },
        // close-up batu mengapung — noPush: batu harus tetap utuh di
        // frame sampai akhir shot (push-in memotong tepi).
        { pos: [0.5, 1.1, 4.6], target: [0.6, 0.25, 0.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 3, name: "tekan: Gilang menekan batu ke dasar dengan kayu, dilepas naik lagi", light: "siang",
      chars: [
        { key: "gilang", x: -1.4, z: 2.6, expr: "worried", action: "celup" },
        { key: "mbah", x: 1.9, z: 3.0, expr: "calm", action: "leanIn" },
      ],
      prop: "tongkat", propState: "tampil", digitalTime: null, clockTime: null,
      // adegan pendek (195 frame) -> planShots memberi SATU shot saja.
      // Dibingkai pada Gilang + batu + tongkat (Mbah di luar frame —
      // narasi beat ini hanya soal Gilang); noPush supaya Gilang tidak
      // terpotong saat push-in mendekat.
      cam: { pos: [-1.0, 1.6, 6.2], target: [-1.0, 0.6, 1.0], push: 0.05 },
      shots: [
        { pos: [-1.0, 1.6, 6.2], target: [-1.0, 0.6, 1.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 4, name: "spons: pecahkan serpihan, lubang-lubang kecil seperti spons", light: "siang",
      chars: [
        { key: "gilang", x: -1.2, z: 2.7, expr: "suspicious", action: "leanIn" },
        { key: "mbah", x: 1.2, z: 3.0, expr: "smile", action: "point" },
      ],
      prop: "chunk", propState: "tampil", digitalTime: null, clockTime: null,
      // bongkahan batu apung besar (pori-pori terlihat) di tengah tepi
      // sungai, di antara kedua karakter. Karakter dirapatkan ke ±1,2
      // + kamera ditarik ke 11 m + noPush (dari 8,5 m keduanya keluar
      // frame — FOV portrait sempit).
      cam: { pos: [0, 2.2, 11.0], target: [0, 0.9, 2.4], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 11.0], target: [0, 0.9, 2.4], push: 0.05, noPush: true },
        // makro pori-pori — noPush: bongkahan harus tetap utuh. Kamera
        // ditarik ke 6,8 m (dari 5,2 m bongkahan memenuhi 100% frame dan
        // terbaca seperti corak abstrak, still f1200 ronde 2).
        { pos: [0.5, 1.3, 6.8], target: [0, 0.6, 2.9], push: 0.05, noPush: true },
      ],
    },
    {
      id: 5, name: "timbangan: batu putih jauh lebih ringan dari batu biasa", light: "siang",
      chars: [
        { key: "gilang", x: -1.4, z: 3.0, expr: "shock", action: "point" },
        { key: "mbah", x: 1.4, z: 3.0, expr: "smile", action: "nod" },
      ],
      prop: "neraca", propState: "tampil", digitalTime: null, clockTime: null,
      // adegan pendek (227 frame) -> SATU shot: neraca di tengah, kedua
      // karakter mengapit — timbangan harus utuh di frame. Karakter
      // dirapatkan ke ±1,4 + kamera ditarik ke 11,5 m (dari ±2,0 / 8 m
      // keduanya keluar frame).
      cam: { pos: [0, 2.2, 11.5], target: [0, 1.0, 2.8], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 11.5], target: [0, 1.0, 2.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 6, name: "ember: mengapung; seminggu kemudian turun sedikit, makin berat", light: "sore",
      chars: [
        { key: "gilang", x: 46.6, z: 2.8, expr: "calm", action: "celup" },
        { key: "mbah", x: 49.5, z: 3.0, expr: "smile", action: "point" },
      ],
      prop: "ember", propState: "tampil", digitalTime: null, clockTime: null,
      // ZONA HALAMAN (x=48): ember seng di tengah halaman, rumah di belakang.
      // Kamera ditarik ke 13,5 m + noPush (pola S1: FOV portrait sempit).
      cam: { pos: [48, 2.5, 13.5], target: [48, 1.0, 1.2], push: 0.05 },
      shots: [
        { pos: [48, 2.5, 13.5], target: [48, 1.0, 1.2], push: 0.05, noPush: true },
        // close-up ember — noPush: ember + batu harus tetap utuh.
        // Kamera RENDAH (y 0,95) dari samping: dari atas (y 1,3) batu
        // hanya tampak sebagai elips kecil di dalam ember (still f1800
        // ronde 2); dari samping kubah batu di atas air terbaca mengapung.
        // Kamera TEPAT di tengah ember (x 48,0): dari x 48,5 kaki kedua
        // karakter mengintip sebagai serpihan hitam di tepi ember.
        { pos: [48.0, 0.95, 5.0], target: [48, 0.5, 2.6], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "TWIST: letusan gunung berapi, lava berbusa, gelembung gas terperangkap", light: "sore",
      chars: [
        { key: "gilang", x: 46.8, z: 1.2, expr: "shock", action: "lookClock" },
        { key: "mbah", x: 49.2, z: 1.2, expr: "smile", action: "point" },
      ],
      prop: "volcano", propState: "tampil", digitalTime: null, clockTime: null,
      // gunung berapi besar di belakang halaman (z -11.5) + papan diagram
      // massa jenis di samping Mbah Harjo. Kamera TINGGI (y 5,0) menengadah
      // ke gunung: dari (48, 2,6, 8,5) gunung TERTUTUP TOTAL oleh atap
      // rumah — hanya asapnya yang tampak (still f1980 ronde 2). noPush:
      // push-in 41% selama shot 1 akan memotong karakter di bawah frame.
      cam: { pos: [48, 5.0, 12.5], target: [48, 3.2, -10.0], push: 0.05 },
      shots: [
        { pos: [48, 5.0, 12.5], target: [48, 3.2, -10.0], push: 0.05, noPush: true },
        // close-up papan diagram massa jenis — noPush: teks harus utuh.
        { pos: [51.0, 1.6, 1.8], target: [51.3, 1.3, -2.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 8, name: "tenggelam juga: air meresap, batu akhirnya tenggelam; Krakatau 20 tahun", light: "sore",
      chars: [
        { key: "gilang", x: 46.6, z: 2.8, expr: "sad", action: "celup" },
        { key: "mbah", x: 49.5, z: 3.0, expr: "calm", action: "nod" },
      ],
      prop: "ember", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [48.4, 1.4, 5.8], target: [48, 0.5, 2.6], push: 0.05 },
      shots: [
        // shot 1: ember — batu tenggelam ke dasar (noPush: ember utuh).
        // Kamera rendah dari samping (pola S6): batu yang tenggelam
        // hilang di balik dinding ember = terbaca "tenggelam". Kamera
        // tepat di tengah ember (x 48,0) supaya kaki karakter tidak
        // mengintip di tepi ember.
        { pos: [48.0, 0.95, 5.0], target: [48, 0.5, 2.6], push: 0.05, noPush: true },
        // shot 2: peta lautan — batu apung Krakatau hanyut 20 tahun.
        { pos: [45.6, 1.7, 2.2], target: [45.6, 1.4, -2.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 9, name: "rak kamar: batu di rak kamar Gilang, ia tersenyum bangga", light: "warm",
      chars: [
        { key: "gilang", x: 47.6, z: -3.6, expr: "smile", action: "nod" },
      ],
      prop: "rak", propState: "tampil", digitalTime: null, clockTime: null,
      // sudut kamar: dinding rumah + rak kayu + batu apung di rak atas.
      // Gilang digeser mendekat ke rak (47,6) + kamera ditarik supaya
      // Gilang dan rak muat bersama di frame portrait.
      cam: { pos: [47.8, 1.9, 2.6], target: [47.4, 1.3, -4.2], push: 0.05 },
      shots: [
        { pos: [47.8, 1.9, 2.6], target: [47.4, 1.3, -4.2], push: 0.05, noPush: true },
        // close-up rak + batu — noPush: rak harus tetap utuh.
        { pos: [46.9, 1.7, -2.6], target: [46.8, 1.7, -5.4], push: 0.05, noPush: true },
      ],
    },
    {
      id: 10, name: "penutup: Gilang menoleh ke kamera, ajakan berkomentar", light: "warm",
      chars: [
        { key: "gilang", x: 48.0, z: -2.5, expr: "smile", action: "wave" },
      ],
      prop: "rak", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [48, 1.6, 1.8], target: [47.8, 1.1, -2.8], push: 0.05 },
      shots: [
        { pos: [48, 1.6, 1.8], target: [47.8, 1.1, -2.8], push: 0.05 },
        { pos: [48, 1.5, 0.2], target: [48, 1.05, -2.5], push: 0.05, noPush: true },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENE_STARTS[SCENE_STARTS.length - 1] + SCENE_FRAMES[SCENE_FRAMES.length - 1]; // 3450 frame = 115 dtk
export const sceneAt = (f: number): number => {
  let s = 1;
  for (let i = 0; i < SCENE_STARTS.length; i++) if (f >= SCENE_STARTS[i]) s = i + 1;
  return Math.min(SCENES.length, s);
};
export { CAPTIONS, captionAt, KEYWORDS, keywordAt };
