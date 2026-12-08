// Dec06_1230 — "Kenapa Guntur Selalu Datang Belakangan, Padahal Kilatnya Sudah Lewat? #viral"
// Slot Minggu 6 Desember 2026, 12:30 WIB, channel @qennanmusic (KV ID 59).
// FINAL — TOTAL 100 dtk = 3000 frame, 1080x1920, 30 fps.
// VO Bodi asli: vo_1230.wav 97,54 dtk, span kata 0,00-97,28 dtk,
// ekor senyap 2,72 dtk. SCENE_STARTS + captions + beats dari word
// timings ASLI (vo_words_6des_1230_corrected.json, 215 kata).
// VO di repo hanya placeholder bisu public/vo-dec06-1230.mp3; VO asli
// di-mux belakangan.
// Gaya hibrida 2 Des: karakter flat RianShort (kepala bulat besar, badan
// kecil, mata titik, outline hitam tebal, warna flat, mulut tertutup tanpa
// lip-sync); lingkungan lebih realistis bertekstur + depth fg/mg/bg
// (panduan RibutApaSih); kamera live-action multi-shot (SEMUA shot
// non-risky, potong tiap ~2-4 dtk, hard cut); caption dua lapis (narasi
// bawah di kotak hitam semi-transparan, maks 28 karakter; kata kunci
// kinetik BESAR 3,0 dtk).
// Karakter: ARKA (anak 11 thn, kaos biru, celana pendek, skala 0,8) +
// PAK HENDRA (ayah 42 thn, kemeja lengan panjang digulung, celana panjang).
// Dunia: beranda rumah desa saat hujan deras siang hari — lantai kayu +
// tiang + atap beranda, dinding + JENDELA KACA (bergetar saat guntur),
// papan nama "RUMAH ARKA", halaman basah + genangan, langit mendung
// kelabu + awan gelap, KILAT (garis petir zigzag + kilatan putih),
// hujan garis jatuh, diagram cahaya-vs-suara (adegan 6), papan hitung
// detik-bagi-tiga (adegan 7-8), pohon pisang + kelapa, pagar bambu.
// Cahaya: siang mendung kelabu redup di semua adegan; kilatan putih
// terang sesaat saat kilat (f168-186 adegan 1, f2430-2458 + kedip
// f2472-2486 adegan 10 spektakuler), lalu kembali redup.
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-dec06-1230-heads.mjs). TIDAK ADA over-shoulder shot.
// Momen spektakuler adegan 10: kilat BESAR membelah langit gelap,
// lalu guntur menggelegar + jendela bergetar; Arka menghitung dengan
// jari: tiga detik — petirnya satu kilometer jauhnya.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 3000;
export const DEC06_1230_FRAMES = TOTAL;

// start_frame tiap adegan dari beats_1230.json (FINAL, timings VO asli):
// adegan 1: 0, 2: 268, 3: 602, 4: 713, 5: 908, 6: 1234, 7: 1741,
// 8: 1989, 9: 2128, 10: 2399, 11: 2804.
export const SCENE_STARTS = [0, 268, 602, 713, 908, 1234, 1741, 1989, 2128, 2399, 2804];
export const SCENE_FRAMES = [268, 334, 111, 195, 326, 507, 248, 139, 271, 405, 196];

export type PropKind = "none" | "papan" | "diagram" | "hitung";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "mendung" | "kilat";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // arka | hendra
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | celup | petik
  scale?: number; // Arka anak 11 thn -> 0,8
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

// Arka di kiri beranda (x ~ -1), Pak Hendra di kanan dekat jendela (x ~ +1,8).
// Jendela kaca di dinding rumah (2.2, 1.6, -3.5); papan diagram di (0, 1.4, -2.9).
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Guntur Selalu Datang Belakangan, Padahal Kilatnya Sudah Lewat? #viral",
  voFile: "vo-dec06-1230.mp3",
  scenes: [
    {
      id: 1, name: "hook: hujan deras siang, langit menyala, kilat tanpa suara", light: "mendung",
      chars: [
        { key: "arka", x: -1.2, z: 0.2, ry: -0.3, expr: "worried", action: "point", scale: 0.8 },
        { key: "hendra", x: 1.8, z: -0.6, ry: 0.4, expr: "calm", action: "idle" },
      ],
      prop: "papan", propState: "tampil",
      cam: { pos: [0, 3.2, 13.0], target: [0, 1.2, -3.0], push: 0.05, noPush: true },
      multi: true, // 268f -> 4 shot (potong tiap ~67f / 2,2 dtk)
      shots: [
        { pos: [0, 3.2, 13.0], target: [0, 1.2, -3.0], push: 0.05, noPush: true },
        // shot 2 (mulai f67, "hujan deras mengguyur desa Arka" 2.23-4.43 dtk):
        // medium Arka menunjuk langit, heran.
        { pos: [-0.4, 1.6, 4.0], target: [-1.2, 1.0, 0.2], push: 0.05, noPush: true },
        // shot 3 (mulai f134, "langit tiba-tiba menyala terang. Kilat
        // membelah awan" 5.45-7.06 dtk): langit + KILAT — kilatan f168-186
        // jatuh di shot ini; garis petir utuh di tengah frame.
        // r1: kamera lama [0,2.5,6] target y 5,0 — kepala Hendra
        // terpotong di tepi kanan + atap memenuhi bawah frame ->
        // kamera dinaikkan + target y 7,0 (menengadah curam, atap
        // keluar frame, Hendra keluar frame).
        { pos: [-0.5, 3.2, 6.0], target: [0.3, 7.0, -12.0], push: 0.05, noPush: true },
        // shot 4 (mulai f201, "tapi tidak ada suara apa-apa" 7.11-8.38 dtk,
        // kata kunci TANPA SUARA 7.52-10.52, puncak f250): two-shot,
        // target y rendah supaya kepala naik di atas pita kata kunci.
        // r1: kamera lama [0.5,2.2,6.0] — Arka terpotong di tepi kiri,
        // Hendra terpotong di tepi kanan -> kamera ditarik mundur ke z 8,5.
        { pos: [0.3, 2.4, 8.5], target: [0.3, 0.4, -0.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 2, name: "guntur datang belakangan, jendela bergetar; Arka kira petir lambat", light: "mendung",
      chars: [
        { key: "arka", x: -1.0, z: 0.3, ry: -0.2, expr: "suspicious", action: "leanIn", scale: 0.8 },
        { key: "hendra", x: 1.8, z: -0.6, ry: 0.4, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // r1: shot 1 lama (wide two-shot) — kata kunci TANPA SUARA
      // menutupi wajah Hendra di f300. Shot 1 baru = HALAMAN HUJAN
      // (tanpa wajah sama sekali, puncak keyword f300 aman); shot 2
      // Arka dibuat menunduk curam (target y 0,2) supaya kepala naik
      // di atas pita JENDELA BERGETAR (f383-402).
      // r3: kamera lama [0,1.2,6] target [0,-0.2,4.5] TERLALU curam —
      // frame jadi bidang tanah gelap + genangan abstrak, hujan tak
      // terbaca -> shot SAMPING halaman: dari kiri memandang menyilang
      // ke kanan, genangan + rumput + hujan + pohon kelapa di frame,
      // beranda + kedua tokoh keluar frame.
      cam: { pos: [-4.5, 1.8, 5.0], target: [2.0, 0.2, 4.0], push: 0.05, noPush: true },
      multi: true, // 334f -> 5 shot (potong tiap ~67f / 2,2 dtk)
      shots: [
        // shot 1: halaman basah + genangan + hujan deras — narasi
        // "Baru beberapa detik kemudian, guntur menggelegar keras".
        { pos: [-4.5, 1.8, 5.0], target: [2.0, 0.2, 4.0], push: 0.05, noPush: true },
        // shot 2 (mulai f335, "Baru beberapa detik kemudian" 10.79-11.92 dtk):
        // medium Arka mendengarkan, curiga — target y 0,2 (menunduk).
        { pos: [-0.2, 2.0, 3.6], target: [-1.0, 0.2, 0.3], push: 0.05, noPush: true },
        // shot 3 (mulai f402, "guntur menggelegar keras sampai jendela
        // bergetar" 11.97-13.46 dtk, kata kunci JENDELA BERGETAR
        // 12.78-15.78, puncak f410): CLOSE-UP jendela — kaca bergetar
        // di kusennya (f330-470), tanpa wajah di frame. Kamera DI
        // BERANDA, 2,3 m di depan jendela (pos lama [2.2,1.8,0.5]
        // DITOLAK planShots: kepala Hendra 1,22 m dari lensa dan
        // terlihat — shot berisiko); dari sini Hendra + Arka ada di
        // BELAKANG kamera, jadi tidak bisa menghalangi.
        { pos: [2.2, 1.6, -1.2], target: [2.2, 1.6, -3.5], push: 0.05, noPush: true },
        // shot 4 (mulai f469, "Arka mengira petirnya berjalan lambat"
        // 14.11-16.64 dtk): medium Hendra menunjuk, tenang.
        { pos: [1.0, 1.7, 2.8], target: [1.8, 1.1, -0.6], push: 0.05, noPush: true },
        // shot 5 (mulai f536, "seperti orang yang kelelahan mengejar
        // kilatnya sendiri" 16.69-19.42 dtk): wide two-shot penutup.
        { pos: [0, 2.4, 7.0], target: [0.3, 0.9, -0.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 3, name: "Pak Hendra tersenyum; coba hitung baik-baik", light: "mendung",
      chars: [
        { key: "arka", x: -0.8, z: 0.4, ry: -0.2, expr: "calm", action: "leanIn", scale: 0.8 },
        { key: "hendra", x: 1.8, z: -0.6, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // 111f < 120f -> single shot (planShots multi): medium Hendra
      // tersenyum menunjuk, Arka mendengarkan di kiri.
      // r1: kamera lama [-0.6,1.9,5.5] — Arka terpotong di tepi kiri ->
      // kamera ditarik mundur ke z 7,0.
      cam: { pos: [-0.6, 2.0, 7.0], target: [0.5, 1.0, -0.2], push: 0.05, noPush: true },
      multi: true,
      shots: [
        { pos: [-0.6, 2.0, 7.0], target: [0.5, 1.0, -0.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 4, name: "Pertama: kilat dan guntur lahir bersamaan", light: "mendung",
      chars: [
        { key: "arka", x: -1.0, z: 0.3, ry: -0.2, expr: "smile", action: "point", scale: 0.8 },
        { key: "hendra", x: 1.8, z: -0.6, ry: 0.4, expr: "smile", action: "nod" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.2, 7.0], target: [0.3, 1.0, -0.2], push: 0.05, noPush: true },
      multi: true, // 195f -> 3 shot (potong tiap ~65f / 2,2 dtk)
      shots: [
        { pos: [0, 2.2, 7.0], target: [0.3, 1.0, -0.2], push: 0.05, noPush: true },
        // shot 2 (mulai f778, "lahir di saat yang sama" 26.13-28.72 dtk):
        // langit mendung + awan gelap — satu sambaran, satu langit.
        // r1: kamera lama [0,3.5,8] target y 3,0 — atap merah memenuhi
        // tengah frame + kepala Hendra terpotong di tepi kanan ->
        // kamera dinaikkan ke y 4,5 + target y 6,5 (menengadah curam).
        { pos: [0, 4.5, 7.0], target: [0, 6.5, -12.0], push: 0.05, noPush: true },
        // shot 3 (mulai f843, "dari satu sambaran petir yang sama"
        // 28.77-29.92 dtk): two-shot dari kiri-depan, sudut baru.
        { pos: [-2.5, 1.9, 5.0], target: [0.4, 1.0, -0.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 5, name: "Kedua + Ketiga: kilat duluan; makin jauh makin lama", light: "mendung",
      chars: [
        { key: "arka", x: -1.0, z: 0.3, ry: -0.2, expr: "suspicious", action: "point", scale: 0.8 },
        { key: "hendra", x: 1.8, z: -0.6, ry: 0.4, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.8, 11.0], target: [0, 1.2, -3.0], push: 0.05, noPush: true },
      multi: true, // 326f -> 5 shot (potong tiap ~65f / 2,2 dtk)
      shots: [
        { pos: [0, 2.8, 11.0], target: [0, 1.2, -3.0], push: 0.05, noPush: true },
        // shot 2 (mulai f973, "Kedua kilat selalu sampai duluan" 30.21-33.54 dtk):
        // medium Hendra menunjuk langit.
        { pos: [1.2, 1.8, 3.0], target: [1.8, 1.2, -0.6], push: 0.05, noPush: true },
        // shot 3 (mulai f1038, "karena cahaya bergerak jauh lebih cepat"
        // 33.59-34.84 dtk, kata kunci LEBIH CEPAT 34.62-37.62, puncak
        // f1070): langit jauh — awan gelap di kejauhan, tanpa wajah.
        // r1: kamera lama [0,2.2,6] target y 4,5 — atap + dinding
        // memenuhi frame, kepala Arka mengintip di tepi bawah ->
        // kamera dinaikkan ke y 4,5 + target y 6,5 (menengadah curam).
        { pos: [0, 4.5, 7.0], target: [-2.0, 6.5, -12.0], push: 0.05, noPush: true },
        // shot 4 (mulai f1104, "Ketiga semakin jauh petirnya, semakin lama
        // guntur itu datang" 36.23-40.56 dtk): medium Arka menunjuk jauh.
        // r1: jendela LEBIH CEPAT masih berjalan s/d f1129 — kamera lama
        // (target y 1,0) akan menutupi wajah Arka -> target y 0,2.
        { pos: [-0.3, 2.0, 3.8], target: [-1.0, 0.2, 0.3], push: 0.05, noPush: true },
        // shot 5 (mulai f1169): wide two-shot penutup adegan.
        { pos: [0, 2.4, 7.5], target: [0.3, 0.9, -0.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 6, name: "TWIST: cahaya 300.000 km/detik vs suara 340 m/detik", light: "mendung",
      chars: [
        { key: "arka", x: -1.2, z: 0.3, ry: -0.2, expr: "shock", action: "leanIn", scale: 0.8 },
        { key: "hendra", x: 1.6, z: -0.6, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "diagram", propState: "tampil",
      cam: { pos: [0, 2.6, 9.0], target: [0, 1.3, -2.9], push: 0.05, noPush: true },
      multi: true, // 507f -> 6 shot (potong tiap ~84f / 2,8 dtk)
      shots: [
        // shot 1: papan diagram UTUH di shot lebar (noPush supaya tepi
        // papan tidak terpotong di akhir shot).
        { pos: [0, 2.6, 9.0], target: [0, 1.3, -2.9], push: 0.05, noPush: true },
        // shot 2 (mulai f1318, "hampir tiga ratus ribu kilometer setiap
        // detik" 43.07-46.18 dtk, kata kunci 300.000 KM 44.49-47.49,
        // puncak f1370): LANGIT — cahaya melesat, tanpa wajah/papan.
        // r1: shot 2 lama (close-up diagram) — kata kunci menutupi
        // "SUARA / 340 METER/DETIK" + wajah Arka di shot 3 (f1420) ->
        // shot 2 dan shot 6 DITUKAR: diagram close-up pindah ke shot 6.
        { pos: [0, 4.5, 7.0], target: [0.5, 6.5, -12.0], push: 0.05, noPush: true },
        // shot 3 (mulai f1403, "sedangkan suara hanya merambat sekitar
        // tiga ratus empat puluh meter" 46.37-49.72 dtk): medium Arka —
        // jendela keyword masih berjalan s/d f1425 -> target y 0,2
        // supaya kepala naik di atas pita kata kunci (r1: f1420 wajah
        // Arka tertutup "300.000 KM").
        { pos: [-0.4, 2.0, 3.6], target: [-1.2, 0.2, 0.3], push: 0.05, noPush: true },
        // shot 4 (mulai f1487, "setiap detik. Karena itulah kilat sampai
        // ke mata hampir seketika" 49.77-54.26 dtk): medium Hendra.
        { pos: [1.0, 1.7, 3.0], target: [1.6, 1.1, -0.6], push: 0.05, noPush: true },
        // shot 5 (mulai f1572, "sementara guntur harus berjalan
        // pelan-pelan lewat udara" 54.31-57.54 dtk): wide two-shot +
        // diagram di latar.
        { pos: [0, 2.4, 7.0], target: [0.2, 1.0, -1.5], push: 0.05, noPush: true },
        // shot 6 (mulai f1656): close-up diagram — papan terbaca BESAR
        // (tukaran dengan shot 2 lama; tanpa kata kunci di shot ini).
        { pos: [0, 1.8, 4.5], target: [0, 1.4, -2.9], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "ukur jarak sendiri: hitung detik, bagi tiga", light: "mendung",
      chars: [
        { key: "arka", x: -0.6, z: 0.3, ry: -0.2, expr: "smile", action: "point", scale: 0.8 },
        { key: "hendra", x: 1.8, z: -0.6, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "hitung", propState: "tampil",
      cam: { pos: [0, 2.6, 9.0], target: [0, 1.3, -2.9], push: 0.05, noPush: true },
      multi: true, // 248f -> 4 shot (potong tiap ~62f / 2,1 dtk)
      shots: [
        // shot 1: papan hitung UTUH di shot lebar (noPush).
        { pos: [0, 2.6, 9.0], target: [0, 1.3, -2.9], push: 0.05, noPush: true },
        // shot 2 (mulai f1803, "Hitung detik dari kilat sampai guntur
        // terdengar" 61.99-64.98 dtk): CLOSE-UP Arka menghitung dengan jari.
        { pos: [-0.2, 1.5, 3.2], target: [-0.6, 1.0, 0.3], push: 0.05, noPush: true },
        // shot 3 (mulai f1865, "lalu bagi tiga" 65.03-65.78 dtk):
        // medium Hendra menunjuk papan.
        { pos: [1.0, 1.7, 3.0], target: [1.8, 1.1, -0.6], push: 0.05, noPush: true },
        // shot 4 (mulai f1927): two-shot penutup adegan — jendela BAGI
        // TIGA mulai f1960 -> target y 0,0 supaya kepala naik di atas
        // pita kata kunci (r1: kamera lama target y 0,9 akan menutupi
        // wajah Arka).
        { pos: [0, 2.6, 6.5], target: [0.5, 0.0, -0.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 8, name: "sembilan detik = tiga kilometer", light: "mendung",
      chars: [
        // r1: Arka lama x -0,6 — kata kunci BAGI TIGA menutupi kepalanya
        // di f2005 -> Arka digeser kiri ke x -1,6 (kepala keluar dari
        // lebar pita kata kunci); Hendra tetap di kanan.
        { key: "arka", x: -1.6, z: 0.3, ry: -0.2, expr: "smile", action: "point", scale: 0.8 },
        { key: "hendra", x: 1.8, z: -0.6, ry: 0.4, expr: "smile", action: "nod" },
      ],
      prop: "hitung", propState: "tampil",
      cam: { pos: [0, 2.8, 9.0], target: [0, 0.6, -2.9], push: 0.05, noPush: true },
      multi: true, // 139f -> 2 shot (potong tiap ~70f / 2,3 dtk)
      shots: [
        // shot 1: papan hitung + kedua karakter; kata kunci BAGI TIGA
        // 65.32-68.32, puncak f2005, jatuh di shot ini — target y 0,6
        // supaya kepala naik di atas pita kata kunci.
        { pos: [0, 2.8, 9.0], target: [0, 0.6, -2.9], push: 0.05, noPush: true },
        // shot 2 (mulai f2058, "petir itu sekitar tiga kilometer darimu"
        // 67.81-70.28 dtk): close-up Arka tersenyum (target ikut ke -1,6).
        { pos: [-1.2, 1.6, 3.4], target: [-1.6, 1.0, 0.3], push: 0.05, noPush: true },
      ],
    },
    {
      id: 9, name: "guntur lahir dari udara 30.000 derajat", light: "mendung",
      chars: [
        { key: "arka", x: -1.0, z: 0.3, ry: -0.2, expr: "shock", action: "leanIn", scale: 0.8 },
        { key: "hendra", x: 1.8, z: -0.6, ry: 0.4, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.8, 11.0], target: [0, 1.2, -3.0], push: 0.05, noPush: true },
      multi: true, // 271f -> 4 shot (potong tiap ~68f / 2,3 dtk)
      shots: [
        { pos: [0, 2.8, 11.0], target: [0, 1.2, -3.0], push: 0.05, noPush: true },
        // shot 2 (mulai f2196, "Guntur sendiri lahir karena udara di jalur
        // petir mendadak panas" 70.87-75.26 dtk): langit + awan gelap.
        // r1: kamera lama [0,2.5,6] target y 4,5 — atap + dinding
        // memenuhi frame, kepala Arka mengintip di tepi bawah ->
        // kamera dinaikkan ke y 4,5 + target y 6,5 (menengadah curam).
        { pos: [0, 4.5, 7.0], target: [0.5, 6.5, -12.0], push: 0.05, noPush: true },
        // shot 3 (mulai f2264, "sampai tiga puluh ribu derajat" 75.31-76.82 dtk,
        // kata kunci 30.000 DERAJAT 75.92-78.92, puncak f2320): medium
        // Arka — target y 0,2 supaya kepala naik di atas pita kata kunci.
        { pos: [-0.3, 2.0, 3.8], target: [-1.0, 0.2, 0.3], push: 0.05, noPush: true },
        // shot 4 (mulai f2331, "lalu mengembang dan meledak menjadi
        // gelombang suara" 76.87-79.44 dtk): medium Hendra — jendela
        // 30.000 DERAJAT masih berjalan s/d f2368 -> target y 0,6
        // supaya kepala naik di atas pita kata kunci (r1: f2360 kata
        // kunci menutupi mulut/dagu Hendra).
        { pos: [1.0, 2.0, 3.0], target: [1.8, 0.6, -0.6], push: 0.05, noPush: true },
      ],
    },
    {
      id: 10, name: "SPEKTAKULER: kilat besar + guntur; Arka menghitung tiga detik, satu kilometer", light: "mendung",
      chars: [
        { key: "arka", x: -0.8, z: 0.2, ry: -0.2, expr: "shock", action: "point", scale: 0.8 },
        { key: "hendra", x: 1.6, z: -0.6, ry: 0.4, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 3.0, 11.0], target: [0.5, 3.5, -10.0], push: 0.05, noPush: true },
      multi: true, // 405f -> 6 shot (potong tiap ~67f / 2,2 dtk)
      shots: [
        // shot 1: wide langit gelap — KILAT BESAR f2430-2458 jatuh di
        // shot ini; garis petir utuh di tengah frame.
        { pos: [0, 3.0, 11.0], target: [0.5, 3.5, -10.0], push: 0.05, noPush: true },
        // shot 2 (mulai f2466, kedip kilat kedua f2472-2486): close-up
        // garis petir di langit.
        // r1: kamera lama [0.5,2.8,6] target y 5,5 — kepala Hendra
        // terpotong di sudut kanan bawah + petir putih tak terbaca ->
        // kamera dinaikkan + target y 7,0 (Hendra keluar frame).
        { pos: [0.0, 3.2, 6.0], target: [0.3, 7.0, -12.0], push: 0.05, noPush: true },
        // shot 3 (mulai f2534, "Itu suara yang berjalan kaki, sementara
        // cahaya naik pesawat" 82.81-86.74 dtk): CLOSE-UP jendela —
        // guntur menggelegar, kaca bergetar di kusennya (f2460-2620).
        // Kamera DI BERANDA, 2,3 m di depan jendela (sama seperti S2:
        // karakter ada di belakang kamera, tidak menghalangi).
        { pos: [2.2, 1.6, -1.2], target: [2.2, 1.6, -3.5], push: 0.05, noPush: true },
        // shot 4 (mulai f2601, "Dan siang ini Arka menghitung sendiri"
        // 87.21-89.58 dtk): medium Arka menghitung dengan jari.
        { pos: [-0.2, 1.6, 3.4], target: [-0.8, 1.0, 0.2], push: 0.05, noPush: true },
        // shot 5 (mulai f2669, "tiga detik petirnya satu kilometer
        // jauhnya" 90.07-93.02 dtk): two-shot.
        { pos: [0, 2.4, 7.0], target: [0.3, 0.9, -0.2], push: 0.05, noPush: true },
        // shot 6 (mulai f2736, kata kunci SATU KILOMETER 91.76-94.76,
        // puncak f2790): CLOSE-UP Arka — target y 0,0 supaya kepala
        // naik di atas pita kata kunci (r1: target y 0,4 — kata kunci
        // mepet dagu Arka).
        { pos: [-0.3, 2.0, 3.2], target: [-0.8, 0.0, 0.2], push: 0.05, noPush: true },
      ],
    },
    {
      id: 11, name: "pertanyaan komentar: berapa detik jeda kilat dan guntur?", light: "mendung",
      chars: [
        { key: "arka", x: 0.2, z: 0.6, ry: 0, expr: "smile", action: "wave", scale: 0.8 },
        { key: "hendra", x: 2.0, z: -0.8, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.6, 3.0, 6.5], target: [1.0, 0.0, 0.0], push: 0.05, noPush: true },
      multi: true, // 196f -> 3 shot (potong tiap ~65f / 2,2 dtk)
      shots: [
        // shot 1: two-shot — jendela kata kunci SATU KILOMETER masih
        // berjalan sampai f2843, target y 0,0 supaya kepala naik di atas
        // pita kata kunci (r1: target y 0,6 — kata kunci mepet dagu Arka).
        { pos: [0.6, 3.0, 6.5], target: [1.0, 0.0, 0.0], push: 0.05, noPush: true },
        // shot 2 (mulai f2869, "detik jeda kilat dan guntur yang pernah
        // kamu hitung?" 94.81-97.48 dtk): medium Arka melambai.
        { pos: [-0.2, 1.8, 3.6], target: [0.2, 0.9, 0.6], push: 0.05, noPush: true },
        // shot 3 (mulai f2935): wide penutup — beranda + halaman basah.
        { pos: [0, 3.0, 10.0], target: [0.5, 1.0, -2.0], push: 0.05, noPush: true },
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
