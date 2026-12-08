// Dec06_1900 — "Kenapa Pelangi Hanya Muncul Setelah Hujan, dan Kenapa Bentuknya Melengkung? #viral"
// Slot Minggu 6 Desember 2026, 19:00 WIB, channel @qennanmusic (KV ID 60).
// FINAL — TOTAL 104 dtk = 3120 frame, 1080x1920, 30 fps.
// VO Bodi asli: vo_1900.wav 101,65 dtk, span kata 0,00-101,26 dtk,
// ekor senyap 2,74 dtk. SCENE_STARTS + captions + beats dari word
// timings ASLI (vo_words_6des_1900_corrected.json, 213 kata).
// VO di repo hanya placeholder bisu public/vo-dec06-1900.mp3; VO asli
// di-mux belakangan.
// Gaya hibrida 2 Des: karakter flat RianShort (kepala bulat besar, badan
// kecil, mata titik, outline hitam tebal, warna flat, mulut tertutup tanpa
// lip-sync); lingkungan lebih realistis bertekstur + depth fg/mg/bg
// (panduan RibutApaSih); kamera live-action multi-shot (SEMUA shot
// non-risky dipakai berurutan, potong tiap ~2-4 dtk, hard cut); caption
// dua lapis (narasi bawah di kotak hitam semi-transparan, maks 28 karakter;
// kata kunci kinetik BESAR 3,0 dtk).
// Karakter: LARAS (anak 9 thn, gaun kuning, rambut dikepang dua, skala
// 0,75) + KAKEK JOYO (70 thn, kemeja putih, sarung, topi petani).
// Dunia: tepi sawah basah berkilau setelah hujan, pematang, langit
// berawan tipis, matahari rendah di barat (di belakang Laras) —
// PELANGI TUJUH WARNA melengkung besar di langit timur, berpusat di
// titik antisolar (bayangan kepala Laras), ujung-ujungnya menyentuh
// tanah; butiran air melayang di udara; diagram sudut 42 derajat
// (adegan 7); pelangi lingkaran penuh seperti cincin dari pesawat
// (adegan 9); momen spektakuler adegan 10: pelangi penuh tujuh warna
// di atas sawah basah yang berkilau.
// Cahaya sore keemasan setelah hujan berubah per babak: emas (adegan
// 1) -> cerah pagi (2, kilas balik: langit cerah TANPA pelangi) ->
// emas (3-8) -> cerah (9, dari pesawat) -> senja (10, spektakuler) ->
// hangat (11), dip 8 frame di tiap batas pergantian.
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-dec06-1900-heads.mjs). TIDAK ADA over-shoulder shot.
// Momen spektakuler adegan 10: pelangi penuh + ~90 kilau di sawah
// basah + butiran air berkilau serempak.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 3120;
export const DEC06_1900_FRAMES = TOTAL;

// start_frame tiap adegan dari beats_1900.json (FINAL, timings VO asli):
// adegan 1: 0, 2: 501, 3: 786, 4: 923, 5: 1153, 6: 1533, 7: 1874,
// 8: 2161, 9: 2426, 10: 2564, 11: 2918.
export const SCENE_STARTS = [0, 501, 786, 923, 1153, 1533, 1874, 2161, 2426, 2564, 2918];
export const SCENE_FRAMES = [501, 285, 137, 230, 380, 341, 287, 265, 138, 354, 202];

export type PropKind = "none" | "papan" | "diagram" | "prisma";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "emas" | "cerah" | "senja" | "hangat";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // laras | joyo
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | celup | petik
  scale?: number; // Laras anak 9 thn -> 0,75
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

// Pelangi berpusat di titik antisolar (bayangan kepala Laras, x -1,3),
// ujung-ujungnya menyentuh tanah di cakrawala timur (z -14).
// Laras di kiri sawah (x ~ -1,3), Kakek Joyo di kanan dekat saung (x ~ +1,8).
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Pelangi Hanya Muncul Setelah Hujan, dan Kenapa Bentuknya Melengkung? #viral",
  voFile: "vo-dec06-1900.mp3",
  scenes: [
    {
      id: 1, name: "hook: sore setelah hujan, Laras menunjuk pelangi besar", light: "emas",
      chars: [
        { key: "laras", x: -1.3, z: 0.6, ry: -0.3, expr: "shock", action: "point", scale: 0.75 },
        { key: "joyo", x: 1.8, z: -0.8, ry: 0.4, expr: "smile", action: "idle" },
      ],
      prop: "papan", propState: "tampil",
      cam: { pos: [0, 3.0, 13.0], target: [0, 1.2, -2.5], push: 0.05, noPush: true },
      multi: true, // 501f -> 6 shot (potong tiap ~84f / 2,8 dtk)
      shots: [
        { pos: [0, 3.0, 13.0], target: [0, 1.2, -2.5], push: 0.05, noPush: true },
        // shot 2 (mulai f84, "Laras menunjuk langit sambil berteriak
        // senang" 2.65-6.62 dtk): medium Laras menunjuk — subjeknya Laras.
        { pos: [-0.3, 1.5, 3.8], target: [-1.3, 1.0, 0.6], push: 0.05, noPush: true },
        // shot 3 (mulai f167, "Sebuah pelangi besar melengkung di atas
        // desa" 7.21-10.74 dtk): medium Kakek Joyo tersenyum.
        { pos: [1.0, 1.7, 2.8], target: [1.8, 1.1, -0.8], push: 0.05, noPush: true },
        // shot 4 (mulai f251, "merah, jingga, kuning, hijau" 11.23-14.8
        // dtk): close-up pelangi dari bawah — busur tujuh warna besar.
        // r1: kepala Laras terpotong di tepi bawah -> kamera diturunkan
        // (target y 3,0) supaya Laras masuk frame utuh di bawah.
        { pos: [-0.5, 2.4, 8.0], target: [-1.3, 2.4, -14], push: 0.05, noPush: true },
        // shot 5 (mulai f334, "biru, dan ungu" 14.99-16.12 dtk, kata kunci
        // TUJUH WARNA 15.54-18.54): low-angle pelangi dari tanah.
        { pos: [-2.0, 1.0, 4.0], target: [-1.3, 5.0, -14], push: 0.05, noPush: true },
        // shot 6 (mulai f418, "Padahal pagi tadi langit cerah" 16.65-17.91
        // dtk): medium-wide penutup — Laras + Joyo + pelangi satu frame.
        // r1: kata kunci TUJUH WARNA menutupi wajah Laras (f480) ->
        // kamera ditarik mundur + menunduk (target y -0,5) supaya kepala
        // naik di atas pita kata kunci.
        { pos: [0.25, 3.2, 10.0], target: [0.25, -0.5, -0.3], push: 0.05, noPush: true },
      ],
    },
    {
      id: 2, name: "pagi cerah tanpa pelangi; Laras kira ada yang menggambar", light: "cerah",
      chars: [
        // r1: shot 1 high-angle -> Laras + Joyo digeser mundur supaya
        // kepala naik di atas pita kata kunci TUJUH WARNA (f511)
        { key: "laras", x: -0.9, z: -1.0, ry: -0.2, expr: "suspicious", action: "leanIn", scale: 0.75 },
        { key: "joyo", x: 1.9, z: -1.5, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // KILAS BALIK pagi cerah: langit BIRU CERAH tanpa pelangi sama
      // sekali (pelangi disembunyikan di adegan ini — lihat butini.ts).
      // r1: kata kunci TUJUH WARNA menutupi wajah Joyo + Laras (f511) ->
      // shot 1 jadi high-angle menunduk supaya kepala naik di atas pita
      // kata kunci; shot 4 gagal (Laras terpotong bawah, Joyo setengah
      // keluar) -> kamera menengadah curam supaya hanya langit kosong.
      cam: { pos: [0, 7.0, 13.0], target: [0, -1.9, -2.5], push: 0.05, noPush: true },
      multi: true, // 285f -> 4 shot (potong tiap ~71f / 2,4 dtk)
      shots: [
        { pos: [0, 7.0, 13.0], target: [0, -1.9, -2.5], push: 0.05, noPush: true },
        // shot 2 (mulai f572, "Laras mengira ada yang menggambar pelangi
        // di langit" 21.05-23.94 dtk): medium Laras (curiga, leanIn).
        { pos: [-0.3, 1.5, 3.8], target: [-0.9, 1.0, -1.0], push: 0.05, noPush: true },
        // shot 3 (mulai f644, "setiap kali hujan berhenti" 23.99-25.58
        // dtk): medium Kakek Joyo menunjuk langit kosong.
        { pos: [1.0, 1.7, 2.8], target: [1.9, 1.1, -1.5], push: 0.05, noPush: true },
        // shot 4 (mulai f715, "Kakek Joyo hanya tersenyum" 26.15-27.7
        // dtk): kamera menengadah ke LANGIT CERAH KOSONG — tidak ada
        // pelangi, membuktikan pengamatan Laras. Karakter sengaja di luar
        // frame (hanya langit + matahari pagi).
        // r2: kepala Laras + wajah Joyo masih mengintip di tepi bawah
        // (f730) -> target dinaikkan lagi (y 9,5) supaya keduanya
        // benar-benar keluar frame.
        { pos: [0, 2.0, 8.0], target: [0, 9.5, -10], push: 0.05, noPush: true },
      ],
    },
    {
      id: 3, name: "Kakek Joyo tersenyum; coba perhatikan baik-baik", light: "emas",
      chars: [
        { key: "laras", x: -0.6, z: 0.4, ry: -0.2, expr: "calm", action: "leanIn", scale: 0.75 },
        { key: "joyo", x: 1.8, z: -0.8, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.2, 1.7, 3.2], target: [1.8, 1.1, -0.8], push: 0.05, noPush: true },
      multi: true, // 137f -> 2 shot (potong f855, ~2,3 dtk)
      shots: [
        { pos: [0.2, 1.7, 3.2], target: [1.8, 1.1, -0.8], push: 0.05, noPush: true },
        // shot 2 (mulai f855, "Katanya, coba perhatikan baik-baik"
        // 27.99-30.52 dtk): two-shot Laras + Joyo — Joyo menunjuk,
        // Laras mendengarkan.
        // r1: Laras terpotong kiri, Joyo terpotong kanan (kamera terlalu
        // dekat) -> ditarik mundur ke z 8,0.
        { pos: [0.6, 2.2, 8.0], target: [0.6, 1.0, -0.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 4, name: "Pertama: pelangi berlawanan dengan matahari", light: "emas",
      chars: [
        { key: "laras", x: -1.3, z: 0.5, ry: -0.3, expr: "worried", action: "point", scale: 0.75 },
        { key: "joyo", x: 1.8, z: -0.9, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // shot 0 = dari TIMUR memandang BARAT: matahari rendah di barat
      // tepat di belakang Laras (matahari di belakangmu) — Laras
      // backlit, matahari jadi subjek.
      // r1: shot 1 GAGAL TOTAL (matahari tak terbaca, Joyo keluar frame,
      // Laras terpotong tepi) -> kamera ditarik jauh ke z -12,5 supaya
      // kedua karakter + matahari masuk frame.
      cam: { pos: [-0.5, 2.2, -12.5], target: [0.2, 1.2, 6], push: 0.05, noPush: true },
      multi: true, // 230f -> 3 shot (potong tiap ~77f / 2,6 dtk)
      shots: [
        { pos: [-0.5, 2.2, -12.5], target: [0.2, 1.2, 6], push: 0.05, noPush: true },
        // shot 2 (mulai f1000, "pelangi selalu muncul di langit yang
        // berlawanan dengan matahari" 33.77-35.4 dtk, kata kunci
        // BERLAWANAN 33.82-36.82): dari BARAT memandang TIMUR — pelangi
        // besar di langit berlawanan, Laras di depan busur.
        // r1: kepala Laras terpotong di tepi bawah (f1060) -> kamera
        // diturunkan (target y 2,6) supaya Laras masuk frame utuh.
        // r2: serpihan topi Joyo masih mengintip di tepi kanan (f1060) ->
        // target digeser kiri (x -2,0) supaya Joyo keluar frame sepenuhnya.
        { pos: [0, 2.6, 8.0], target: [-2.0, 2.6, -14], push: 0.05, noPush: true },
        // shot 3 (mulai f1077, "dan matahari ada di belakangmu" 35.71-37.76
        // dtk): medium-wide dua karakter + pelangi di latar.
        // r1: Laras hampir keluar kiri, Joyo terpotong kanan (f1100) ->
        // kamera ditarik mundur ke z 9,5.
        { pos: [0, 2.2, 9.5], target: [0.3, 1.0, -0.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 5, name: "Kedua + Ketiga: butuh butiran air; tidak pernah tengah hari", light: "emas",
      chars: [
        { key: "laras", x: -0.7, z: 0.3, ry: -0.2, expr: "worried", action: "leanIn", scale: 0.75 },
        { key: "joyo", x: 1.7, z: -0.9, ry: 0.4, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // shot 4-5 = tengah hari: matahari TINGGI di langit (sunDisc
      // dipindah ke atas, lihat butini.ts) — pelangi tidak muncul.
      cam: { pos: [0, 3.0, 12.0], target: [0, 1.5, -3], push: 0.05, noPush: true },
      multi: true, // 380f -> 5 shot (potong tiap ~76f / 2,5 dtk)
      shots: [
        { pos: [0, 3.0, 12.0], target: [0, 1.5, -3], push: 0.05, noPush: true },
        // shot 2 (mulai f1229, "kalau masih ada butiran air yang melayang
        // di udara" 40.57-44.54 dtk): close-up butiran air melayang di
        // udara — kecil, tersebar, berkilau.
        // r1: Laras terpotong di tepi kiri (f1260) -> kamera digeser
        // kanan supaya Laras keluar frame sepenuhnya (hanya butiran).
        // r2: giliran Joyo yang terpotong di tepi kanan (f1260) -> target
        // digeser kiri (x -0,5) supaya Joyo ikut keluar frame.
        { pos: [1.0, 1.6, 3.2], target: [-0.5, 1.5, -1.0], push: 0.05, noPush: true },
        // shot 3 (mulai f1305, "Ketiga, pelangi tidak pernah muncul di
        // tengah hari" 45.03-48.12 dtk): medium Laras menengadah.
        { pos: [-0.5, 1.8, 4.0], target: [-0.7, 1.2, 0.3], push: 0.05, noPush: true },
        // shot 4 (mulai f1381, "karena matahari sedang tinggi-tingginya"
        // 48.35-50.5 dtk): kamera menengadah ke MATAHARI TINGGI di
        // langit biru — tidak ada pelangi.
        { pos: [0, 1.5, 4.0], target: [0, 8.0, -6], push: 0.05, noPush: true },
        // shot 5 (mulai f1457, penutup adegan): two-shot Laras + Joyo.
        // r1: Laras terpotong di tepi kiri (f1480) -> ditarik mundur.
        { pos: [0.6, 2.2, 8.0], target: [0.5, 1.0, -0.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 6, name: "butiran air seperti kaca kecil; cahaya dibiaskan dan diuraikan", light: "emas",
      chars: [
        { key: "laras", x: -0.8, z: 0.3, ry: -0.2, expr: "suspicious", action: "celup", scale: 0.75 },
        { key: "joyo", x: 1.9, z: -0.9, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "prisma", propState: "tampil",
      // TWIST FISIKA: butiran air hero (kaca kecil) + seberkas cahaya
      // putih masuk dan terurai jadi kipas spektrum tujuh warna.
      cam: { pos: [0.5, 1.4, 0.9], target: [0.3, 1.1, -1.8], push: 0.05, noPush: true },
      multi: true, // 341f -> 5 shot (potong tiap ~68f / 2,3 dtk)
      shots: [
        { pos: [0.5, 1.4, 0.9], target: [0.3, 1.1, -1.8], push: 0.05, noPush: true },
        // shot 2 (mulai f1601, "di udara bekerja seperti kaca kecil"
        // 53.27-56.2 dtk, kata kunci KACA KECIL 55.14-58.14): close-up
        // butiran dari kiri-dekat, sudut baru.
        { pos: [-1.2, 1.3, 0.2], target: [0.3, 1.05, -1.8], push: 0.05, noPush: true },
        // shot 3 (mulai f1669, "Cahaya matahari masuk ke dalamnya, lalu
        // dibiaskan dan diuraikan" 56.75-60.7 dtk): close-up dari
        // kanan-atas — seberkas cahaya + kipas spektrum terbaca.
        // r2: lengan Joyo menjuntai masuk di tepi kanan (f1699) -> target
        // digeser kiri (x -0,3) supaya Joyo keluar frame sepenuhnya.
        { pos: [2.2, 1.8, 1.8], target: [-0.3, 1.0, -1.8], push: 0.05, noPush: true },
        // shot 4 (mulai f1737, "menjadi warna-warna" 60.75-62 dtk):
        // medium Laras + butiran hero — Laras menyentuh butiran.
        // r1: Laras tidak terlihat sama sekali (f1780) -> target digeser
        // ke Laras supaya ia masuk frame bersama butiran.
        { pos: [-0.2, 1.6, 4.2], target: [-0.6, 1.0, -0.5], push: 0.05, noPush: true },
        // shot 5 (mulai f1805, penutup adegan): close-up dari atas —
        // kipas spektrum tujuh warna di bawah butiran.
        { pos: [0.3, 2.6, 2.6], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "TWIST: merah paling sedikit, ungu paling banyak; sudut 42 derajat", light: "emas",
      chars: [
        { key: "laras", x: -1.6, z: 0.2, ry: -0.2, expr: "smile", action: "point", scale: 0.75 },
        { key: "joyo", x: 1.9, z: -0.9, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "diagram", propState: "tampil",
      // papan diagram SUDUT 42 DERAJAT harus TERBACA UTUH di shot lebar.
      cam: { pos: [0, 2.8, 9.5], target: [0, 1.3, -3.0], push: 0.05, noPush: true },
      multi: true, // 287f -> 4 shot (potong tiap ~72f / 2,4 dtk)
      shots: [
        { pos: [0, 2.8, 9.5], target: [0, 1.3, -3.0], push: 0.05, noPush: true },
        // shot 2 (mulai f1946, "Warna merah dibelokkan paling sedikit,
        // warna ungu paling banyak" 62.43-65.66 dtk): medium diagram —
        // panah merah pendek vs panah ungu panjang terbaca.
        { pos: [-2.6, 1.8, 5.5], target: [0, 1.2, -2.5], push: 0.05, noPush: true },
        // shot 3 (mulai f2018, "dan semuanya berkumpul pada sudut empat
        // puluh dua derajat" 65.71-70.12 dtk, kata kunci 42 DERAJAT
        // 69.3-72.3): medium Laras menunjuk diagram.
        { pos: [-0.3, 1.6, 3.8], target: [-1.3, 1.0, 0.2], push: 0.05, noPush: true },
        // shot 4 (mulai f2090, "dari bayangan kepalamu" 70.17-71.3 dtk):
        // diagram + pelangi di latar — bayangan kepala di tengah busur.
        { pos: [0, 2.5, 7.0], target: [-0.5, 2.0, -6.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 8, name: "pelangi sebenarnya lingkaran penuh; tanah menutupi bawahnya", light: "emas",
      chars: [
        { key: "laras", x: -0.7, z: 0.5, ry: -0.3, expr: "smile", action: "point", scale: 0.75 },
        { key: "joyo", x: 1.4, z: -1.2, ry: 0.4, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      // busur pelangi + garis bawah lingkaran yang tersembunyi di balik
      // tanah (cincin putus-putus samar di bawah cakrawala).
      cam: { pos: [0, 3.0, 12.0], target: [-1.3, 2.5, -10], push: 0.05, noPush: true },
      multi: true, // 265f -> 4 shot (potong tiap ~66f / 2,2 dtk)
      shots: [
        { pos: [0, 3.0, 12.0], target: [-1.3, 2.5, -10], push: 0.05, noPush: true },
        // shot 2 (mulai f2227, "Kita hanya melihat busurnya, karena tanah
        // menutupi bagian bawahnya" 76.13-80.54 dtk, kata kunci
        // LINGKARAN PENUH 74.7-77.7): low-angle — busur + tanah yang
        // menutupi bawah lingkaran.
        // r1: Laras terpotong di tepi kanan (f2286) -> kamera digeser
        // kiri supaya Laras masuk frame.
        { pos: [-1.5, 1.4, 5.5], target: [-1.0, 3.0, -14], push: 0.05, noPush: true },
        // shot 3 (mulai f2293, "Dari pesawat, orang bisa melihat pelangi
        // melingkar utuh seperti cincin" 80.83-84.84 dtk): medium Laras
        // + Joyo menunjuk langit.
        { pos: [-0.3, 1.8, 4.5], target: [0.2, 1.0, 0.0], push: 0.05, noPush: true },
        // shot 4 (mulai f2359, penutup adegan): wide dari sisi kanan —
        // busur penuh + sawah + pematang.
        { pos: [5.0, 2.5, 6.0], target: [-1.3, 3.0, -12], push: 0.05, noPush: true },
      ],
    },
    {
      id: 9, name: "dari pesawat terlihat melingkar utuh seperti cincin", light: "cerah",
      chars: [],
      prop: "none", propState: "tampil",
      // SUDUT PESAWAT: cincin pelangi UTUH (lingkaran penuh tujuh warna)
      // melayang di atas awan — tanpa karakter (pengambilan udara).
      // r1: cincin terlalu besar, bagian bawah tertutup bukit, puncak
      // terpotong -> cincin dikecilkan + dinaikkan (pusat y 4,5) dan
      // kamera membidik pusat cincin; awan rendah di bawah cincin.
      cam: { pos: [0, 4.0, 8.0], target: [-1.3, 4.0, -12], push: 0.05, noPush: true },
      multi: true, // 138f -> 2 shot (potong f2495, ~2,3 dtk)
      shots: [
        { pos: [0, 4.0, 8.0], target: [-1.3, 4.0, -12], push: 0.05, noPush: true },
        // shot 2 (mulai f2495, "utuh seperti cincin" 83.41-84.84 dtk, kata
        // kunci SEPERTI CINCIN 84.12-87.12): lebih dekat ke cincin —
        // ketujuh warna cincin terbaca berurutan.
        { pos: [0, 3.5, 4.0], target: [-1.3, 4.0, -12], push: 0.05, noPush: true },
      ],
    },
    {
      id: 10, name: "SPEKTAKULER: pelangi penuh melengkung di atas sawah Laras", light: "senja",
      chars: [
        // Laras digeser mundur + kiri supaya kepala naik jelas di atas
        // pita kata kunci (puncak SEPERTI CINCIN f2569, shot 1);
        // Joyo digeser kiri supaya topi tidak terpotong di tepi kanan.
        { key: "laras", x: -1.3, z: -1.3, ry: -0.3, expr: "shock", action: "leanIn", scale: 0.75 },
        { key: "joyo", x: 1.6, z: -0.9, ry: 0.4, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      // shot 0 + shot 1 menunduk ke sawah (target y rendah) supaya kepala
      // karakter naik di atas pita kata kunci — pelajaran Dec04/Dec05.
      // r1: kata kunci SEPERTI CINCIN menutupi wajah Laras + Joyo keluar
      // frame (f2580) -> shot 1 diganti low-angle menengadah ke pelangi
      // (kepala di bawah pita kata kunci, Joyo masuk frame).
      // r2: Joyo MASIH terpotong di tepi kanan (f2580/f2620) -> kamera
      // ditarik mundur (z 10,5) + digeser kanan (x 0,4, target x -0,9)
      // supaya kedua karakter masuk frame utuh.
      cam: { pos: [0.4, 1.8, 10.5], target: [-0.9, 4.5, -14], push: 0.05, noPush: true },
      multi: true, // 354f -> 5 shot (potong tiap ~71f / 2,4 dtk)
      shots: [
        { pos: [0.4, 1.8, 10.5], target: [-0.9, 4.5, -14], push: 0.05, noPush: true },
        // shot 2 (mulai f2635, "Itu cahaya matahari yang dipecah jutaan
        // tetes air menjadi warna" 87.89-92.2 dtk): kamera TURUN +
        // MENDEKAT, sudut datar ke pelangi — tujuh warna terbaca BESAR.
        // r2: Laras terpotong di sudut kiri bawah (f2700 — itu ekor shot
        // 2, bukan shot 3) -> target dinaikkan (y 7,0) supaya kedua
        // karakter keluar frame; shot ini close-up pelangi murni.
        { pos: [0.3, 2.2, 3.5], target: [-1.3, 7.0, -14], push: 0.05, noPush: true },
        // shot 3 (mulai f2706, "Dan sore ini, pelangi itu melengkung penuh
        // di atas sawah Laras" 92.71-96.8 dtk): medium-wide dari
        // kiri-depan — sawah berkilau + pelangi + karakter.
        // r1: Laras terpotong di sudut kiri bawah (f2700) -> kamera
        // ditarik mundur + target digeser ke Laras.
        { pos: [-2.5, 2.4, 4.5], target: [-0.8, 1.0, -2.0], push: 0.05, noPush: true },
        // shot 4 (mulai f2777, penutup adegan): close-up sawah basah
        // berkilau — kilau + butiran air memenuhi frame.
        // r1: kilau nyaris tak terlihat + Laras terpotong kiri (f2800) ->
        // jadi close-up sawah murni tanpa karakter (kilau menghadap
        // kamera, lihat butini.ts).
        // r2: Joyo MASIH mengintip di tepi kanan (f2800) -> target
        // digeser ke Laras (x -1,0): Laras masuk frame penuh, Joyo keluar.
        { pos: [0, 1.2, 3.5], target: [-1.0, 0.15, -2.5], push: 0.05, noPush: true },
        // shot 5 (mulai f2848, penutup adegan): wide JAUH dua karakter +
        // pelangi penuh di atas sawah — ujung-ujung busur menyentuh
        // tanah terlihat utuh (r1: ujung selalu terpotong di shot wide).
        { pos: [-1.3, 4.5, 26.0], target: [-1.3, 3.5, -14], push: 0.05, noPush: true },
      ],
    },
    {
      id: 11, name: "pertanyaan komentar: warna apa yang paling jelas di pelangi?", light: "hangat",
      chars: [
        { key: "laras", x: 0.2, z: 0.6, ry: 0, expr: "smile", action: "wave", scale: 0.75 },
        // r1: Joyo terpotong di tepi kanan shot 2 + 3 (f3026, f3119) ->
        // digeser kiri (x 2,0 -> 1,4)
        { key: "joyo", x: 1.4, z: -0.8, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // r1: shot 1 pelangi tidak terlihat (kamera menunduk ke sawah,
      // f2950) -> kamera dinaikkan membidik pelangi; shot 2 kata kunci
      // PALING JELAS? menutupi wajah Laras (f3026) -> kamera menunduk
      // (target y 0,0) supaya wajah naik di atas pita kata kunci.
      cam: { pos: [0.6, 2.6, 6.5], target: [0.8, 1.5, -4.0], push: 0.05, noPush: true },
      multi: true, // 202f -> 3 shot (potong tiap ~67f / 2,2 dtk)
      shots: [
        { pos: [0.6, 2.6, 6.5], target: [0.8, 1.5, -4.0], push: 0.05, noPush: true },
        // shot 2 (mulai f2985, "apa yang paling jelas di pelangi yang
        // pernah kamu lihat?" 98.75-101.46 dtk, kata kunci PALING JELAS?
        // 99.38-102.38): medium Laras — wajah di atas pita kata kunci.
        { pos: [-0.3, 2.2, 5.5], target: [0.4, 0.0, 0.5], push: 0.05, noPush: true },
        // shot 3 (mulai f3052, penutup): wide Laras + Joyo + pelangi.
        // r1: Joyo terpotong kanan (f3119) -> ditarik mundur ke z 8,5.
        { pos: [0, 2.5, 8.5], target: [0, 1.0, -1.0], push: 0.05, noPush: true },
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
