// Dec10_1900 — "Kenapa Lebah Selalu Pulang ke Sarang yang Sama, Padahal
// Bunga di Kebun Berpindah Setiap Musim? #viral"
// Slot 19:00 Rabu 10 Desember 2026, channel @qennanmusic.
// FINAL — TOTAL 2730 frame = 91.0 dtk (VO Bodi asli 87.70 dtk, span kata 0.00-87.70 dtk).
// VO di repo hanya placeholder bisu public/vo-dec10-1900.mp3; VO asli
// di-mux belakangan.
// Gaya hibrida 2 Des: karakter flat RianChar (kepala bulat besar, badan
// kecil, mata titik, outline hitam tebal, warna flat, mulut tertutup tanpa
// lip-sync); lingkungan lebih realistis bertekstur + depth fg/mg/bg
// (panduan RibutApaSih); kamera live-action multi-shot (SEMUA shot
// non-risky, potong tiap ~2-4 dtk, hard cut) + push-in pelan di SETIAP
// shot (driveCam default); caption dua lapis (narasi bawah di kotak hitam
// semi-transparan, maks 28 karakter; kata kunci kinetik BESAR 3,0 dtk).
// Karakter: PAK JONO (pemilik kebun, kemeja cokelat, caping, stout) +
// PENELITI (peneliti lebah, kemeja khaki, topi rimba, kamera + alat
// pelacak) + ANAK 1 & 2 (anak desa, skala 0,7).
// Dunia: kebun bunga desa bertekstur (pohon jambu besar + sarang lebah
// gantung posisi TETAP (-2,5, 1,9, -2,9), pohon mangga, bedeng bunga
// warna-warni, rumah kayu, pagar bambu, jalan tanah), RUMPUT HELAI
// (bilah individu, bukan kerucut). Kawanan lebah terbang (48 lebah,
// orbit deterministik) + TARIAN lebah = spiral cahaya emas berputar
// di udara (hanya sore, adegan 8).
// Cahaya: pagi hangat (S1-3) -> siang terik (S4-6) -> sore keemasan
// (S7-9, SPEKTAKULER: tarian + kawanan pulang serentak melintasi langit
// senja) -> malam biru + bulan (S10-11).
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (cek:
// scripts/audit-dec10-1900.ts). TIDAK ADA over-shoulder shot.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 2730;
export const DEC10_1900_FRAMES = TOTAL;

// start_frame tiap adegan dari vo_words_10des_1900.json (FINAL):
// adegan 1: 0, 2: 172, 3: 398, 4: 576,
// 5: 792, 6: 993, 7: 1369, 8: 1548,
// 9: 1768, 10: 2062, 11: 2348.
export const SCENE_STARTS = [0, 172, 398, 576, 792, 993, 1369, 1548, 1768, 2062, 2348];
export const SCENE_FRAMES = [159, 206, 154, 193, 181, 341, 163, 209, 267, 265, 382];

export type PropKind = "none" | "kamera";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // jono | peneliti | anak1 | anak2
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | celup | petik
  scale?: number; // anak kecil -> 0,7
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
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // shots[0] harus sama dengan cam; multi: pakai SEMUA shot non-risky berurutan
  multi?: boolean; // live-action: pakai SEMUA shot non-risky, potong tiap ~2-4 dtk
};

// Sarang lebah TETAP di (-2,5, 1,9, -2,9) di dahan pohon jambu (-2,5, -3,5).
// Bedeng bunga: (-4,5, 1,2), (3,8, 1,0), (-0,5, -1,2), (1,5, -4,6).
// Rumah kayu di (-9, -6). Jalan tanah di z ~4,2. Pagar bambu di z 7,6.
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Lebah Selalu Pulang ke Sarang yang Sama, Padahal Bunga di Kebun Berpindah Setiap Musim? #viral",
  voFile: "vo-dec10-1900.mp3",
  scenes: [
    {
      id: 1, name: "hook: pagi di kebun mangga; sarang lebah sepuluh tahun di pohon jambu", light: "pagi",
      chars: [
        { key: "jono", x: 0.5, z: 0.5, ry: 0, expr: "calm", action: "point" },
        { key: "anak1", x: -3.5, z: 1.2, ry: 0, expr: "calm", action: "idle", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.5, 2.6, 9.5], target: [-1.2, 1.8, -2.5], push: 0.05 },
      multi: true, // 212f -> 3 shot (potong tiap ~71f / 2,4 dtk)
      shots: [
        // shot 1: WIDE kebun pagi — pohon jambu + sarang di dahan,
        // Pak Jono menunjuk ke atas ("Di kebun mangga Pak Jono, ada
        // sarang lebah yang sudah berdiri sepuluh tahun di atas pohon
        // jambu" 0,0-7,1 dtk).
        { pos: [0.5, 2.6, 9.5], target: [-1.2, 1.8, -2.5], push: 0.05 },
        // shot 2 (mulai f71): CLOSE-UP sarang lebah gantung di dahan
        // jambu — kotak kayu madu bertingkat + lebah keluar-masuk.
        { pos: [-0.6, 2.8, 0.6], target: [-2.5, 2.3, -2.9], push: 0.05 },
        // shot 3 (mulai f141): MEDIUM Pak Jono menatap sarang — kamera
        // dari depan-kanan, Jono di tengah frame, jambu + sarang di
        // latar kiri (kamera kiri lama menaruh Jono di luar tepi kanan
        // frame — still f176).
        { pos: [2.2, 1.6, 3.2], target: [0.5, 1.1, 0.5], push: 0.05 },
      ],
    },
    {
      id: 2, name: "pagi: ribuan lebah terbang ke segala arah, selalu pulang", light: "pagi",
      chars: [
        { key: "jono", x: 0.5, z: 0.5, ry: 0, expr: "calm", action: "point" },
        { key: "anak1", x: -3.5, z: 1.2, ry: 0, expr: "smile", action: "wave", scale: 0.7 },
        { key: "anak2", x: 3.0, z: 1.0, ry: 0, expr: "calm", action: "idle", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.6, 10.0], target: [-0.8, 1.6, -2.0], push: 0.05 },
      multi: true, // 236f -> 3 shot (potong tiap ~79f / 2,6 dtk)
      shots: [
        // shot 1: WIDE kawanan lebah beterbangan di atas kebun pagi —
        // kamera ditarik ke z 10 supaya Jono tidak terpotong di tepi
        // kanan frame (still f251: Jono setengah keluar frame).
        { pos: [0, 2.6, 10.0], target: [-0.8, 1.6, -2.0], push: 0.05 },
        // shot 2 (mulai f241, kata kunci TANPA PERNAH TERSESAT
        // jendela 3,0 dtk dari kata "tanpa" f340): MEDIUM lebah pulang
        // ke sarang — target y dinaikkan supaya kepala Jono duduk di
        // bawah pita kata kunci.
        { pos: [-0.8, 2.2, 2.0], target: [-2.5, 2.2, -3.0], push: 0.05 },
        // shot 3 (mulai f310): WIDE anak-anak menunjuk lebah pulang.
        // r4: kata kunci f340–f430 jatuh di shot ini (bukan shot 2
        // seperti draf) dan menutupi wajah Jono (still f340, crop
        // membuktikan mata+mulut tertutup huruf) — target y dinaikkan
        // 1,2 → 2,2 supaya kepala Jono turun di bawah pita kata kunci.
        { pos: [2.0, 1.8, 6.0], target: [0, 2.2, 0.5], push: 0.05 },
      ],
    },
    {
      id: 3, name: "pagi: bunga berpindah tiap musim, pohon berganti warna", light: "pagi",
      chars: [
        { key: "jono", x: 0.5, z: 0.5, ry: 0, expr: "calm", action: "idle" },
        { key: "anak2", x: 3.0, z: 1.0, ry: 0, expr: "calm", action: "leanIn", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [1.5, 1.4, 4.5], target: [-1.5, 0.6, 0.0], push: 0.05 },
      multi: true, // 175f -> 2 shot (potong tiap ~88f / 2,9 dtk)
      shots: [
        // shot 1: MEDIUM bedeng bunga warna-warni — bunga merah,
        // kuning, putih, oranye ("Padahal bunga-bunga di kebun itu
        // berpindah setiap musim" 14,9-17,8 dtk).
        { pos: [1.5, 1.4, 4.5], target: [-1.5, 0.6, 0.0], push: 0.05 },
        // shot 2 (mulai f536): WIDE pohon mangga + jambu berganti warna
        // — kamera ditarik ke z 9,5 + target geser kanan supaya anak2
        // tidak terpotong di tepi kanan (still f579: anak2 setengah
        // keluar frame).
        { pos: [1.5, 2.6, 9.5], target: [2.0, 2.0, -3.5], push: 0.05 },
      ],
    },
    {
      id: 4, name: "siang: Pak Jono memindahkan sarang lima meter", light: "siang",
      chars: [
        { key: "jono", x: -1.2, z: -1.2, ry: 0, expr: "worried", action: "leanIn" },
        { key: "anak1", x: -3.5, z: 1.2, ry: 0, expr: "worried", action: "idle", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.8, 2.0, 3.5], target: [-2.0, 1.8, -2.5], push: 0.05 },
      multi: true, // 249f -> 3 shot (potong tiap ~83f / 2,8 dtk)
      shots: [
        // shot 1: MEDIUM Pak Jono di bawah jambu, menatap sarang yang
        // dipindah ("Pak Jono pernah memindahkan sarang itu sejauh
        // lima meter" 20,8-24,4 dtk).
        { pos: [0.8, 2.0, 3.5], target: [-2.0, 1.8, -2.5], push: 0.05 },
        // shot 2 (mulai f706): CLOSE-UP sarang di tempat baru — lebah
        // berputar kebingungan di sekitarnya.
        { pos: [-0.6, 2.8, 0.6], target: [-2.5, 2.3, -2.9], push: 0.05 },
        // shot 3 (mulai f789): WIDE lebah kembali ke tempat sarang lama
        // ("dan keesokan paginya lebah-lebah itu kembali ke tempat
        // sarang yang lama" 25,4-29,1 dtk).
        { pos: [0, 2.6, 9.0], target: [-1.5, 1.6, -2.5], push: 0.05 },
      ],
    },
    {
      id: 5, name: "siang: angin kencang menggoyang pohon jambu", light: "siang",
      chars: [
        { key: "jono", x: 0.5, z: 0.5, ry: 0, expr: "worried", action: "point" },
        { key: "anak2", x: 3.0, z: 1.0, ry: 0, expr: "worried", action: "idle", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.6, 10.0], target: [-1.2, 2.0, -2.5], push: 0.05 },
      multi: true, // 211f -> 3 shot (potong tiap ~70f / 2,3 dtk)
      shots: [
        // shot 1: WIDE jambu bergoyang kena angin kencang ("Bahkan
        // saat angin kencang menggoyang pohon jambu" 29,1-32,4 dtk) —
        // kamera ditarik ke z 10 supaya Jono tidak terpotong di tepi
        // kanan (still f907: Jono setengah keluar frame).
        { pos: [0, 2.6, 10.0], target: [-1.2, 2.0, -2.5], push: 0.05 },
        // shot 2 (mulai f942): MEDIUM sarang bergoyang di dahan, lebah
        // tetap berpegangan.
        { pos: [-0.4, 2.6, 1.2], target: [-2.5, 2.3, -2.9], push: 0.05 },
        // shot 3 (mulai f1012): MEDIUM Jono + anak menatap cemas —
        // tidak satu lebah pun salah sarang ("tidak satu pun lebah
        // yang salah masuk ke sarang tetangga" 33,3-36,1 dtk).
        { pos: [2.0, 1.7, 3.5], target: [0.8, 1.1, 0.7], push: 0.05 },
      ],
    },
    {
      id: 6, name: "siang: warga percaya peta gaib; anak memanjat jambu, lebah berputar tiga kali", light: "siang",
      chars: [
        { key: "jono", x: 0.5, z: 0.5, ry: 0, expr: "calm", action: "armsCrossed" },
        { key: "anak1", x: -3.5, z: 1.2, ry: 0, expr: "smile", action: "point", scale: 0.7 },
        { key: "anak2", x: 3.0, z: 1.0, ry: 0, expr: "smile", action: "wave", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.4, 8.5], target: [0, 1.2, 0.0], push: 0.05 },
      multi: true, // 374f -> 5 shot (potong tiap ~75f / 2,5 dtk)
      shots: [
        // shot 1: WIDE warga berkumpul di kebun siang ("Warga mulai
        // percaya lebah-lebah itu punya peta gaib" 36,1-39,2 dtk).
        { pos: [0, 2.4, 8.5], target: [0, 1.2, 0.0], push: 0.05 },
        // shot 2 (mulai f1158): MEDIUM Jono + anak-anak berbisik.
        { pos: [1.8, 1.7, 3.5], target: [0.3, 1.1, 0.6], push: 0.05 },
        // shot 3 (mulai f1233): MEDIUM anak di bawah jambu menunjuk ke
        // atas ("Anak-anak yang memanjat pohon jambu pun bersumpah"
        // 41,5-44,4 dtk) — kamera dari kiri, anak1 di tengah frame,
        // jambu di latar kanan (kamera lama menaruh anak1 di luar
        // tepi kiri — still f1270).
        { pos: [-4.5, 1.6, 3.5], target: [-3.0, 1.0, 0.5], push: 0.05 },
        // shot 4 (mulai f1308): CLOSE-UP lebah berputar tiga kali di
        // udara sebelum pulang — TANPA wajah di frame.
        { pos: [-1.2, 2.6, 0.2], target: [-2.5, 2.4, -2.2], push: 0.05 },
        // shot 5 (mulai f1383): WIDE penutup babak siang — kebun +
        // jambu + sarang.
        { pos: [0.5, 2.8, 10.0], target: [-1.0, 1.8, -2.5], push: 0.05 },
      ],
    },
    {
      id: 7, name: "sore: peneliti lebah datang membawa kamera dan alat pelacak", light: "sore",
      chars: [
        { key: "peneliti", x: 1.8, z: -0.6, ry: 0, expr: "calm", action: "point" },
        { key: "jono", x: 0.5, z: 0.5, ry: 0, expr: "smile", action: "wave" },
        { key: "anak1", x: -3.5, z: 1.2, ry: 0, expr: "smile", action: "idle", scale: 0.7 },
      ],
      prop: "kamera", propState: "tampil",
      cam: { pos: [2.6, 2.2, 6.5], target: [0.8, 1.2, -0.2], push: 0.05 },
      multi: true, // 199f -> 3 shot (potong tiap ~66f / 2,2 dtk)
      shots: [
        // shot 1: MEDIUM peneliti datang dari jalan desa, kamera di
        // tripod ("Sampai suatu pagi, seorang peneliti lebah datang
        // ke kebun itu membawa kamera dan alat pelacak kecil"
        // 48,6-55,2 dtk) — kamera ditarik ke z 6,5 supaya Jono DAN
        // peneliti utuh (still r1 f1490: Jono setengah; r2 f1490:
        // peneliti setengah — kartu karakter lebar 1,3 m).
        { pos: [2.6, 2.2, 6.5], target: [0.8, 1.2, -0.2], push: 0.05 },
        // shot 2 (mulai f1451): CLOSE-UP kamera di tripod + alat
        // pelacak kecil di tangan peneliti — tripod di samping kanan
        // peneliti (2,7, 0,1), bukan di depannya (still f1490: tripod
        // menutupi badan peneliti). r4: peneliti setengah keluar tepi
        // kiri (still f1491) — kamera ditarik ke z 3,2 + target geser
        // kiri (2,7 → 2,2) supaya peneliti utuh di frame.
        { pos: [3.4, 1.6, 3.2], target: [2.2, 1.0, 0.0], push: 0.05 },
        // shot 3 (mulai f1589): TWO-SHOT peneliti + Jono menyambut.
        { pos: [0.2, 1.8, 4.5], target: [1.1, 1.2, 0.0], push: 0.05 },
      ],
    },
    {
      id: 8, name: "SORE SPEKTAKULER: lebah menari di dalam sarang — tarian memberi arah & jarak bunga", light: "sore",
      chars: [
        { key: "peneliti", x: 1.8, z: -0.6, ry: 0, expr: "shock", action: "point" },
        { key: "jono", x: 0.5, z: 0.5, ry: 0, expr: "shock", action: "leanIn" },
      ],
      prop: "kamera", propState: "tampil",
      cam: { pos: [0, 2.4, 6.5], target: [-2.5, 2.2, -2.2], push: 0.05 },
      multi: true, // 224f -> 3 shot (potong tiap ~75f / 2,5 dtk)
      shots: [
        // shot 1: WIDE sore keemasan — spiral cahaya emas berputar di
        // depan sarang ("Ia menemukan bahwa lebah menari di dalam
        // sarang" 55,2-58,5 dtk).
        { pos: [0, 2.4, 6.5], target: [-2.5, 2.2, -2.2], push: 0.05 },
        // shot 2 (mulai f1731, kata kunci TARIAN jendela 3,0 dtk dari
        // kata "menari"): CLOSE-UP spiral emas berputar — TANPA wajah
        // di frame (puncak aman).
        { pos: [-1.0, 2.4, 1.4], target: [-2.5, 2.2, -1.6], push: 0.05 },
        // shot 3 (mulai f1806): MEDIUM peneliti + Jono takjub menatap
        // tarian ("dan tarian itu memberi tahu teman-temannya arah
        // dan jarak bunga" 59,3-62,7 dtk) — kamera ditarik ke z 6
        // supaya kedua wajah utuh (still f1842: Jono + peneliti
        // sama-sama setengah terpotong di kedua tepi).
        { pos: [1.2, 2.0, 6.0], target: [1.1, 1.2, 0.0], push: 0.05 },
      ],
    },
    {
      id: 9, name: "sore: membaca posisi matahari seperti kompas; bukan peta gaib", light: "sore",
      chars: [
        { key: "peneliti", x: 1.8, z: -0.6, ry: 0, expr: "calm", action: "point" },
        { key: "jono", x: 0.5, z: 0.5, ry: 0, expr: "smile", action: "nod" },
        { key: "anak2", x: 3.0, z: 1.0, ry: 0, expr: "calm", action: "idle", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [-2.5, 3.1, 5.0], target: [7, 1.6, -12], push: 0.05 },
      multi: true, // 249f -> 3 shot (potong tiap ~83f / 2,8 dtk)
      shots: [
        // shot 1: WIDE langit senja — matahari keemasan rendah di barat
        // ("Mereka juga membaca posisi matahari seperti kompas"
        // 62,7-66,0 dtk) — kamera diarahkan ke matahari (10, 3,2, -14)
        // supaya cakram matahari masuk frame (still f1921: langit
        // kosong, matahari di luar frame); kamera dinaikkan supaya
        // kepala Jono tidak terpotong tepi bawah (still r2 f1921).
        // r4: Jono MASIH terpotong tepi bawah (still f1808/f1812) DAN
        // matahari tidak terlihat — cakram (10, 3,2, -14) tertutup
        // tajuk pohon dari sudut ini (crop langit f1812 membuktikan
        // langit kosong). Kamera digeser kiri x −1,0 → −2,5 (paralaks:
        // matahari lepas dari tajuk) + dinaikkan y 2,6 → 3,1 (kepala
        // Jono naik ke dalam frame).
        // r5: perbaikan pertama SALAH ARAH — menaikkan kamera sambil
        // target tetap justru mendorong Jono makin ke bawah (still
        // f1812: tinggal ujung topi di tepi bawah) dan matahari tetap
        // tertutup bukit (cakram di y~52% masih di balik garis bukit).
        // Perbaikan kedua: target y 3,4 → 1,6 — kamera menunduk,
        // Jono+peneliti naik ke dalam frame, cakram matahari naik ke
        // y~38% di atas garis bukit dan di atas pita kata kunci.
        { pos: [-2.5, 3.1, 5.0], target: [7, 1.6, -12], push: 0.05 },
        // shot 2 (mulai f1963, kata kunci POSISI MATAHARI jendela 3,0
        // dtk dari kata "matahari"): CLOSE-UP matahari senja + lebah
        // beterbangan — TANPA wajah di frame (puncak aman). Kamera
        // lama menaruh peneliti di tengah frame sehingga pita kata
        // kunci menutupi wajahnya (still f2004); kamera digeser ke
        // kiri supaya matahari tidak tertutup tajuk mangga (still r2
        // f2004: matahari hilang di balik tajuk).
        { pos: [-2.0, 2.0, 4.0], target: [7, 3.0, -12], push: 0.05 },
        // shot 3 (mulai f2046): WIDE kawanan lebah pulang serentak
        // melintasi langit senja ("Bukan peta gaib, melainkan tarian
        // dan cahaya matahari" 67,6-71,0 dtk).
        { pos: [0, 2.6, 9.5], target: [-1.0, 2.0, -3.0], push: 0.05 },
      ],
    },
    {
      id: 10, name: "malam: Pak Jono tidak lagi memindahkan sarang; kebun tetap berbunga", light: "malam",
      chars: [
        { key: "jono", x: 0.5, z: 0.5, ry: 0, expr: "smile", action: "idle" },
        { key: "anak1", x: -3.5, z: 1.2, ry: 0, expr: "calm", action: "idle", scale: 0.7 },
        { key: "anak2", x: 3.0, z: 1.0, ry: 0, expr: "calm", action: "idle", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.5, 2.4, 8.5], target: [-1.2, 1.6, -2.5], push: 0.05 },
      multi: true, // 298f -> 4 shot (potong tiap ~75f / 2,5 dtk)
      shots: [
        // shot 1: WIDE malam biru — bulan purnama + lampu jendela rumah
        // hangat ("Sejak hari itu, Pak Jono tidak lagi memindahkan
        // sarang itu" 71,0-75,1 dtk).
        { pos: [0.5, 2.4, 8.5], target: [-1.2, 1.6, -2.5], push: 0.05 },
        // shot 2 (mulai f2204): MEDIUM Jono menyiram bedeng bunga di
        // bawah bulan — kamera ditarik ke z 5,5 supaya Jono utuh
        // (still f2240: Jono setengah terpotong di tepi kanan).
        { pos: [1.5, 1.8, 5.5], target: [0.0, 0.9, 0.3], push: 0.05 },
        // shot 3 (mulai f2279): CLOSE-UP bunga bermekaran di malam hari
        // ("Ia justru menjaga kebunnya tetap berbunga sepanjang tahun"
        // 75,1-78,8 dtk). Kamera dari kiri (kamera kanan lama menabrak
        // torso Jono di garis pandang, lateral 0,54 m — audit).
        { pos: [-2.6, 1.2, 2.6], target: [-0.5, 0.4, -1.2], push: 0.05 },
        // shot 4 (mulai f2354): MEDIUM Jono di bawah jambu, menatap
        // sarang — kamera dari depan-kanan, Jono di tengah (kamera
        // lama menaruh Jono + anak1 di luar kedua tepi — still f2390:
        // tidak ada karakter di frame).
        { pos: [1.8, 1.8, 4.5], target: [0.5, 1.1, 0.5], push: 0.05 },
      ],
    },
    {
      id: 11, name: "penutup malam: cara pulang lebah lebih hebat + pertanyaan komentar", light: "malam",
      chars: [
        { key: "jono", x: 0.5, z: 0.5, ry: 0, expr: "smile", action: "wave" },
        { key: "anak1", x: -3.5, z: 1.2, ry: 0, expr: "smile", action: "wave", scale: 0.7 },
        { key: "anak2", x: 3.0, z: 1.0, ry: 0, expr: "smile", action: "wave", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.5, 2.4, 8.5], target: [0, 1.4, 0.0], push: 0.05 },
      multi: true, // 441f -> 5 shot (potong tiap ~88f / 2,9 dtk)
      shots: [
        // shot 1: WIDE malam — Jono + anak-anak melambai di kebun
        // ("Karena kadang, makhluk sekecil lebah pun punya cara pulang
        // yang lebih hebat dari kita" 80,9-86,7 dtk).
        { pos: [0.5, 2.4, 8.5], target: [0, 1.4, 0.0], push: 0.05 },
        // shot 2 (mulai f2515, kata kunci CARA PULANG jendela 3,0 dtk
        // dari kata "cara"): CLOSE-UP sarang di bawah bulan — TANPA
        // wajah di frame (puncak aman).
        { pos: [-0.6, 2.8, 0.6], target: [-2.5, 2.3, -2.9], push: 0.05 },
        // shot 3 (mulai f2603): MEDIUM Jono tersenyum ke kamera.
        { pos: [1.4, 1.6, 3.0], target: [0.5, 1.2, 0.5], push: 0.05 },
        // shot 4 (mulai f2691): MEDIUM anak1 melambai ("Hewan apa
        // di kampungmu yang punya kebiasaan paling aneh?" 86,7-90,5 dtk)
        // — kamera ke anak1 (kedua anak 6,5 m berjauhan, tidak muat
        // satu frame medium; kamera lama malah menaruh Jono di tengah
        // — still f2736).
        { pos: [-2.0, 1.4, 3.8], target: [-3.5, 0.8, 1.2], push: 0.05 },
        // shot 5 (mulai f2779): WIDE penutup — kebun malam, bulan,
        // sarang, lebah pulang ("Ceritakan di kolom komentar" 90,5-92,1
        // dtk + ekor).
        { pos: [0.5, 2.8, 10.5], target: [-1.0, 1.6, -2.5], push: 0.05 },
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
