// Dec03_0700 — "Kenapa Laron Berkerumun di Lampu Saat Hujan Turun? #viral"
// Slot Kamis 3 Desember 2026, 07:00 WIB, channel @qennanmusic.
// FINAL — TOTAL 105 dtk = 3150 frame, 1080x1920, 30 fps.
// VO Bodi asli: vo_0700.wav 102,12 dtk, span kata 0,00-101,64 dtk,
// ekor senyap 2,88 dtk. SCENE_STARTS + captions + beats dari word
// timings ASLI (vo_words_3des_0700_corrected.json, 218 kata).
// VO di repo hanya placeholder bisu public/vo-dec03-0700.mp3; VO asli
// di-mux belakangan.
// Gaya hibrida 2 Des: karakter flat RianShort (kepala bulat besar, badan
// kecil, mata titik, outline hitam tebal, warna flat, mulut tertutup tanpa
// lip-sync); lingkungan lebih realistis bertekstur + depth fg/mg/bg
// (panduan RibutApaSih); kamera ganti tiap beat; hard cut; caption dua
// lapis (narasi bawah di kotak hitam semi-transparan, maks 28 karakter;
// kata kunci kinetik BESAR 3,0 dtk).
// Karakter: BIMO (anak 9 thn, kaos kuning, skala 0,75) + MBAH WULAN
// (nenek 68 thn, kebaya ungu, sanggul). Dunia: halaman rumah desa malam
// hujan — rumah + teras + lampu gantung (pusat cerita), pagar bambu,
// pohon, jalan tanah basah + genangan, baskom air, papan nama.
// Cahaya: malam biru gelap + bulan + lampu teras hangat (adegan 1-4, 7-8)
// -> pagi cerah (adegan 5-6, 9-10), dip 8 frame di tiap batas pergantian.
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-dec03-0700-heads.mjs). TIDAK ADA over-shoulder shot.
// Momen spektakuler adegan 8: pusaran ~150 laron mengelilingi lampu +
// sayap berguguran seperti salju.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 3150;
export const DEC03_0700_FRAMES = TOTAL;

// start_frame tiap adegan dari beats_0700.json (FINAL, timings VO asli):
// adegan 1: 0, 2: 352, 3: 768, 4: 1088, 5: 1449, 6: 1675, 7: 1892,
// 8: 2248, 9: 2606, 10: 2867.
export const SCENE_STARTS = [0, 352, 768, 1088, 1449, 1675, 1892, 2248, 2606, 2867];
export const SCENE_FRAMES = [352, 416, 320, 361, 226, 217, 356, 358, 261, 283];

export type PropKind = "none" | "papan" | "baskom" | "peyek";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "malam" | "pagi";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // bimo | wulan
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | siram | petik
  scale?: number; // Bimo anak 9 thn -> 0,75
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

// Lampu teras di (1.6, 2.6, -4.5); pusaran laron berpusat di (1.6, 2.3, -4.3).
// Bimo di kiri halaman (x ~ -1,2), Mbah Wulan di kanan dekat teras (x ~ +2).
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Laron Berkerumun di Lampu Saat Hujan Turun? #viral",
  voFile: "vo-dec03-0700.mp3",
  scenes: [
    {
      id: 1, name: "hook: halaman malam hujan, lampu teras diserbu ribuan laron", light: "malam",
      chars: [
        { key: "bimo", x: -1.4, z: 0.8, ry: -0.3, expr: "worried", action: "point", scale: 0.75 },
        { key: "wulan", x: 1.9, z: -0.9, ry: 0.4, expr: "smile", action: "idle" },
      ],
      prop: "papan", propState: "tampil",
      cam: { pos: [0, 2.8, 14.5], target: [0.5, 1.6, -4.2], push: 0.05, noPush: true },
      shots: [
        { pos: [0, 2.8, 14.5], target: [0.5, 1.6, -4.2], push: 0.05, noPush: true },
        { pos: [-3.8, 2.0, 8.5], target: [0.6, 1.7, -4.0], push: 0.05, noPush: true },
        { pos: [4.5, 2.2, 8.0], target: [0.2, 1.5, -4.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 2, name: "Bimo takut (pertanda buruk), Mbah Wulan tersenyum menenangkan", light: "malam",
      chars: [
        { key: "bimo", x: -1.0, z: 0.5, ry: -0.3, expr: "worried", action: "shakeHead", scale: 0.75 },
        { key: "wulan", x: 1.6, z: -0.6, ry: 0.4, expr: "smile", action: "nod" },
      ],
      prop: "papan", propState: "tampil",
      cam: { pos: [-0.4, 1.8, 7.5], target: [0.3, 1.1, -0.1], push: 0.05 },
      shots: [
        { pos: [-0.4, 1.8, 7.5], target: [0.3, 1.1, -0.1], push: 0.05 },
        { pos: [2.6, 1.6, 5.0], target: [-0.4, 1.0, 0.2], push: 0.05, noPush: true },
        { pos: [-3.0, 1.5, 4.6], target: [0.5, 1.0, -0.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 3, name: "Pertama: laron terbang menuju cahaya, mengejar sesuatu", light: "malam",
      chars: [
        { key: "bimo", x: -0.8, z: -0.2, ry: -0.2, expr: "calm", action: "leanIn", scale: 0.75 },
        { key: "wulan", x: 1.9, z: -0.9, ry: 0.4, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [1.0, 2.2, 1.5], target: [1.6, 2.4, -4.4], push: 0.05 },
      shots: [
        { pos: [1.0, 2.2, 1.5], target: [1.6, 2.4, -4.4], push: 0.05 },
        // shot 2 dari kanan (bukan kiri): shot kiri lama menaruh kepala
        // Bimo 3,3 m dari lensa di tengah bawah frame (f880 r1)
        { pos: [4.0, 2.2, 1.2], target: [1.9, 2.3, -4.4], push: 0.05, noPush: true },
        { pos: [-2.5, 1.9, 2.5], target: [1.6, 2.3, -4.4], push: 0.05, noPush: true },
      ],
    },
    {
      id: 4, name: "Kedua: sayap rontok seperti salju, menempel di baju dan rambut", light: "malam",
      chars: [
        { key: "bimo", x: -0.6, z: 0.2, ry: -0.2, expr: "worried", action: "leanIn", scale: 0.75 },
        { key: "wulan", x: 1.9, z: -0.9, ry: 0.4, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [-0.6, 1.0, 3.2], target: [-0.3, 0.4, -0.3], push: 0.05 },
      shots: [
        { pos: [-0.6, 1.0, 3.2], target: [-0.3, 0.4, -0.3], push: 0.05 },
        { pos: [1.8, 0.9, 2.6], target: [-0.5, 0.5, 0.0], push: 0.05, noPush: true },
        { pos: [-0.2, 2.4, 4.5], target: [-0.4, 0.6, 0.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 5, name: "Ketiga: keesokan pagi, lantai penuh sayap, laronnya hilang", light: "pagi",
      chars: [
        { key: "bimo", x: 0.2, z: 0.6, ry: -0.2, expr: "worried", action: "leanIn", scale: 0.75 },
        { key: "wulan", x: 2.0, z: -1.0, ry: 0.4, expr: "calm", action: "nod" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 1.2, 5.5], target: [0, 0.3, -0.5], push: 0.05 },
      shots: [
        { pos: [0, 1.2, 5.5], target: [0, 0.3, -0.5], push: 0.05 },
        { pos: [-3.0, 1.0, 3.0], target: [0.3, 0.4, -0.6], push: 0.05, noPush: true },
        { pos: [0, 3.2, 5.0], target: [0, 0.2, -0.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 6, name: "Bimo mengintip tanah: laron berpasangan berjalan tanpa sayap", light: "pagi",
      chars: [
        { key: "bimo", x: -0.45, z: 1.9, ry: 0.3, expr: "calm", action: "leanIn", scale: 0.75 },
        { key: "wulan", x: 2.2, z: -1.2, ry: 0.4, expr: "smile", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // kamera dimundur ke 5,6 m (r3: Bimo di (-0,2, 1,5) memenuhi
      // setengah frame kiri, pasangan nyaris tak terlihat, f1770);
      // noPush: push-in 25% selama adegan mendorong Bimo keluar tepi
      // kiri di akhir adegan (f1770 r4)
      cam: { pos: [0.05, 1.6, 5.6], target: [0.05, 0.2, 0.9], push: 0.05, noPush: true },
      shots: [
        { pos: [0.05, 1.6, 5.6], target: [0.05, 0.2, 0.9], push: 0.05, noPush: true },
        { pos: [-1.6, 1.2, 4.0], target: [0.2, 0.2, 0.8], push: 0.05, noPush: true },
        { pos: [0.05, 2.6, 5.2], target: [0.05, 0.15, 0.9], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "TWIST: laron = rayap bersayap, calon raja-ratu, lampu disangka bulan", light: "malam",
      chars: [
        { key: "bimo", x: -1.2, z: 0.6, ry: -0.3, expr: "suspicious", action: "point", scale: 0.75 },
        { key: "wulan", x: 1.9, z: -0.9, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "papan", propState: "tampil",
      cam: { pos: [0, 2.6, 13.5], target: [0.5, 2.0, -5.0], push: 0.05, noPush: true },
      shots: [
        { pos: [0, 2.6, 13.5], target: [0.5, 2.0, -5.0], push: 0.05, noPush: true },
        { pos: [-3.4, 2.2, 6.5], target: [1.2, 2.0, -4.4], push: 0.05, noPush: true },
        { pos: [4.2, 1.8, 5.5], target: [0.5, 2.0, -4.6], push: 0.05, noPush: true },
      ],
    },
    {
      id: 8, name: "SPEKTAKULER: pusaran ribuan laron, sayap seperti salju, pasangan ke tanah lembap", light: "malam",
      chars: [
        // Bimo digeser mendekat ke teras (r1: di (-1,0,0.8) ia keluar
        // frame di kedua shot adegan 8, f2200/f2400)
        { key: "bimo", x: -0.3, z: -0.8, ry: -0.3, expr: "shock", action: "leanIn", scale: 0.75 },
        { key: "wulan", x: 1.9, z: -0.9, ry: 0.4, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      // high-angle direndahkan (r1: dari (0,5.5,6.5) lampu tertutup
      // atap teras + Bimo keluar frame)
      cam: { pos: [0, 4.2, 8.0], target: [1.2, 2.0, -3.8], push: 0.05, noPush: true },
      shots: [
        { pos: [0, 4.2, 8.0], target: [1.2, 2.0, -3.8], push: 0.05, noPush: true },
        { pos: [0, 2.4, 9.0], target: [1.4, 2.2, -4.2], push: 0.05, noPush: true },
        { pos: [-3.2, 3.0, 5.0], target: [1.2, 2.0, -4.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 9, name: "Penutup: bukan pertanda buruk, kehidupan baru; laron di baskom air", light: "pagi",
      chars: [
        { key: "bimo", x: 0.8, z: 0.9, ry: -0.4, expr: "smile", action: "idle", scale: 0.75 },
        { key: "wulan", x: 2.0, z: -0.6, ry: 0.5, expr: "smile", action: "point" },
      ],
      prop: "baskom", propState: "tampil",
      // kamera ditarik mundur (r1: Bimo keluar frame di shot 0, f2600)
      cam: { pos: [1.2, 1.7, 5.8], target: [1.5, 0.7, 0.0], push: 0.05 },
      shots: [
        { pos: [1.2, 1.7, 5.8], target: [1.5, 0.7, 0.0], push: 0.05 },
        { pos: [3.2, 1.6, 4.6], target: [1.4, 0.7, 0.4], push: 0.05, noPush: true },
        { pos: [-1.5, 1.6, 4.0], target: [1.5, 0.7, 0.6], push: 0.05, noPush: true },
      ],
    },
    {
      id: 10, name: "Peyek pagi + pertanyaan komentar", light: "pagi",
      chars: [
        { key: "bimo", x: 0.3, z: 0.8, ry: 0, expr: "smile", action: "wave", scale: 0.75 },
        { key: "wulan", x: 2.0, z: -0.8, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "peyek", propState: "tampil",
      // kamera dinaik + dimundur (r1: kata kunci PEYEK/KOMENTAR menutupi
      // wajah Bimo + Wulan terpotong di tepi kanan, f2902/f2992);
      // noPush: push-in 27% selama shot 0 mendorong Bimo ke tepi kiri
      // di akhir adegan (f2992 r2)
      // FINALISASI (timings asli): puncak KOMENTAR bergeser ke f3016 —
      // masih shot-0 (shot-2 baru mulai f3023), wajah Bimo tertutup
      // "KO"; puncak PEYEK f2956 (shot-0) juga menyentuh tepi kanan
      // wajahnya dengan huruf P. Shot-0 ikut dinaikkan seperti shot-2
      // r7 (kamera y 2,4 -> 3,0, target y 0,7 -> 0,0) supaya wajah
      // Bimo naik di atas pita kata kunci selama shot-0 juga.
      cam: { pos: [0.6, 3.0, 6.2], target: [1.1, 0.0, -0.4], push: 0.05, noPush: true },
      shots: [
        { pos: [0.6, 3.0, 6.2], target: [1.1, 0.0, -0.4], push: 0.05, noPush: true },
        // shot 2 = wide tinggi (r2: shot 2 lama (2,8, 1,8, 4,4) menaruh
        // wajah Bimo tepat di tengah — kata kunci KOMENTAR menutupinya,
        // f3050; r6: kamera (0,6, 2,8, 7,0) masih menaruh kepala Bimo
        // di tepi huruf K — target diturunkan ke tanah (y 0,0) supaya
        // kepala naik di atas pita kata kunci)
        { pos: [0.6, 3.2, 7.0], target: [1.1, 0.0, -0.4], push: 0.05, noPush: true },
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
