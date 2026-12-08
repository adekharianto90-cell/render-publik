// SawitBadak — Sawit vs Badak Sumatera, video Shorts baru (bukan bagian
// dari seri harian 1 Des). Judul: "Badak Sumatera Tinggal 40 Ekor,
// Sawitnya 16 Juta Hektar. Hebat Sekali, Bukan? #viral".
// Gaya 30 Nov (sistem karakter RianShort + kamera RianShort), 9 adegan x
// 10 dtk (TOTAL 2700 frame = 90 s). VO suara bawaan 86,33 dtk
// (vo_sawit_builtin.mp3) — word timings + captions dibangun dari VO itu
// (vo_words_sawit_builtin_corrected.json), span kata 0,00-85,98 dtk.
// Pembagian adegan mengikuti timing VO sebenarnya, BUKAN perkiraan:
//   S1 0-10   hook "Indonesia itu hebat..." (kata 0-8,3 dtk)
//   S2 10-20  sawit 16 juta ha, Riau 3,4 juta ha (8,5-19,7 dtk)
//   S3 20-30  badak Sumatera: terkecil, dua cula (19,9-30,5 dtk)
//   S4 30-40  "dua dari lima spesies" (32,0-38,7 dtk)
//   S5 40-50  habitat terpotong-potong, jantan-betina tak bertemu (38,8-47,1)
//   S6 50-60  Rawa Singkil: sawit ilegal di suaka (51,2-58,8 dtk)
//   S7 60-70  menghitung badak: 47, 45, 40 (60,6-71,5 dtk)
//   S8 70-80  "kita masih punya fotonya" (72,8-78,1 dtk)
//   S9 80-90  penutup: "siapa yang harus mengalah?" (78,1-86,0 dtk)
// TIGA DUNIA (crossfade = dip di tsx di batas zona): hutan hujan Sumatera
// (x=0: S1, S3, S4, S8, S9), kebun sawit (x=48: S2, S5), suaka margasatwa
// Rawa Singkil (x=96: S6, S7).
// Karakter: BADAK (custom 3D — bukan RianChar: tubuh tambun berbulu, dua
// cula kecil; badak2 = badak Jawa: satu cula, lebih kecil, lebih gelap),
// PETANI sawit (RianChar, topi caping, kaos), RANGER (RianChar, seragam
// hijau, topi rimba). Semua karakter HARUS BERGERAK di tiap adegan
// (pose-to-pose tegas dan cepat, tahan di pose akhir; HINDARI sway/drift
// sinus lambat — aturan pengguna 28 Nov 2026). Mulut tertutup, tanpa
// lip-sync. TIDAK ADA over-shoulder shot (planShots menolak shot berisiko).
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-sawit-heads.mjs — kepala badak dihitung dari posisi grup +
// arah hadap ry, offset kepala lokal (0.92, 1.02, 0) x skala, radius 0,30).
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export type PropKind = "truk" | "papan" | "hitung" | "foto" | "dodos" | "none";
export type PropState = "tampil" | "sembunyi" | "muncul";
export type LightKind = "pagi" | "siang" | "sore" | "malam" | "fajar" | "subuh" | "warm";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // badak | badak2 | petani | ranger
  x: number;
  y?: number;
  z?: number; // default -0.15 (belakang); 2.2 = depan
  ry?: number; // arah hadap (badak: 0 = +x, -PI/2 = +z/menghadap kamera)
  scale?: number; // badak2 (badak Jawa) = 0.92
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn
  // badak (custom 3D): walk | graze | look | stand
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

// Zona dunia (absolut, sumbu x): hutan x=0, kebun sawit x=48, suaka x=96.
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Badak Sumatera Tinggal 40 Ekor, Sawitnya 16 Juta Hektar. Hebat Sekali, Bukan? #viral",
  voFile: "vo-sawit-badak.mp3",
  scenes: [
    {
      id: 1, name: "hook: hutan hujan, badak sendirian di kabut pagi", light: "pagi",
      chars: [{ key: "badak", x: 0.2, z: -0.5, ry: -0.7, expr: "calm", action: "walk" }],
      prop: "none", propState: "tampil", digitalTime: null, clockTime: null,
      // hook wide: kamera ditarik mundur (z 8.2 -> 10.8) — di still f150
      // kepala badak terpotong di tepi kanan karena push-in + badak di x 0.5
      cam: { pos: [0, 2.0, 10.8], target: [0, 1.1, -1.0], push: 0.05 },
      shots: [
        { pos: [0, 2.0, 10.8], target: [0, 1.1, -1.0], push: 0.05 },
        // shot 2 ditarik mundur + target ke arah kepala + noPush — di
        // still f240 (akhir shot 2) kepala badak terpotong di tepi kanan
        { pos: [2.2, 1.7, 5.2], target: [0.5, 1.0, -0.4], push: 0.05, noPush: true },
        { pos: [-3.4, 1.1, 5.0], target: [0.2, 0.9, -0.5], push: 0.06, noPush: true },
      ],
    },
    {
      id: 2, name: "kebun sawit: 16 juta hektar, barisan rapi, truk TBS", light: "siang",
      // petani digeser ke x 47.0 (tengah di antara kolom sawit 46.5 dan
      // 47.5) — di still f500 batang sawit tepat di belakang kepalanya
      chars: [{ key: "petani", x: 47.0, z: 3.6, ry: -0.6, expr: "smile", action: "nod" }],
      prop: "truk", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [48, 2.6, 10.5], target: [48, 1.8, -2.0], push: 0.05 },
      shots: [
        { pos: [48, 2.6, 10.5], target: [48, 1.8, -2.0], push: 0.05 },
        { pos: [45.6, 1.7, 6.4], target: [47.0, 1.3, 3.6], push: 0.05 },
        { pos: [52.2, 1.4, 5.6], target: [49.8, 0.9, 2.2], push: 0.05 },
      ],
    },
    {
      id: 3, name: "close-up badak: terkecil, dua cula, kerabat badak wol", light: "pagi",
      chars: [{ key: "badak", x: 0, z: -1.0, ry: -0.9, expr: "calm", action: "graze" }],
      prop: "none", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.3, 3.0], target: [0, 1.0, -0.8], push: 0.05 },
      shots: [
        // shot 1 ditarik mundur (3,0 -> 3,8) + target ke arah kepala +
        // noPush — di still f650 moncong badak terpotong di tepi kanan
        { pos: [0, 1.4, 3.8], target: [0.3, 1.0, -0.7], push: 0.05, noPush: true },
        // close-up ditarik mundur (2.2 -> 2.8/3.2) — di still f800 kepala
        // mengisi seluruh frame dan moncongnya mendominasi
        // noPush: shot 2 berlangsung 135 frame — push-in 22% di akhir shot
        // akan memotong ujung cula (still f1180 di S4 menunjukkan efek ini)
        { pos: [2.8, 1.4, 3.2], target: [0.1, 1.0, -0.6], push: 0.05, noPush: true },
        { pos: [-2.6, 0.9, 4.6], target: [0, 0.9, -1.0], push: 0.06 },
      ],
    },
    {
      id: 4, name: "dua dari lima: dua badak berhadapan di hutan", light: "pagi",
      chars: [
        { key: "badak", x: -1.8, z: -0.5, ry: 0, expr: "calm", action: "look" },
        { key: "badak2", x: 1.8, z: -0.5, ry: Math.PI, scale: 0.92, expr: "calm", action: "look" },
      ],
      prop: "none", propState: "tampil", digitalTime: null, clockTime: null,
      // wide: kamera ditarik jauh (z 9.0 -> 15.5) + noPush — dua badak
      // (rentang ekor -3,0..3,0) tidak muat di frame portrait dari jarak
      // dekat; wide ini belum pernah di-still (f950 baru ditambahkan)
      cam: { pos: [0, 3.0, 15.5], target: [0, 1.0, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 3.0, 15.5], target: [0, 1.0, -0.5], push: 0.05, noPush: true },
        // close-up ditarik mundur + target ke arah kepala — di still f1100
        // moncong badak A terpotong di tepi kanan
        // noPush: shot 2 berlangsung 135 frame — di still f1180 (akhir
        // shot 2) push-in 19% memotong moncong dan ekor
        { pos: [0.5, 1.5, 3.2], target: [-1.1, 1.0, -0.5], push: 0.05, noPush: true },
        { pos: [-0.5, 1.5, 3.2], target: [1.1, 1.0, -0.5], push: 0.05 },
      ],
    },
    {
      id: 5, name: "fragmentasi: dua pulau hutan dipisah barisan sawit", light: "siang",
      // PULAU DIPERSEMPIT (lokal ±5.5 -> ±3.5) + pita sawit MUDA (butini.ts):
      // wide lama dari jarak 10,5 m hanya menampilkan dinding batang sawit
      // dewasa — pulau dan badak tertutup total (still f1250/f1400).
      // Badak menghadap ke kameranya masing-masing (ry -2.4 / -0.74) —
      // sebelumnya menghadap ke pita, jadi close-up hanya menampilkan
      // punggungnya (still f1400).
      chars: [
        { key: "badak", x: 44.5, z: -0.5, ry: -2.4, expr: "sad", action: "look" },
        { key: "badak2", x: 51.5, z: -0.5, ry: -0.74, scale: 0.92, expr: "sad", action: "look" },
      ],
      prop: "none", propState: "tampil", digitalTime: null, clockTime: null,
      // wide TINGGI gaya drone (13 m, 22 m ke belakang) — di still f1250
      // badak kanan terpotong: dua pulau (±3,5 m) tidak muat di frame
      // portrait dari jarak 15 m; dari 26 m + ketinggian 13 m, pita sawit
      // muda (puncak ~2,3 m) tetap terlihat di bawah garis pandang
      cam: { pos: [48, 13.0, 22.0], target: [48, 0.5, -1.0], push: 0.05 },
      shots: [
        { pos: [48, 13.0, 22.0], target: [48, 0.5, -1.0], push: 0.05, noPush: true },
        // noPush: shot 2 berlangsung 135 frame — kepala badak di tepi
        // frame akan terpotong di akhir shot bila push-in dibiarkan
        { pos: [41.0, 2.0, 4.5], target: [44.5, 1.0, -0.5], push: 0.05, noPush: true },
        { pos: [55.0, 2.0, 4.5], target: [51.5, 1.0, -0.5], push: 0.05 },
      ],
    },
    {
      id: 6, name: "Rawa Singkil: papan suaka + sawit ilegal di dalamnya", light: "pagi",
      // ranger BERDIRI DI SEBELAH PAPAN (94.3, -0.5) — di x 93.2 dia
      // keluar dari frame kiri di wide DAN di shot 2 (f1700 ronde 5-6:
      // hanya bayangan + ujung lengan yang terlihat). Di 94.3 dia tepat
      // di kiri papan tanpa menutupi teks (teks mulai x 95.08).
      chars: [{ key: "ranger", x: 94.3, z: -0.5, ry: -0.5, expr: "angry", action: "point" }],
      prop: "papan", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [96, 2.4, 9.5], target: [96, 1.6, -2.0], push: 0.05 },
      shots: [
        { pos: [96, 2.4, 9.5], target: [96, 1.6, -2.0], push: 0.05 },
        // shot 2 DIBINGKAI ULANG sebagai medium-wide ranger + papan.
        // Percobaan pertama (93.0, 7.5) mengeluarkan ranger dari frame
        // kiri (f1700 ronde 5: hanya papan + tiang). Kamera ditarik ke
        // 11,0 m supaya sudut ranger–papan muat di frame portrait.
        { pos: [93.0, 1.8, 11.0], target: [94.6, 1.35, -0.8], push: 0.05, noPush: true },
        { pos: [98.8, 1.7, 5.2], target: [96, 1.7, -2.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "menghitung badak: papan 47 -> 45 -> 40", light: "pagi",
      // ranger BERDIRI DI SEBELAH PAPAN (94.6, -0.3) — di x 94.0 dia
      // terpotong di tepi kiri wide (f1850 ronde 6: hanya sepotong kepala
      // yang terlihat). Di 94.6 dia utuh di frame tanpa menutupi teks
      // papan (teks mulai x 95.34).
      chars: [{ key: "ranger", x: 94.6, z: -0.3, ry: -0.4, expr: "worried", action: "point" }],
      prop: "hitung", propState: "tampil", digitalTime: null, clockTime: null,
      // shot 1 noPush — papan hitung harus tetap utuh selama wide
      cam: { pos: [96, 2.1, 8.8], target: [96, 1.4, -1.2], push: 0.05 },
      shots: [
        { pos: [96, 2.1, 8.8], target: [96, 1.4, -1.2], push: 0.05, noPush: true },
        { pos: [98.4, 1.6, 4.6], target: [96, 1.4, -2.0], push: 0.05, noPush: true },
        { pos: [92.6, 1.6, 3.4], target: [94.6, 1.3, -0.3], push: 0.05 },
      ],
    },
    {
      id: 8, name: "foto badak: bingkai foto di tengah hutan", light: "warm",
      // badak BERDIRI DI SEBELAH FOTO menghadap kamera (ry -1.57) —
      // sebelumnya di (-1.7, 0.4) ry -1.1: badak menyamping, ekornya keluar
      // frame kiri di wide (f1850 S7 menunjukkan pola yang sama).
      // x -1.6 -> -1.2: di still f2150 ronde 8 kepala badak terpotong
      // di tepi kiri wide.
      chars: [{ key: "badak", x: -1.2, z: -0.8, ry: -1.57, expr: "sad", action: "look" }],
      prop: "foto", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.0, 8.6], target: [0, 1.3, -0.8], push: 0.05 },
      shots: [
        { pos: [0, 2.0, 8.6], target: [0, 1.3, -0.8], push: 0.05 },
        { pos: [0, 1.5, 3.4], target: [0, 1.3, -1.5], push: 0.05, noPush: true },
        { pos: [-3.2, 1.4, 3.4], target: [-1.2, 1.0, -0.8], push: 0.05 },
      ],
    },
    {
      id: 9, name: "penutup: siapa yang harus mengalah — badak, atau sawit?", light: "warm",
      chars: [{ key: "badak", x: -0.7, z: 0.6, ry: -0.9, expr: "calm", action: "stand" }],
      prop: "foto", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.3, 10.0], target: [0, 1.4, -0.8], push: 0.05 },
      shots: [
        // shot 1 noPush — badak + foto harus tetap utuh selama wide
        { pos: [0, 2.3, 10.0], target: [0, 1.4, -0.8], push: 0.05, noPush: true },
        // noPush: shot 2 berlangsung 135 frame — ekor badak terpotong di
        // akhir shot bila push-in dibiarkan
        { pos: [0.2, 1.9, 6.2], target: [-0.3, 1.2, -0.6], push: 0.05, noPush: true },
        { pos: [0, 3.2, 9.0], target: [0, 1.2, -0.5], push: 0.06 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENES.length * SCENE_FRAMES; // 2700 frames = 90 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
