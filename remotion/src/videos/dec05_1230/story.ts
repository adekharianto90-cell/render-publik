// Dec05_1230 — "Kenapa Semut Berbaris Rapi Tanpa Bertabrakan, Padahal Tidak Ada yang Mengatur? #viral"
// Slot Sabtu 5 Desember 2026, 12:30 WIB, channel @qennanmusic (KV ID 56).
// *** FINAL — dari VO ASLI Bodi (vo_1230.wav, 94,85 dtk; word timings
// vo_words_5des_1230_corrected.json, 211/211 kata, span 0,00-94,44 dtk).
// TOTAL 97 dtk = 2910 frame (VO + ekor 2,56 dtk), 1080x1920, 30 fps.
// SCENE_STARTS/SCENE_FRAMES dari timings asli (build-captions-5des-1230.py);
// caption + keywords di captions.ts juga dari timings asli.
// Gaya hibrida 2 Des: karakter flat RianShort (kepala bulat besar, badan kecil,
// mata titik, outline hitam tebal, mulut tertutup tanpa lip-sync); halaman
// rumah Mbah Sari siang terik bertekstur + depth fg/mg/bg (panduan
// RibutApaSih); kamera ganti tiap 2-4 detik (2 shot per adegan, hard cut
// 50% — planShots lokal di butini.ts, BUKAN planShots rianCam yang hanya
// reframe di 55% dan satu shot untuk adegan < 240 frame); caption dua lapis.
// Kata kunci BESAR di ATAS layar (paddingTop 130) supaya tidak menutupi
// wajah di frame puncak (pelajaran dec04 r0).
// SATU lokasi: halaman rumah Mbah Sari (rumah x -2, atap genteng, pagar
// bambu z 4,6, pohon mangga, pohon pisang, sawah di seberang jalan).
// Sarang semut (-2,6, 0, -0,4); gula batu (1,2, 0, 2,0); jalur semut
// melengkung sarang -> gula batu, dilewati semut yang berbaris dua arah.
// Cahaya: TERIK sepanjang video (siang terik, langit biru cerah, matahari
// tinggi, bayangan pendek tajam).
// Tokoh: DIMAS (10 tahun, build kid, kaos oranye, topi merah) + MBAH SARI
// (65 tahun, nenek Dimas, build adult, kebaya pink, rambut abu-abu).
// Momen spektakuler: adegan 13 — bird's-eye, jalur semut menyala keemasan
// dari sarang ke gula batu + partikel kilau. Kata kunci "PETA BERCAHAYA"
// 88,94 dtk + kick; kick pertama di "FEROMON" 57,32 dtk.
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-dec05-1230-heads.mjs; kepala Dimas y=1,07 kid-build,
// Mbah Sari y=1,44 adult-build).
// TIDAK ADA over-shoulder shot (planShots lokal menolak shot berisiko
// via shotRisky).
// Sapu lidi: bersandar di dinding rumah (kecuali adegan 7 — Dimas menyapu
// jalur); papan FEROMON (-1,4, 0, 0,7) adegan 8; papan ILMUWAN (-1,4, 0, 0,7)
// adegan 11.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 2910;
// Start frame tiap adegan (dari beats_1230.json, timings VO asli).
export const SCENE_STARTS = [0, 297, 563, 657, 812, 1046, 1250, 1486, 1769, 2023, 2183, 2433, 2542, 2738];
export const SCENE_FRAMES = [297, 266, 94, 155, 234, 204, 236, 283, 254, 160, 250, 109, 196, 172];
export type PropKind = "boardFeromon" | "boardIlmuwan" | "none";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "siang" | "terik" | "sore";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // dimas | sari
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
// sarang semut (-2,6, 0, -0,4); gula batu (1,2, 0, 2,0); jalur semut
// melengkung (-2,6,-0,4) -> (-1,6,0,1) -> (-0,4,0,6) -> (0,5,1,2) ->
// (1,0,1,7) -> (1,2,2,0); sapu lidi bersandar (-4,2, 0, -1,9);
// pagar bambu z 4,6 (celah gerbang x 0,3..1,7); sawah z 7,4..9,8.
// papan diagram (-1,4, 0, 0,7).
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Semut Berbaris Rapi Tanpa Bertabrakan, Padahal Tidak Ada yang Mengatur? #viral",
  voFile: "vo-dec05-1230.mp3",
  scenes: [
    {
      id: 1, name: "S1 hook: siang terik, Dimas menjatuhkan gula batu", light: "terik",
      chars: [
        { key: "dimas", x: 0.6, z: 2.8, expr: "worried", action: "leanIn" },
        { key: "sari", x: -2.2, z: 1.6, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // Dimas berjalan dari gerbang (1,0, 4,2) ke (0,6, 2,8) selama u 0-0,5
      // (butini.ts); gula batu jatuh dari tangannya ke (1,2, 2,0) pada
      // u 0,1-0,3. Mbah Sari di tepi teras. Keyword GULA BATU 3,90 dtk.
      cam: { pos: [-3.0, 4.5, 11.5], target: [-0.5, 1.0, 1.6], push: 0.05 },
      shots: [
        { pos: [-3.0, 4.5, 11.5], target: [-0.5, 1.0, 1.6], push: 0.05 },
        { pos: [3.8, 2.0, 6.2], target: [0.6, 1.0, 2.6], push: 0.05 },
      ],
    },
    {
      id: 2, name: "S2 semut datang berbaris rapi seperti kereta kecil", light: "terik",
      chars: [
        { key: "dimas", x: 1.6, z: 2.5, expr: "suspicious", action: "leanIn" },
        { key: "sari", x: -1.2, z: 1.8, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // Dimas membungkuk menonton barisan semut di jalur; Mbah Sari
      // menunjuk jalur. Semut berbaris dua arah (butini.ts).
      // Keyword KERETA KECIL 15,60 dtk (VO asli) — di ATAS layar.
      // Shot 2 extreme close-up jalur + semut + gula batu.
      cam: { pos: [0.5, 3.5, 10.0], target: [0.3, 0.9, 1.6], push: 0.05 },
      shots: [
        { pos: [0.5, 3.5, 10.0], target: [0.3, 0.9, 1.6], push: 0.05 },
        { pos: [2.2, 1.0, 3.8], target: [0.7, 0.15, 1.5], push: 0.05 },
      ],
    },
    {
      id: 3, name: "S3 Dimas mengira ada semut pemimpin beri aba-aba", light: "terik",
      chars: [
        { key: "dimas", x: 0.5, z: 2.6, expr: "suspicious", action: "point" },
        { key: "sari", x: -1.8, z: 1.6, expr: "smile", action: "shakeHead" },
      ],
      prop: "none", propState: "tampil",
      // Dimas menunjuk barisan semut sambil menebak ada pemimpin;
      // Mbah Sari menggeleng sambil tersenyum.
      cam: { pos: [0.8, 2.2, 6.0], target: [0.0, 1.0, 2.2], push: 0.05 },
      shots: [
        { pos: [0.8, 2.2, 6.0], target: [0.0, 1.0, 2.2], push: 0.05 },
        { pos: [2.8, 1.6, 5.2], target: [0.7, 1.0, 2.4], push: 0.05 },
      ],
    },
    {
      id: 4, name: "S4 Mbah Sari tertawa, coba perhatikan baik-baik", light: "terik",
      chars: [
        { key: "dimas", x: 0.6, z: 2.4, expr: "suspicious", action: "leanIn" },
        { key: "sari", x: -1.2, z: 1.8, expr: "smile", action: "nod" },
      ],
      prop: "none", propState: "tampil",
      // Mbah Sari tertawa (mengangguk tersenyum), Dimas membungkuk
      // memperhatikan jalur semut. Shot 1 medium Mbah Sari; shot 2
      // two-shot dari kanan.
      cam: { pos: [-2.0, 1.8, 4.2], target: [-1.2, 1.2, 1.8], push: 0.05 },
      shots: [
        { pos: [-2.0, 1.8, 4.2], target: [-1.2, 1.2, 1.8], push: 0.05 },
        { pos: [-0.5, 3.2, 7.5], target: [-0.3, 1.0, 2.0], push: 0.05 },
      ],
    },
    {
      id: 5, name: "S5 Pertama: jalur selalu sama dari sarang ke gula batu", light: "terik",
      chars: [
        { key: "dimas", x: 2.4, z: 2.8, expr: "calm", action: "point" },
        { key: "sari", x: -1.0, z: 2.2, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // High-angle: seluruh jalur semut sarang -> gula batu terlihat
      // utuh; kedua tokoh menunjuk ujung jalur masing-masing.
      // Shot 2 close-up sarang semut (gundukan + lubang + semut keluar).
      cam: { pos: [0.8, 7.5, 12.0], target: [0.6, 0.2, 1.2], push: 0.05 },
      shots: [
        { pos: [0.8, 7.5, 12.0], target: [0.6, 0.2, 1.2], push: 0.05 },
        { pos: [-3.2, 2.2, 1.8], target: [-2.6, 0.1, -0.4], push: 0.05 },
      ],
    },
    {
      id: 6, name: "S6 Kedua: semut saling menyentuh antena berpapasan", light: "terik",
      chars: [
        { key: "dimas", x: 0.4, z: 2.6, expr: "calm", action: "leanIn" },
        { key: "sari", x: -1.0, z: 2.0, expr: "calm", action: "leanIn" },
      ],
      prop: "none", propState: "tampil",
      // Shot 1 medium dua tokoh membungkuk menonton jalur; shot 2
      // EXTREME close-up dua semut berpapasan di tengah jalur (0,2, 0,9)
      // — antena saling menyentuh (butini.ts: pasangan semut berhenti
      // berhadapan di tengah jalur).
      cam: { pos: [0.0, 3.2, 7.0], target: [0.0, 0.9, 1.8], push: 0.05 },
      shots: [
        { pos: [0.0, 3.2, 7.0], target: [0.0, 0.9, 1.8], push: 0.05 },
        { pos: [1.0, 0.7, 2.2], target: [0.2, 0.15, 0.9], push: 0.05 },
      ],
    },
    {
      id: 7, name: "S7 Ketiga: sapu lidi membubarkan barisan, semut bingung", light: "terik",
      chars: [
        { key: "dimas", x: 0.6, z: 2.2, expr: "worried", action: "leanIn" },
        { key: "sari", x: -2.0, z: 1.8, expr: "worried", action: "leanIn" },
      ],
      prop: "none", propState: "tampil",
      // Dimas menyapu jalur dengan sapu lidi (butini.ts: sapu bergerak
      // menyapu u 0,2-0,7; semut bubar berhamburan menjauhi jalur setelah
      // sapuan). Mbah Sari membungkuk khawatir.
      // Keyword SAPU LIDI 44,60 dtk (VO asli) — di atas layar.
      // Shot 2 close-up sapu + jalur yang kosong.
      cam: { pos: [-0.8, 3.2, 7.0], target: [0.2, 0.8, 1.8], push: 0.05 },
      shots: [
        { pos: [-0.8, 3.2, 7.0], target: [0.2, 0.8, 1.8], push: 0.05 },
        { pos: [0.5, 1.8, 5.0], target: [0.6, 0.5, 2.0], push: 0.05 },
      ],
    },
    {
      id: 8, name: "S8 twist: semut pramuka tinggalkan jejak bau feromon", light: "terik",
      chars: [
        { key: "dimas", x: 0.5, z: 2.6, expr: "suspicious", action: "leanIn" },
        { key: "sari", x: -3.1, z: 2.6, expr: "calm", action: "point" },
      ],
      prop: "boardFeromon", propState: "tampil",
      // Papan FEROMON (-1,4, 0, 0,7): "FEROMON — JEJAK BAU TAK TERLIHAT".
      // Mbah Sari di tepi kiri shot 1 sambil menunjuk papan; Dimas di
      // depan papan membungkuk. Shot 1 papan utuh (y 2,8, noPush);
      // shot 2 close-up Dimas dari DEPAN (bukan dari kiri — pelajaran
      // dec04 r4: pohon + kendi di belakang kepala dari samping).
      // Keyword FEROMON 57,32 dtk — di atas layar.
      cam: { pos: [-1.5, 2.8, 12.5], target: [-1.8, 1.25, 0.6], push: 0.05, noPush: true },
      shots: [
        { pos: [-1.5, 2.8, 12.5], target: [-1.8, 1.25, 0.6], push: 0.05, noPush: true },
        { pos: [-1.2, 1.4, 5.2], target: [0.8, 1.0, 2.6], push: 0.05 },
      ],
    },
    {
      id: 9, name: "S9 semut lain mencium jejak, memperkuat jalur", light: "terik",
      chars: [
        { key: "dimas", x: 0.4, z: 2.6, expr: "smile", action: "nod" },
        { key: "sari", x: -1.4, z: 2.0, expr: "calm", action: "nod" },
      ],
      prop: "none", propState: "tampil",
      // Jalur kini lebih terang (jejak diperkuat — butini.ts: glow naik
      // ke 0,7; semut lebih rapat). Shot 1 close-up jalur + semut;
      // shot 2 medium dua tokoh mengangguk.
      cam: { pos: [2.4, 2.0, 5.6], target: [0.6, 0.6, 1.8], push: 0.05 },
      shots: [
        { pos: [2.4, 2.0, 5.6], target: [0.6, 0.6, 1.8], push: 0.05 },
        { pos: [-1.0, 3.2, 7.5], target: [-0.4, 1.0, 2.0], push: 0.05 },
      ],
    },
    {
      id: 10, name: "S10 feromon menguap, jalur tak dipakai hilang sendiri", light: "terik",
      chars: [
        { key: "dimas", x: 0.2, z: 2.6, expr: "calm", action: "leanIn" },
        { key: "sari", x: -1.2, z: 2.0, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // Jejak memudar di ujung jauh (butini.ts: glow turun ke 0,25,
      // sebagian semut menjauh dari jalur). Shot 1 wide halaman;
      // shot 2 close-up gula batu dengan sedikit semut.
      cam: { pos: [-1.6, 3.4, 10.5], target: [-0.3, 0.9, 1.4], push: 0.05 },
      shots: [
        { pos: [-1.6, 3.4, 10.5], target: [-0.3, 0.9, 1.4], push: 0.05 },
        { pos: [2.0, 1.6, 4.6], target: [0.4, 0.3, 1.9], push: 0.05 },
      ],
    },
    {
      id: 11, name: "S11 ilmuwan meniru semut: lalu lintas & program komputer", light: "terik",
      chars: [
        { key: "dimas", x: 0.5, z: 2.6, expr: "smile", action: "nod" },
        { key: "sari", x: -3.1, z: 2.6, expr: "calm", action: "point" },
      ],
      prop: "boardIlmuwan", propState: "tampil",
      // Papan ILMUWAN (-1,4, 0, 0,7): "ILMUWAN MENIRU SEMUT" + jalan +
      // komputer. Mbah Sari menunjuk papan dari tepi kiri; Dimas
      // mengangguk di depan papan. Shot 1 papan utuh; shot 2 close-up
      // Dimas dari depan.
      cam: { pos: [-1.5, 2.8, 12.5], target: [-1.8, 1.25, 0.6], push: 0.05, noPush: true },
      shots: [
        { pos: [-1.5, 2.8, 12.5], target: [-1.8, 1.25, 0.6], push: 0.05, noPush: true },
        { pos: [-1.2, 1.4, 5.2], target: [0.8, 1.0, 2.6], push: 0.05 },
      ],
    },
    {
      id: 12, name: "S12 tidak ada semut pemimpin yang berteriak perintah", light: "terik",
      chars: [
        { key: "dimas", x: 0.6, z: 2.4, expr: "smile", action: "nod" },
        { key: "sari", x: -1.6, z: 1.6, expr: "smile", action: "shakeHead" },
      ],
      prop: "none", propState: "tampil",
      // Mbah Sari menggeleng sambil tersenyum (tidak ada pemimpin),
      // Dimas mengangguk paham. Keyword TANPA PEMIMPIN 82,54 dtk.
      cam: { pos: [-0.6, 3.0, 8.5], target: [-0.5, 1.0, 1.8], push: 0.05 },
      shots: [
        { pos: [-0.6, 3.0, 8.5], target: [-0.5, 1.0, 1.8], push: 0.05 },
        { pos: [-2.4, 1.5, 4.2], target: [-1.6, 1.2, 1.6], push: 0.05 },
      ],
    },
    {
      id: 13, name: "S13 SPEKTAKULER: dari atas, peta bercahaya sarang ke gula", light: "terik",
      chars: [
        { key: "dimas", x: 2.0, z: 2.8, expr: "shock", action: "leanIn" },
        { key: "sari", x: -1.2, z: 2.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // Bird's-eye: jalur semut menyala keemasan penuh dari sarang ke
      // gula batu + partikel kilau (butini.ts: glow 1,0 + sparkles).
      // Shot 1 dari ATAS-MIRING [0, 10, 4] (bukan tepat vertikal — kartu
      // karakter billboard akan tampak setipis garis bila kamera tepat
      // di atas kepala); shot 2 high-angle miring dengan kedua tokoh
      // di tepi menunduk ke jalur.
      // Keyword PETA BERCAHAYA 88,94 dtk + kick — di atas layar.
      cam: { pos: [0.4, 11.0, 6.0], target: [0.2, 0.0, 1.0], push: 0.05 },
      shots: [
        { pos: [0.4, 11.0, 6.0], target: [0.2, 0.0, 1.0], push: 0.05 },
        { pos: [3.0, 7.0, 6.0], target: [-0.2, 0.0, 1.2], push: 0.05 },
      ],
    },
    {
      id: 14, name: "S14 penutup: di rumahmu semut berbaris menuju makanan apa?", light: "terik",
      chars: [
        { key: "dimas", x: 0.6, z: 2.2, expr: "smile", action: "wave" },
        { key: "sari", x: -1.2, z: 1.8, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      // Dimas + Mbah Sari melambai ke kamera; jalur semut masih
      // berkilau lembut di belakang. Keyword KOMENTAR 91,68 dtk.
      // Ekor 2,56 dtk di akhir adegan (frame 2738-2910 menahan pose).
      cam: { pos: [-0.8, 3.2, 8.5], target: [0.0, 1.0, 1.6], push: 0.05 },
      shots: [
        { pos: [-0.8, 3.2, 8.5], target: [0.0, 1.0, 1.6], push: 0.05 },
        { pos: [1.4, 1.7, 5.0], target: [0.2, 1.0, 2.0], push: 0.05 },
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
