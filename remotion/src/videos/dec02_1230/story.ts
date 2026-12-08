// Dec02_1230 — Kunang-Kunang Serempak di Sungai Bakau, slot 12:30 Rabu 2 Des 2026.
// Judul: "Kenapa Kunang-Kunang di Sungai Ini Berkedip Serempak, Seperti Ada yang Mengatur? #viral"
// Gaya 2 Des (panduan-gaya-ributapasih.md): karakter tetap RianShort flat
// (kepala bulat besar, badan kecil, mata titik, outline hitam tebal, mulut
// tertutup tanpa lip-sync); lingkungan malam lebih realistis bertekstur
// (air sungai, akar bakau, dahan berembang, langit berbintang); kamera
// berpindah tiap beat; hard cut; caption dua lapis.
// VO Bodi 111,45 dtk (vo_2des_1230_bodi.wav) — word timings + captions dari
// VO itu (vo_words_2des_1230_corrected.json). TOTAL 3450 frame = 115 dtk.
// ADEGAN BERVARIASI (dari beats_1230.json, BUKAN 300 frame seragam):
//   S1  0-239    hook: pohon gelap lalu menyala (MENYALA)
//   S2  239-512  wide sungai, ribuan kunang-kunang serempak (SEREMPAK)
//   S3  512-740  pohon seberang, ritme sama tapi tidak bersamaan (LAGU SENDIRI)
//   S4  740-923  bulan purnama, kedipan meredup (BULAN)
//   S5  923-1585 Bimo mendayung sampan mendekat, close-up serangga (TIDAK ADA LAMPU)
//   S6  1585-1876 Pak Darma menunjuk: jantan / betina (JANTAN / BETINA)
//   S7  1876-2298 TWIST diagram gelombang cahaya, ritme menyatu (PTEROPTYX)
//   S8  2298-2675 sinyal kawin: betina menemukan jantan sejenis (SINYAL KAWIN)
//   S9  2675-3215 payoff: sampan, pohon megah, sungai tenang (JATUH CINTA)
//   S10 3215-3450 penutup: Bimo menoleh ke kamera (KOMENTAR)
// Jeda antar beat (akhir beat -> awal beat berikut) masuk ke adegan
// BERIKUTNYA: visual berganti saat jeda, sebelum kata berikutnya.
// DUNIA: satu zona tepi Sungai Bakau malam (x=0). Sungai membujur sumbu x:
// air z -1,5..2,0; tepi dekat (karakter, sampan) z > 2,0; tepi seberang
// z < -1,5. Pohon berembang UTAMA di (-2,8, 3,2) tepi dekat; pohon SEBERANG
// di (3,8, -3,8). Bulan purnama di langit (11, 11, -14).
// Karakter: PAK DARMA (nelayan tua, topi caping 3D, baju biru, kumis abu-abu,
// stout) + BIMO (pemuda, kaos hijau, rambut hitam).
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-dec02-1230-heads.mjs). Bimo di sampan (adegan 5) bergerak
// x 2,4 -> 0,8 — posisi story memakai x TERDEKAT (0,8) supaya scan
// mengukur jarak minimum; Darma di adegan 5 digeser ke (-3,8, 4,2).
// Kamera: tiap adegan membawa `shots` (shots[0] = cam) — planShots memilih
// reframe aman di 55% adegan (adegan < 240 frame = satu shot saja).
// TIDAK ADA over-shoulder shot (planShots menolak shot berisiko).
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 3450;
// Start frame tiap beat (dari beats_1230.json); adegan terakhir sampai 3450.
export const SCENE_STARTS = [0, 239, 512, 740, 923, 1585, 1876, 2298, 2675, 3215];
export const SCENE_FRAMES = [239, 273, 228, 183, 662, 291, 422, 377, 540, 235];
export type PropKind = "sampan" | "diagram" | "none";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // darma | bimo
  x: number;
  y?: number;
  z?: number; // default -0.15 (belakang); tepi sungai ~2,4-3,0
  ry?: number;
  expr?: Expr;
  action?: string; // idle | point | nod | shakeHead | armsCrossed | wave | leanIn | celup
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

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Kunang-Kunang di Sungai Ini Berkedip Serempak, Seperti Ada yang Mengatur? #viral",
  voFile: "vo-dec02-1230.mp3",
  scenes: [
    {
      id: 1, name: "hook: tepi sungai malam, pohon gelap lalu menyala", light: "malam",
      chars: [
        { key: "darma", x: -1.2, z: 3.0, expr: "calm", action: "leanIn" },
        { key: "bimo", x: 1.6, z: 2.6, expr: "worried", action: "leanIn" },
      ],
      prop: "none", propState: "tampil",
      // wide: pohon utama kiri, dua karakter kanan menengadah — pohon
      // menyala di tengah adegan (butini.ts: amplitudo kunang-kunang 0->1).
      // noPush (r2): push-in eksponensial driveCam (~35% selama 239 frame)
      // mengusir Bimo keluar tepi kanan di akhir shot (r1 f150).
      cam: { pos: [0, 2.8, 12.5], target: [0.2, 2.2, 0], push: 0.05, noPush: true },
      shots: [
        { pos: [0, 2.8, 12.5], target: [0.2, 2.2, 0], push: 0.05, noPush: true },
        { pos: [1.5, 2.2, 7.5], target: [-1.5, 2.6, 2.5], push: 0.05 },
      ],
    },
    {
      id: 2, name: "wide sungai: ribuan kunang-kunang berkedip bersamaan", light: "malam",
      chars: [
        { key: "darma", x: -1.2, z: 3.0, expr: "smile", action: "nod" },
        { key: "bimo", x: 1.6, z: 2.6, expr: "calm", action: "nod" },
      ],
      prop: "none", propState: "tampil",
      // wide tinggi sungai + kedua pohon; shot 2 mendekat ke kanopi utama
      // (r2: ditarik mundur sedikit — r1 kanopi memenuhi frame jadi void hitam)
      cam: { pos: [0.5, 4.2, 13.0], target: [0, 2.6, -1.0], push: 0.05 },
      shots: [
        { pos: [0.5, 4.2, 13.0], target: [0, 2.6, -1.0], push: 0.05 },
        { pos: [-0.5, 3.8, 9.0], target: [-2.8, 4.0, 3.2], push: 0.05 },
      ],
    },
    {
      id: 3, name: "pohon seberang: ritme sama, tidak bersamaan", light: "malam",
      chars: [
        { key: "darma", x: -1.2, z: 3.0, expr: "calm", action: "point" },
        { key: "bimo", x: 1.6, z: 2.6, expr: "worried", action: "leanIn" },
      ],
      prop: "none", propState: "tampil",
      // wide dua pohon (fase pohon seberang +0,5 di butini.ts); adegan
      // 228 frame < 240 -> satu shot saja (planShots), shot 2 dead code.
      // r2: kamera ditarik mundur (z 12,5 -> 14) + target digeser kiri
      // supaya push-in tidak mengusir Darma keluar tepi kiri (r1 f680).
      cam: { pos: [0.5, 3.2, 14.0], target: [0.2, 3.0, -1.0], push: 0.05 },
      shots: [
        { pos: [0.5, 3.2, 14.0], target: [0.2, 3.0, -1.0], push: 0.05 },
        { pos: [1.0, 3.0, 6.5], target: [3.8, 3.8, -3.8], push: 0.05 },
      ],
    },
    {
      id: 4, name: "bulan purnama terang, kedipan meredup", light: "malam",
      chars: [
        { key: "darma", x: -1.2, z: 3.0, expr: "calm", action: "nod" },
        { key: "bimo", x: 1.6, z: 2.6, expr: "calm", action: "leanIn" },
      ],
      prop: "none", propState: "tampil",
      // kamera dari sisi kanan mengarah ke bulan (11, 11, -14) — r3: bulan
      // dipindah ke langit kanan-atas supaya tidak tertutup kanopi pohon
      // seberang; target (8, 8,5, -12) menempatkan bulan di kuadran kanan-atas
      // dengan siluet pohon seberang di tepi kiri. Kunang-kunang diredupkan
      // ke 0,35 di butini.ts; adegan 183 frame -> satu shot saja
      cam: { pos: [3.5, 3.0, 9.5], target: [8.0, 8.5, -12.0], push: 0.05 },
      shots: [
        { pos: [3.5, 3.0, 9.5], target: [8.0, 8.5, -12.0], push: 0.05 },
        { pos: [2.8, 2.0, 6.0], target: [1.6, 1.8, 2.6], push: 0.05 },
      ],
    },
    {
      id: 5, name: "Bimo mendayung sampan mendekat, close-up serangga", light: "malam",
      chars: [
        // Bimo x=0,8 = posisi TERDEKAT sampan (akhir pendekatan) — scan
        // anti-tembus mengukur jarak minimum; di butini.ts x dianimasikan
        // 2,4 -> 0,8 sepanjang adegan (r2: mulai 2,4 bukan 3,6 supaya Bimo
        // sudah di dalam frame sejak awal shot). Darma jauh di kiri (-3,8)
        // supaya tidak menghalangi close-up dahan di shot 2.
        { key: "darma", x: -3.8, z: 4.2, expr: "calm", action: "leanIn" },
        { key: "bimo", x: 0.8, z: 1.2, expr: "worried", action: "celup" },
      ],
      prop: "sampan", propState: "tampil",
      // shot 1 medium sampan mendekat; shot 2 close-up dahan + kunang-kunang
      // (tidak ada kabel/lampu — hanya serangga kecil di dahan basah).
      // r2: pendekatan sampan mulai x 2,4 (bukan 3,6 — r1 Bimo di luar
      // frame sampai sepertiga adegan, f1000/f1100).
      // r4: shot 2 ditarik mundur + diturunkan — r3 hanya kanopi + titik,
      // dahan/batang tidak terbaca sama sekali (f1350).
      cam: { pos: [0, 2.3, 9.0], target: [1.6, 1.2, 1.2], push: 0.05 },
      shots: [
        { pos: [0, 2.3, 9.0], target: [1.6, 1.2, 1.2], push: 0.05 },
        { pos: [0.8, 3.0, 8.5], target: [-2.4, 3.2, 2.4], push: 0.05 },
      ],
    },
    {
      id: 6, name: "Pak Darma menunjuk: jantan berkedip, betina membalas", light: "malam",
      chars: [
        { key: "darma", x: -1.6, z: 2.8, expr: "calm", action: "point" },
        { key: "bimo", x: 0.6, z: 2.4, expr: "smile", action: "leanIn" },
      ],
      prop: "none", propState: "tampil",
      // medium dua karakter; shot 2 rendah ke bawah kanopi — betina
      // membalas dari bawah (titik betina fase +0,5, butini.ts).
      // r2: shot 1 ditarik mundur (z 8 -> 12) — r1 kedua karakter terpotong
      // tepi kiri + kanan sejak awal shot (f1620/f1650).
      // r3: shot 2 DIKEMBALIKAN ke posisi r1 — posisi r2 malah memasukkan
      // Darma setengah terpotong di tepi kanan (f1800).
      cam: { pos: [0, 2.2, 12.0], target: [-0.5, 1.8, 2.6], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 12.0], target: [-0.5, 1.8, 2.6], push: 0.05 },
        { pos: [-1.0, 1.2, 6.5], target: [-2.8, 1.0, 3.2], push: 0.05 },
      ],
    },
    {
      id: 7, name: "TWIST: diagram gelombang cahaya, ritme menyatu", light: "malam",
      chars: [
        { key: "darma", x: -2.4, z: 2.8, expr: "calm", action: "point" },
        { key: "bimo", x: 2.4, z: 2.8, expr: "smile", action: "nod" },
      ],
      prop: "diagram", propState: "tampil",
      // shot 1 papan diagram utuh (noPush: papan 3,2 m hanya muat dari
      // ~7 m; push-in akan memotong tepinya di akhir shot). Shot 2 wide
      // pohon: fase pohon seberang menyatu 0,5 -> 0 sepanjang adegan.
      cam: { pos: [0.3, 1.9, 8.8], target: [0.3, 1.4, 1.8], push: 0.05, noPush: true },
      shots: [
        { pos: [0.3, 1.9, 8.8], target: [0.3, 1.4, 1.8], push: 0.05, noPush: true },
        { pos: [0, 3.0, 12.0], target: [0, 2.8, -1.0], push: 0.05 },
      ],
    },
    {
      id: 8, name: "sinyal kawin: betina menemukan jantan sejenis", light: "malam",
      chars: [
        { key: "darma", x: -1.6, z: 2.8, expr: "smile", action: "nod" },
        { key: "bimo", x: 0.6, z: 2.4, expr: "calm", action: "leanIn" },
      ],
      prop: "none", propState: "tampil",
      // close-up kanopi: sepasang kunang-kunang menyala lebih terang
      // (butini.ts: pair glow hanya di adegan ini); shot 2 medium Bimo.
      // r2: target diangkat (y 3,6 -> 4,1) — r1 ujung caping Darma menyembul
      // di tepi bawah frame (f2330).
      cam: { pos: [-0.5, 2.8, 7.8], target: [-1.8, 4.1, 2.8], push: 0.05 },
      shots: [
        { pos: [-0.5, 2.8, 7.8], target: [-1.8, 4.1, 2.8], push: 0.05 },
        { pos: [1.5, 2.0, 6.0], target: [0.6, 1.4, 2.4], push: 0.05 },
      ],
    },
    {
      id: 9, name: "payoff: sampan, pohon megah, sungai tenang", light: "malam",
      chars: [
        { key: "darma", x: -1.5, z: 3.0, expr: "smile", action: "nod" },
        { key: "bimo", x: 1.2, z: 1.2, expr: "calm", action: "idle" },
      ],
      prop: "sampan", propState: "tampil",
      // wide rendah sungai tenang; shot 2 medium sampan Bimo.
      // r2: Darma -2,0 -> -1,5 + noPush — r1 push-in 41% selama 297 frame
      // mengusir Darma keluar tepi kiri (f2800); shot 2 digeser supaya
      // lentera tidak terpotong tepi kiri (f3050).
      cam: { pos: [0, 2.4, 13.5], target: [0, 2.4, 0], push: 0.05, noPush: true },
      shots: [
        { pos: [0, 2.4, 13.5], target: [0, 2.4, 0], push: 0.05, noPush: true },
        { pos: [2.2, 1.8, 6.8], target: [0.9, 1.2, 1.2], push: 0.05 },
      ],
    },
    {
      id: 10, name: "penutup: Bimo menoleh ke kamera, ajakan komentar", light: "malam",
      chars: [
        { key: "darma", x: -2.0, z: 3.0, expr: "smile", action: "nod" },
        { key: "bimo", x: 0.8, z: 2.4, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      // medium-close Bimo menghadap kamera; adegan 235 frame -> satu shot.
      // r2: target diangkat (y 1,35 -> 1,65) + kamera mundur — r1 kata kunci
      // KOMENTAR menutupi mata Bimo (f3250).
      cam: { pos: [0.8, 1.7, 6.4], target: [0.8, 1.65, 2.4], push: 0.05 },
      shots: [
        { pos: [0.8, 1.7, 6.4], target: [0.8, 1.65, 2.4], push: 0.05 },
        { pos: [-0.6, 1.8, 5.2], target: [0.8, 1.4, 2.4], push: 0.05 },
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
