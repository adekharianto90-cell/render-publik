// Dec07_1230 — "Kenapa Burung Bisa Bertengger di Kabel Listrik Tanpa Kesetrum, Padahal Kabelnya Bertegangan Tinggi? #viral"
// Slot SEMENTARA 7 Desember 2026, 12:30 WIB, channel @qennanmusic.
// FINAL — TOTAL 95 dtk = 2850 frame, 1080x1920, 30 fps.
// VO Bodi asli: vo_1230.wav 92,03 dtk, span kata 0,00-91,70 dtk,
// ekor senyap 3,30 dtk. SCENE_STARTS + captions + beats dari word
// timings ASLI (vo_words_7des_1230_corrected.json, 216 kata).
// VO di repo hanya placeholder bisu public/vo-dec07-1230.mp3; VO asli
// di-mux belakangan.
// Gaya hibrida 2 Des: karakter flat RianShort (kepala bulat besar, badan
// kecil, mata titik, outline hitam tebal, warna flat, mulut tertutup tanpa
// lip-sync); lingkungan lebih realistis bertekstur + depth fg/mg/bg
// (panduan RibutApaSih); kamera live-action multi-shot (SEMUA shot
// non-risky, potong tiap ~2-4 dtk, hard cut) + GAYA KAMERA BARU 7 DES:
// push-in pelan di SETIAP shot (driveCam default; noPush dihapus dari
// 52/54 cam 2 Des r8 — 2 pengecualian: S6 shot 5 close-up diagram,
// teks "TEGANGAN = AMAN" terpotong tepi kanan di f1494 bila push-in
// aktif; S8 shot 2 close-up dua kabel, titik kuning/merah keluar
// frame di f1915/f1969 bila push-in aktif; keduanya dibuktikan A/B);
// caption dua lapis (narasi bawah di kotak hitam semi-transparan,
// maks 28 karakter; kata kunci kinetik BESAR 3,0 dtk).
// Karakter: BAGAS (anak 9 thn, kaos kuning, celana pendek, skala 0,75) +
// PAK SLAMET (60 thn, tukang listrik desa / pensiunan PLN, kemeja biru
// dongker, celana cokelat, kumis tipis, rambut beruban).
// Dunia: jalan desa tanah + tiang listrik beton + DUA kabel (atas y 5,35,
// bawah y 4,85) membentang di atas jalan, sawah hijau di latar, rumah
// desa + papan "JALAN DESA / DESA SUKAMAJU", diagram SAMA-vs-BEDA
// TEGANGAN (adegan 6-7), papan "AWAS! TEGANGAN TINGGI" (adegan 8),
// 3 burung pipit bertengger di kabel, pohon kelapa + pisang, pagar bambu,
// bedeng bunga (id 16), RUMPUT HELAI (bilah individu, bukan kerucut).
// Cahaya: sore keemasan (S1-4) -> siang terik (S5-7, penjelasan) ->
// sore keemasan (S8-9) -> senja keemasan (S10 spektakuler, S11).
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-dec07-1230-heads.mjs). TIDAK ADA over-shoulder shot.
// Momen spektakuler adegan 10: kilau arus listrik mengalir di kabel
// (titik cahaya kuning bergerak sepanjang kabel) + burung pipit tetap
// tenang bertengger, lalu terbang pergi; dua burung lain tetap di kabel.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 2850;
export const DEC07_1230_FRAMES = TOTAL;

// start_frame tiap adegan dari beats_1230.json (FINAL, timings VO asli):
// adegan 1: 0, 2: 321, 3: 607, 4: 824, 5: 888, 6: 1191, 7: 1495,
// 8: 1794, 9: 1970, 10: 2219, 11: 2641.
export const SCENE_STARTS = [0, 321, 607, 824, 888, 1191, 1495, 1794, 1970, 2219, 2641];
export const SCENE_FRAMES = [321, 286, 217, 64, 303, 304, 299, 176, 249, 422, 209];

export type PropKind = "none" | "papan" | "diagram" | "bahaya";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "sore" | "siang" | "senja";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // bagas | slamet
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | celup | petik
  scale?: number; // Bagas anak 9 thn -> 0,75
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

// Bagas di kiri jalan (x ~ -1,2), Pak Slamet di kanan dekat tiang (x ~ +1,6).
// Tiang listrik di (x -5,5 dan +5,5, z -2,5); kabel atas y 5,35, kabel
// bawah y 4,85, membentang sepanjang x di z -2,5; burung pipit di kabel
// atas (x -2,2 / -0,9 / +0,4). Papan diagram di (0, 1,4, -2,9).
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Burung Bisa Bertengger di Kabel Listrik Tanpa Kesetrum, Padahal Kabelnya Bertegangan Tinggi? #viral",
  voFile: "vo-dec07-1230.mp3",
  scenes: [
    {
      id: 1, name: "hook: sore di jalan desa; Bagas menunjuk kabel, burung pipit bertengger", light: "sore",
      chars: [
        { key: "bagas", x: -1.2, z: 0.2, ry: -0.3, expr: "shock", action: "point", scale: 0.75 },
        { key: "slamet", x: 1.6, z: -0.4, ry: 0.4, expr: "calm", action: "idle" },
      ],
      prop: "papan", propState: "tampil",
      cam: { pos: [3.0, 2.8, 9.0], target: [-0.5, 2.0, -2.5], push: 0.05 },
      multi: true, // 321f -> 5 shot (potong tiap ~64f / 2,1 dtk)
      shots: [
        { pos: [3.0, 2.8, 9.0], target: [-0.5, 2.0, -2.5], push: 0.05 },
        // shot 2 (mulai f64, "Sore itu, Bagas menunjuk ke atas" 0-2,13 dtk):
        // medium Bagas menunjuk ke atas, kaget.
        { pos: [-0.6, 1.6, 4.0], target: [-1.2, 1.0, 0.2], push: 0.05 },
        // shot 3 (mulai f128, "Di kabel listrik yang tegangannya tinggi,
        // seekor burung pipit bertengger tenang" 3,9-6,4 dtk): CLOSE-UP
        // kabel + burung pipit — kamera menengadah, kabel di tengah frame.
        { pos: [-0.5, 5.0, -0.5], target: [-0.9, 5.35, -2.5], push: 0.05 },
        // shot 4 (mulai f193, "seolah kabel itu hanya ranting biasa"
        // 6,4-8,6 dtk): two-shot Bagas + Slamet, jalan + tiang di latar.
        { pos: [0.3, 2.2, 8.5], target: [0.2, 1.0, -0.1], push: 0.05 },
        // shot 5 (mulai f257): CLOSE-UP papan JALAN DESA / DESA SUKAMAJU
        // — kartu lokasi, papan terbaca utuh (r3: papan tidak terbaca
        // utuh di shot manapun sebelumnya).
        { pos: [1.0, 2.0, 9.0], target: [-2.6, 1.6, 2.2], push: 0.05 },
      ],
    },
    {
      id: 2, name: "kabel bisa menyetrum manusia; burung kedua + ketiga hinggap", light: "sore",
      chars: [
        { key: "bagas", x: -1.4, z: 0.3, ry: -0.2, expr: "worried", action: "leanIn", scale: 0.75 },
        { key: "slamet", x: 1.8, z: -0.4, ry: 0.4, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.6, 10.5], target: [0, 1.2, -0.5], push: 0.05 },
      multi: true, // 286f -> 4 shot (potong tiap ~72f / 2,4 dtk)
      shots: [
        // shot 1: wide two-shot — "Padahal, kabel yang sama bisa
        // menyetrum manusia sampai terpental" (10,7-13,1 dtk).
        { pos: [0, 2.6, 10.5], target: [0, 1.2, -0.5], push: 0.05 },
        // shot 2 (mulai f393, "sampai terpental" + "Tidak lama kemudian,
        // seekor burung kedua hinggap" 13,1-15,5 dtk, kata kunci SAMPAI
        // TERPENTAL 13,70-16,70, puncak f456): CLOSE-UP kabel — burung
        // kedua + ketiga hinggap, TANPA wajah di frame (puncak aman).
        { pos: [-0.5, 5.0, -0.5], target: [-0.9, 4.7, -2.5], push: 0.05 },
        // shot 3 (mulai f464, "di sebelahnya, lalu seekor burung ketiga"
        // 15,5-17,9 dtk): medium Bagas takjub menengadah.
        { pos: [-0.5, 1.7, 3.8], target: [-1.4, 0.3, 0.3], push: 0.05 },
        // shot 4 (mulai f536): wide kabel — TIGA burung bertengger
        // berderet di kabel atas, jalan + sawah di bawah.
        { pos: [0, 3.2, 11.5], target: [-0.5, 3.0, -2.5], push: 0.05 },
      ],
    },
    {
      id: 3, name: "ketiganya diam santai; Pak Slamet tersenyum", light: "sore",
      chars: [
        { key: "bagas", x: -1.2, z: 0.2, ry: -0.2, expr: "smile", action: "leanIn", scale: 0.75 },
        { key: "slamet", x: 1.6, z: -0.4, ry: 0.4, expr: "smile", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [-0.5, 5.0, -0.5], target: [-0.9, 5.35, -2.5], push: 0.05 },
      multi: true, // 217f -> 3 shot (potong tiap ~72f / 2,4 dtk)
      shots: [
        // shot 1: close-up kabel — tiga burung diam santai ("Ketiganya
        // diam saja, seolah kabel panas itu kursi santai" 20,2-22,6 dtk).
        { pos: [-0.5, 5.0, -0.5], target: [-0.9, 5.35, -2.5], push: 0.05 },
        // shot 2 (mulai f679, "di sore hari. Pak Slamet hanya tersenyum"
        // 22,6-25,0 dtk): medium Slamet tersenyum tenang.
        { pos: [1.0, 1.7, 3.0], target: [1.6, 1.1, -0.4], push: 0.05 },
        // shot 3 (mulai f752): two-shot penutup adegan.
        { pos: [0, 2.4, 8.0], target: [0.2, 1.0, -0.1], push: 0.05 },
      ],
    },
    {
      id: 4, name: "coba perhatikan baik-baik", light: "sore",
      chars: [
        { key: "bagas", x: -1.0, z: 0.3, ry: -0.2, expr: "calm", action: "leanIn", scale: 0.75 },
        { key: "slamet", x: 1.6, z: -0.4, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // 64f < 120f -> single shot (planShots multi): medium Slamet
      // menunjuk ke atas, Bagas mendengarkan di kiri.
      cam: { pos: [-0.4, 1.8, 7.5], target: [0.2, 0.8, -0.2], push: 0.05 },
      multi: true,
      shots: [
        { pos: [-0.4, 1.8, 7.5], target: [0.2, 0.8, -0.2], push: 0.05 },
      ],
    },
    {
      id: 5, name: "Pertama + Kedua: satu kabel yang sama; titik hampir sama tegangannya", light: "siang",
      chars: [
        { key: "bagas", x: -1.2, z: 0.2, ry: -0.2, expr: "calm", action: "point", scale: 0.75 },
        { key: "slamet", x: 1.6, z: -0.4, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.8, 10.0], target: [0, 1.5, -2.0], push: 0.05 },
      multi: true, // 303f -> 5 shot (potong tiap ~61f / 2,0 dtk)
      shots: [
        // shot 1: wide two-shot + kabel di atas ("Pertama, burung itu
        // berdiri dengan kedua kakinya di satu kabel yang sama" 29,6-31,6 dtk).
        { pos: [0, 2.8, 10.0], target: [0, 1.5, -2.0], push: 0.05 },
        // shot 2 (mulai f949, "di satu kabel yang sama" 31,6-33,6 dtk):
        // CLOSE-UP kaki burung di SATU kabel — dua titik kaki menyala
        // kuning SAMA (visualisasi potensial sama, lihat butini.ts).
        { pos: [-0.5, 5.0, -0.5], target: [-0.9, 5.35, -2.5], push: 0.05 },
        // shot 3 (mulai f1009, "Kedua, kedua kakinya menempel pada titik
        // yang hampir sama tegangannya" 33,6-35,7 dtk): medium Slamet
        // menjelaskan sambil menunjuk ke atas.
        { pos: [1.0, 1.8, 3.2], target: [1.6, 1.2, -0.4], push: 0.05 },
        // shot 4 (mulai f1070): close-up kaki burung dari samping —
        // kedua kaki di kabel yang sama, jarak kaki terlihat dekat.
        { pos: [-2.6, 5.0, 0.0], target: [-0.9, 5.35, -2.5], push: 0.05 },
        // shot 5 (mulai f1130): two-shot penutup adegan.
        { pos: [0, 2.4, 8.0], target: [0.2, 1.0, -0.1], push: 0.05 },
      ],
    },
    {
      id: 6, name: "Ketiga + twist: arus butuh beda tegangan; tanpa itu tak ada arus", light: "siang",
      chars: [
        { key: "bagas", x: -1.2, z: 0.3, ry: -0.2, expr: "shock", action: "leanIn", scale: 0.75 },
        { key: "slamet", x: 1.6, z: -0.4, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "diagram", propState: "tampil",
      cam: { pos: [0, 2.6, 10.0], target: [0, 1.3, -2.9], push: 0.05 },
      multi: true, // 304f -> 5 shot (potong tiap ~61f / 2,0 dtk)
      shots: [
        // shot 1: papan diagram UTUH di shot lebar — push-in AKTIF
        // (r8: noPush dihapus 2 Des, gaya kamera baru 7 Des; still
        // akhir-shot f1251 membuktikan papan + teks utuh, tidak
        // terpotong) — "Ketiga, arus listrik
        // hanya mau mengalir kalau ada beda tegangan" (39,7-41,7 dtk).
        { pos: [0, 2.6, 10.0], target: [0, 1.3, -2.9], push: 0.05 },
        // shot 2 (mulai f1252, "di antara dua titik" 41,7-43,8 dtk):
        // medium Bagas mendengarkan, heran.
        { pos: [-0.5, 1.7, 3.6], target: [-1.2, 0.3, 0.3], push: 0.05 },
        // shot 3 (mulai f1313, "Karena tidak ada beda tegangan, tidak ada
        // arus yang mengalir lewat tubuh burung itu" 43,8-45,8 dtk, kata
        // kunci BEDA TEGANGAN 43,50-46,50, puncak f1350): CLOSE-UP kabel +
        // burung pipit — tanpa wajah di frame (puncak aman). Shot diagram
        // close-up lama DITOLAK kw-head-check: kepala Bagas mengintip di
        // tepi kiri bawah frame dan tertutup pita kata kunci -> diagram
        // close-up pindah ke shot 5 (tanpa kata kunci).
        { pos: [-0.5, 5.0, -0.5], target: [-0.9, 4.7, -2.5], push: 0.05 },
        // shot 4 (mulai f1373, "lewat tubuh burung itu" 45,8-47,8 dtk):
        // medium Slamet menunjuk kabel (dari timur — papan diagram
        // di belakang kamera, latar sawah).
        { pos: [4.5, 1.7, -1.0], target: [1.6, 0.5, -0.4], push: 0.05 },
        // shot 5 (mulai f1434): close-up diagram — papan terbaca BESAR
        // (tukaran dengan shot 3 lama; tanpa kata kunci di shot ini).
        // Kamera digeser kanan (pos x 0,6 / target x 0,2) supaya kepala
        // Bagas tidak mengintip di tepi kiri frame.
        // "TEGANGAN = AMAN" terpotong tepi kanan di akhir shot (f1494)
        // bila push-in aktif; A/B pre-fix f1494 membuktikan teks utuh
        // tanpa push-in. Satu dari 2 noPush di video ini (satunya lagi
        // S8 shot 2 close-up dua kabel).
        { pos: [0.0, 1.8, 4.5], target: [-0.2, 1.4, -2.9], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "tubuh jadi perpanjangan kabel; beda tegangan nyaris nol", light: "siang",
      chars: [
        { key: "bagas", x: -1.2, z: 0.2, ry: -0.2, expr: "smile", action: "point", scale: 0.75 },
        { key: "slamet", x: 1.6, z: -0.4, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "diagram", propState: "tampil",
      cam: { pos: [0, 2.4, 7.0], target: [0.2, 1.0, -1.5], push: 0.05 },
      multi: true, // 299f -> 4 shot (potong tiap ~75f / 2,5 dtk)
      shots: [
        // shot 1: two-shot — "Tubuhnya jadi seperti perpanjangan kabel,
        // bukan jalan pintas" (49,8-52,3 dtk).
        { pos: [0, 2.4, 7.0], target: [0.2, 0.0, -1.5], push: 0.05 },
        // shot 2 (mulai f1570, "bukan jalan pintas. Kabel di antara kedua
        // kakinya pun hambatannya sangat kecil" 52,3-54,8 dtk, kata kunci
        // SEPERTI KABEL 51,94-54,94, puncak f1603): CLOSE-UP kabel + kaki
        // burung + dua titik kuning SAMA — tanpa wajah (puncak aman).
        { pos: [-0.5, 5.0, -0.5], target: [-0.9, 4.7, -2.5], push: 0.05 },
        // shot 3 (mulai f1645, "jadi beda tegangannya nyaris nol"
        // 54,8-57,3 dtk): medium Slamet tersenyum, mengangguk.
        { pos: [4.5, 1.7, -1.0], target: [1.6, 0.5, -0.4], push: 0.05 },
        // shot 4 (mulai f1719): wide kabel + burung + kedua tokoh kecil
        // di bawah — penutup babak penjelasan.
        { pos: [0, 3.2, 11.0], target: [-0.5, 3.0, -2.5], push: 0.05 },
      ],
    },
    {
      id: 8, name: "bahaya: dua kabel sekaligus atau kabel + tiang besi", light: "sore",
      chars: [
        { key: "bagas", x: -1.0, z: 0.3, ry: -0.2, expr: "worried", action: "leanIn", scale: 0.75 },
        { key: "slamet", x: 1.8, z: -0.4, ry: 0.4, expr: "calm", action: "point" },
      ],
      prop: "bahaya", propState: "tampil",
      cam: { pos: [0, 2.8, 9.0], target: [0.5, 2.0, -2.5], push: 0.05 },
      multi: true, // 176f -> 2 shot (potong tiap ~88f / 2,9 dtk)
      shots: [
        // shot 1: wide tiang + DUA kabel + papan AWAS — "Bahayanya baru
        // datang kalau burung itu menyentuh dua kabel sekaligus"
        // (59,8-62,7 dtk).
        { pos: [0, 2.8, 9.0], target: [0.5, 0.5, -2.5], push: 0.05 },
        // shot 2 (mulai f1882, "atau kabel dan tiang besinya" 62,7-65,7 dtk,
        // kata kunci DUA KABEL 62,32-65,32, puncak f1915): CLOSE-UP dua
        // kabel + tiang — titik kuning (kabel atas) vs titik MERAH
        // (kabel bawah, beda tegangan) — tanpa wajah (puncak aman).
        // PENGECUALIAN noPush (r8, 2 Des): titik kuning + merah duduk
        // di tepi kanan frame — push-in menggesernya keluar (f1915
        // setengah terpotong, f1969 hilang total); A/B pre-fix
        // membuktikan keduanya utuh tanpa push-in.
        { pos: [1.0, 4.6, 1.0], target: [2.0, 5.1, -2.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 9, name: "rangkaian tertutup; manusia kesetrum karena ke tanah", light: "sore",
      chars: [
        { key: "bagas", x: -1.0, z: 0.3, ry: -0.2, expr: "shock", action: "leanIn", scale: 0.75 },
        { key: "slamet", x: 1.4, z: -0.4, ry: 0.4, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.6, 9.0], target: [0, 1.2, -0.5], push: 0.05 },
      multi: true, // 249f -> 4 shot (potong tiap ~62f / 2,1 dtk)
      shots: [
        // shot 1: wide two-shot — "Saat itulah rangkaian tertutup, dan
        // arus mengalir lewat tubuhnya" (65,7-67,7 dtk).
        { pos: [0, 2.6, 9.0], target: [0, 1.2, -0.5], push: 0.05 },
        // shot 2 (mulai f2032, "lewat tubuhnya. Manusia bisa kesetrum"
        // 67,7-69,8 dtk): medium Slamet menunjuk ke bawah (tanah).
        { pos: [1.0, 1.7, 3.0], target: [1.4, 0.6, -0.4], push: 0.05 },
        // shot 3 (mulai f2095, "karena tubuhnya menghubungkan kabel ke
        // tanah" 69,8-71,9 dtk): medium Bagas kaget, menunduk ke tanah.
        { pos: [-0.4, 1.8, 3.6], target: [-1.0, 0.4, 0.3], push: 0.05 },
        // shot 4 (mulai f2157, kata kunci KE TANAH 72,94-75,94 mulai
        // f2188): TANAH — dasar tiang + tanah dari dekat, TANPA wajah
        // (kata kunci tidak menutupi wajah).
        { pos: [3.5, 0.8, 1.0], target: [5.0, 0.6, -2.5], push: 0.05 },
      ],
    },
    {
      id: 10, name: "SPEKTAKULER: burung terbang lagi; kilau arus di kabel", light: "senja",
      chars: [
        { key: "bagas", x: -1.2, z: 0.2, ry: -0.2, expr: "shock", action: "point", scale: 0.75 },
        { key: "slamet", x: 1.6, z: -0.4, ry: 0.4, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [-0.5, 5.0, -0.5], target: [-0.9, 4.7, -2.5], push: 0.05 },
      multi: true, // 422f -> 7 shot (potong tiap ~60f / 2,0 dtk)
      shots: [
        // shot 1: CLOSE-UP kabel SPEKTAKULER — kilau arus (titik cahaya
        // kuning bergerak sepanjang kabel) + 3 burung tetap tenang
        // bertengger. Kata kunci KE TANAH 72,94-75,94, puncak f2233:
        // TANPA wajah di frame (puncak aman).
        { pos: [-0.5, 5.0, -0.5], target: [-0.9, 4.7, -2.5], push: 0.05 },
        // shot 2 (mulai f2279, "Dan sore itu burung pipit itu terbang lagi"
        // 76,0-78,0 dtk, kata kunci TERBANG LAGI 76,06-79,06, puncak
        // f2327): WIDE — burung pipit terbang naik ke langit senja di
        // atas pita kata kunci, tanpa wajah (puncak aman).
        { pos: [0, 3.0, 10.0], target: [-1.5, 4.0, -4.0], push: 0.05 },
        // shot 3 (mulai f2340, "tenang, meninggalkan Bagas yang masih
        // menatap kabel" 78,0-80,0 dtk): medium Bagas menengadah takjub.
        { pos: [-0.5, 1.7, 3.8], target: [-1.2, 0.3, 0.2], push: 0.05 },
        // shot 4 (mulai f2400, "di atas kepalanya. Ternyata, listrik bukan
        // soal seberapa besar tegangannya" 80,0-82,0 dtk): two-shot.
        { pos: [0, 2.4, 8.0], target: [0.2, 1.0, -0.1], push: 0.05 },
        // shot 5 (mulai f2460, "tapi soal ada tidaknya jalan untuk
        // mengalir" 82,0-84,0 dtk): medium Slamet tersenyum, mengangguk.
        { pos: [1.0, 1.7, 3.0], target: [1.6, 1.1, -0.4], push: 0.05 },
        // shot 6 (mulai f2520): wide kabel — dua burung tersisa di kabel,
        // kilau arus masih bergerak pelan.
        { pos: [0, 3.2, 10.0], target: [-0.5, 3.0, -2.5], push: 0.05 },
        // shot 7 (mulai f2581): wide senja penutup — jalan desa, tiang,
        // kabel, sawah keemasan.
        { pos: [-2.5, 3.6, 11.0], target: [0.5, 2.0, -2.5], push: 0.05 },
      ],
    },
    {
      id: 11, name: "pertanyaan komentar: pernahkah melihat burung di kabel?", light: "senja",
      chars: [
        { key: "bagas", x: -1.0, z: 0.4, ry: 0, expr: "smile", action: "wave", scale: 0.75 },
        { key: "slamet", x: 1.8, z: -0.4, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.4, 2.6, 7.5], target: [0.4, -0.4, 0.0], push: 0.05 },
      multi: true, // 209f -> 3 shot (potong tiap ~70f / 2,3 dtk)
      shots: [
        // shot 1: two-shot — jendela kata kunci PERNAHKAH KAMU? mulai
        // f2665, puncak f2710 di ujung shot ini -> target y -0,4 supaya
        // kepala naik di atas pita kata kunci (kw-head-check: target y
        // 0,0 kurang 0,006 NDC — tepi bawah kepala Bagas 0,249 vs batas
        // aman 0,255; target -0,4 mengangkat kepala ~0,15 NDC).
        { pos: [0.4, 2.6, 7.5], target: [0.4, -0.4, 0.0], push: 0.05 },
        // shot 2 (mulai f2711, "pernahkah kamu melihat burung bertengger
        // di kabel listrik?" 90,4-92,7 dtk): medium Bagas melambai.
        { pos: [-0.4, 1.8, 3.6], target: [-1.0, 0.3, 0.4], push: 0.05 },
        // shot 3 (mulai f2780): wide penutup — jalan desa senja, tiang +
        // kabel + dua burung di kabel, sawah keemasan.
        { pos: [0, 3.0, 10.0], target: [0.5, 1.5, -2.5], push: 0.05 },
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
