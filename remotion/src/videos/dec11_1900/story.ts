// Dec11_1900 — "Kenapa Buah Jambu di Pohon Ini Selalu Jatuh ke Satu
// Sisi, Padahal Angin Bertiup dari Segala Arah? #viral"
// Slot 19:00 Kamis 11 Desember 2026, channel @qennanmusic.
// FINAL — TOTAL 2880 frame = 96,0 dtk (VO Bodi asli 92,65 dtk, span kata 0,00-92,52 dtk).
// VO di repo hanya placeholder bisu public/vo-dec11-1900.mp3; VO asli
// di-mux belakangan.
// Gaya hibrida 2 Des: karakter flat RianChar (kepala bulat besar, badan
// kecil, mata titik, outline hitam tebal, warna flat, mulut tertutup tanpa
// lip-sync); lingkungan lebih realistis bertekstur + depth fg/mg/bg
// (panduan RibutApaSih); kamera live-action multi-shot (SEMUA shot
// non-risky, potong tiap ~2-4 dtk, hard cut) + push-in pelan di SETIAP
// shot (driveCam default); caption dua lapis (narasi bawah di kotak hitam
// semi-transparan, maks 28 karakter; kata kunci kinetik BESAR 3,0 dtk).
// Karakter: MBAH WARSI (pemilik halaman, kebaya batik + bonnet, stout) +
// PAK BUDI (petani, kemeja cokelat, caping, stout) + BU LASTRI (daster
// batik + bonnet) + GURU BIOLOGI (kemeja khaki, topi rimba, meteran +
// benang) + ANAK (anak desa, skala 0,7).
// Dunia: halaman Mbah Warsi bertekstur (pohon jambu besar + CABANG TIMUR
// memanjang & condong ke bawah mengejar matahari pagi, buah jambu merah
// muda menumpuk di sisi timur, tikar kosong di sisi barat, pohon mangga,
// bedeng bunga, rumah kayu, pagar bambu, jalan tanah), RUMPUT HELAI
// (bilah individu, bukan kerucut). Hujan buah jambu jatuh serentak ke
// sisi timur (S2, S5, S9 — SPEKTAKULER S9) + kilau cahaya pagi emas di
// dahan timur (S8-S9).
// Cahaya: pagi hangat (S1-3) -> siang terik (S4-6) -> sore keemasan
// (S7-9, SPEKTAKULER: hujan buah + kilau pagi) -> malam biru + bulan (S10-11).
// TIMUR = +x (kanan layar pada wide standar). Matahari pagi di timur
// (+x), sore di barat (-x).
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (cek:
// scripts/audit-dec11-1900.ts). TIDAK ADA over-shoulder shot.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 2880;
export const DEC11_1900_FRAMES = TOTAL;

// start_frame tiap adegan dari vo_words_11des_1900.json (FINAL):
// adegan 1: 0, 2: 171, 3: 433, 4: 661,
// 5: 785, 6: 1030, 7: 1197, 8: 1401,
// 9: 1625, 10: 1827, 11: 2017.
export const SCENE_STARTS = [0, 171, 433, 661, 785, 1030, 1197, 1401, 1625, 1827, 2017];
export const SCENE_FRAMES = [148, 242, 228, 124, 241, 150, 186, 224, 190, 165, 863];

export type PropKind = "none" | "meteran";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // warsi | budi | lastri | guru | anak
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

// Pohon jambu TETAP di (-2,5, -3,5), cabang timur (+x) memanjang &
// condong ke bawah. Tikar kosong di sisi barat (-4,6, -1,0). Buah jatuh
// menumpuk di sisi timur (x -1,8..0,8, z -4,6..-2,2).
// Bedeng bunga: (-4,5, 1,2), (3,8, 1,0), (-0,5, -1,2), (1,5, -4,6).
// Rumah kayu di (-9, -6). Jalan tanah di z ~4,2. Pagar bambu di z 7,6.
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Buah Jambu di Pohon Ini Selalu Jatuh ke Satu Sisi, Padahal Angin Bertiup dari Segala Arah? #viral",
  voFile: "vo-dec11-1900.mp3",
  scenes: [
    {
      id: 1, name: "hook: pagi di halaman Mbah Warsi; pohon jambu yang buahnya tak pernah jatuh sembarangan", light: "pagi",
      chars: [
        { key: "warsi", x: -0.5, z: 1.5, ry: 0, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.5, 2.6, 9.5], target: [-1.2, 1.8, -2.5], push: 0.05 },
      multi: true, // 148f -> 2 shot (potong tiap ~74f / 2,5 dtk)
      shots: [
        // shot 1: WIDE halaman pagi — pohon jambu + rumah + Mbah Warsi
        // ("Di halaman Mbah Warsi, ada pohon jambu yang buahnya tak
        // pernah jatuh sembarangan" 0,0-5,0 dtk).
        { pos: [0.5, 2.6, 9.5], target: [-1.2, 1.8, -2.5], push: 0.05 },
        // shot 2 (mulai f74, kata kunci JATUH KE SISI TIMUR jendela
        // 3,0 dtk dari kata "jatuh" f118): CLOSE-UP dahan timur +
        // gugusan buah jambu merah muda — TANPA wajah di frame
        // (puncak aman). Kamera dari timur-depan supaya buah di luar
        // siluet tajuk terbaca (kamera lama menatap batang — kanopi
        // menutupi semua buah).
        { pos: [1.2, 2.4, 1.5], target: [-0.6, 2.6, -3.3], push: 0.05 },
      ],
    },
    {
      id: 2, name: "pagi: setiap pagi buah matang jatuh ke satu sisi, sisi timur", light: "pagi",
      chars: [
        { key: "warsi", x: -0.5, z: 1.5, ry: 0, expr: "calm", action: "point" },
        { key: "budi", x: 0.8, z: 0.8, ry: 0, expr: "calm", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.6, 11.5], target: [-0.8, 2.0, -2.5], push: 0.05 },
      multi: true, // 242f -> 3 shot (potong tiap ~81f / 2,7 dtk)
      shots: [
        // shot 1: WIDE buah jatuh ke timur — kamera ditarik ke z 11,5
        // + Budi digeser ke (0,8, 0,8) supaya Warsi+Budi utuh di frame
        // (kamera lama: Budi setengah terpotong di tepi kanan);
        // kepala di bawah pita kata kunci JATUH KE SISI TIMUR
        // (jendela f118-208, ekor f171-208 di shot ini).
        { pos: [0, 2.6, 11.5], target: [-0.8, 2.0, -2.5], push: 0.05 },
        // shot 2 (mulai f251): MEDIUM buah jatuh serentak ke sisi
        // timur — close-up tanah timur + buah berjatuhan — TANPA wajah.
        // Kamera ditarik supaya tumpukan buah tidak memenuhi frame
        // seperti telur raksasa (kamera lama terlalu dekat).
        { pos: [-3.0, 2.2, 1.5], target: [-0.8, 0.5, -3.2], push: 0.05 },
        // shot 3 (mulai f332): MEDIUM Warsi + Budi menunjuk ke timur.
        { pos: [0.15, 2.0, 9.0], target: [0.15, 1.3, 1.15], push: 0.05 },
      ],
    },
    {
      id: 3, name: "pagi: Pak Budi memungut dua puluh buah di sisi timur, barat kosong", light: "pagi",
      chars: [
        { key: "budi", x: 1.5, z: 0.5, ry: 0, expr: "calm", action: "petik" },
        { key: "anak", x: 2.6, z: 2.0, ry: 0, expr: "smile", action: "point", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.6, 10.5], target: [0.0, 2.0, -2.0], push: 0.05 },
      multi: true, // 228f -> 3 shot (potong tiap ~76f / 2,5 dtk)
      shots: [
        // shot 1: WIDE Budi memungut buah di sisi timur — target y 2,0
        // supaya kepala di bawah pita kata kunci DUA PULUH BUAH
        // (jendela f471-561, awal f471-509 di shot ini).
        { pos: [0, 2.6, 10.5], target: [0.0, 2.0, -2.0], push: 0.05 },
        // shot 2 (mulai f509, kata kunci DUA PULUH BUAH f509-561 di
        // shot ini): MEDIUM Budi + keranjang buah — target y 2,2,
        // kepala Budi di bawah pita kata kunci.
        { pos: [2.2, 1.7, 3.5], target: [1.2, 2.2, 0.5], push: 0.05 },
        // shot 3 (mulai f585): MEDIUM anak menunjuk sisi barat yang
        // kosong ("sementara di sisi barat tak ada satu pun").
        { pos: [-2.0, 1.6, 4.5], target: [2.0, 1.2, 1.2], push: 0.05 },
      ],
    },
    {
      id: 4, name: "siang: Bu Lastri menaruh tikar di sisi barat, tetap kosong tiga hari", light: "siang",
      chars: [
        { key: "lastri", x: -3.5, z: 1.2, ry: 0, expr: "worried", action: "leanIn" },
        { key: "warsi", x: -0.5, z: 1.5, ry: 0, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [-1.0, 2.2, 5.5], target: [-4.0, 0.7, -0.2], push: 0.05 },
      multi: true, // 124f -> 2 shot (potong tiap ~62f / 2,1 dtk)
      shots: [
        // shot 1: MEDIUM Bu Lastri di samping tikar kosong sisi barat
        // — kamera ditarik ke z 5,5 supaya kepala Lastri >4 m dari
        // lensa (tidak risky meski di garis pandang ke tikar).
        { pos: [-1.0, 2.2, 5.5], target: [-4.0, 0.7, -0.2], push: 0.05 },
        // shot 2 (mulai f723): WIDE halaman — tikar barat kosong vs
        // buah menumpuk di timur.
        { pos: [0, 2.6, 10.5], target: [-2.6, 1.6, -2.5], push: 0.05 },
      ],
    },
    {
      id: 5, name: "siang: angin kencang dari barat, buah tetap jatuh ke timur", light: "siang",
      chars: [
        { key: "budi", x: 1.5, z: 0.5, ry: 0, expr: "worried", action: "point" },
        { key: "lastri", x: -2.8, z: 1.2, ry: 0, expr: "worried", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.6, 13.0], target: [-1.0, 1.8, -2.0], push: 0.05 },
      multi: true, // 241f -> 3 shot (potong tiap ~80f / 2,7 dtk)
      shots: [
        // shot 1: WIDE jambu bergoyang kena angin kencang ("Bahkan
        // saat angin kencang datang dari barat" 26,2-29,4 dtk).
        { pos: [0, 2.6, 13.0], target: [-1.0, 1.8, -2.0], push: 0.05 },
        // shot 2 (mulai f865): CLOSE-UP dahan timur bergoyang, buah
        // jatuh — TANPA wajah di frame.
        { pos: [-0.4, 2.6, 1.2], target: [-1.6, 2.4, -3.2], push: 0.05 },
        // shot 3 (mulai f946): MEDIUM Budi menatap cemas ke timur
        // ("buah itu tetap jatuh ke timur, seolah pohon sengaja
        // memilih arah") — Budi saja; kamera lama menatap ruang
        // kosong di antara Budi+Lastri (frame tanpa karakter).
        { pos: [2.2, 1.8, 4.5], target: [1.5, 1.2, 0.5], push: 0.05 },
      ],
    },
    {
      id: 6, name: "siang: warga percaya pohon dijaga penunggu", light: "siang",
      chars: [
        { key: "warsi", x: -0.5, z: 1.5, ry: 0, expr: "worried", action: "armsCrossed" },
        { key: "budi", x: 1.5, z: 0.5, ry: 0, expr: "worried", action: "armsCrossed" },
        { key: "lastri", x: -2.8, z: 1.2, ry: 0, expr: "worried", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.4, 13.0], target: [-1.0, 1.2, 0.0], push: 0.05 },
      multi: true, // 150f -> 2 shot (potong tiap ~75f / 2,5 dtk)
      shots: [
        // shot 1: WIDE warga berkumpul di halaman siang ("Warga mulai
        // percaya pohon itu dijaga" 34,3-37,0 dtk).
        { pos: [0, 2.4, 13.0], target: [-1.0, 1.2, 0.0], push: 0.05 },
        // shot 2 (mulai f1105): MEDIUM Warsi + Budi berbisik takut
        // ("dan buah di sisi barat milik penunggu pohon") — kamera
        // ditarik ke z 8 supaya keduanya utuh (kamera lama: frame
        // kosong, keduanya di luar tepi).
        { pos: [0.5, 2.0, 8.0], target: [0.5, 1.2, 1.0], push: 0.05 },
      ],
    },
    {
      id: 7, name: "sore: guru biologi datang mengukur cabang dengan benang dan meteran", light: "sore",
      chars: [
        { key: "guru", x: 1.8, z: -0.6, ry: 0, expr: "calm", action: "point" },
        { key: "budi", x: 0.5, z: 0.5, ry: 0, expr: "smile", action: "wave" },
      ],
      prop: "meteran", propState: "tampil",
      cam: { pos: [2.6, 2.2, 6.5], target: [1.2, 1.2, -0.2], push: 0.05 },
      multi: true, // 186f -> 3 shot (potong tiap ~62f / 2,1 dtk)
      shots: [
        // shot 1: MEDIUM guru datang dari jalan desa, meteran di tangan
        // ("Sampai suatu pagi, seorang guru biologi datang" 39,9-43,0 dtk).
        { pos: [2.6, 2.2, 6.5], target: [1.2, 1.2, -0.2], push: 0.05 },
        // shot 2 (mulai f1259): CLOSE-UP benang + meteran di cabang
        // timur — TANPA wajah di frame.
        { pos: [0.5, 2.4, 1.0], target: [-1.2, 2.4, -3.0], push: 0.05 },
        // shot 3 (mulai f1321): TWO-SHOT guru + Budi menyambut.
        { pos: [0.2, 1.8, 5.5], target: [1.1, 1.0, -0.5], push: 0.05 },
      ],
    },
    {
      id: 8, name: "sore: cabang timur lebih panjang, mengejar cahaya matahari pagi", light: "sore",
      chars: [
        { key: "guru", x: 1.8, z: -0.6, ry: 0, expr: "calm", action: "point" },
        { key: "warsi", x: -0.5, z: 1.5, ry: 0, expr: "smile", action: "nod" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.5, 2.6, 9.0], target: [0.0, 2.0, -1.5], push: 0.05 },
      multi: true, // 224f -> 3 shot (potong tiap ~75f / 2,5 dtk)
      shots: [
        // shot 1: WIDE sore keemasan — jambu + kilau matahari di dahan
        // timur ("Cabang di sisi timur tumbuh lebih panjang dan
        // condong ke bawah" 46,7-50,0 dtk).
        { pos: [0.5, 2.6, 9.0], target: [0.0, 2.0, -1.5], push: 0.05 },
        // shot 2 (mulai f1475): MEDIUM guru menunjuk cabang timur yang
        // condong ("karena selama bertahun-tahun pohon itu mengejar
        // cahaya matahari pagi").
        { pos: [2.6, 1.8, 3.5], target: [1.2, 1.4, -0.5], push: 0.05 },
        // shot 3 (mulai f1550, kata kunci MENGEJAR MATAHARI jendela
        // 3,0 dtk dari kata "mengejar" f1573): CLOSE-UP cabang timur +
        // kilau cahaya pagi — TANPA wajah di frame (puncak aman).
        { pos: [-0.2, 2.6, 0.8], target: [-1.0, 2.6, -3.2], push: 0.05 },
      ],
    },
    {
      id: 9, name: "SORE SPEKTAKULER: buah lebih berat, gravitasi menarik lurus ke bawah", light: "sore",
      chars: [
        { key: "guru", x: 1.8, z: -0.6, ry: 0, expr: "calm", action: "point" },
        { key: "budi", x: 0.5, z: 0.5, ry: 0, expr: "calm", action: "leanIn" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [-0.5, 2.2, 2.5], target: [-0.8, 0.8, -3.0], push: 0.05 },
      multi: true, // 190f -> 3 shot (potong tiap ~63f / 2,1 dtk)
      shots: [
        // shot 1: CLOSE-UP HUJAN BUAH jatuh serentak ke sisi timur +
        // kilau cahaya pagi — TANPA wajah (kata kunci MENGEJAR
        // MATAHARI ekor f1625-1663 di shot ini; "Buah di cabang itu
        // lebih berat, tangkainya lebih rapuh").
        { pos: [-0.5, 2.2, 2.5], target: [-0.8, 0.8, -3.0], push: 0.05 },
        // shot 2 (mulai f1688): MEDIUM guru + Budi menatap buah jatuh
        // ("dan gravitasi menariknya lurus ke bawah").
        { pos: [1.2, 2.0, 5.0], target: [1.1, 1.0, 0.0], push: 0.05 },
        // shot 3 (mulai f1751): WIDE sore — jambu + buah berserakan
        // di sisi timur.
        { pos: [0.5, 2.8, 12.0], target: [0.0, 1.6, -1.5], push: 0.05 },
      ],
    },
    {
      id: 10, name: "malam: bukan penunggu, melainkan cahaya matahari sepuluh tahun", light: "malam",
      chars: [
        { key: "guru", x: 1.8, z: -0.6, ry: 0, expr: "calm", action: "point" },
        { key: "warsi", x: -0.5, z: 1.5, ry: 0, expr: "smile", action: "nod" },
        { key: "anak", x: 2.6, z: 2.0, ry: 0, expr: "calm", action: "idle", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [1.05, 2.0, 12.0], target: [1.05, 1.2, 0.75], push: 0.05 },
      multi: true, // 165f -> 2 shot (potong tiap ~82f / 2,7 dtk)
      shots: [
        // shot 1: MEDIUM guru menjelaskan ke Warsi + anak ("Bukan
        // penunggu, melainkan cahaya matahari" 60,9-63,5 dtk).
        { pos: [1.05, 2.0, 12.0], target: [1.05, 1.2, 0.75], push: 0.05 },
        // shot 2 (mulai f1909, kata kunci SEPULUH TAHUN jendela 3,0
        // dtk dari kata "sepuluh" f1936): WIDE tajuk jambu malam +
        // dahan timur berbuah — TANPA wajah di frame (puncak aman).
        // Bulan sengaja TIDAK di shot ini (bulan + tajuk 17 derajat
        // terpisah — tidak muat satu frame; bulan tampil di S11
        // shot 6, langitnya sudah dipindah ke barat yang bersih).
        { pos: [2.0, 2.6, 5.0], target: [-2.5, 4.0, -3.5], push: 0.05 },
      ],
    },
    {
      id: 11, name: "penutup malam: warga tak lagi takut + tanaman mengejar cahaya + pertanyaan komentar", light: "malam",
      chars: [
        { key: "warsi", x: -0.5, z: 1.5, ry: 0, expr: "smile", action: "wave" },
        { key: "budi", x: 1.5, z: 0.5, ry: 0, expr: "smile", action: "wave" },
        { key: "anak", x: 2.6, z: 2.0, ry: 0, expr: "smile", action: "wave", scale: 0.7 },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.5, 2.6, 11.0], target: [1.0, 1.8, 0.0], push: 0.05 },
      multi: true, // 863f -> 10 shot (potong tiap ~86f / 2,9 dtk)
      shots: [
        // shot 1: WIDE malam — Warsi + Budi + anak melambai di halaman
        // ("Sejak hari itu, warga tidak lagi takut memungut buah dari
        // sisi barat" 67,2-71,2 dtk; ekor kata kunci SEPULUH TAHUN
        // f2017-2026 — target y 2,0 supaya kepala di bawah pita).
        { pos: [0.5, 2.6, 11.0], target: [1.0, 1.8, 0.0], push: 0.05 },
        // shot 2 (mulai f2103): MEDIUM Warsi tersenyum ke kamera.
        { pos: [0.8, 1.6, 4.0], target: [-0.5, 1.2, 1.5], push: 0.05 },
        // shot 3 (mulai f2189): MEDIUM Budi memungut jambu ("Mereka
        // justru belajar, bahwa tanaman pun bergerak pelan-pelan
        // mengejar cahaya") — kamera dari barat-daya (anak pindah ke
        // (2,6, 2,0) menabrak kamera lama dari timur).
        { pos: [-0.5, 1.8, 4.5], target: [1.5, 0.9, 0.5], push: 0.05 },
        // shot 4 (mulai f2276): CLOSE-UP buah jambu berserakan di
        // tanah timur — TANPA wajah di frame.
        { pos: [-3.0, 2.2, 1.0], target: [-0.5, 0.3, -3.2], push: 0.05 },
        // shot 5 (mulai f2362): MEDIUM anak menunjuk pohon ("Karena
        // kadang, yang kita kira misteri, hanyalah alam yang bekerja
        // sangat pelan").
        { pos: [1.8, 1.4, 3.8], target: [2.6, 0.9, 2.0], push: 0.05 },
        // shot 6 (mulai f2448): WIDE langit malam + bulan + jambu
        // ("sampai kita lupa memperhatikan") — TANPA wajah di frame.
        { pos: [4.0, 3.0, 2.0], target: [-9, 9.0, -4], push: 0.05 },
        // shot 7 (mulai f2534): MEDIUM Warsi + Budi berbincang.
        { pos: [0.5, 2.0, 8.0], target: [0.5, 1.2, 1.0], push: 0.05 },
        // shot 8 (mulai f2621): MEDIUM anak melambai ("Pernahkah kamu
        // melihat pohon yang buahnya jatuh ke satu arah di
        // kampungmu?").
        { pos: [2.0, 1.5, 4.2], target: [2.6, 0.9, 2.0], push: 0.05 },
        // shot 9 (mulai f2707): MEDIUM Budi melambai — kamera dari
        // barat-daya (alasan sama seperti shot 3).
        { pos: [-0.8, 1.7, 5.0], target: [1.5, 1.2, 0.5], push: 0.05 },
        // shot 10 (mulai f2793): WIDE penutup — halaman malam, bulan,
        // jambu, buah jatuh ("Ceritakan di kolom komentar" + ekor).
        { pos: [0.5, 2.8, 12.0], target: [1.2, 1.6, -1.0], push: 0.05 },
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
