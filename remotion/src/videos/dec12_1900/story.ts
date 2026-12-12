// Dec12_1900 — "Kenapa Kacang Tanah Berbuah di Dalam Tanah, Padahal
// Bunganya di Atas? #viral"
// Slot 19:00 Sabtu 12 Desember 2026, channel @qennanmusic.
// FINAL — TOTAL 2880 frame = 96,0 dtk (VO Bodi asli 92,86 dtk, span kata
// 0,00-92,62 dtk). VO di repo hanya placeholder bisu
// public/vo-dec12-1900.mp3; VO asli di-mux belakangan.
// Karakter flat RianChar (kepala bulat besar, badan kecil, mata titik,
// outline hitam tebal, mulut tertutup tanpa lip-sync); ladang kacang
// berbedeng tanah gembur + bedeng tengah CROSS-SECTION tanah berlapis
// (polong berjaring di bawah tanah, ginofor menusuk masuk), petak kanan
// kering retak (ginofor gagal), rumah kampung, pagar bambu, jalan tanah,
// papan KAMPUNG WONOSARI, rumput helai. Kamera multi-shot hard cut
// ~2,4 dtk + push-in pelan tiap shot, tanpa over-shoulder. Caption dua
// lapis maks 28 karakter + kata kunci kinetik BESAR 3,0 dtk.
// Cahaya: pagi hangat (S1-2) -> siang terik (S3-6) -> sore keemasan
// (S7-10, SPEKTAKULER S8 ginofor) -> malam biru + bulan (S11).
// ANTI-TEMBUS: jarak kepala >= 1,40 m (scripts/audit-dec12-1900.ts).
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 2880;
export const DEC12_1900_FRAMES = TOTAL;

// start_frame tiap adegan dari vo_words_12des_1900.json (FINAL)
export const SCENE_STARTS = [0, 304, 612, 776, 1090, 1284, 1491, 1656, 1860, 2161, 2305];
export const SCENE_FRAMES = [283, 288, 144, 290, 169, 190, 155, 181, 283, 121, 575];

export type PropKind = "none" | "cangkul" | "tanaman";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // marni | suroto | penyuluh | cucu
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

// Bedeng tengah cross-section di (0,-2,0), muka tanah z=-1,44, tanaman
// hero (-0,35,0,95,-2,1), bunga hero dunia (-0,07,1,37,-1,68), polong
// hero (0,4,0,3,-1,34). Petak kering (3,6,-2,0). Keranjang (-2,9,0,7).
// Papan kampung (-5,4,0,9). Rumah (-9,-6). Jalan z~4,4. Pagar z 7,8.
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Kacang Tanah Berbuah di Dalam Tanah, Padahal Bunganya di Atas? #viral",
  voFile: "vo-dec12-1900.mp3",
  scenes: [
    {
      id: 1, name: "hook pagi: aturan aneh musim panen, buah bersembunyi di dalam tanah", light: "pagi",
      chars: [
        { key: "marni", x: -1.72, z: 1.8, expr: "calm", action: "point" },
        { key: "cucu", x: -0.15, z: 2.15, expr: "shock", action: "point", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.7, 12.5], target: [-0.6, 1.7, -2.0], push: 0.05 },
      multi: true, // 283f -> 4 shot
      shots: [
        { pos: [0, 2.7, 12.5], target: [-0.6, 1.7, -2.0], push: 0.05 },
        { pos: [-1.0, 1.9, 8.0], target: [-1.0, 1.2, 1.9], push: 0.05 },
        { pos: [0.4, 2.0, 6.5], target: [-0.4, 0.9, -2.0], push: 0.05 },
        // kata kunci BUAH DI TANAH (f238): CLOSE cross-section polong
        // di dalam tanah — TANPA wajah.
        { pos: [0.2, 1.35, 2.6], target: [0.05, 0.65, -1.5], push: 0.05 },
      ],
    },
    {
      id: 2, name: "pagi: bunga kuning mekar di atas, Bu Marni menunjukkan ke cucu, seminggu hilang", light: "pagi",
      chars: [
        { key: "marni", x: -1.72, z: 1.8, expr: "smile", action: "point" },
        { key: "cucu", x: -0.15, z: 2.15, expr: "smile", action: "leanIn", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.6, 1.8, 2.2], target: [-0.15, 1.25, -1.7], push: 0.05 },
      multi: true, // 288f -> 4 shot
      shots: [
        // CLOSE-UP bunga kuning hero di atas tanah
        { pos: [0.6, 1.8, 2.2], target: [-0.15, 1.25, -1.7], push: 0.05 },
        { pos: [-1.0, 1.9, 8.0], target: [-1.0, 1.2, 1.9], push: 0.05 },
        { pos: [-1.5, 2.0, 7.5], target: [-1.95, 0.9, -1.5], push: 0.05 },
        { pos: [0, 2.7, 12.5], target: [-0.6, 1.7, -2.0], push: 0.05 },
      ],
    },
    {
      id: 3, name: "siang: Pak Suroto mengira bunga rontok dimakan ayam", light: "siang",
      chars: [
        { key: "suroto", x: 1.62, z: 1.7, expr: "suspicious", action: "shakeHead" },
        { key: "marni", x: -1.72, z: 1.8, expr: "worried", action: "armsCrossed" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.5, 12.5], target: [0, 1.4, -0.5], push: 0.05 },
      multi: true, // 144f -> 2 shot
      shots: [
        { pos: [0, 2.5, 12.5], target: [0, 1.4, -0.5], push: 0.05 },
        // MEDIUM ayam mematuk tanah dekat Pak Suroto
        { pos: [3.6, 1.3, 4.4], target: [2.55, 0.45, 0.45], push: 0.05 },
      ],
    },
    {
      id: 4, name: "siang: tanah digali, tangkai seperti jarum menusuk ke bawah, polong membesar", light: "siang",
      chars: [
        { key: "marni", x: -1.72, z: 1.8, expr: "shock", action: "leanIn" },
        { key: "cucu", x: -0.15, z: 2.15, expr: "shock", action: "point", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.5, 11.5], target: [-0.5, 1.3, -1.0], push: 0.05 },
      multi: true, // 290f -> 4 shot
      shots: [
        { pos: [0, 2.5, 11.5], target: [-0.5, 1.3, -1.0], push: 0.05 },
        // kata kunci TANGKAI SEPERTI JARUM (f839): CLOSE ginofor
        // menusuk muka tanah — TANPA wajah.
        { pos: [0.35, 1.5, 2.4], target: [0.15, 0.8, -1.5], push: 0.05 },
        { pos: [-1.0, 1.9, 8.0], target: [-1.0, 1.2, 1.9], push: 0.05 },
        { pos: [0.2, 1.1, 2.2], target: [0.2, 0.45, -1.45], push: 0.05 },
      ],
    },
    {
      id: 5, name: "siang: warga menyebut buah yang malu, bersembunyi dari pencuri", light: "siang",
      chars: [
        { key: "suroto", x: 1.62, z: 1.7, expr: "suspicious", action: "armsCrossed" },
        { key: "marni", x: -1.72, z: 1.8, expr: "worried", action: "nod" },
        { key: "cucu", x: -0.15, z: 2.15, expr: "calm", action: "idle", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.6, 12.5], target: [0, 1.5, -0.5], push: 0.05 },
      multi: true, // 169f -> 2 shot
      shots: [
        { pos: [0, 2.6, 12.5], target: [0, 1.5, -0.5], push: 0.05 },
        { pos: [1.62, 1.9, 6.5], target: [1.62, 1.2, 1.7], push: 0.05 },
      ],
    },
    {
      id: 6, name: "siang terik: petak tanah mengeras setelah kemarau, hampir tidak berpolong", light: "siang",
      chars: [
        { key: "marni", x: -1.72, z: 1.8, expr: "sad", action: "shakeHead" },
        { key: "suroto", x: 1.62, z: 1.7, expr: "worried", action: "leanIn" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [3.6, 1.6, 2.6], target: [3.55, 0.55, -1.8], push: 0.05 },
      multi: true, // 190f -> 3 shot
      shots: [
        // CLOSE petak kering retak + ginofor membengkok gagal
        { pos: [3.6, 1.6, 2.6], target: [3.55, 0.55, -1.8], push: 0.05 },
        { pos: [0, 2.6, 12.5], target: [0.05, 1.4, -1.0], push: 0.05 },
        { pos: [-1.72, 1.9, 6.5], target: [-1.72, 1.2, 1.8], push: 0.05 },
      ],
    },
    {
      id: 7, name: "sore: penyuluh menggali satu tanaman utuh, memperlihatkan ke warga", light: "sore",
      chars: [
        { key: "penyuluh", x: 1.78, z: 1.5, expr: "calm", action: "point" },
        { key: "marni", x: -1.72, z: 1.8, expr: "shock", action: "leanIn" },
        { key: "cucu", x: -0.15, z: 2.15, expr: "shock", action: "point", scale: 0.7 },
      ],
      prop: "tanaman", propState: "tampil",
      cam: { pos: [0, 2.6, 12.5], target: [0.2, 1.5, -0.5], push: 0.05 },
      multi: true, // 155f -> 2 shot
      shots: [
        { pos: [0, 2.6, 12.5], target: [0.2, 1.5, -0.5], push: 0.05 },
        // MEDIUM penyuluh + tanaman cabutan berpolong bergantungan
        { pos: [2.0, 1.8, 6.0], target: [1.95, 1.05, 0.9], push: 0.05 },
      ],
    },
    {
      id: 8, name: "SORE SPEKTAKULER: bakal buah memanjang jadi ginofor, mendorong masuk tanah gembur", light: "sore",
      chars: [
        { key: "penyuluh", x: 1.78, z: 1.5, expr: "calm", action: "point" },
        { key: "cucu", x: -0.15, z: 2.15, expr: "shock", action: "point", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.6, 1.8, 2.2], target: [-0.15, 1.25, -1.7], push: 0.05 },
      multi: true, // 181f -> 3 shot
      shots: [
        // bunga diserbuki di atas tanah
        { pos: [0.6, 1.8, 2.2], target: [-0.15, 1.25, -1.7], push: 0.05 },
        // kata kunci GINOFOR MASUK TANAH (f1754): CLOSE cross-section
        // ginofor menusuk + kilau — TANPA wajah.
        { pos: [0.35, 1.5, 2.4], target: [0.15, 0.8, -1.5], push: 0.05 },
        { pos: [0, 2.6, 12.5], target: [0.2, 1.5, -0.5], push: 0.05 },
      ],
    },
    {
      id: 9, name: "sore: di tanah gelap lembap ujung jadi polong; tanah keras ginofor gagal", light: "sore",
      chars: [
        { key: "penyuluh", x: 1.78, z: 1.5, expr: "calm", action: "nod" },
        { key: "marni", x: -1.72, z: 1.8, expr: "smile", action: "nod" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.2, 1.1, 2.2], target: [0.2, 0.45, -1.45], push: 0.05 },
      multi: true, // 283f -> 4 shot
      shots: [
        // CLOSE polong membesar di tanah gelap
        { pos: [0.2, 1.1, 2.2], target: [0.2, 0.45, -1.45], push: 0.05 },
        { pos: [0, 2.6, 12.5], target: [0, 1.5, -0.5], push: 0.05 },
        // petak keras: ginofor gagal masuk
        { pos: [3.6, 1.6, 2.6], target: [3.55, 0.55, -1.8], push: 0.05 },
        { pos: [1.78, 1.9, 6.5], target: [1.78, 1.2, 1.5], push: 0.05 },
      ],
    },
    {
      id: 10, name: "sore: petani menggemburkan tanah sebelum bunga layu", light: "sore",
      chars: [
        { key: "suroto", x: 1.62, z: 1.7, expr: "smile", action: "petik" },
        { key: "marni", x: -1.72, z: 1.8, expr: "smile", action: "nod" },
      ],
      prop: "cangkul", propState: "tampil",
      cam: { pos: [1.6, 1.9, 6.5], target: [1.55, 0.95, 1.0], push: 0.05 },
      multi: true, // 121f -> 2 shot
      shots: [
        { pos: [1.6, 1.9, 6.5], target: [1.55, 0.95, 1.0], push: 0.05 },
        { pos: [0, 2.6, 12.5], target: [0, 1.5, -0.5], push: 0.05 },
      ],
    },
    {
      id: 11, name: "penutup malam: cucu menunggu tanah bercerita + pertanyaan komentar", light: "malam",
      chars: [
        { key: "marni", x: -1.72, z: 1.8, expr: "smile", action: "wave" },
        { key: "cucu", x: -0.15, z: 2.15, expr: "smile", action: "wave", scale: 0.7 },
        { key: "suroto", x: 1.62, z: 1.7, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.7, 12.5], target: [0, 1.7, -0.5], push: 0.05 },
      multi: true, // 575f -> 9 shot
      shots: [
        { pos: [0, 2.7, 12.5], target: [0, 1.7, -0.5], push: 0.05 },
        { pos: [-1.0, 1.9, 8.0], target: [-1.0, 1.2, 1.9], push: 0.05 },
        // kata kunci TANAH BERCERITA (f2442): CLOSE polong di tanah
        // malam — TANPA wajah.
        { pos: [0.2, 1.2, 2.4], target: [0.1, 0.55, -1.45], push: 0.05 },
        { pos: [-2.95, 1.3, 4.6], target: [-2.85, 0.45, 0.6], push: 0.05 },
        // langit malam + bulan
        { pos: [3.5, 2.8, 3.0], target: [-8, 8.5, -4], push: 0.05 },
        { pos: [-0.15, 1.5, 6.0], target: [-0.15, 0.9, 2.15], push: 0.05 },
        { pos: [1.62, 1.9, 6.5], target: [1.62, 1.2, 1.7], push: 0.05 },
        { pos: [0.6, 1.8, 2.4], target: [-0.15, 1.2, -1.7], push: 0.05 },
        { pos: [0, 2.8, 12.5], target: [0, 1.6, -1.0], push: 0.05 },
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
