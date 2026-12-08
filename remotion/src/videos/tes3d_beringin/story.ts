// Tes3dBeringin — "Kenapa Pohon Beringin Tua Itu Bercahaya Saat
// Hujan Turun? #viral" — VIDEO TES 3D one-off (di luar slot harian).
// 77 dtk = 2310 frame, 1080x1920, 30 fps. VO Bodi (vo-bodi.wav, 74,13
// dtk, 138 kata) — di repo hanya placeholder bisu
// public/vo-tes3d-beringin.mp3; VO asli di-mux belakangan.
// Batas scene dari word timings faster-whisper (model small, id) pada
// vo-bodi.wav — BUKAN estimasi kata: P1 berakhir 13,30 dtk, P2 32,02,
// P3 52,06, P4 62,12, P5 73,62. Scene 3/4/5/6 dipotong di jeda antar
// kalimat (26,3 / 32,8 / 42,0 / 63,2 dtk).
// Gaya hibrida 2 Des (panduan RibutApaSih): karakter flat RianShort
// (kepala bulat besar, badan kecil, mata titik, outline hitam tebal,
// warna flat, mulut tertutup tanpa lip-sync); lingkungan bertekstur
// + depth fg/mg/bg; cahaya mengikuti babak (siang -> senja -> malam
// hujan -> magis -> hangat); kamera ganti tiap beat; hard cut;
// caption dua lapis.
// Dunia: alun-alun desa — BERINGIN RAKSASA di (0, 0, -2.5) dengan
// batang berlubang + celah kayu bercahaya, jalan batu, rumah beratap
// genteng, menara jam, umbul-umbul, papan "ALUN-ALUN".
// Karakter: DIMAS (anak 10 th, kaos putih, skala 0,8) + IBU + ANAK
// (skala 0,72, bersembunyi di balik ibu) + WARGA1 + WARGA2.
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-tes3d-beringin-heads.mjs). TIDAK ADA over-shoulder shot.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 2310;
export const TES3D_BERINGIN_FRAMES = TOTAL;

// Batas scene (frame) dari faster-whisper: S1 0-450 (P1), S2 450-789
// (P2 bag. 1: hujan + cahaya muncul), S3 789-984 (P2 bag. 2: takut),
// S4 984-1260 (P3 bag. 1: Dimas mendekat + mengintip),
// S5 1260-1896 (P3 bag. 2 + P4: twist kunang-kunang),
// S6 1896-2310 (P5: penutup hangat + ekor senyap s.d. 2310).
export const SCENE_STARTS = [0, 450, 789, 984, 1260, 1896];
export const SCENE_FRAMES = [450, 339, 195, 276, 636, 414];

export type PropKind = "none" | "papan";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "siang" | "senja" | "malam" | "magis" | "hangat";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // dimas | ibu | anak | warga1 | warga2
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | siram | petik
  scale?: number; // dimas 0.8, anak 0.72 (kepala y = 1.44 * scale — scan membacanya)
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

// Beringin raksasa di (0, 0, -2.5). Alun-alun: jalan batu di depan
// (z ~ 3.9), rumah + menara jam di belakang (z -6..-9), umbul-umbul
// di tepi jalan. Warga berdiri di sisi jalan menghadap pohon.
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Pohon Beringin Tua Itu Bercahaya Saat Hujan Turun? #viral",
  voFile: "vo-tes3d-beringin.mp3",
  scenes: [
    {
      id: 1, name: "hook: wide alun-alun siang, beringin raksasa di tengah", light: "siang",
      chars: [
        { key: "warga1", x: -3.6, z: 1.6, ry: -0.3, expr: "calm", action: "idle" },
        { key: "warga2", x: 4.2, z: 0.6, ry: 0.4, expr: "calm", action: "idle" },
      ],
      prop: "papan", propState: "tampil",
      // wide ditarik mundur (r1: kamera z=16 terlalu dekat — kanopi
      // memenuhi frame, warga di tepi terpotong)
      cam: { pos: [0, 4.5, 21.5], target: [0, 3.5, -2.5], push: 0.05, noPush: true },
      shots: [
        { pos: [0, 4.5, 21.5], target: [0, 3.5, -2.5], push: 0.05, noPush: true },
        { pos: [-4.5, 2.6, 12.5], target: [0, 2.4, -2.5], push: 0.05, noPush: true },
        { pos: [4.8, 2.6, 13.0], target: [-0.4, 2.4, -2.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 2, name: "misteri: close-up batang berlubang, hujan, cahaya menyala dari celah", light: "senja",
      chars: [],
      prop: "papan", propState: "tampil",
      // noPush di shot 1 (r1: push-in 29% menggeser celah keluar frame
      // di akhir shot); shot 2 ditarik mundur (r1: terlalu dekat).
      cam: { pos: [0.4, 1.7, 2.6], target: [0, 1.5, -2.2], push: 0.05, noPush: true },
      shots: [
        { pos: [0.4, 1.7, 2.6], target: [0, 1.5, -2.2], push: 0.05, noPush: true },
        // shot 2 dari kiri-depan, dekat sumbu shot 1 (r7: kamera
        // [-1,4, 1,4, 2,2] memasukkan tepi papan yang terpotong di
        // kiri frame; kamera baru menempatkan papan jauh di luar frame)
        { pos: [-0.9, 1.4, 2.2], target: [0, 1.5, -2.3], push: 0.05, noPush: true },
        { pos: [-1.6, 2.0, 1.2], target: [0, 1.6, -2.4], push: 0.05, noPush: true },
      ],
    },
    {
      id: 3, name: "takut: warga menatap pohon dari jauh, anak bersembunyi di balik ibu", light: "senja",
      chars: [
        { key: "ibu", x: -2.2, z: 1.8, ry: -0.2, expr: "worried", action: "armsCrossed" },
        { key: "anak", x: -1.2, z: 2.8, ry: -0.3, expr: "worried", action: "idle", scale: 0.72 },
        { key: "warga1", x: 2.8, z: 1.5, ry: 0.5, expr: "worried", action: "point" },
      ],
      prop: "papan", propState: "tampil",
      // shot 1 ditarik mundur (r1: ibu terpotong di tepi kiri, warga1
      // di luar frame, papan terpotong; r2: warga1 masih di luar frame
      // — kelompok selebar 5,0 m butuh kamera z=14).
      // noPush: adegan ini hanya 195 frame (< 240) sehingga planShots
      // TIDAK PERNAH memakai shot 2 — push-in 29% di akhir adegan
      // memotong papan di tepi kiri (r4: f978). Shot 2 di bawah ini
      // dead code (seperti shot 3 di semua adegan).
      cam: { pos: [0.5, 2.2, 14.0], target: [0.2, 1.2, 1.0], push: 0.05, noPush: true },
      shots: [
        { pos: [0.5, 2.2, 14.0], target: [0.2, 1.2, 1.0], push: 0.05, noPush: true },
        // shot 2 = close-up warga1 menunjuk ke pohon (r3: kamera lama
        // [4,6, 1,6, 5,2] memotong papan "ALUN-ALUN" di tepi kiri;
        // kamera baru menempatkan papan 21° di luar sumbu pandang)
        { pos: [4.4, 1.6, 3.6], target: [2.6, 1.3, 1.4], push: 0.05, noPush: true },
        { pos: [-4.4, 1.7, 6.0], target: [0.4, 1.3, 1.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 4, name: "penyelidikan: malam hujan deras, Dimas berjalan mendekat lalu mengintip lubang", light: "malam",
      chars: [
        { key: "dimas", x: 0.9, z: -0.6, ry: 0.1, expr: "calm", action: "leanIn", scale: 0.8 },
      ],
      prop: "papan", propState: "tampil",
      cam: { pos: [3.8, 2.0, 8.0], target: [1.2, 1.3, -0.5], push: 0.05 },
      shots: [
        { pos: [3.8, 2.0, 8.0], target: [1.2, 1.3, -0.5], push: 0.05 },
        // shot 2: target di dekat kepala Dimas (0,5, 1,25, -1,3) supaya
        // Dimas lolos shotRisky sebagai SUBJEK (jarak kepala-target
        // 0,68 < 1,0) — kamera lama [1,6, 1,5, 1,2] menarget lubang
        // dan kepala Dimas 1,96 m dari lensa tepat di garis pandang.
        { pos: [2.0, 1.6, 1.6], target: [0.5, 1.25, -1.3], push: 0.05, noPush: true },
        { pos: [-2.0, 1.6, 2.0], target: [0.4, 1.2, -2.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 5, name: "TWIST: di dalam lubang batang — ribuan kunang-kunang berkerumun, cahaya meledak lewat celah", light: "magis",
      chars: [],
      prop: "papan", propState: "tampil",
      // shot 1: dari luar, celah kayu + glow. shot 2: kamera MASUK ke
      // dalam lubang (interior cavity BackSide) — swarm padat + sayap
      // bergetar + glow puncak di jendela keyword (45,1-48,1 dtk).
      cam: { pos: [0, 1.7, 3.2], target: [0, 1.5, -2.5], push: 0.05 },
      shots: [
        { pos: [0, 1.7, 3.2], target: [0, 1.5, -2.5], push: 0.05 },
        { pos: [0.25, 1.5, -1.55], target: [0, 1.6, -3.1], push: 0.05, noPush: true },
        { pos: [-0.3, 1.2, 1.8], target: [0, 1.5, -2.4], push: 0.05, noPush: true },
      ],
    },
    {
      id: 6, name: "penutup: wide alun-alun malam hujan, pohon bercahaya, warga berkumpul tersenyum", light: "hangat",
      chars: [
        { key: "dimas", x: 0.8, z: 1.2, ry: -0.1, expr: "smile", action: "wave", scale: 0.8 },
        // ibu digeser ke kiri (r1: kepala ibu menutupi "DESA KAMI" di
        // papan pada wide adegan 6)
        { key: "ibu", x: -3.0, z: 2.0, ry: -0.2, expr: "smile", action: "nod" },
        { key: "anak", x: -1.6, z: 3.0, ry: -0.2, expr: "smile", action: "wave", scale: 0.72 },
        { key: "warga1", x: 3.0, z: 1.8, ry: 0.3, expr: "smile", action: "nod" },
        { key: "warga2", x: -4.0, z: 0.8, ry: -0.4, expr: "smile", action: "idle" },
      ],
      prop: "papan", propState: "tampil",
      // wide ditarik mundur (r1: kanopi terpotong di atas, warga1
      // terpotong di tepi kanan); r3: geser tengah ke x=-0,5 + mundur
      // ke z=18,5 (r2: warga2 terpotong di tepi kiri)
      cam: { pos: [-0.5, 3.4, 18.5], target: [-0.5, 3.2, -2.5], push: 0.05, noPush: true },
      shots: [
        { pos: [-0.5, 3.4, 18.5], target: [-0.5, 3.2, -2.5], push: 0.05, noPush: true },
        { pos: [0, 2.6, 11.5], target: [0, 1.8, -1.0], push: 0.05, noPush: true },
        { pos: [4.6, 2.2, 9.5], target: [-0.5, 1.8, -2.0], push: 0.05, noPush: true },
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
