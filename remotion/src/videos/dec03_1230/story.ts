// Dec03_1230 — "Kenapa Kucing Selalu Mendarat dengan Kakinya? #viral"
// Slot Kamis 3 Desember 2026, 12:30 WIB, channel @qennanmusic (KV ID 33).
// *** FINAL — dari VO ASLI Bodi (vo_1230.wav, 104,99 dtk; word timings
// vo_words_3des_1230_corrected.json, 221/221 kata, span 0,00-104,74 dtk).
// TOTAL 107 dtk = 3210 frame (VO + ekor 2,01 dtk), 1080x1920, 30 fps.
// SCENE_STARTS/SCENE_FRAMES dari timings asli (gen_final_1230.py);
// caption + keywords di captions.ts juga dari timings asli.
// Gaya hibrida 2 Des: karakter flat RianShort (kepala bulat besar, badan kecil,
// mata titik, outline hitam tebal, mulut tertutup tanpa lip-sync); halaman +
// atap rumah desa siang bertekstur + depth fg/mg/bg (panduan RibutApaSih);
// kamera ganti tiap 2-4 detik (2 shot per adegan, hard cut 50% — planShots
// lokal di butini.ts, BUKAN planShots rianCam yang hanya reframe di 55% dan
// satu shot untuk adegan < 240 frame); caption dua lapis.
// SATU lokasi: halaman rumah desa Ayu (rumah x -2, atap genteng, pagar bambu
// z 4,6, kursi, meja, pohon mangga). Cahaya per babak: siang terik adegan
// 1-10 -> sore hangat adegan 11-17.
// Tokoh: AYU (8 tahun, build kid, dress pink) + MILO (kucing oranye, model
// 3D primitif: badan lentur dua segmen, ekor terangkat) + ANAK KUCING
// (mini Milo skala 0,55, adegan 14-15).
// Momen spektakuler: adegan 12 — putaran Milo di udara dalam GERAK LAMBAT
// (jatuh dari atap selama ~85% adegan, roll pi -> 0 + puntiran depan/belakang
// berlawanan arah, kaki merentang), kata kunci "0,3 DETIK" + kick 7 frame.
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-dec03-1230-heads.mjs; kepala Ayu y=1,07 kid-build, Milo
// y=0,42, anak kucing y=0,23). TIDAK ADA over-shoulder shot (planShots lokal
// menolak shot berisiko via shotRisky).
// Milo JATUH di adegan 1, 5, 6, 8, 12: posisi story memakai y=0 (tanah —
// jarak terdekat) supaya scan mengukur jarak minimum sepanjang jatuhnya.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 3210;
// Start frame tiap adegan (dari beats_1230.json, timings VO asli).
export const SCENE_STARTS = [0, 199, 401, 574, 686, 911, 1105, 1343, 1553, 1789, 1925, 2154, 2314, 2489, 2673, 2803, 3007];
export const SCENE_FRAMES = [199, 202, 173, 112, 225, 194, 238, 210, 236, 136, 229, 160, 175, 184, 130, 204, 203];
export type PropKind = "board" | "stake" | "none";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "siang" | "sore";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // ayu | milo | kitten
  x: number;
  y?: number;
  z?: number; // default 0
  ry?: number;
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn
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
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

// Koordinat kunci dunia (butini.ts):
// rumah x -2 (dinding depan z -2,2; atap: bubung y 3,7 z -3,7, lis y 2,55 z -1,4);
// Milo jatuh dari atap (-2,0, 2,8, -1,9) -> tanah (-2,0, 0, -0,6).
// pagar bambu z 4,6 (Milo melompat dari (3,0, 1,1, 4,6) -> (3,0, 0, 3,4)).
// kursi (1,0, 0, 1,6) dudukan y 0,48; meja (-3,4, 0, 1,2) atas y 0,8.
// pohon mangga (5,0, 0, -1,0); papan diagram (-0,6, 0, 0,7); patok 1 meter (-0,2, 0, 0,8).
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Kucing Selalu Mendarat dengan Kakinya? #viral",
  voFile: "vo-dec03-1230.mp3",
  scenes: [
    {
      id: 1, name: "S1a hook: Milo jatuh dari atap, Ayu menjerit", light: "siang",
      chars: [
        { key: "ayu", x: 0.7, z: 2.6, expr: "shock", action: "leanIn" },
        { key: "milo", x: -2.0, y: 0, z: -0.6, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // wide rumah + atap: Milo duduk di ujung atap (u 0-0,15), lalu
      // tergelincir + berputar (butini.ts). Ayu di (0,7, 2,6) — r2: di
      // (0,9, 2,6) Ayu setengah terpotong tepi kanan shot 2 (f120/f152).
      // Shot 2 two-shot dari jauh.
      cam: { pos: [0.5, 2.6, 11.5], target: [-0.9, 2.0, -1.0], push: 0.05 },
      shots: [
        { pos: [0.5, 2.6, 11.5], target: [-0.9, 2.0, -1.0], push: 0.05 },
        { pos: [0.2, 1.9, 8.5], target: [-0.6, 1.0, 0.8], push: 0.05 },
      ],
    },
    {
      id: 2, name: "S1b Milo mendarat sempurna, berjalan santai", light: "siang",
      chars: [
        { key: "ayu", x: 1.0, z: 2.4, expr: "worried", action: "leanIn" },
        { key: "milo", x: -1.2, y: 0, z: 0.6, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // Milo berjalan santai x -2,0 -> -1,2 (butini.ts), ekor terangkat.
      // Shot 1 two-shot ditarik mundur (r1: Ayu di luar frame). Shot 2
      // close-up Milo + ekor. Keyword MENDARAT SEMPURNA 7,58 dtk (VO asli).
      cam: { pos: [0.0, 1.8, 9.0], target: [-0.2, 0.9, 1.0], push: 0.05 },
      shots: [
        { pos: [0.0, 1.8, 9.0], target: [-0.2, 0.9, 1.0], push: 0.05 },
        { pos: [-0.4, 0.9, 3.6], target: [-1.2, 0.45, 0.6], push: 0.05 },
      ],
    },
    {
      id: 3, name: "S2a ekor Milo tetap terangkat tinggi", light: "siang",
      chars: [
        { key: "ayu", x: 1.2, z: 2.2, expr: "calm", action: "leanIn" },
        { key: "milo", x: -0.6, y: 0, z: 1.0, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // medium Ayu memperhatikan (kamera ditarik mundur — r1 Ayu di luar
      // frame); shot 2 close-up ekor terangkat Milo (ditarik mundur sedikit
      // supaya ujung ekor tidak terpotong tepi atas). Shot 1 y 2,2 (r2:
      // dari y 1,7 bilah pagar menutupi badan bawah Milo, f400).
      cam: { pos: [0.4, 2.2, 8.5], target: [0.0, 0.9, 1.4], push: 0.05 },
      shots: [
        { pos: [0.4, 2.2, 8.5], target: [0.0, 0.9, 1.4], push: 0.05 },
        { pos: [0.2, 1.1, 4.6], target: [-0.6, 0.55, 1.0], push: 0.05 },
      ],
    },
    {
      id: 4, name: "S2b Ayu penasaran, memperhatikan Milo seharian", light: "siang",
      chars: [
        { key: "ayu", x: 1.2, z: 2.2, expr: "suspicious", action: "leanIn" },
        { key: "milo", x: -0.6, y: 0, z: 1.0, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // adegan pendek 84 frame — shot 1 close-up Ayu menatap (r1: Ayu
      // terpotong tepi kanan karena target di tengah); shot 2 close-up Milo.
      cam: { pos: [0.4, 1.5, 5.0], target: [0.9, 1.0, 2.2], push: 0.05 },
      shots: [
        { pos: [0.4, 1.5, 5.0], target: [0.9, 1.0, 2.2], push: 0.05 },
        { pos: [0.0, 1.0, 4.0], target: [-0.6, 0.55, 1.0], push: 0.05 },
      ],
    },
    {
      id: 5, name: "S3 pertama: Milo jatuh dari kursi, berputar di udara", light: "siang",
      chars: [
        { key: "ayu", x: -1.2, z: 2.8, expr: "worried", action: "leanIn" },
        { key: "milo", x: 1.0, y: 0, z: 2.4, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // Milo duduk di kursi (1,0, 0,48, 1,6) u 0-0,2, lalu jatuh ke
      // (1,0, 0, 2,4) dengan putaran penuh (butini.ts). Shot 1 two-shot
      // ditarik mundur (r1: Ayu di luar frame). Shot 2 dari sisi kanan
      // (r3: shot 2 lama [2,0, 0,7, 4,4] DITOLAK shotRisky — torso "hantu"
      // Milo setinggi dewasa 0,9 m dianggap menghalangi sightline, padahal
      // Milo asli 0,42 m; akibatnya adegan 5 tidak pernah ganti kamera.
      // Kamera baru [2,8, 1,0, 3,4] lolos guard + Ayu di luar frame).
      // Keyword BERPUTAR 27,32 dtk (VO asli).
      cam: { pos: [0.6, 2.0, 9.5], target: [-0.2, 0.9, 2.0], push: 0.05 },
      shots: [
        { pos: [0.6, 2.0, 9.5], target: [-0.2, 0.9, 2.0], push: 0.05 },
        { pos: [2.8, 1.0, 3.4], target: [1.0, 0.5, 2.2], push: 0.05 },
      ],
    },
    {
      id: 6, name: "S4 kedua: Milo melompat dari pagar yang tinggi", light: "siang",
      chars: [
        { key: "ayu", x: 1.2, z: 2.8, expr: "smile", action: "point" },
        { key: "milo", x: 3.0, y: 0, z: 3.4, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // Milo di atas pagar (3,0, 1,1, 4,6) -> melompat ke (3,0, 0, 3,4),
      // busur lompat u 0-0,5. Ayu di (1,2, 2,8) — r2: di (0,6, 2,8) Ayu
      // di tepi kiri shot 1 (NDC -0,85, f820). Shot 2 high-angle dari jalan
      // supaya pagar tidak menutupi Milo yang sudah mendarat (r1: Milo di
      // balik bilah pagar).
      cam: { pos: [-0.8, 2.2, 9.5], target: [1.6, 1.0, 3.8], push: 0.05 },
      shots: [
        { pos: [-0.8, 2.2, 9.5], target: [1.6, 1.0, 3.8], push: 0.05 },
        { pos: [2.4, 3.2, 8.0], target: [2.9, 0.8, 3.8], push: 0.05 },
      ],
    },
    {
      id: 7, name: "S5 ketiga: boneka jatuh terbalik, Milo tidak pernah", light: "siang",
      chars: [
        { key: "ayu", x: -1.8, z: 2.9, expr: "calm", action: "point" },
        { key: "milo", x: -1.0, y: 0, z: 1.4, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // Boneka di meja (-3,4, 0,82, 1,2) -> jatuh terbalik ke
      // (-3,4, 0,40, 2,0), rotation.x -> pi selama u 0,25-0,6 (butini.ts:
      // r2 boneka y 0,06 membuat kepala terkubur di bawah tanah karena
      // rotasi x=pi membalik sumbu y; y 0,40 menahan boneka terbalik utuh
      // di atas tanah). Ayu digeser ke (-1,8, 2,9) + shot 1 noPush: r1
      // push-in 31% membesarkan Ayu yang berdiri di antara kamera dan meja
      // sampai memenuhi frame (f1100). Shot 2 close-up meja + boneka
      // terbalik. Keyword TERBALIK 41,26 dtk (VO asli).
      cam: { pos: [-1.2, 1.7, 5.5], target: [-3.0, 0.9, 1.4], push: 0.05, noPush: true },
      shots: [
        { pos: [-1.2, 1.7, 5.5], target: [-3.0, 0.9, 1.4], push: 0.05, noPush: true },
        { pos: [-1.8, 1.2, 3.6], target: [-3.3, 0.7, 1.4], push: 0.05 },
      ],
    },
    {
      id: 8, name: "S6 sendok jatuh begitu saja, Milo jatuh dengan gaya", light: "siang",
      chars: [
        { key: "ayu", x: -2.4, z: 2.8, expr: "calm", action: "leanIn" },
        { key: "milo", x: -1.0, y: 0, z: 3.4, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // Sendok di meja (-3,4, 0,82, 1,2) -> jatuh datar ke (-3,0, 0, 2,2).
      // Milo melompat anggun dari meja (-2,6, 0,82, 1,2) -> (-1,0, 0, 3,4)
      // dengan putaran kecil. Shot 1 wide + noPush (r1: Ayu membesar
      // memenuhi frame kiri karena push-in; Milo terpotong tepi atas).
      // Shot 2 close-up sendok dari sisi kiri, diperketat (r2 f1300:
      // sendok kecil di frame kosong) — Ayu off-axis, Milo > 2 m.
      cam: { pos: [-0.6, 1.8, 7.5], target: [-2.4, 0.9, 2.0], push: 0.05, noPush: true },
      shots: [
        { pos: [-0.6, 1.8, 7.5], target: [-2.4, 0.9, 2.0], push: 0.05, noPush: true },
        { pos: [-4.0, 0.8, 3.3], target: [-3.1, 0.1, 2.15], push: 0.05 },
      ],
    },
    {
      id: 9, name: "S7a ternyata: alat penyeimbang di telinga Milo", light: "siang",
      chars: [
        { key: "ayu", x: 1.8, z: 2.6, expr: "suspicious", action: "leanIn" },
        { key: "milo", x: -0.6, y: 0, z: 1.0, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // close-up kepala Milo (telinga); Ayu di (1,8, 2,6) — di luar sumbu
      // kamera close-up supaya shot 2 tidak ditolak shotRisky (kepala Ayu
      // > 30 deg off-axis). Keyword TELINGA DALAM 55,02 dtk (VO asli).
      cam: { pos: [0.6, 1.1, 3.4], target: [-0.6, 0.55, 1.0], push: 0.05 },
      shots: [
        { pos: [0.6, 1.1, 3.4], target: [-0.6, 0.55, 1.0], push: 0.05 },
        { pos: [0.2, 0.9, 2.6], target: [-0.6, 0.6, 1.0], push: 0.05 },
      ],
    },
    {
      id: 10, name: "S7b tulang punggung lentur, tanpa tulang selangka kaku", light: "siang",
      chars: [
        { key: "ayu", x: 1.2, z: 2.4, expr: "calm", action: "point" },
        { key: "milo", x: -0.6, y: 0, z: 1.0, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // Milo meregang: punggung melengkung (butini.ts: backGroup naik,
      // kaki depan merentang ke depan), Ayu menunjuk punggungnya. Shot 1
      // target digeser ke kanan (r2 f1650: Ayu serpihan di tepi kanan).
      // Shot 2 close-up punggung Milo.
      cam: { pos: [0.6, 1.7, 7.5], target: [0.2, 0.8, 1.6], push: 0.05 },
      shots: [
        { pos: [0.6, 1.7, 7.5], target: [0.2, 0.8, 1.6], push: 0.05 },
        { pos: [0.4, 1.0, 3.6], target: [-0.6, 0.45, 1.0], push: 0.05 },
      ],
    },
    {
      id: 11, name: "S8 TWIST: papan — badan depan & belakang berputar berlawanan", light: "sore",
      chars: [
        { key: "ayu", x: -1.9, z: 2.2, expr: "calm", action: "point" },
        { key: "milo", x: 0.8, y: 0, z: 1.8, expr: "calm", action: "idle" },
      ],
      prop: "board", propState: "tampil",
      // Papan diagram (-0,6, 0, 0,7): "BADAN DEPAN & BELAKANG / BERPUTAR
      // BERLAWANAN ARAH" + dua panah melengkung berlawanan. Ayu di
      // (-1,9, 2,2) — r2: di (-2,2, 2,2) Ayu serpihan di tepi kiri shot 1
      // (f1830); di -1,9 ia utuh di frame tanpa menutupi lingkaran papan.
      // Shot 1 papan utuh — kamera ditarik ke 9,5 m + noPush (r1: papan
      // 3,2 m terpotong kiri-kanan dari 7,5 m; kursi menutupi sisi kanan).
      // Shot 2 medium Milo + papan. Cahaya sore hangat mulai di sini.
      cam: { pos: [-0.6, 1.8, 9.5], target: [-0.6, 1.3, 0.6], push: 0.05, noPush: true },
      shots: [
        { pos: [-0.6, 1.8, 9.5], target: [-0.6, 1.3, 0.6], push: 0.05, noPush: true },
        { pos: [-1.8, 1.7, 6.0], target: [0.0, 1.0, 1.4], push: 0.05 },
      ],
    },
    {
      id: 12, name: "S9 SPEKTAKULER: putaran di udara dalam gerak lambat", light: "sore",
      chars: [
        { key: "ayu", x: 1.6, z: 2.6, expr: "worried", action: "leanIn" },
        { key: "milo", x: -2.0, y: 0, z: -0.6, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // Milo jatuh dari atap (-2,0, 2,8, -1,9) dalam 3 fase (butini.ts):
      // duduk tegak u 0-0,1, tergelincir jadi terbalik u 0,1-0,35, righting
      // gerak lambat u 0,35-0,9 (roll pi -> 0, puntiran +/-0,8, kaki
      // merentang), mendarat u > 0,9. Cahaya sore keemasan. Keyword
      // "0,3 DETIK" 73,58 dtk (VO asli) + kick 7 frame.
      cam: { pos: [0.5, 2.6, 11.0], target: [-1.5, 1.8, -0.8], push: 0.05 },
      shots: [
        { pos: [0.5, 2.6, 11.0], target: [-1.5, 1.8, -0.8], push: 0.05 },
        { pos: [0.2, 2.2, 5.0], target: [-1.5, 1.6, -0.6], push: 0.05 },
      ],
    },
    {
      id: 13, name: "S10 syarat: jatuh dari ketinggian minimal satu meter", light: "sore",
      chars: [
        { key: "ayu", x: 0.2, z: 2.0, expr: "calm", action: "point" },
        { key: "milo", x: -0.9, y: 0, z: 1.0, expr: "calm", action: "idle" },
      ],
      prop: "stake", propState: "tampil",
      // Patok kayu 1 m + papan "1 METER" di (-0,2, 0, 0,8); Milo berdiri
      // di sampingnya setinggi patok. Shot 1 digeser ke x -0,6 supaya tiang
      // gerbang tidak menutupi tengah frame (r1: tiang 1,4 m dari lensa
      // memenuhi tengah). Shot 2 dari kiri (r3: shot 2 lama [0, 1,1, 4,2]
      // DITOLAK shotRisky — torso "hantu" Ayu setinggi dewasa 0,9 m
      // dianggap menghalangi sightline; akibatnya adegan 13 tidak pernah
      // ganti kamera (f2440 selama ini shot 1 + push-in). Kamera baru
      // [-1,6, 1,1, 4,2] lolos guard). Ayu digeser ke (0,2, 2,0) supaya
      // masuk frame.
      cam: { pos: [-0.6, 1.6, 6.0], target: [-0.5, 0.8, 1.0], push: 0.05 },
      shots: [
        { pos: [-0.6, 1.6, 6.0], target: [-0.5, 0.8, 1.0], push: 0.05 },
        { pos: [-1.6, 1.1, 4.2], target: [-0.2, 0.8, 0.9], push: 0.05 },
      ],
    },
    {
      id: 14, name: "S11a anak kucing baru bisa umur 6-7 minggu", light: "sore",
      chars: [
        { key: "ayu", x: 1.5, z: 2.4, expr: "smile", action: "leanIn" },
        { key: "milo", x: -1.2, y: 0, z: 1.2, expr: "calm", action: "idle" },
        { key: "kitten", x: 0.4, y: 0, z: 1.5, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // Anak kucing mini (skala 0,55) duduk di (0,4, 0, 1,5); Ayu digeser
      // ke (1,5, 2,4) + shot 1 ditarik mundur supaya Ayu + anak kucing
      // sama-sama masuk frame (r1: hanya anak kucing + Milo terpotong).
      // Shot 2 close-up anak kucing (Ayu off-axis).
      cam: { pos: [1.0, 1.7, 7.0], target: [0.9, 0.7, 1.9], push: 0.05 },
      shots: [
        { pos: [1.0, 1.7, 7.0], target: [0.9, 0.7, 1.9], push: 0.05 },
        { pos: [1.2, 0.9, 3.6], target: [0.5, 0.35, 1.5], push: 0.05 },
      ],
    },
    {
      id: 15, name: "S11b anak kucing yang jatuh hanya bisa mengeong", light: "sore",
      chars: [
        { key: "ayu", x: 1.5, z: 2.4, expr: "sad", action: "leanIn" },
        { key: "milo", x: -1.2, y: 0, z: 1.2, expr: "calm", action: "idle" },
        { key: "kitten", x: 0.4, y: 0, z: 1.5, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // Anak kucing ekor turun (butini.ts); Ayu menunduk iba. Shot 1
      // ditarik mundur supaya Ayu masuk frame (r1: hanya anak kucing).
      // Shot 2 close-up anak kucing dari kiri (r1: Ayu 1,4 m dari lensa
      // shotRisky-menolak shot dari kanan).
      cam: { pos: [0.8, 1.6, 6.5], target: [0.7, 0.7, 1.9], push: 0.05 },
      shots: [
        { pos: [0.8, 1.6, 6.5], target: [0.7, 0.7, 1.9], push: 0.05 },
        { pos: [-0.6, 1.1, 3.6], target: [0.5, 0.4, 1.5], push: 0.05 },
      ],
    },
    {
      id: 16, name: "S12a moral: kucing jago mendarat, tapi tetap bisa terluka", light: "sore",
      chars: [
        { key: "ayu", x: 0.9, z: 2.0, expr: "calm", action: "nod" },
        { key: "milo", x: -0.8, y: 0, z: 1.4, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // Medium dua karakter di halaman sore; shot 1 digeser ke x -0,8
      // supaya tiang gerbang tidak menutupi tengah frame (r1: tiang 2,4 m
      // dari lensa memenuhi tengah, Milo terpotong). Shot 2 close Ayu serius.
      cam: { pos: [-0.8, 1.8, 7.0], target: [0.0, 1.0, 1.4], push: 0.05 },
      shots: [
        { pos: [-0.8, 1.8, 7.0], target: [0.0, 1.0, 1.4], push: 0.05 },
        { pos: [1.0, 1.5, 4.4], target: [0.9, 1.0, 2.0], push: 0.05 },
      ],
    },
    {
      id: 17, name: "S12b penutup: jangan sengaja menjatuhkan kucing + CTA", light: "sore",
      chars: [
        { key: "ayu", x: 0.9, z: 2.0, expr: "smile", action: "wave" },
        { key: "milo", x: -0.8, y: 0, z: 1.4, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // Ayu melambai ke kamera, Milo duduk ekor terangkat. Shot 1 digeser
      // ke x -0,8 (tiang gerbang — r1 menutupi tengah + Milo). Keyword
      // JANGAN JATUHKAN 100,46 dtk + KOMENTAR 102,82 dtk (VO asli).
      // Ekor 2,01 dtk di akhir adegan (frame 3007-3210 menahan pose penutup).
      cam: { pos: [-0.8, 1.8, 7.0], target: [0.0, 1.0, 1.4], push: 0.05 },
      shots: [
        { pos: [-0.8, 1.8, 7.0], target: [0.0, 1.0, 1.4], push: 0.05 },
        { pos: [1.0, 1.6, 4.6], target: [0.9, 1.0, 2.0], push: 0.05 },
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
