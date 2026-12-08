// Dec02_1600 — "Kenapa Pohon Pisang Menangis Setiap Pagi, Padahal Tidak
// Ada yang Melukainya? #viral" — Rabu 2 Desember 2026, slot 16:00 WIB,
// channel @qennanmusic. VO Bodi (Gemini 3.8) 119,19 dtk
// (vo_2des_1600_bodi.wav) — video 120 dtk = 3600 frame, ekor 0,81 dtk
// disengaja supaya tetap dalam batas Shorts 120 dtk.
// Gaya hibrida 2 Des (panduan-gaya-ributapasih.md): karakter flat RianShort
// (kepala bulat besar, badan kecil, mata titik, outline hitam tebal, mulut
// TERTUTUP tanpa lip-sync); lingkungan lebih realistis bertekstur — kebun
// pisang pagi (daun besar bergradasi + TETESAN AIR di ujung daun, tanah
// lembap + lingkaran basah, kabut pagi tipis, rumah di belakang).
// TWIST: gutasi — malam akar menyerap air, tekanan akar naik, air didorong
// keluar lewat hidatoda di ujung daun; air dari DALAM tanaman, bukan langit.
// Adegan = 10 beat dari beats_1600.json (BATAS ADEGAN = start_frame tiap
// beat; jeda antar beat masuk ke adegan BERIKUTNYA; adegan terakhir sampai
// frame 3600). Panjang adegan BERVARIASI (bukan 300 frame seragam).
//   S1 0-364    kebun pagi, tetesan, tanah basah (MENANGIS)
//   S2 364-641  close-up tetesan daun muda + lingkaran basah (TETESAN)
//   S3 641-851  Sinta mengusap tetesan; besok pagi muncul lagi (MUNCUL LAGI)
//   S4 851-1281 Sinta vs Mbah Kirno: embun di seluruh daun vs tetesan
//               hanya di ujung (BUKAN EMBUN)
//   S5 1281-1997 Sinta periksa rumput (menetes juga), lalu SIANG tetesan
//               hilang — shot 1 pagi, shot 2 siang (HANYA PAGI)
//   S6 1997-2354 MALAM: akar menyerap air, diagram tekanan akar (AKAR)
//   S7 2354-2597 TWIST: makro hidatoda di ujung daun (HIDATODA)
//   S8 2597-2764 air dari dalam tanaman, bukan langit; diagram langit vs
//               akar (DARI DALAM)
//   S9 2764-3428 Sinta tertawa, menyapa pohon; Mbah Kirno tertawa (TEMAN)
//   S10 3428-3600 Sinta menoleh ke kamera, ajakan komentar (KOMENTAR)
// Karakter: MBAH KIRNO (petani pisang tua, caping jerami, sarung) + SINTA
// (gadis muda, cucu, kerudung kuning). SEMUA karakter bergerak pose-to-pose
// CEPAT dan tegas (poseOpts: transisi selesai 30% pertama shot, tahan 70%
// sisanya), TANPA sway/drift sinus lambat. Anti-tembus: jarak kepala 3D
// >= 1,40 (scan: scripts/scan-dec02-1600-heads.mjs).
// Kamera RianShort: planShots hanya memakai 2 shot per adegan (shot[0] +
// satu lanjutan pertama yang tidak risky); shot ke-3 = dead code.
// TIDAK ADA over-shoulder shot (shotRisky menolaknya).
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export type PropKind = "none" | "dewLeaf" | "grass" | "rootBoard" | "macroLeaf" | "skyBoard";
export type PropState = "tampil" | "sembunyi" | "muncul";
export type LightKind = "pagi" | "siang" | "sore" | "malam" | "fajar" | "subuh" | "warm";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // kirno | sinta
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  scale?: number;
  expr?: Expr;
  action?: string;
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
  cam: CamDef;
  shots?: CamDef[];
};

// BATAS ADEGAN = start_frame tiap beat (beats_1600.json). Jeda antar beat
// (akhir beat -> awal beat berikut) adalah jeda narasi dan masuk ke adegan
// BERIKUTNYA — visual berganti saat jeda, sebelum kata berikutnya.
export const SCENE_STARTS = [0, 364, 641, 851, 1281, 1997, 2354, 2597, 2764, 3428];
export const SCENE_FRAMES = [364, 277, 210, 430, 716, 357, 243, 167, 664, 172];
export const TOTAL = 3600;

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Pohon Pisang Menangis Setiap Pagi, Padahal Tidak Ada yang Melukainya? #viral",
  voFile: "vo-dec02-1600.mp3",
  scenes: [
    {
      id: 1, name: "hook: kebun pisang pagi, tetesan di ujung daun, tanah basah", light: "pagi",
      chars: [],
      prop: "none", propState: "tampil", digitalTime: null, clockTime: null,
      // wide kebun: rumpun utama di tengah, tetesan di ujung daun, lingkaran
      // basah di bawah pohon; rumah di belakang kiri, kabut pagi tipis.
      cam: { pos: [0, 2.2, 10.5], target: [0, 1.6, -1.5], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 10.5], target: [0, 1.6, -1.5], push: 0.05 },
        { pos: [3.4, 1.6, 6.2], target: [0.3, 1.3, -1.2], push: 0.05, noPush: true },
        { pos: [-3.4, 1.8, 6.0], target: [-0.5, 1.4, -1.5], push: 0.05 },
      ],
    },
    {
      id: 2, name: "close-up tetesan di daun muda + lingkaran basah", light: "pagi",
      chars: [],
      prop: "none", propState: "tampil", digitalTime: null, clockTime: null,
      // close-up daun muda (rumpun muda x=1.8): tetesan menggantung di ujung
      // daun; shot 2 turun ke lingkaran basah di bawah pohon utama.
      cam: { pos: [2.9, 1.6, 2.4], target: [1.8, 1.5, -0.5], push: 0.05 },
      shots: [
        { pos: [2.9, 1.6, 2.4], target: [1.8, 1.5, -0.5], push: 0.05, noPush: true },
        { pos: [2.2, 1.6, 4.2], target: [-0.2, 0.25, -0.6], push: 0.05, noPush: true },
        { pos: [0.4, 1.8, 2.0], target: [1.8, 1.4, -0.5], push: 0.05 },
      ],
    },
    {
      id: 3, name: "Sinta mengusap tetesan; besok pagi tetesan baru muncul lagi", light: "pagi",
      // Sinta di depan rumpun utama, menjangkau ujung daun (leanIn/petik).
      // Adegan pendek (210 frame) -> planShots hanya 1 shot; shot[0] harus
      // sudah memuat Sinta + daun + tetesan.
      chars: [{ key: "sinta", x: 0.9, z: 0.6, ry: -0.4, expr: "calm", action: "petik" }],
      prop: "none", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [2.6, 1.5, 4.4], target: [0.8, 1.2, 0.0], push: 0.05 },
      shots: [
        { pos: [2.6, 1.5, 4.4], target: [0.8, 1.2, 0.0], push: 0.05, noPush: true },
        { pos: [-1.8, 1.4, 3.8], target: [0.9, 1.1, 0.2], push: 0.05 },
        { pos: [0.9, 1.1, 2.6], target: [0.9, 1.3, -0.6], push: 0.05 },
      ],
    },
    {
      id: 4, name: "Sinta vs Mbah Kirno: embun di seluruh daun vs tetesan di ujung", light: "pagi",
      // Dua karakter berjauhan (jarak kepala 3,10 m): Sinta kiri dekat daun
      // berembun, Kirno kanan menggeleng. Daun berembun (prop dewLeaf)
      // berdiri di kiri, tetesan ujung di rumpun utama.
      chars: [
        { key: "sinta", x: -1.5, z: 0.4, ry: -0.3, expr: "worried", action: "point" },
        { key: "kirno", x: 1.6, z: 0.2, ry: 0.4, expr: "calm", action: "shakeHead" },
      ],
      prop: "dewLeaf", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.0, 9.0], target: [0, 1.2, 0.0], push: 0.05 },
      shots: [
        { pos: [0, 2.0, 9.0], target: [0, 1.2, 0.0], push: 0.05, noPush: true },
        { pos: [3.0, 1.5, 4.8], target: [-1.3, 1.2, 0.2], push: 0.05, noPush: true },
        { pos: [-3.0, 1.5, 4.8], target: [1.4, 1.2, 0.0], push: 0.05 },
      ],
    },
    {
      id: 5, name: "Sinta periksa rumput (menetes juga), lalu siang hari tetesan hilang", light: "pagi",
      // Shot 1 (pagi): Sinta membungkuk memeriksa rumput bertetesan.
      // Shot 2 (SIANG — cahaya diganti di butini.ts saat shotIdx 1):
      // tetesan rumput disembunyikan, langit terang, tetesan hilang.
      // Reframe + ganti cahaya di t lokal 182 (frame 1463, kata "Ia
      // memeriksa siang hari" 48.77 dtk) — BUKAN di 55% (lihat butini.ts).
      chars: [{ key: "sinta", x: 0.6, z: 1.2, ry: -0.3, expr: "calm", action: "leanIn" }],
      prop: "grass", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [2.6, 1.9, 6.0], target: [0.6, 0.6, 1.0], push: 0.05 },
      shots: [
        { pos: [2.6, 1.9, 6.0], target: [0.6, 0.6, 1.0], push: 0.05, noPush: true },
        { pos: [-2.4, 1.7, 5.2], target: [0.6, 1.0, 0.6], push: 0.05, noPush: true },
        { pos: [2.8, 1.0, 3.0], target: [0.6, 0.6, 1.0], push: 0.05 },
      ],
    },
    {
      id: 6, name: "MALAM: akar menyerap air, daun tidak menguap, diagram tekanan akar", light: "malam",
      // Tanpa karakter: papan diagram tekanan akar di depan rumpun utama,
      // bulan di langit. Papan di z -0,8 (DI DEPAN rumpun) — r3: papan di
      // z -2,0 tertutup batang + daun rumpun utama di tengah frame.
      chars: [],
      prop: "rootBoard", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 6.8], target: [0, 1.3, -0.8], push: 0.05 },
      shots: [
        { pos: [0, 1.8, 6.8], target: [0, 1.3, -0.8], push: 0.05, noPush: true },
        { pos: [2.8, 1.2, 3.6], target: [0, 1.0, -0.8], push: 0.05, noPush: true },
        { pos: [-2.8, 1.4, 4.0], target: [0, 1.1, -0.8], push: 0.05 },
      ],
    },
    {
      id: 7, name: "TWIST: makro hidatoda di ujung daun, air didorong keluar", light: "pagi",
      // Makro: daun raksasa (prop macroLeaf) di depan kamera — ujung daun
      // + lubang hidatoda + tetesan besar yang didorong keluar. Kick 7
      // frame di awal beat (kata HIDATODA, 78.48 dtk).
      chars: [],
      prop: "macroLeaf", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [2.3, 1.7, 3.6], target: [1.2, 1.15, 1.0], push: 0.05 },
      shots: [
        { pos: [2.3, 1.7, 3.6], target: [1.2, 1.15, 1.0], push: 0.05, noPush: true },
        { pos: [0.0, 1.4, 2.8], target: [1.2, 1.15, 1.0], push: 0.05, noPush: true },
        { pos: [2.6, 1.9, 2.2], target: [1.2, 1.3, 1.0], push: 0.05 },
      ],
    },
    {
      id: 8, name: "air dari dalam tanaman, bukan dari langit; diagram langit vs akar", light: "pagi",
      // Adegan pendek (167 frame) -> 1 shot: papan diagram langit vs akar
      // harus utuh di frame. Papan di z -0,8 (DI DEPAN rumpun) — sama
      // seperti papan akar beat 6, supaya tidak tertutup batang. Tanpa karakter.
      chars: [],
      prop: "skyBoard", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.0, 8.2], target: [0, 1.3, -0.8], push: 0.05 },
      shots: [
        { pos: [0, 2.0, 8.2], target: [0, 1.3, -0.8], push: 0.05, noPush: true },
        { pos: [2.4, 1.5, 4.6], target: [0, 1.2, -0.8], push: 0.05 },
        { pos: [-2.4, 1.5, 4.6], target: [0, 1.2, -0.8], push: 0.05 },
      ],
    },
    {
      id: 9, name: "payoff: Sinta tertawa menyapa pohon, Mbah Kirno tertawa", light: "pagi",
      // Dua karakter berjauhan (jarak kepala 2,90 m): Sinta melambai ke
      // pohon, Kirno tertawa mengangguk.
      chars: [
        { key: "sinta", x: -1.4, z: 0.6, ry: -0.2, expr: "smile", action: "wave" },
        { key: "kirno", x: 1.5, z: 0.4, ry: 0.3, expr: "smile", action: "nod" },
      ],
      prop: "none", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [0, 2.0, 9.5], target: [0, 1.2, 0.0], push: 0.05 },
      shots: [
        { pos: [0, 2.0, 9.5], target: [0, 1.2, 0.0], push: 0.05, noPush: true },
        { pos: [-2.8, 1.5, 5.0], target: [-1.2, 1.3, 0.4], push: 0.05, noPush: true },
        { pos: [2.8, 1.5, 5.0], target: [1.3, 1.3, 0.2], push: 0.05 },
      ],
    },
    {
      id: 10, name: "penutup: Sinta menoleh ke kamera, ajakan komentar", light: "pagi",
      // Adegan pendek (172 frame) -> 1 shot: Sinta sendiri, medium
      // close-up, menghadap kamera, melambai.
      chars: [{ key: "sinta", x: 0, z: 0.8, ry: 0, expr: "smile", action: "wave" }],
      prop: "none", propState: "tampil", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.7, 4.6], target: [0, 1.3, 0.6], push: 0.05 },
      shots: [
        { pos: [0, 1.7, 4.6], target: [0, 1.3, 0.6], push: 0.05, noPush: true },
        { pos: [1.6, 1.5, 3.6], target: [0, 1.2, 0.6], push: 0.05 },
        { pos: [-1.6, 1.5, 3.6], target: [0, 1.2, 0.6], push: 0.05 },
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
