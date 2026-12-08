// Dec05_1900 — "Kenapa Bulan Purnama Terlihat Lebih Besar Saat Terbit, Padahal Ukurannya Sama? #viral".
// Jumat 5 Desember 2026, 19:00 WIB, channel @qennanmusic.
// Gaya 2 Des (panduan-gaya-ributapasih.md): karakter tetap RianShort
// (kepala bulat besar, badan kecil, mata titik, outline hitam tebal,
// warna flat, mulut tertutup tanpa lip-sync); lapangan desa di tepi
// sawah bertekstur (rumput, sawah + air, jalan tanah, rumah genteng,
// pohon kelapa, pagar bambu, papan LAPANGAN DESA) + depth fg/mg/bg;
// kamera ganti tiap adegan; hard cut; pencahayaan senja keemasan (S1-S2)
// lalu malam biru gelap + bulan (S3-S11); caption dua lapis (narasi
// bawah + kata kunci kinetik besar).
// FINAL (1 Des 2026): VO Bodi asli 94,63 dtk, 213/213 kata,
// span 0,00-94,30 dtk, ekor 2,70 dtk. TOTAL 2910 frame = 97 dtk.
// SCENE_STARTS / SCENE_FRAMES dari word timings ASLI
// (vo_words_5des_1900_corrected.json, beats_1900.json FINAL).
// ADEGAN BERVARIASI: batas adegan = start_frame tiap kalimat pertama;
// jeda antar adegan masuk ke adegan BERIKUTNYA.
//   S1  0-232    hook: lapangan desa malam purnama, Nadia heran bulan raksasa (senja)
//   S2  232-407  bulan oranye raksasa menutupi pohon kelapa (senja)
//   S3  407-554  Kakek Jaya tersenyum: coba perhatikan baik-baik
//   S4  554-724  Pertama: bulan raksasa di atas atap rumah dan pohon
//   S5  724-943  Kedua: makin tinggi naik, makin kecil terlihat (bulan naik + mengecil)
//   S6  943-1199 Ketiga: Nadia melihat lewat gulungan kertas teropong
//   S7  1199-1511 Ternyata ukuran tak berubah: setengah derajat, kuku jempol
//   S8  1511-1977 Otak membandingkan dengan pohon dan rumah (ilusi Ponzo)
//   S9  1977-2497 SPEKTAKULER: bulan oranye raksasa terbit lalu mengecil saat naik
//   S10 2497-2677 penutup: bulan tak membesar, otak bermain sulap
//   S11 2677-2910 pertanyaan komentar: coba lihat lewat gulungan kertas
// SATU LOKASI (lapangan desa, x -14..14, z -14..16; kamera selalu dari
// selatan, z>0, menghadap utara -z ke arah horizon + bulan + kelapa).
// BULAN HERO: cakram + kawah + halo, posisi/skala/warna diatur per adegan
// (rendah + oranye raksasa saat terbit -> tinggi + pucat kecil saat naik).
// Karakter: NADIA (11 th, baju pink, skala grup 0,68 — kepala y =
// 1,44 x 0,68 = 0,98) + KAKEK JAYA (70 th, rambut putih, kumis putih,
// batik cokelat, sarung gelap).
// Semua karakter HARUS BERGERAK di tiap adegan (pose-to-pose tegas dan
// cepat, tahan di pose akhir; HINDARI sway/drift sinus lambat — aturan
// pengguna 28 Nov 2026). TIDAK ADA over-shoulder shot (planShots menolak
// shot berisiko). ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40
// (scan: scripts/scan-dec05-1900-heads.mjs — kepala Nadia y=0,98 r=0,19;
// kepala Jaya y=1,44 r=0,26).
// CATATAN planShots: adegan < 240 frame hanya dapat SATU shot (shot-0 +
// push-in); hanya S6 (256f), S7 (312f), S8 (466f), S9 (520f) yang punya
// reframe tengah adegan. Variasi kamera datang dari hard cut antar adegan.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export type PropKind = "moon" | "none";
export type PropState = "tampil" | "sembunyi" | "muncul";
export type LightKind = "senja" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // nadia | jaya
  x: number;
  y?: number;
  z?: number; // default -0.15 (belakang); 2.6-3.0 = depan (dekat kamera)
  ry?: number; // RianChar: diabaikan (billboard faceCamera); dipakai scan saja
  scale?: number; // nadia = 0.68 (anak 11 tahun); kepala y = 1.44 x skala
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | lookClock
};
export type CamDef = { pos: [number, number, number]; target: [number, number, number]; push?: number; noPush?: boolean };
export type SceneDef = {
  id: number;
  name: string;
  light: LightKind;
  chars: CharSpec[];
  prop: PropKind;
  propState: PropState;
  digitalTime?: string | null;
  clockTime?: string | null;
  hand?: "in" | "take" | null;
  handX?: number;
  handShot?: number;
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

// Batas adegan (FINAL, dari beats_1900.json). Adegan terakhir
// sampai frame 2910 (TOTAL).
export const SCENE_STARTS = [0, 232, 407, 554, 724, 943, 1199, 1511, 1977, 2497, 2677];
export const SCENE_FRAMES = [232, 175, 147, 170, 219, 256, 312, 466, 520, 180, 233];

// Layout lapangan (absolut): tanah y=0; horizon z=-13 (pegunungan +
// baris kelapa); sawah di barat (x -12..-4); rumah A (-6,5, -8) +
// rumah B (6,5, -9); kelapa hero (-3,5, -10,5) + (2,5, -11);
// papan LAPANGAN DESA (2,2, -2,5); kamera selalu dari selatan (z>0).
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Bulan Purnama Terlihat Lebih Besar Saat Terbit, Padahal Ukurannya Sama? #viral",
  voFile: "vo-dec05-1900.mp3",
  scenes: [
    {
      id: 1, name: "hook: lapangan desa malam purnama, Nadia heran bulan raksasa", light: "senja",
      chars: [
        { key: "nadia", x: -1.3, z: -1.0, expr: "worried", action: "point" },
        { key: "jaya", x: 0.7, z: -1.2, expr: "smile", action: "nod" },
      ],
      prop: "moon", propState: "tampil", digitalTime: null, clockTime: null,
      // wide lapangan dari selatan: sawah (kiri), jalan tanah (tengah),
      // rumah + kelapa + bulan terbit oranye (utara), papan LAPANGAN DESA
      // (kanan, terbaca utuh). noPush: framing ronde 1 dihitung untuk
      // jarak akhir push-in.
      cam: { pos: [0.2, 1.9, 9.8], target: [0, 1.5, -4], push: 0.05, noPush: true },
    },
    {
      id: 2, name: "bulan oranye raksasa menutupi pohon kelapa", light: "senja",
      chars: [
        { key: "nadia", x: -0.9, z: -0.4, expr: "shock", action: "leanIn" },
      ],
      prop: "moon", propState: "tampil", digitalTime: null, clockTime: null,
      // low-angle ke bulan raksasa di balik kelapa hero: Nadia kecil di
      // kiri bawah menengadah. Kata kunci RAKSASA (f300-390) di tengah —
      // bulan subjeknya, wajah Nadia di kiri bawah (dicek di stills).
      cam: { pos: [-1.2, 1.2, 5.5], target: [-2.8, 2.6, -11], push: 0.05, noPush: true },
    },
    {
      id: 3, name: "Kakek Jaya tersenyum: coba perhatikan baik-baik", light: "malam",
      chars: [
        { key: "nadia", x: -1.0, z: -0.8, expr: "worried", action: "leanIn" },
        { key: "jaya", x: 0.8, z: -1.0, expr: "smile", action: "nod" },
      ],
      prop: "moon", propState: "tampil", digitalTime: null, clockTime: null,
      // two-shot dari selatan: Nadia membungkuk heran, Kakek mengangguk
      // tersenyum; bulan oranye di langit utara di atas mereka.
      // RONDE 1: push-in memotong Nadia di tepi kiri pada akhir adegan
      // (Jaya 1,4 juga menutupi papan) — noPush + tarik mundur + Jaya 1,0.
      cam: { pos: [0.2, 1.7, 8.5], target: [0.2, 1.3, -1.0], push: 0.05, noPush: true },
    },
    {
      id: 4, name: "Pertama: bulan raksasa di atas atap rumah dan pohon", light: "malam",
      chars: [
        { key: "nadia", x: -2.0, z: -1.2, expr: "calm", action: "point" },
        { key: "jaya", x: -0.4, z: -1.4, expr: "calm", action: "leanIn" },
      ],
      prop: "moon", propState: "tampil", digitalTime: null, clockTime: null,
      // wide ke barat-utara: rumah A + bulan raksasa tepat di atas
      // atapnya; Nadia menunjuk ke atap, Kakek membungkuk memperhatikan.
      // RONDE 1: Jaya (0,8) di luar frame kanan — keduanya digeser ke
      // barat + kamera ditarik mundur + noPush.
      cam: { pos: [-0.6, 2.0, 12.0], target: [-2.6, 2.2, -8], push: 0.05, noPush: true },
    },
    {
      id: 5, name: "Kedua: makin tinggi naik, makin kecil terlihat", light: "malam",
      chars: [
        { key: "nadia", x: -0.8, z: -0.6, expr: "suspicious", action: "lookClock" },
        { key: "jaya", x: 0.8, z: -1.0, expr: "calm", action: "point" },
      ],
      prop: "moon", propState: "tampil", digitalTime: null, clockTime: null,
      // medium menengadah: bulan NAIK + MENGECIL sepanjang adegan
      // (u 0 -> 1: y 2,0 -> 5,0, skala 2,6 -> 1,2) — gerak bulan
      // didorong u adegan, bukan shot. Nadia menengadah mengikuti.
      // RONDE 1: Jaya (2,0) di luar frame; kepala Nadia terpotong tepi
      // bawah di akhir (target y 3,2 terlalu tinggi + push-in) —
      // target diturunkan, kamera ditarik mundur, noPush.
      cam: { pos: [0.2, 1.6, 9.5], target: [-0.2, 2.6, -10], push: 0.05, noPush: true },
    },
    {
      id: 6, name: "Ketiga: Nadia melihat lewat gulungan kertas teropong", light: "malam",
      chars: [
        { key: "nadia", x: -0.8, z: -0.8, expr: "suspicious", action: "leanIn" },
        { key: "jaya", x: 0.8, z: -1.2, expr: "smile", action: "nod" },
      ],
      prop: "moon", propState: "tampil", digitalTime: null, clockTime: null,
      // medium: Nadia menggulung kertas jadi teropong (gulungan di tangan
      // mengarah ke bulan); lalu close-up wajah + teropong, bulan kecil
      // pucat di langit. Kata kunci TEROPONG (f1056-1146) di shot-2 —
      // wajah Nadia di kiri, teropong di tengah (dicek di stills).
      cam: { pos: [0.4, 1.6, 7.5], target: [0.4, 1.4, -0.8], push: 0.05 },
      shots: [
        { pos: [0.4, 1.6, 7.5], target: [0.4, 1.4, -0.8], push: 0.05, noPush: true },
        { pos: [-0.8, 1.5, 3.2], target: [-0.8, 1.3, -0.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "Ternyata ukuran tak berubah: setengah derajat, kuku jempol", light: "malam",
      chars: [
        { key: "nadia", x: -1.2, z: -1.0, expr: "calm", action: "point" },
        { key: "jaya", x: 0.8, z: -1.2, expr: "smile", action: "nod" },
      ],
      prop: "moon", propState: "tampil", digitalTime: null, clockTime: null,
      // medium: papan SAMA BESAR (dua lingkaran bulan sama besar) di
      // kiri, Nadia menunjuk ke bulan; lalu close-up Nadia menunjuk,
      // bulan pucat di atas kepalanya. Kata kunci SETENGAH / DERAJAT
      // (f1382-1472) di shot-2 — wajah di bawah tengah (dicek di stills).
      // RONDE 1: papan di (-2,8) terpotong tepi kiri — papan pindah ke
      // (-2,3); target shot-0 digeser ke -0,3 supaya Jaya tidak menempel
      // tepi kanan.
      cam: { pos: [0.3, 1.7, 8.5], target: [-0.3, 1.5, -2.5], push: 0.05 },
      shots: [
        { pos: [0.3, 1.7, 8.5], target: [-0.3, 1.5, -2.5], push: 0.05, noPush: true },
        { pos: [-1.2, 1.5, 3.0], target: [-1.2, 1.4, -1.0], push: 0.05, noPush: true },
      ],
    },
    {
      id: 8, name: "Otak membandingkan dengan pohon dan rumah (ilusi Ponzo)", light: "malam",
      chars: [
        { key: "nadia", x: -1.4, z: -1.0, expr: "calm", action: "point" },
        { key: "jaya", x: 0.6, z: -1.2, expr: "calm", action: "leanIn" },
      ],
      prop: "moon", propState: "tampil", digitalTime: null, clockTime: null,
      // shot-1 wide: bulan RENDAH di horizon di antara kelapa + rumah
      // (ada pembanding -> tampak raksasa); shot-2 menengadah: bulan
      // TINGGI di langit kosong (tanpa pembanding -> tampak kecil).
      // Kata kunci OTAK KITA (f1541-1631) di shot-1.
      // RONDE 1: Jaya (1,6) terpotong tepi kanan di shot-1; di shot-2
      // kedua kepala terpotong tepi bawah — Jaya ke 0,6, shot-2 ditarik
      // mundur + target diturunkan.
      cam: { pos: [0, 1.8, 10.0], target: [-1.5, 2.0, -9], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 10.0], target: [-1.5, 2.0, -9], push: 0.05, noPush: true },
        { pos: [0.5, 2.6, 9.0], target: [0, 4.2, -12], push: 0.05, noPush: true },
      ],
    },
    {
      id: 9, name: "SPEKTAKULER: bulan oranye raksasa terbit lalu mengecil saat naik", light: "malam",
      chars: [],
      prop: "moon", propState: "tampil", digitalTime: null, clockTime: null,
      // TANPA karakter: bulan oranye RAKSASA terbit perlahan di balik
      // siluet pohon kelapa (u 0 -> 0,6: y 1,0 -> 3,2, skala 3,4 -> 2,0),
      // lalu naik + mengecil ke langit berbintang (u 0,6 -> 1: y 3,2 ->
      // 4,8, skala 2,0 -> 1,1, oranye -> pucat). Dua shot: wide low-angle
      // lalu lebih dekat. Kata kunci ILUSI / BULAN (f2013-2103) di
      // shot-1 — subjeknya bulan, bukan wajah.
      cam: { pos: [0, 1.4, 9.0], target: [-2.0, 2.5, -11], push: 0.05 },
      shots: [
        { pos: [0, 1.4, 9.0], target: [-2.0, 2.5, -11], push: 0.05, noPush: true },
        { pos: [-1.0, 1.8, 6.5], target: [-2.5, 3.0, -11], push: 0.05, noPush: true },
      ],
    },
    {
      id: 10, name: "penutup: bulan tak membesar, otak bermain sulap", light: "malam",
      chars: [
        { key: "nadia", x: -1.0, z: -0.8, expr: "smile", action: "idle" },
        { key: "jaya", x: 0.8, z: -1.0, expr: "smile", action: "nod" },
      ],
      prop: "moon", propState: "tampil", digitalTime: null, clockTime: null,
      // medium hangat: lentera menyala di antara mereka, bulan tinggi
      // kecil pucat di langit; Nadia tersenyum memandang langit.
      // Kata kunci BERMAIN / SULAP (f2625-2715) mulai di akhir adegan —
      // wajah di kiri/kanan, bukan tengah (dicek di stills).
      // RONDE 1: push-in memotong kedua karakter di tepi pada akhir
      // adegan + kepala Jaya menutupi papan — noPush + Jaya 1,0.
      cam: { pos: [0.2, 1.7, 8.5], target: [0.2, 1.4, -0.9], push: 0.05, noPush: true },
    },
    {
      id: 11, name: "pertanyaan komentar: coba lihat lewat gulungan kertas", light: "malam",
      chars: [
        { key: "nadia", x: -1.2, z: -0.8, expr: "smile", action: "wave" },
        { key: "jaya", x: 0.8, z: -1.0, expr: "smile", action: "nod" },
      ],
      prop: "moon", propState: "tampil", digitalTime: null, clockTime: null,
      // medium: Nadia melambai ke kamera (keyword MENGECIL / JUGA?
      // f2809-2899 di jendela ini); Kakek mengangguk di kanan; bulan
      // tinggi kecil di langit utara.
      // RONDE 1: push-in memotong Nadia (kiri) + Jaya (kanan) di akhir
      // adegan — noPush + tarik mundur + Jaya 1,2.
      cam: { pos: [0, 1.7, 9.0], target: [0.1, 1.3, -0.9], push: 0.05, noPush: true },
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENE_STARTS[SCENE_STARTS.length - 1] + SCENE_FRAMES[SCENE_FRAMES.length - 1]; // 2910 frame = 97 dtk (FINAL)
export const sceneAt = (f: number): number => {
  let s = 1;
  for (let i = 0; i < SCENE_STARTS.length; i++) if (f >= SCENE_STARTS[i]) s = i + 1;
  return Math.min(SCENES.length, s);
};
export { CAPTIONS, captionAt, KEYWORDS, keywordAt };
