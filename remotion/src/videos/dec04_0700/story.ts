// Dec04_0700 — "Kenapa Air di Daun Talas Selalu Menggumpal Jadi Bola, Padahal Daun Lain Basah? #viral"
// Slot Jumat 4 Desember 2026, 07:00 WIB, channel @qennanmusic.
// FINAL — TOTAL 100 dtk = 3000 frame, 1080x1920, 30 fps.
// VO Bodi asli: vo_0700.wav 98,17 dtk, span kata 0,00-97,74 dtk,
// ekor senyap 2,26 dtk. SCENE_STARTS + captions + beats dari word
// timings ASLI (vo_words_4des_0700_corrected.json, 218 kata).
// VO di repo hanya placeholder bisu public/vo-dec04-0700.mp3; VO asli
// di-mux belakangan.
// Gaya hibrida 2 Des: karakter flat RianShort (kepala bulat besar, badan
// kecil, mata titik, outline hitam tebal, warna flat, mulut tertutup tanpa
// lip-sync); lingkungan lebih realistis bertekstur + depth fg/mg/bg
// (panduan RibutApaSih); kamera ganti tiap beat; hard cut; caption dua
// lapis (narasi bawah di kotak hitam semi-transparan, maks 28 karakter;
// kata kunci kinetik BESAR 3,0 dtk).
// Karakter: RAKA (anak 10 thn, kaos merah, topi kuning, skala 0,75) +
// PAK JONO (petani talas 55 thn, kemeja cokelat, caping). Dunia: kebun
// talas di tepi sawah, pagi setelah hujan — bedengan talas + DAUN TALAS
// HERO (pusat cerita) di (0.3, 1.0, -1.8), daun lain basah menempel di
// tanah, saung, papan nama "KEBUN TALAS PAK JONO", sawah + pohon kelapa.
// Cahaya pagi terang hangat berubah per babak: embun dingin (adegan 1-2)
// -> cerah (3-5) -> emas (6-8) -> terik berkilau (9, spektakuler) ->
// hangat (10), dip 8 frame di tiap batas pergantian.
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-dec04-0700-heads.mjs). TIDAK ADA over-shoulder shot.
// Momen spektakuler adegan 9: ~120 bola air berkilau menggelinding
// serempak di tiga daun, membersihkan lumpur, daun jadi mengkilap.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 3000;
export const DEC04_0700_FRAMES = TOTAL;

// start_frame tiap adegan dari beats_0700.json (FINAL, timings VO asli):
// adegan 1: 0, 2: 333, 3: 631, 4: 1041, 5: 1277, 6: 1465, 7: 1855,
// 8: 2324, 9: 2598, 10: 2839.
export const SCENE_STARTS = [0, 333, 631, 1041, 1277, 1465, 1855, 2324, 2598, 2839];
export const SCENE_FRAMES = [333, 298, 410, 236, 188, 390, 469, 274, 241, 161];

export type PropKind = "none" | "papan" | "ember";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "embun" | "cerah" | "emas" | "terik" | "hangat";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // raka | jono
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | siram | petik
  scale?: number; // Raka anak 10 thn -> 0,75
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
  multi?: boolean; // live-action 1 Des 2026: pakai SEMUA shot non-risky, potong tiap ~2-4 dtk
};

// Daun talas hero di (0.3, 1.0, -1.8), miring ~20 derajat ke arah kamera;
// tetesan menggelinding menuruni daun ke arah +x/+z.
// Raka di kiri kebun (x ~ -1), Pak Jono di kanan dekat saung (x ~ +2).
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Air di Daun Talas Selalu Menggumpal Jadi Bola, Padahal Daun Lain Basah? #viral",
  voFile: "vo-dec04-0700.mp3",
  scenes: [
    {
      id: 1, name: "hook: pagi setelah hujan, kebun talas; Raka heran, daun lain basah", light: "embun",
      chars: [
        { key: "raka", x: -1.3, z: 0.6, ry: -0.3, expr: "worried", action: "point", scale: 0.75 },
        { key: "jono", x: 1.8, z: -0.8, ry: 0.4, expr: "smile", action: "idle" },
      ],
      prop: "papan", propState: "tampil",
      cam: { pos: [0, 3.0, 13.0], target: [0, 1.2, -2.5], push: 0.05, noPush: true },
      multi: true, // 333f -> 5 shot (potong tiap ~67f / 2,2 dtk)
      shots: [
        { pos: [0, 3.0, 13.0], target: [0, 1.2, -2.5], push: 0.05, noPush: true },
        // shot 2 (mulai f67, "Raka menemukan sesuatu yang aneh" 2.23-4.43 dtk):
        // medium Raka (menunjuk, heran) — subjeknya Raka.
        { pos: [-0.3, 1.5, 3.8], target: [-1.3, 1.0, 0.6], push: 0.05, noPush: true },
        // shot 3 (mulai f133, "kebun talas Pak Jono" 4.43-6.67 dtk):
        // medium Pak Jono tersenyum di kebunnya.
        { pos: [1.0, 1.7, 2.8], target: [1.8, 1.1, -0.8], push: 0.05, noPush: true },
        // shot 4 (mulai f200, "Daun-daun lain basah kuyup" 6.67-8.87 dtk):
        // turun ke daun basah di tanah (-2.2, 1.6), bukan daun hero —
        // kamera menyorot kontrasnya.
        { pos: [-0.6, 1.7, 5.6], target: [-2.4, 0.15, 1.2], push: 0.05, noPush: true },
        // shot 5 (mulai f266, "menempel di tanah... Tapi daun talas tetap"
        // 8.87-11.1 dtk): medium-wide penghubung — daun basah di kiri
        // depan, daun hero di tengah belakang.
        { pos: [0, 2.0, 6.0], target: [-0.8, 0.5, -0.3], push: 0.05, noPush: true },
      ],
    },
    {
      id: 2, name: "daun talas tetap kering, bola-bola air berkilau seperti kaca; Raka kira minyak", light: "embun",
      chars: [
        { key: "raka", x: -0.9, z: 0.2, ry: -0.2, expr: "suspicious", action: "leanIn", scale: 0.75 },
        { key: "jono", x: 1.9, z: -0.9, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.6, 1.6, 2.6], target: [0.3, 1.0, -1.8], push: 0.05 },
      multi: true, // 298f -> 4 shot (potong tiap ~75f / 2,5 dtk)
      shots: [
        { pos: [0.6, 1.6, 2.6], target: [0.3, 1.0, -1.8], push: 0.05 },
        // shot 2 (mulai f408, "ada bola-bola air yang berkilau" 13.6-16.07 dtk,
        // kata kunci BOLA-BOLA AIR 14.64-17.12): close-up daun hero dari
        // ATAS-depan — bola air tetap BESAR, sudut baru. (Sudut kiri
        // [-2.6,1.8,1.2] DITOLAK audit: Raka berdiri tepat di garis
        // pandang ke daun hero — shotRisky/over-shoulder.)
        { pos: [0.3, 3.2, 3.0], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
        // shot 3 (mulai f482, "berkilau seperti kaca... Raka mengira"
        // 16.07-18.57 dtk): medium Raka (curiga, leanIn) — subjeknya Raka.
        { pos: [-0.1, 1.6, 3.6], target: [-0.9, 1.1, 0.2], push: 0.05, noPush: true },
        // shot 4 (mulai f557, "daun talas itu dilapisi minyak... Pak Jono
        // hanya tertawa" 18.57-21.03 dtk): wide depan — Raka + daun hero +
        // Jono satu frame, penutup adegan.
        { pos: [0, 2.5, 6.5], target: [0.5, 1.0, -0.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 3, name: "Pak Jono tertawa; Pertama: tetes menggumpal jadi bola, menggelinding saat daun dimiringkan", light: "cerah",
      chars: [
        { key: "raka", x: -0.6, z: 0.4, ry: -0.2, expr: "calm", action: "leanIn", scale: 0.75 },
        { key: "jono", x: 1.8, z: -0.8, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // shot 0 = MEDIUM PAK JONO (21.02-25.16 dtk: "Pak Jono hanya
      // tertawa. Katanya, coba perhatikan baik-baik") — Jono subjeknya,
      // kamera pindah dari daun ke Jono; noPush supaya framing stabil.
      cam: { pos: [0.2, 1.7, 3.2], target: [1.8, 1.1, -0.8], push: 0.05, noPush: true },
      multi: true, // 410f -> 6 shot (potong tiap ~68f / 2,3 dtk)
      shots: [
        { pos: [0.2, 1.7, 3.2], target: [1.8, 1.1, -0.8], push: 0.05, noPush: true },
        // shot 2 (mulai f699, "Katanya, coba perhatikan baik-baik" 23.3-25.6 dtk):
        // two-shot Raka + Jono — Jono menunjuk, Raka mendengarkan.
        // (r2: kamera ditarik ke z 6.0 — FOV horizontal 9:16 sempit
        // (~13,4 derajat setengah), di z 5.0 kedua karakter terpotong
        // di tepi; ember di depan bawah ikut membesar, masih di luar
        // subjek tengah.)
        { pos: [0.6, 1.9, 6.0], target: [0.6, 1.0, -0.2], push: 0.05, noPush: true },
        // shot 3 (mulai f768, "Pertama, tetesan air itu tidak pernah"
        // 25.6-27.87 dtk): CLOSE-UP daun hero dari depan-dekat — tetesan
        // terbaca besar, bukan titik kecil di wide shot.
        { pos: [0.5, 1.4, 0.9], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
        // shot 4 (mulai f836, "menyebar. Ia selalu menggumpal jadi bola"
        // 27.87-30.13 dtk, kata kunci MENGGUMPAL 29.94-32.94): close-up
        // daun dari kiri-rendah — sudut baru, bola air besar.
        { pos: [-1.5, 0.8, 0.5], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
        // shot 5 (mulai f904, "menggumpal jadi bola, lalu menggelinding
        // sendiri" 30.13-32.43 dtk): close-up daun dari kanan-atas.
        // (r2: target x digeser 0.3 -> 0.0 supaya Jono keluar frame —
        // di r1 wajah Jono terpotong setengah di tepi kanan.
        // r3: target x -> -0.3 — di r2 ujung caping Jono masih menyembul
        // setipis garis di tepi kanan saat kata kunci MENGGUMPAL.)
        { pos: [2.8, 2.0, 2.5], target: [-0.3, 1.0, -1.8], push: 0.05, noPush: true },
        // shot 6 (mulai f973, "saat daunnya dimiringkan" 32.43-34.7 dtk):
        // close-up daun dari depan-rendah, menekankan kemiringan daun.
        { pos: [0.3, 1.2, 1.2], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 4, name: "Kedua: bola air membawa debu dan lumpur pergi, daun bersih mengkilap", light: "cerah",
      chars: [
        { key: "raka", x: -0.5, z: 0.5, ry: -0.2, expr: "smile", action: "point", scale: 0.75 },
        { key: "jono", x: 2.0, z: -0.9, ry: 0.4, expr: "smile", action: "nod" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0.4, 1.4, 3.0], target: [0.3, 1.0, -1.8], push: 0.05 },
      multi: true, // 236f -> 3 shot (potong tiap ~79f / 2,6 dtk)
      shots: [
        { pos: [0.4, 1.4, 3.0], target: [0.3, 1.0, -1.8], push: 0.05 },
        // shot 2 (mulai f1171, "Daun yang tadinya kotor jadi bersih
        // mengkilap" 39.54-41.96 dtk): close-up daun dari kiri-rendah,
        // sudut baru + lebih dekat — daun bersih mengkilap jadi subjek.
        { pos: [-2.2, 1.1, 0.8], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
        { pos: [0.3, 2.8, 3.5], target: [0.3, 0.9, -1.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 5, name: "Ketiga: hujan semalaman, tidak setetes pun air meresap", light: "cerah",
      chars: [
        { key: "raka", x: -0.7, z: 0.3, ry: -0.2, expr: "worried", action: "leanIn", scale: 0.75 },
        { key: "jono", x: 1.9, z: -0.9, ry: 0.4, expr: "calm", action: "idle" },
      ],
      prop: "none", propState: "tampil",
      // multi 188f -> 3 shot: hujan + daun hero di tengah frame —
      // target digeser tepat ke daun hero + kamera sedikit lebih dekat
      // supaya daun (yang "tidak setetes pun air meresap") terbaca,
      // hujan tetap terlihat di seluruh frame.
      cam: { pos: [0.2, 2.3, 7.4], target: [0.7, 1.0, -1.8], push: 0.05, noPush: true },
      multi: true, // 188f -> 3 shot (potong tiap ~63f / 2,1 dtk)
      shots: [
        { pos: [0.2, 2.3, 7.4], target: [0.7, 1.0, -1.8], push: 0.05, noPush: true },
        // shot 2 (mulai f1340, "tidak setetes pun air" 44.67-46.73 dtk):
        // close-up daun hero dari kanan-rendah — hujan + daun kering
        // terbaca besar. (Sudut kiri [-1.8,1.5,2.5] DITOLAK audit: Raka
        // berdiri tepat di garis pandang ke daun hero — shotRisky.)
        { pos: [2.0, 1.2, 1.2], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
        { pos: [0, 4.5, 4.5], target: [0.3, 0.8, -1.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 6, name: "TWIST: tonjolan mikro + lilin tipis, kasur udara", light: "emas",
      chars: [
        { key: "raka", x: -0.8, z: 0.3, ry: -0.2, expr: "suspicious", action: "leanIn", scale: 0.75 },
        { key: "jono", x: 1.9, z: -0.9, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // TWIST: tonjolan mikro + kasur udara — kedua shot CLOSE-UP daun,
      // lebih dekat dari sebelumnya supaya bola air besar yang melayang
      // di atas kasur udara (proxy tonjolan yang "tidak terlihat mata")
      // terbaca besar di frame.
      cam: { pos: [0.5, 1.4, 0.9], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
      multi: true, // 390f -> 6 shot (potong tiap ~65f / 2,2 dtk)
      shots: [
        { pos: [0.5, 1.4, 0.9], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
        // shot 2 (mulai f1530, "tonjolan kecil sekali, dilapisi lilin tipis"
        // 51.0-53.17 dtk): close-up dari kiri-dekat, sudut baru.
        { pos: [-1.2, 1.3, 0.2], target: [0.3, 1.05, -1.8], push: 0.05, noPush: true },
        // shot 3 (mulai f1595, "lilin tipis yang tidak terlihat mata"
        // 53.17-55.33 dtk): close-up dari kanan-atas.
        { pos: [2.2, 1.8, 1.8], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
        // shot 4 (mulai f1660, "Tonjolan itu menahan air" 55.33-57.5 dtk):
        // close-up dari depan-rendah — bola air "melayang" di atas daun.
        { pos: [0.3, 0.9, 1.5], target: [0.3, 1.05, -1.8], push: 0.05, noPush: true },
        // shot 5 (mulai f1725, "seperti kasur udara" 57.5-59.67 dtk, kata
        // kunci KASUR UDARA 58.12-61.12): close-up dari atas — kasur
        // udara + bola air terbaca besar.
        { pos: [0.3, 2.2, 2.6], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
        // shot 6 (mulai f1790, "sehingga air tidak bisa menempel" 59.67-61.83 dtk):
        // EXTREME close-up tetesan di permukaan daun.
        { pos: [0.5, 1.2, 0.3], target: [0.3, 0.9, -1.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "efek lotus; cat anti air meniru rahasia daun", light: "emas",
      chars: [
        { key: "raka", x: -1.0, z: 0.5, ry: -0.3, expr: "smile", action: "point", scale: 0.75 },
        // Jono digeser kiri (r1: berdiri DI DALAM kolam teratai di shot 2)
        { key: "jono", x: 1.4, z: -1.2, ry: 0.4, expr: "smile", action: "wave" },
      ],
      prop: "papan", propState: "tampil",
      // shot 0 = MEDIUM KOLAM TERATAI (61.84-67.08 dtk: "efek lotus,
      // karena daun teratai punya rahasia yang sama") — kamera pindah
      // ke kolam (2.8, 0, -0.2), daun teratai + bunga jadi subjek.
      // (r1: wide lama membuat kolam kecil di tepi frame.)
      cam: { pos: [0.0, 2.2, 5.6], target: [2.0, 0.35, -0.2], push: 0.05, noPush: true },
      multi: true, // 469f -> 7 shot (potong tiap ~67f / 2,2 dtk)
      shots: [
        { pos: [0.0, 2.2, 5.6], target: [2.0, 0.35, -0.2], push: 0.05, noPush: true },
        // shot 2 (mulai f1922, "karena daun teratai punya rahasia" 64.07-66.3 dtk,
        // kata kunci EFEK LOTUS 63.68-66.68): close-up kolam — daun
        // teratai + bunga merah muda besar.
        // (r2: kamera digeser ke kiri [0.2,1.5,3.5] — di r1 mobil merah
        // memenuhi sepertiga kanan frame.
        // r3: sudut UTARA [2.8,1.6,-3.5] GAGAL TOTAL — mobil justru
        // tampil besar di latar tengah (di balik kolam) + daun depan
        // menutupi kolam.
        // r4: kembali ke barat [0.2,1.5,3.5], target digeser kiri
        // 2.8 -> 2.4 supaya sudut mobil keluar frame kanan.)
        { pos: [0.2, 1.5, 3.5], target: [2.4, 0.3, -0.2], push: 0.05, noPush: true },
        // shot 3 (mulai f1989, "yang sama. Dan tahukah kamu" 66.3-68.53 dtk):
        // medium Raka menunjuk — subjeknya Raka.
        { pos: [-0.2, 1.6, 3.8], target: [-1.0, 1.0, 0.5], push: 0.05, noPush: true },
        // shot 4 (mulai f2056, "cat anti air untuk mobil" 68.53-70.77 dtk):
        // medium-wide dari kanan-atas — MOBIL (3, 0, 2.0) utuh di frame
        // bawah + Jono + papan + kolam.
        { pos: [6.5, 3.2, 8.5], target: [1.6, 0.9, -2.5], push: 0.05, noPush: true },
        // shot 5 (mulai f2123, "dan dinding rumah" 70.77-73.0 dtk): dinding
        // dari barat — garis pandang melewati samping daun hero (dinding
        // 1.9x1.7 m di (0.6, 0, -5.8)).
        // (r2: kamera dinaikkan ke y 2.8 — di r1 dinding tampil tapi
        // kecil dan tertutup daun depan; bila masih kurang jelas, butuh
        // perubahan dunia — lihat laporan.)
        { pos: [-4.0, 2.8, -2.5], target: [0.6, 0.9, -5.8], push: 0.05, noPush: true },
        // shot 6 (mulai f2190, "supaya air hujan menggelinding pergi"
        // 73.0-75.23 dtk): close-up mobil — tetesan menggumpal di bodi
        // merah (cat anti air meniru daun).
        { pos: [5.5, 1.5, 4.5], target: [3.0, 0.5, 2.0], push: 0.05, noPush: true },
        // shot 7 (mulai f2257, "dinding tetap bersih" 75.23-77.47 dtk):
        // dinding dari TIMUR-ATAS — garis pandang melewati atas daun hero
        // dan TIDAK melewati papan nama.
        // (r2: sudut depan-atas [-2.5,3.0,1.0] GAGAL — papan nama
        // menutupi dinding sepenuhnya; dinding tidak terlihat sama sekali.)
        { pos: [4.5, 3.0, 0.5], target: [0.6, 0.9, -5.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 8, name: "tetesan membersihkan daun, menangkap cahaya; bukan dilapisi minyak", light: "emas",
      chars: [
        { key: "raka", x: -0.6, z: 0.4, ry: -0.2, expr: "smile", action: "nod", scale: 0.75 },
        // Jono digeser kiri (r1: keluar frame kanan di shot 0)
        { key: "jono", x: 1.5, z: -0.9, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // shot 0 = CLOSE-UP daun hero (77.46-82.96 dtk: "Tetesan yang
      // menggelinding itu juga membersihkan daun") — daun + tetesan
      // besar di frame, bukan medium-wide lama.
      cam: { pos: [0.4, 1.5, 2.8], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
      multi: true, // 274f -> 4 shot (potong tiap ~69f / 2,3 dtk)
      shots: [
        { pos: [0.4, 1.5, 2.8], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
        // shot 2 (mulai f2393, "membersihkan daun, supaya daun tetap bisa"
        // 79.77-82.03 dtk): close-up daun dari kiri.
        { pos: [-2.8, 1.4, 1.6], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
        // shot 3 (mulai f2461, "menangkap cahaya matahari" 82.03-84.33 dtk):
        // kamera MUNDUR ke medium-wide — daun hero di tengah bawah +
        // MATAHARI pagi (5.5, 5.5, -13.5) di langit atas satu frame:
        // "daun tetap bisa menangkap cahaya matahari". Jono masuk
        // frame utuh di kiri daun, tidak menutupi daun.
        { pos: [0.0, 1.6, 5.5], target: [1.2, 1.8, -4.0], push: 0.05, noPush: true },
        // shot 4 (mulai f2530, "Jadi, daun talas itu bukan dilapisi minyak"
        // 84.33-86.6 dtk): close-up daun dari depan-rendah.
        // (r2: sudut kanan-atas [2.4,2.0,2.2] DIGANTI — Jono membesar
        // dan terpotong di tepi kanan frame.)
        { pos: [0.3, 1.1, 1.0], target: [0.3, 1.0, -1.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 9, name: "SPEKTAKULER: baju zirah + ratusan bola air berkilau seperti permata", light: "terik",
      chars: [
        // Raka digeser mundur + kiri (r1: kepala tepat di tengah — kata
        // kunci PERMATA menyentuh topinya; r3: wajah masih menempel tepi
        // atas huruf — geser lagi menjauhi titik target supaya kepala
        // naik jelas di atas pita kata kunci); Jono digeser kiri (r1:
        // caping terpotong di tepi kanan pada shot 2)
        { key: "raka", x: -1.0, z: -1.2, ry: -0.3, expr: "shock", action: "leanIn", scale: 0.75 },
        { key: "jono", x: 1.6, z: -0.9, ry: 0.4, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      // shot 0 + shot 1 menunduk ke daun (target y rendah) supaya kepala
      // karakter naik di atas pita kata kunci PERMATA (puncak f2779,
      // shot 1) — pelajaran dari Dec03 adegan 10.
      cam: { pos: [0, 4.6, 7.5], target: [0.3, 0.2, -1.5], push: 0.05, noPush: true },
      multi: true, // 241f -> 4 shot (potong tiap ~60f / 2,0 dtk)
      shots: [
        { pos: [0, 4.6, 7.5], target: [0.3, 0.2, -1.5], push: 0.05, noPush: true },
        // shot 2 (mulai f2658, "Dan pagi ini bola-bola air itu" 88.6-90.63 dtk):
        // kamera TURUN + MENDEKAT, sudut datar ke daun hero — 120 bola
        // air (boost 1,4x) + kilau terbaca BESAR, bukan titik kecil dari
        // wide tinggi lama. Kepala karakter tetap di luar/di atas pita
        // kata kunci PERMATA.
        { pos: [0.3, 2.2, 3.5], target: [0.3, 0.6, -1.8], push: 0.05, noPush: true },
        // shot 3 (mulai f2719, "air itu berkilau seperti" 90.63-92.63 dtk):
        // medium-wide dari kiri-depan — kebun + daun berkilau + karakter.
        { pos: [-2.5, 2.2, 3.0], target: [0.3, 0.6, -1.8], push: 0.05, noPush: true },
        // shot 4 (mulai f2779, "permata di kebun Pak Jono" 92.63-94.63 dtk,
        // kata kunci PERMATA 92.64-93.98): EXTREME close-up daun — bola
        // air berkilau memenuhi frame.
        { pos: [0.3, 1.5, 0.6], target: [0.3, 0.9, -1.8], push: 0.05, noPush: true },
      ],
    },
    {
      id: 10, name: "pertanyaan komentar: daun apa yang paling cepat kering?", light: "hangat",
      chars: [
        { key: "raka", x: 0.2, z: 0.6, ry: 0, expr: "smile", action: "wave", scale: 0.75 },
        { key: "jono", x: 2.0, z: -0.8, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // multi 161f -> 2 shot (potong f2920, ~2,7 dtk): kamera dinaikkan
      // supaya wajah naik di atas pita KOMENTAR (jendela 94.64-97.64 dtk,
      // f2839-2929, seluruhnya shot 0).
      cam: { pos: [0.6, 3.0, 6.0], target: [1.1, 0.0, 0.0], push: 0.05, noPush: true },
      multi: true,
      shots: [
        { pos: [0.6, 3.0, 6.0], target: [1.1, 0.0, 0.0], push: 0.05, noPush: true },
        // shot 2 (mulai f2920, "daun apa yang paling cepat kering setelah
        // hujan?" 97.33-100 dtk): medium dari kiri — Raka + Jono lebih
        // dekat, wajah di atas pita KOMENTAR.
        { pos: [-2.4, 1.8, 5.0], target: [0.8, 0.9, -0.2], push: 0.05, noPush: true },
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
