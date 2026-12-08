// Dec04_1230 — "Kenapa Air di Kendi Tanah Liat Selalu Dingin, Padahal Tidak Ada Esnya? #viral"
// Slot Jumat 4 Desember 2026, 12:30 WIB, channel @qennanmusic (KV ID 53).
// *** FINAL — dari VO ASLI Bodi (vo_1230.wav, 84,81 dtk; word timings
// vo_words_4des_1230_corrected.json, 229/229 kata, span 0,00-84,56 dtk).
// TOTAL 87 dtk = 2610 frame (VO + ekor 2,44 dtk), 1080x1920, 30 fps.
// SCENE_STARTS/SCENE_FRAMES dari timings asli (build-captions-4des-1230.py);
// caption + keywords di captions.ts juga dari timings asli.
// Gaya hibrida 2 Des: karakter flat RianShort (kepala bulat besar, badan kecil,
// mata titik, outline hitam tebal, mulut tertutup tanpa lip-sync); bengkel
// gerabah + beranda rumah desa siang terik bertekstur + depth fg/mg/bg
// (panduan RibutApaSih); kamera ganti tiap 2-4 detik (multi-shot live-action
// 1 Des 2026 — planShotsDec04 lokal di butini.ts, BUKAN planShots rianCam
// yang hanya reframe di 55% dan satu shot untuk adegan < 240 frame);
// caption dua lapis. Flash putih 4 frame di akhir adegan 13 (frame
// 2224-2227) — transisi ke cahaya sore.
// REVISI r1 (cek stills 30 Nov): bangku kendi PINDAH ke kanan-depan
// (2,6, 0, 1,8) supaya kendi TIDAK PERNAH sejajar di belakang kepala
// Bagas dari kamera depan (cacat r0: kendi tampak seperti topi di kepala
// Bagas di f2136/f1990/f2260/f2510); meja kecil pindah ke (3,4, 0, 0,4);
// papan diagram pindah ke x -1,4 supaya tidak tertutup kendi; kamera
// shot-1 dinaikkan (y 2,2-3,0) supaya pagar bambu jatuh ke bawah frame,
// bukan menutupi papan/teks; kamera shot-2 dari DALAM pagar (z < 4,6).
// Kata kunci BESAR dipindah ke ATAS layar (Dec04_1230.tsx, paddingTop)
// supaya tidak menutupi wajah di frame puncak (cacat r0: menutupi wajah
// Harto di f1990/f2510 + kendi di f370/f1270).
// SATU lokasi: bengkel gerabah + beranda rumah Pak Harto (rumah x -2,
// atap genteng, pagar bambu z 4,6, meja putar gerabah, rak kendi, tungku,
// sawah di depan pagar kiri). Cahaya per babak: siang adegan 1-11 ->
// terik menyengat adegan 12-13 -> sore hangat adegan 14-16.
// Tokoh: BAGAS (12 tahun, build kid, kaos putih) + PAK HARTO (60 tahun,
// pembuat gerabah, build stout, rambut + kumis abu-abu, jaket bata).
// Momen spektakuler: adegan 13 — uap tipis mengepul dari seluruh dinding
// kendi di bawah matahari terik (kolom uap + tetesan berkilau); adegan 15
// — segelas air dituang dengan uap dingin. Kata kunci "KULKAS TANPA
// LISTRIK" 66,08 dtk + kick; kick kedua di puncak uap 71,20 dtk.
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-dec04-1230-heads.mjs; kepala Bagas y=1,07 kid-build,
// Pak Harto y=1,44 stout-build; r1 terdekat 1,48 m adegan 13).
// TIDAK ADA over-shoulder shot (planShots lokal menolak shot berisiko
// via shotRisky).
// Kendi pahlawan di bangku (2,35, 0,75, 1,8); gelas di bangku
// (2,95, 0,75, 1,8); kendi plastik / kendi cat di meja kecil
// (3,4, 0,78, 0,4); papan diagram (-1,4, 0, 0,7).
// REVISI KAMERA 1 Des 2026 (kamera ikut narator, deadline 10:45 WIB):
// shot-1/shot-2 tiap adegan dipetakan ke objek yang disebut narator di
// beat itu (sudut pandang horizontal ~13,4 deg; garis bidik lewat celah
// gerbang x 0,3..1,7 di z 4,6). S3/S4 shot-2 Harto -> kendi; S12 shot-2
// -> close-up kendi ("kulkas tanpa listrik"); S16 shot-1/2 kini memuat
// kendi ("masih ada kendi seperti ini?"). TOTAL tetap 2610 frame.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 2610;
// Start frame tiap adegan (dari beats_1230.json, timings VO asli).
export const SCENE_STARTS = [0, 258, 482, 695, 868, 1019, 1191, 1338, 1462, 1564, 1720, 1877, 2076, 2228, 2360, 2485];
export const SCENE_FRAMES = [258, 224, 213, 173, 151, 172, 147, 124, 102, 156, 157, 199, 152, 132, 125, 125];
export type PropKind = "boardPori" | "boardDerajat" | "none";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "siang" | "terik" | "sore";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // bagas | harto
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
  multi?: boolean; // live-action 1 Des 2026: pakai SEMUA shot non-risky, potong tiap ~2-4 dtk
};

// Koordinat kunci dunia (butini.ts):
// rumah x -2 (dinding depan z -2,2; atap: bubung y 3,7 z -3,7, lis y 2,55 z -1,4);
// bangku kendi (2,6, 0, 1,8) atas y 0,75; meja kecil (3,4, 0, 0,4) atas y 0,78;
// meja putar gerabah (-3,8, 0, 0,4); rak kendi (-4,3, 0, -1,85); tungku (-6,8, 0, -2,2).
// pagar bambu z 4,6 (celah gerbang x 0,3..1,7); sawah z 7,4..9,8.
// papan diagram (-1,4, 0, 0,7); gelas di bangku (2,95, 0,75, 1,8).
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Air di Kendi Tanah Liat Selalu Dingin, Padahal Tidak Ada Esnya? #viral",
  voFile: "vo-dec04-1230.mp3",
  scenes: [
    {
      id: 1, name: "S1 hook: siang terik, Bagas pulang dari sawah haus", light: "siang",
      chars: [
        { key: "bagas", x: 0.2, z: 2.6, expr: "worried", action: "leanIn" },
        { key: "harto", x: -2.6, z: 1.2, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // Bagas berjalan dari gerbang (1,0, 4,2) ke beranda (0,2, 2,6)
      // selama u 0-0,6 (butini.ts). r1: shot 1 ditarik mundur + naik
      // (y 3,0, z 13,5) supaya Bagas + Harto + rumah muat + pagar ke bawah
      // frame; r2-kamera: shot 2 SAMPING dari timur (dalam pagar): kendi depan, Bagas di belakangnya.
      cam: { pos: [-1.0, 3.0, 13.5], target: [-0.5, 1.0, 1.0], push: 0.05 },
      shots: [
        { pos: [-1.0, 3.0, 13.5], target: [-0.5, 1.0, 1.0], push: 0.05 },
        { pos: [6.0, 1.9, 2.2], target: [0.8, 1.0, 2.2], push: 0.05 },
        // rework live-action 1 Des: shot 3 close-up kendi dari depan-rendah
        // ("di beranda ada kendi tanah liat", 5,52 dtk); shot 4 medium
        // Bagas tiba di beranda + kendi ("sudah menunggu sejak pagi") —
        // r2: kamera ditarik jauh + naik (z 9,0, y 2,8, garis bidik lewat
        // tengah celah gerbang) — dari dekat (z 5,5) Bagas keluar frame
        // (FOV horizontal 9:16 sempit) + kendi terpotong di tepi (f226 r1).
        // r3: kamera geser ke x 1,5 — di r2 garis bidik ke Bagas melewati
        // tiang gerbang (0,3, 4,6) tepat di depan badannya (f226 r2).
        { pos: [1.0, 0.9, 4.2], target: [2.35, 1.0, 1.8], push: 0.05 },
        { pos: [1.5, 2.8, 9.0], target: [1.3, 1.0, 2.2], push: 0.05 },
      ],
    },
    {
      id: 2, name: "S2 kendi di beranda, air dingin tanpa es", light: "siang",
      chars: [
        { key: "bagas", x: 0.6, z: 2.2, expr: "suspicious", action: "leanIn" },
        { key: "harto", x: -1.2, z: 1.4, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // r1: Bagas geser ke (0,6, 2,2) — kendi (2,35, 1,8) kini 1,75 m di
      // kanannya, tidak lagi di belakang kepala (cacat r0 f340). r3: shot 1
      // ditarik mundur ke z 11,5 supaya Harto tidak terpotong di tepi kiri
      // (cacat r2 f340). Shot 2 close-up kendi + tetesan berkilau.
      // Keyword DINGIN TANPA ES 10,18 dtk (VO asli) — di ATAS layar.
      cam: { pos: [-1.2, 2.4, 11.5], target: [1.2, 1.0, 1.5], push: 0.05 },
      shots: [
        { pos: [-1.2, 2.4, 11.5], target: [1.2, 1.0, 1.5], push: 0.05 },
        { pos: [3.2, 1.2, 3.6], target: [2.35, 1.0, 1.8], push: 0.05 },
        // rework live-action 1 Des: shot 3 low-angle kendi ("kendi itu
        // duduk di bawah matahari", 14,00 dtk) — kamera rendah di dalam pagar.
        { pos: [1.4, 0.55, 4.4], target: [2.35, 1.25, 1.8], push: 0.05 },
      ],
    },
    {
      id: 3, name: "S3 Bagas kira ada es batu; Pak Harto menggeleng", light: "siang",
      chars: [
        { key: "bagas", x: -0.2, z: 2.2, expr: "suspicious", action: "point" },
        { key: "harto", x: -1.6, z: 1.2, expr: "smile", action: "shakeHead" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // Bagas menunjuk kendi, Pak Harto menggeleng sambil tersenyum.
      // r1: shot 1 dinaikkan (y 2,4) supaya pagar ke bawah frame.
      // r2-kamera: shot 2 SAMPING dari timur: kendi depan, Bagas menunjuk + Harto jauh di belakang.
      cam: { pos: [-0.4, 2.4, 8.5], target: [-0.8, 1.0, 1.4], push: 0.05 },
      shots: [
        { pos: [-0.4, 2.4, 8.5], target: [-0.8, 1.0, 1.4], push: 0.05 },
        { pos: [6.2, 1.8, 2.0], target: [0.5, 1.0, 2.0], push: 0.05 },
        // rework live-action 1 Des: shot 3 close-up Harto tersenyum
        // ("Katanya, coba pegang kendi ini", 21,16 dtk).
        { pos: [-0.6, 1.5, 3.8], target: [-1.6, 1.3, 1.2], push: 0.05 },
      ],
    },
    {
      id: 4, name: "S4 Pertama: dinding kendi lembap dan dingin", light: "siang",
      chars: [
        { key: "bagas", x: 1.5, z: 1.9, expr: "calm", action: "leanIn" },
        { key: "harto", x: -1.8, z: 1.4, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // r1: Bagas di (1,5, 1,9) — membungkuk di samping kendi (2,35, 1,8),
      // memegang dindingnya; tetesan air berkilau (butini.ts). Shot 1
      // medium Bagas + kendi; r-kamera: shot 2 close-up dinding kendi + tetesan.
      cam: { pos: [1.0, 1.8, 7.0], target: [1.8, 1.0, 1.6], push: 0.05 },
      shots: [
        { pos: [1.0, 1.8, 7.0], target: [1.8, 1.0, 1.6], push: 0.05 },
        { pos: [3.3, 1.1, 3.4], target: [2.35, 1.0, 1.8], push: 0.05 },
      ],
    },
    {
      id: 5, name: "S5 Kedua: kendi ditutup plastik jadi kurang dingin", light: "siang",
      chars: [
        { key: "bagas", x: 0.2, z: 2.0, expr: "calm", action: "point" },
        { key: "harto", x: -1.2, z: 1.4, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // r1: shot 1 two-shot Bagas + Harto menunjuk ke meja kecil;
      // kendi berplastik di meja kecil (3,4, 0, 0,4) — plastik bening
      // menutupi mulut kendi (butini.ts). Shot 2 close-up kendi plastik.
      cam: { pos: [-0.6, 2.2, 8.5], target: [1.4, 1.0, 1.2], push: 0.05 },
      shots: [
        { pos: [-0.6, 2.2, 8.5], target: [1.4, 1.0, 1.2], push: 0.05 },
        { pos: [4.2, 1.2, 2.8], target: [3.4, 0.95, 0.4], push: 0.05 },
      ],
    },
    {
      id: 6, name: "S6 Ketiga: kendi dicat airnya hangat", light: "siang",
      chars: [
        { key: "bagas", x: 1.9, z: 2.4, expr: "worried", action: "leanIn" },
        { key: "harto", x: -0.6, z: 1.6, expr: "calm", action: "nod" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // r1: Bagas di (2,4, 1,6) — menyentuh kendi cat di meja kecil
      // (3,4, 0, 0,4) lalu menarik tangan (hangat). r5b: Bagas PINDAH ke
      // (1,9, 2,4) — di (2,4, 1,6) ia berdiri TEPAT di belakang bangku +
      // kendi dari kamera shot 1, kepala + badan tertutup kendi (cacat r5
      // f1060: hanya kaki yang terlihat). Di (1,9, 2,4) ia di DEPAN
      // bangku, membungkuk ke arah meja kecil. r5: shot 1 kamera
      // DINAIKKAN (y 3,0) + ditarik mundur (z 9,5) + garis bidik lewat
      // tengah celah gerbang (x 1,0 di z 4,6) — di r3 (f1060) Bagas
      // tersembunyi SEPENUHNYA di balik tiang gerbang (1,7, 4,6) karena
      // garis bidik lama melewati tiang itu. Shot 1 medium Bagas + meja;
      // shot 2 close-up kendi cat mengkilap merah.
      cam: { pos: [1.15, 3.0, 9.5], target: [1.8, 0.9, 1.2], push: 0.05 },
      shots: [
        { pos: [1.15, 3.0, 9.5], target: [1.8, 0.9, 1.2], push: 0.05 },
        { pos: [4.2, 1.2, 2.8], target: [3.4, 0.95, 0.4], push: 0.05 },
      ],
    },
    {
      id: 7, name: "S7 pori-pori kecil tanah liat tak terlihat mata", light: "siang",
      chars: [
        { key: "bagas", x: 1.5, z: 2.2, expr: "suspicious", action: "leanIn" },
        { key: "harto", x: -3.0, z: 2.8, expr: "calm", action: "point" },
      ],
      prop: "boardPori", propState: "tampil",
      multi: true,
      // r1: papan PINDAH ke (-1,4, 0, 0,7) — kendi tidak lagi menutupi
      // teks bawah (cacat r0 f1230/f1270). r3: Harto ke (-3,0, 2,8) supaya
      // masuk tepi kiri shot 1 sambil menunjuk papan (cacat r2 f1230:
      // tidak ada karakter di frame papan). Shot 1 papan utuh — kamera naik
      // (y 2,8) supaya pagar jatuh ke bawah frame + noPush.
      // Shot 2 close-up Bagas dari DEPAN (r4: dari kiri, batang pohon
      // mangga tepat di belakang kepala Bagas + kendi tampak seperti topi
      // di kepalanya — cacat r3 f1270; dari depan, kendi di kanan Bagas,
      // pohon di luar frame). Keyword PORI-PORI 42,02 dtk — di atas layar.
      cam: { pos: [-1.4, 2.8, 9.5], target: [-1.4, 1.25, 0.6], push: 0.05, noPush: true },
      shots: [
        { pos: [-1.4, 2.8, 9.5], target: [-1.4, 1.25, 0.6], push: 0.05, noPush: true },
        { pos: [1.5, 1.3, 4.5], target: [1.5, 1.0, 2.2], push: 0.05 },
      ],
    },
    {
      id: 8, name: "S8 air meresap pelan keluar, menguap di permukaan", light: "siang",
      chars: [
        { key: "bagas", x: 1.4, z: 2.0, expr: "calm", action: "leanIn" },
        { key: "harto", x: -1.6, z: 1.4, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // r1: Bagas di (1,4, 2,0) membungkuk ke kendi; shot 1 medium Bagas
      // + kendi (Harto di luar frame); shot 2 close-up dinding kendi:
      // tetesan meresap + uap tipis mulai naik (butini.ts).
      // Keyword MENGUAP 47,24 dtk (VO asli).
      cam: { pos: [1.0, 2.0, 7.5], target: [1.8, 0.9, 1.6], push: 0.05 },
      shots: [
        { pos: [1.0, 2.0, 7.5], target: [1.8, 0.9, 1.6], push: 0.05 },
        { pos: [3.4, 1.0, 3.6], target: [2.35, 0.95, 1.8], push: 0.05 },
      ],
    },
    {
      id: 9, name: "S9 setiap tetes menguap membawa panas pergi", light: "siang",
      chars: [
        { key: "bagas", x: 1.4, z: 2.0, expr: "calm", action: "leanIn" },
        { key: "harto", x: -1.4, z: 1.4, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // Tetesan di dinding kendi menyusut + uap naik membawa panas
      // (butini.ts: tetesan mengecil seiring u). Shot 1 medium Bagas +
      // kendi; shot 2 close-up kendi.
      cam: { pos: [1.0, 1.8, 6.5], target: [1.8, 0.9, 1.6], push: 0.05 },
      shots: [
        { pos: [1.0, 1.8, 6.5], target: [1.8, 0.9, 1.6], push: 0.05 },
        { pos: [3.3, 1.0, 3.4], target: [2.35, 1.0, 1.8], push: 0.05 },
      ],
    },
    {
      id: 10, name: "S10 mendinginkan 2-5 derajat dari udara sekitar", light: "siang",
      chars: [
        { key: "bagas", x: 1.2, z: 2.2, expr: "smile", action: "nod" },
        { key: "harto", x: -3.0, z: 2.8, expr: "calm", action: "point" },
      ],
      prop: "boardDerajat", propState: "tampil",
      multi: true,
      // Papan diagram (-1,4, 0, 0,7): "2-5 DERAJAT" + "LEBIH DINGIN" +
      // panah termometer turun. Shot 1 papan utuh (9,5 m + noPush);
      // r3: Harto ke (-3,0, 2,8) masuk tepi kiri shot 1 (cacat r2 f1620:
      // tidak ada karakter). Shot 2 close-up Bagas dari DEPAN (r4, sama
      // seperti S7 — cacat r3 f1660: pohon + kendi di belakang kepala).
      // Keyword 2-5 DERAJAT 55,04 dtk (VO asli).
      cam: { pos: [-1.4, 2.8, 9.5], target: [-1.4, 1.25, 0.6], push: 0.05, noPush: true },
      shots: [
        { pos: [-1.4, 2.8, 9.5], target: [-1.4, 1.25, 0.6], push: 0.05, noPush: true },
        { pos: [1.5, 1.3, 4.5], target: [1.2, 1.0, 2.2], push: 0.05 },
      ],
    },
    {
      id: 11, name: "S11 kendi dicat pori tertutup, tidak bisa dingin", light: "siang",
      chars: [
        { key: "bagas", x: 1.9, z: 2.4, expr: "calm", action: "nod" },
        { key: "harto", x: -0.8, z: 1.6, expr: "calm", action: "shakeHead" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // r1: Bagas di (2,4, 1,6) di samping kendi cat di meja kecil;
      // Pak Harto menggeleng. r5: shot 1 sama seperti S6 — kamera
      // dinaikkan + garis bidik lewat tengah celah gerbang (cacat r3
      // f1760: tidak ada karakter di frame, Bagas di balik tiang gerbang).
      // r5b: Bagas ke (1,9, 2,4) — di (2,4, 1,6) ia tertutup bangku +
      // kendi (cacat r5 f1760). Shot 1 medium Bagas + meja; shot 2
      // close-up kendi cat (tanpa uap/tetesan — pori tertutup).
      cam: { pos: [1.15, 3.0, 9.5], target: [1.8, 0.9, 1.2], push: 0.05 },
      shots: [
        { pos: [1.15, 3.0, 9.5], target: [1.8, 0.9, 1.2], push: 0.05 },
        { pos: [4.2, 1.2, 2.8], target: [3.4, 0.95, 0.4], push: 0.05 },
      ],
    },
    {
      id: 12, name: "S12 pendinginan evaporatif, kulkas tanpa listrik", light: "terik",
      chars: [
        { key: "bagas", x: -0.9, z: 2.4, expr: "smile", action: "nod" },
        { key: "harto", x: -2.0, z: 1.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // r1: Bagas ke (-0,9, 2,4) + Harto ke (-2,0, 1,4) — kendi (2,35)
      // tidak lagi di belakang kepala Bagas (cacat r0 f1990). r1b: shot 1
      // digeser ke kiri (kamera x -0,5) supaya tiang gerbang (0,3, 4,6)
      // tidak tepat di sumbu kamera (cacat r0 f2400: tiang menutupi Bagas).
      // Cahaya TERIK menyengat (matahari tinggi, langit lebih terang).
      // r-kamera: shot 2 close-up kendi beruap ("kulkas tanpa listrik"). Keyword KULKAS TANPA
      // LISTRIK 66,08 dtk + kick 0,5 — di atas layar.
      cam: { pos: [-0.5, 2.6, 11.0], target: [0.6, 1.0, 1.4], push: 0.05 },
      shots: [
        { pos: [-0.5, 2.6, 11.0], target: [0.6, 1.0, 1.4], push: 0.05 },
        { pos: [3.2, 1.2, 3.6], target: [2.35, 1.0, 1.8], push: 0.05 },
        // rework live-action 1 Des: shot 3 low-angle kendi beruap
        // ("nenek moyang kita", 67,96 dtk) — ekor keyword KULKAS TANPA LISTRIK.
        { pos: [3.6, 0.7, 4.2], target: [2.35, 1.1, 1.8], push: 0.05 },
      ],
    },
    {
      id: 13, name: "S13 SPEKTAKULER: uap mengepul dari dinding kendi", light: "terik",
      chars: [
        { key: "bagas", x: -0.3, z: 2.2, expr: "shock", action: "leanIn" },
        { key: "harto", x: -1.6, z: 1.6, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // r1: Bagas ke (-0,3, 2,2) — kendi kini di KANAN kepalanya, bukan
      // di belakang (cacat r0 f2136). r3: shot 1 PINDAH ke kanan-depan
      // [6,0, 2,4, 7,5] target [1,0, 1,0, 1,7] — dari depan, kendi
      // (2,35, 1,8) jatuh di LUAR frame (cacat r2 f2100/f2136: momen
      // spektakuler tidak terlihat di shot 1). Uap tipis mengepul dari
      // SELURUH dinding kendi (kolom uap, butini.ts), tetesan berkilau,
      // matahari terik menyilaukan. Kick kedua di puncak uap 71,20 dtk.
      // Flash putih 4 frame di akhir adegan (2224-2227) — transisi ke sore.
      cam: { pos: [6.0, 2.4, 7.5], target: [1.3, 1.0, 1.7], push: 0.05 },
      shots: [
        { pos: [6.0, 2.4, 7.5], target: [1.3, 1.0, 1.7], push: 0.05 },
        { pos: [3.0, 1.0, 3.4], target: [2.35, 1.0, 1.8], push: 0.05 },
      ],
    },
    {
      id: 14, name: "S14 kendi bukan bocor, ia sedang bekerja", light: "sore",
      chars: [
        { key: "bagas", x: 0.2, z: 1.8, expr: "smile", action: "nod" },
        { key: "harto", x: -1.6, z: 1.4, expr: "smile", action: "armsCrossed" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // Cahaya SORE hangat. r1: shot 1 dinaikkan (y 2,4) + ditarik mundur
      // supaya Harto muat + pagar ke bawah frame; kendi (2,35, 1,8) di
      // kanan Bagas, bukan di belakang kepala (cacat r0 f2260). r3: shot 1
      // ditarik mundur ke z 10,5 — Harto terpotong di tepi kiri (cacat r2
      // f2260). r2-kamera: shot 2 SAMPING dari timur: kendi depan, Bagas + Harto belakang.
      // r3-kamera: kamera dinaikkan (y 2,4) + geser (z 3,2) — di r2 Bagas (z 1,8)
      // tepat di belakang kendi dari kamera timur, hanya selintir kepala terlihat (f2300).
      cam: { pos: [-0.6, 2.6, 11.5], target: [0.5, 1.0, 1.45], push: 0.05 },
      shots: [
        { pos: [-0.6, 2.6, 11.5], target: [0.5, 1.0, 1.45], push: 0.05 },
        { pos: [6.0, 2.4, 3.2], target: [0.8, 1.0, 2.2], push: 0.05 },
      ],
    },
    {
      id: 15, name: "S15 segelas air dituang dengan uap dingin", light: "sore",
      chars: [
        { key: "bagas", x: 1.6, z: 2.0, expr: "smile", action: "leanIn" },
        { key: "harto", x: -1.4, z: 1.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // r1: Bagas ke (1,6, 2,0) — membungkuk di samping bangku menonton
      // tuang. Kendi miring menuang ke gelas di bangku (butini.ts: kendi
      // miring u 0,15-0,35, aliran air + gelas terisi + uap dari gelas;
      // aliran DIPERBAIKI r1: silinder pendek tepat cerat -> gelas).
      // Keyword SEGAR DARI ES TEH 80,86 dtk (VO asli) — di atas layar.
      // Shot 2 close-up tuang dari dalam pagar. r1b: shot 1 DINAIKKAN
      // (y 3,0) supaya tiang gerbang (1,7, 4,6) jatuh ke bawah frame, bukan
      // menutupi Bagas (cacat r0 f2400).
      cam: { pos: [1.2, 3.0, 7.5], target: [2.0, 0.8, 1.6], push: 0.05 },
      shots: [
        { pos: [1.2, 3.0, 7.5], target: [2.0, 0.8, 1.6], push: 0.05 },
        { pos: [3.6, 1.1, 3.4], target: [2.5, 0.95, 1.8], push: 0.05 },
      ],
    },
    {
      id: 16, name: "S16 penutup: di rumahmu masih ada kendi seperti ini?", light: "sore",
      chars: [
        { key: "bagas", x: 0.6, z: 2.0, expr: "smile", action: "wave" },
        { key: "harto", x: -1.2, z: 1.6, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      multi: true,
      // Bagas + Pak Harto melambai ke kamera, kendi beruap tipis di bangku
      // kanan. r1: shot 1 dinaikkan (y 2,4); kendi di kanan Bagas, bukan
      // di belakang kepala (cacat r0 f2510). Keyword KOMENTAR 82,98 dtk
      // (VO asli) — di atas layar. Ekor 2,44 dtk di akhir adegan
      // (frame 2485-2610 menahan pose penutup).
      cam: { pos: [-0.2, 2.6, 10.5], target: [0.7, 1.0, 1.6], push: 0.05 },
      shots: [
        { pos: [-0.2, 2.6, 10.5], target: [0.7, 1.0, 1.6], push: 0.05 },
        { pos: [1.2, 1.8, 6.5], target: [1.4, 1.0, 1.9], push: 0.05 },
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
