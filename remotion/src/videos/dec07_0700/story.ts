// Dec07_0700 — "Kenapa Daun Pisang Selalu Robek di Tengah, Padahal Tidak Ada yang Merobeknya? #viral"
// Slot SEMENTARA Minggu 7 Desember 2026, 07:00 WIB, channel @qennanmusic.
// (Slot ketiga 7 Des sudah diisi video cerita cerdas "air cucian beras"
// yang slotnya BELUM diputuskan pengguna; bila nanti slot beras ternyata
// 07:00, label ini akan digeser.)
// FINAL — TOTAL 98 dtk = 2940 frame, 1080x1920, 30 fps.
// VO Bodi asli: vo_0700.wav 95,54 dtk, span kata 0,00-95,16 dtk,
// ekor senyap 2,84 dtk. SCENE_STARTS + captions + beats dari word
// timings ASLI (vo_words_7des_0700_corrected.json, 217 kata).
// VO di repo hanya placeholder bisu public/vo-dec07-0700.mp3; VO asli
// di-mux belakangan.
// Gaya hibrida 2 Des: karakter flat RianShort (kepala bulat besar, badan
// kecil, mata titik, outline hitam tebal, warna flat, mulut tertutup tanpa
// lip-sync); lingkungan lebih realistis bertekstur + depth fg/mg/bg
// (panduan RibutApaSih); kamera live-action multi-shot (SEMUA shot
// non-risky, potong tiap ~2-4 dtk, hard cut) + GAYA KAMERA BARU 7 DES:
// push-in pelan di SETIAP shot (driveCam default, noPush HANYA di
// close-up papan diagram supaya teks tidak terpotong); potongan di awal
// klausa 0-2 dtk SEBELUM kata objeknya; kamera per kata-objek, tanpa
// over-shoulder. Caption dua lapis (narasi bawah di kotak hitam
// semi-transparan, maks 28 karakter; kata kunci kinetik BESAR 3,0 dtk).
// Karakter: SARI (anak 9 thn, kaos merah muda, skala 0,75) +
// PAK DARMA (petani pisang 55 thn, kemeja batik hijau, sarung, caping).
// Dunia: kebun pisang desa — rumpun pisang berdaun robek mengikuti urat,
// rumput HELAI DEMI HELAI (bilah individu, bukan kerucut), pagar bambu,
// pohon kelapa, parit bening, saung bata, jalan tanah, papan nama
// "KEBUN PISANG SUKAMAJU".
// Cahaya berubah per babak: pagi hangat (1) -> MALAM biru + bulan (2,
// kilas balik semalam: daun masih utuh) -> pagi (3-5) -> siang terik
// (6-7) -> sore keemasan (8-10, spektakuler) -> hangat (11), dip 8 frame
// di tiap batas pergantian cahaya.
// ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40 (scan:
// scripts/scan-dec07-0700-heads.mjs). TIDAK ADA over-shoulder shot.
// Momen spektakuler adegan 10: ANGIN KENCANG membelah daun pisang jadi
// segmen-segmen di depan mata Sari (segmen menyebar + tangkai memuntir),
// pohon tetap tegak.
// Daun pisang HERO (di atas kepala Sari): utuh di adegan 2 (semalam),
// robek mengikuti urat di adegan lain; di adegan 10 robekan MELEBAR
// mengikuti u adegan (angin). Lihat butini.ts (leafTorn / windAmount).
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 2940;
export const DEC07_0700_FRAMES = TOTAL;

// start_frame tiap adegan dari beats_0700.json (FINAL, timings VO asli):
// adegan 1: 0, 2: 294, 3: 572, 4: 757, 5: 1121, 6: 1258,
// 7: 1600, 8: 1875, 9: 2112, 10: 2504, 11: 2753.
export const SCENE_STARTS = [0, 294, 572, 757, 1121, 1258, 1600, 1875, 2112, 2504, 2753];
export const SCENE_FRAMES = [294, 278, 185, 364, 137, 342, 275, 237, 392, 249, 187];

export type PropKind = "none" | "papan" | "diagramUrat" | "layar" | "diagramSegmen";
export type PropState = "tampil" | "sembunyi";
export type LightKind = "pagi" | "malam" | "siang" | "sore" | "hangat";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // sari | darma
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | celup | petik
  scale?: number; // Sari anak 9 thn -> 0,75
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
  shots?: CamDef[]; // shots[0] harus sama dengan cam
  multi?: boolean; // live-action: pakai SEMUA shot non-risky, potong tiap ~2-4 dtk
};

// Sari di kiri kebun (x ~ -1,2), Pak Darma di kanan (x ~ +2) — jarak
// kepala 3D selalu >= 2,2 m (batas kritis 1,40 m).
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Daun Pisang Selalu Robek di Tengah, Padahal Tidak Ada yang Merobeknya? #viral",
  voFile: "vo-dec07-0700.mp3",
  scenes: [
    {
      id: 1, name: "hook: pagi di kebun pisang; Sari terkejut, daun robek semua", light: "pagi",
      chars: [
        { key: "sari", x: -1.2, z: 0.6, ry: -0.3, expr: "shock", action: "point", scale: 0.75 },
        { key: "darma", x: 2.2, z: -0.8, ry: 0.4, expr: "smile", action: "idle" },
      ],
      prop: "papan", propState: "tampil",
      cam: { pos: [0, 3.0, 13.0], target: [0, 1.2, -2.5] },
      multi: true, // 294f -> 4 shot (potong tiap ~74f / 2,5 dtk)
      shots: [
        { pos: [0, 3.0, 13.0], target: [0, 1.2, -2.5] },
        // shot 2 (mulai f74, "berlari ke kebun pisang dan langsung
        // berhenti terkejut" 2.5-4.9 dtk): medium Sari berhenti terkejut.
        { pos: [3.5, 1.5, 3.5], target: [-1.2, 1.0, 0.6] },
        // shot 3 (mulai f147, "Daun pisang di atas kepalanya robek
        // semua" 4.9-7.4 dtk): close-up daun HERO robek di atas Sari.
        { pos: [1.5, 2.2, 3.0], target: [-1.4, 1.8, -0.9] },
        // shot 4 (mulai f221, "seperti disobek tangan raksasa"
        // 7.4-9.8 dtk): medium-wide Sari + daun robek + Darma.
        { pos: [0, 2.6, 9.5], target: [0.3, 1.2, -0.8] },
      ],
    },
    {
      id: 2, name: "semalam masih utuh; Sari kira ada yang jahil merobek", light: "malam",
      chars: [
        { key: "sari", x: -1.0, z: 0.5, ry: -0.2, expr: "calm", action: "leanIn", scale: 0.75 },
        { key: "darma", x: 2.0, z: -0.8, ry: 0.4, expr: "smile", action: "nod" },
      ],
      prop: "none", propState: "tampil",
      // shot 0 menampung puncak TANGAN RAKSASA (f303, 10.1 dtk): jauh +
      // tinggi + target rendah supaya kepala naik jauh di atas pita kata
      // kunci (pola Dec06 yang terbukti).
      cam: { pos: [0, 4.5, 11.0], target: [0, -1.2, -1.0] },
      multi: true, // 278f -> 4 shot (potong tiap ~70f / 2,3 dtk)
      shots: [
        { pos: [0, 4.5, 11.0], target: [0, -1.2, -1.0] },
        // shot 2 (mulai f364, "Padahal semalam daun itu masih utuh"
        // 12.1-14.4 dtk): medium Sari + daun HERO UTUH di bawah bulan.
        { pos: [2.0, 1.8, 3.0], target: [-1.0, 1.2, 0.2] },
        // shot 3 (mulai f433, "hijau lebar seperti payung" 14.4-16.8 dtk):
        // close-up daun utuh lebar di bawah bulan.
        { pos: [1.5, 2.2, 3.0], target: [-1.4, 1.8, -0.9] },
        // shot 4 (mulai f503, "Sari mengira ada yang jahil merobek
        // daun pisang ayahnya diam-diam" 16.8-19.1 dtk): two-shot Sari
        // curiga + Darma tersenyum.
        { pos: [0.4, 2.2, 9.5], target: [0.4, 1.0, -0.2] },
      ],
    },
    {
      id: 3, name: "Pertama: daun paling besar robek paling banyak", light: "pagi",
      chars: [
        { key: "sari", x: -1.4, z: 0.8, ry: -0.3, expr: "suspicious", action: "point", scale: 0.75 },
        { key: "darma", x: 2.2, z: -0.6, ry: 0.4, expr: "calm", action: "leanIn" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 2.8, 9.5], target: [-0.5, 1.2, -0.8] },
      multi: true, // 185f -> 3 shot (potong tiap ~62f / 2,1 dtk)
      shots: [
        { pos: [0, 2.8, 9.5], target: [-0.5, 1.2, -0.8] },
        // shot 2 (mulai f634, "daun yang paling besar robek paling
        // banyak" 21.1-23.2 dtk): close-up daun besar robek + belahan
        // terkulai ke tanah.
        { pos: [-7.0, 3.2, 1.2], target: [-3.8, 1.6, -1.9] },
        // shot 3 (mulai f696, "belahannya jatuh terkulai ke tanah"
        // 23.2-25.2 dtk): low — belahan daun terkulai menyentuh tanah.
        { pos: [1.5, 1.8, 4.5], target: [-1.6, 1.4, -0.8] },
      ],
    },
    {
      id: 4, name: "Kedua + Ketiga: daun muda dan daun tengah kebun ikut robek", light: "pagi",
      chars: [
        { key: "sari", x: -0.8, z: 0.4, ry: -0.2, expr: "worried", action: "leanIn", scale: 0.75 },
        { key: "darma", x: 2.4, z: -0.9, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 3.0, 12.0], target: [0, 0.8, -1.5] },
      multi: true, // 364f -> 5 shot (potong tiap ~73f / 2,4 dtk)
      shots: [
        { pos: [0, 3.0, 12.0], target: [0, 0.8, -1.5] },
        // shot 2 (mulai f830, "Kedua, daun yang masih muda juga sudah
        // robek" 27.7-30.1 dtk): close-up daun muda (rumpun kecil).
        { pos: [2.5, 1.8, 1.5], target: [4.5, 1.2, -3.5] },
        // shot 3 (mulai f903, "padahal belum pernah disentuh siapa pun"
        // 30.1-32.5 dtk): medium Sari memperhatikan daun muda.
        { pos: [1.5, 1.8, 2.5], target: [-0.8, 1.0, 0.4] },
        // shot 4 (mulai f976, "Ketiga, bahkan daun di tengah kebun yang
        // jauh dari jalan ikut robek" 32.5-34.9 dtk): wide tengah kebun.
        { pos: [-1.0, 3.2, 10.0], target: [0.5, 1.0, -2.0] },
        // shot 5 (mulai f1049, "persis di sepanjang uratnya" 35.0-37.4 dtk):
        // close-up urat daun yang robek lurus mengikuti urat.
        { pos: [-6.8, 2.6, 1.2], target: [-3.8, 1.6, -1.8] },
      ],
    },
    {
      id: 5, name: "Pak Darma tersenyum; coba perhatikan baik-baik", light: "pagi",
      chars: [
        { key: "sari", x: -0.6, z: 0.4, ry: -0.2, expr: "calm", action: "leanIn", scale: 0.75 },
        { key: "darma", x: 1.9, z: -0.8, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [1.0, 1.7, 3.0], target: [1.9, 1.1, -0.8] },
      multi: true, // 137f -> 2 shot (potong f1190, ~2,3 dtk)
      shots: [
        { pos: [1.0, 1.7, 3.0], target: [1.9, 1.1, -0.8] },
        // shot 2 (mulai f1190, "Katanya, coba perhatikan baik-baik"
        // 39.7-42.0 dtk): two-shot, Darma menunjuk, Sari mendengarkan.
        { pos: [0.6, 2.2, 9.0], target: [0.6, 1.0, -0.2] },
      ],
    },
    {
      id: 6, name: "urat daun sejajar dari tulang tengah ke tepi, tidak bercabang", light: "siang",
      chars: [
        { key: "sari", x: -1.6, z: 0.2, ry: -0.2, expr: "smile", action: "point", scale: 0.75 },
        { key: "darma", x: 3.2, z: -0.5, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "diagramUrat", propState: "tampil",
      cam: { pos: [0, 3.0, 11.0], target: [0.8, 1.3, -3.2] },
      multi: true, // 342f -> 5 shot (potong tiap ~68f / 2,3 dtk)
      shots: [
        { pos: [0.6, 3.0, 13.0], target: [1.2, 1.3, -3.8] },
        // shot 2 (mulai f1326, "Urat daun pisang itu sejajar" 44.2-46.5 dtk,
        // kata kunci URAT SEJAJAR 43.16-46.16, puncak f1340): medium Sari +
        // Darma di dekat papan diagram, jauh + tinggi + target rendah
        // supaya kepala naik jauh di atas pita kata kunci.
        { pos: [0.5, 4.5, 10.0], target: [0, -1.2, -1.0] },
        // shot 3 (mulai f1395, "lurus dari tulang tengah sampai ke tepi"
        // 46.5-48.8 dtk): close-up papan diagram urat (noPush supaya teks
        // tidak terpotong push-in).
        { pos: [0.2, 2.0, 6.0], target: [0.8, 1.5, -3.8], noPush: true },
        // shot 4 (mulai f1463, "tidak bercabang seperti daun mangga"
        // 48.8-51.1 dtk): medium Darma menunjuk urat daun HERO.
        { pos: [0.2, 1.8, 2.0], target: [1.9, 1.2, -0.9] },
        // shot 5 (mulai f1532, "Karena itu daun pisang mudah sekali robek,
        // mengikuti arah uratnya" 51.1-53.4 dtk): two-shot Sari + Darma.
        { pos: [0.2, 2.4, 10.0], target: [0.2, 1.0, -0.4] },
      ],
    },
    {
      id: 7, name: "TWIST: robekan bukan rusak; daun lebar seperti layar kapal", light: "siang",
      chars: [
        { key: "sari", x: -1.2, z: 0.5, ry: -0.3, expr: "shock", action: "leanIn", scale: 0.75 },
        { key: "darma", x: 3.2, z: -0.5, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "layar", propState: "tampil",
      cam: { pos: [0, 3.0, 11.0], target: [0.6, 1.0, -2.0] },
      multi: true, // 275f -> 4 shot (potong tiap ~69f / 2,3 dtk)
      shots: [
        { pos: [0.6, 3.0, 13.0], target: [1.2, 1.0, -3.8] },
        // shot 2 (mulai f1669, "Dan ternyata robekan itu bukan rusak"
        // 55.6-57.9 dtk): medium Sari terkejut + Darma tersenyum.
        { pos: [-0.5, 1.6, 4.0], target: [-1.2, 1.0, 0.5] },
        // shot 3 (mulai f1738, "Daun pisang yang lebar seperti layar kapal,
        // kalau tertiup angin kencang" 57.9-60.3 dtk, kata kunci LAYAR
        // KAPAL 57.96-60.96, puncak f1784): medium-wide, jauh + tinggi +
        // target rendah supaya kepala naik jauh di atas pita kata kunci.
        { pos: [0, 4.5, 10.0], target: [-0.5, -1.2, -0.5] },
        // shot 4 (mulai f1806, "tanpa robek, pohonnya bisa tumbang"
        // 60.2-62.5 dtk): wide — rumpun pisang bergoyang angin, Sari +
        // Darma memegangi caping.
        { pos: [0.5, 3.2, 10.0], target: [0, 1.0, -1.5] },
      ],
    },
    {
      id: 8, name: "robekan membagi daun jadi segmen seperti anak daun", light: "sore",
      chars: [
        { key: "sari", x: -1.0, z: 0.5, ry: -0.2, expr: "smile", action: "point", scale: 0.75 },
        { key: "darma", x: 3.2, z: -0.5, ry: 0.4, expr: "smile", action: "nod" },
      ],
      prop: "diagramSegmen", propState: "tampil",
      cam: { pos: [0, 3.0, 11.0], target: [0.6, 0.8, -1.5] },
      multi: true, // 237f -> 3 shot (potong tiap ~79f / 2,6 dtk)
      shots: [
        { pos: [0.6, 3.0, 13.0], target: [1.2, 1.2, -3.8] },
        // shot 2 (mulai f1954, "Robekan itu membagi daun jadi
        // segmen-segmen kecil, seperti anak daun" 65.1-67.7 dtk, kata
        // kunci ANAK DAUN 63.94-66.94, puncak f1963): medium-wide, jauh +
        // tinggi + target rendah supaya kepala naik jauh di atas pita.
        { pos: [0.5, 4.5, 10.0], target: [0, -1.2, -1.0] },
        // shot 3 (mulai f2033, "supaya angin bisa lolos lewat celahnya"
        // 67.8-70.3 dtk): close-up celah segmen daun — angin lolos.
        { pos: [-6.8, 2.6, 1.2], target: [-3.8, 1.6, -1.8] },
      ],
    },
    {
      id: 9, name: "daun robek tetap berfotosintesis; tangkai lentur memuntir", light: "sore",
      chars: [
        { key: "sari", x: -1.3, z: 0.6, ry: -0.2, expr: "smile", action: "leanIn", scale: 0.75 },
        { key: "darma", x: 2.1, z: -0.7, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      cam: { pos: [0, 3.0, 12.0], target: [0, 0.8, -1.5] },
      multi: true, // 392f -> 5 shot (potong tiap ~78f / 2,6 dtk)
      shots: [
        { pos: [0, 3.0, 12.0], target: [0, 0.8, -1.5] },
        // shot 2 (mulai f2190, "Hebatnya, daun yang robek tetap bisa
        // berfotosintesis" 73.0-75.6 dtk): close-up daun robek di bawah
        // sinar sore — hijau segar, urat jelas.
        { pos: [-6.8, 2.6, 1.2], target: [-3.8, 1.6, -1.8] },
        // shot 3 (mulai f2269, "karena pembuluhnya tidak melintasi zona
        // robek" 75.6-78.2 dtk): medium Sari menunjuk zona robek.
        { pos: [0.6, 1.7, 3.8], target: [-1.3, 1.0, 0.6] },
        // shot 4 (mulai f2347, "Tangkai daunnya pun lentur, memuntir
        // mengikuti arah angin" 78.2-80.8 dtk, kata kunci MEMUNTIR
        // 78.84-81.84, puncak f2410): medium-wide tangkai + daun, jauh +
        // tinggi + target rendah supaya kepala naik di atas pita.
        { pos: [0.5, 3.8, 9.0], target: [0.2, -0.6, -0.2] },
        // shot 5 (mulai f2426, "seperti pegas yang tidak pernah patah"
        // 80.9-83.5 dtk): two-shot Sari + Darma tersenyum.
        { pos: [0.2, 2.4, 10.0], target: [0.4, 1.0, -0.2] },
      ],
    },
    {
      id: 10, name: "SPEKTAKULER: angin kencang membelah daun jadi segmen; pohon tetap tegak", light: "sore",
      chars: [
        { key: "sari", x: -1.6, z: -0.4, ry: -0.3, expr: "shock", action: "leanIn", scale: 0.75 },
        { key: "darma", x: 1.6, z: -1.0, ry: 0.4, expr: "smile", action: "wave" },
      ],
      prop: "none", propState: "tampil",
      // shot 0 + shot 2 menunduk ke daun/pohon (target y rendah) supaya
      // kepala karakter naik di atas pita kata kunci BUKAN KALAH
      // (puncak f2621, shot 2) — pola Dec06 yang terbukti.
      cam: { pos: [-1.5, 3.2, 11.0], target: [0, 0.8, -1.0] },
      multi: true, // 249f -> 4 shot (potong tiap ~62f / 2,1 dtk)
      shots: [
        { pos: [-1.5, 3.2, 11.0], target: [0, 0.8, -1.0] },
        // shot 2 (mulai f2566, "Jadi, daun pisang yang robek itu bukan
        // daun yang kalah" 85.5-87.9 dtk, kata kunci BUKAN KALAH
        // 85.86-88.86, puncak f2621): wide tinggi dari selatan — Sari +
        // Darma + rumpun pisang + daun membelah + angin, target y -1.2
        // supaya kepala naik jauh di atas pita kata kunci.
        { pos: [0, 3.4, 10.5], target: [-0.5, -1.2, -1.2] },
        // shot 3 (mulai f2629, "Itu daun yang pintar melindungi pohonnya"
        // 87.6-90.1 dtk): medium Sari + Darma, daun terbelah di belakang.
        { pos: [0.5, 4.2, 9.5], target: [-0.5, -1.0, -0.8] },
        // shot 4 (mulai f2691, "dengan cara mengalah pada angin" 89.7-91.8 dtk):
        // low wide menyusuri rumpun pisang yang tetap tegak.
        { pos: [2.5, 2.0, 5.0], target: [-1.0, 1.0, -1.0] },
      ],
    },
    {
      id: 11, name: "pertanyaan komentar: daun apa yang paling sering robek?", light: "hangat",
      chars: [
        { key: "sari", x: 0.2, z: 0.6, ry: 0, expr: "smile", action: "wave", scale: 0.75 },
        { key: "darma", x: 2.0, z: -0.8, ry: 0.4, expr: "smile", action: "point" },
      ],
      prop: "none", propState: "tampil",
      // kamera dinaikkan + target y -1.2 supaya wajah naik jauh di atas
      // pita PALING SERING? (jendela 93.88-96.88 dtk, f2816-2906, puncak
      // f2861 di shot 2).
      cam: { pos: [0.6, 3.0, 10.0], target: [1.1, 1.0, -0.2] },
      multi: true, // 187f -> 3 shot (potong tiap ~62f / 2,1 dtk)
      shots: [
        { pos: [0.6, 3.0, 10.0], target: [1.1, 1.0, -0.2] },
        // shot 2 (mulai f2815, "daun apa yang paling sering robek
        // tertiup angin?" 93.8-95.2 dtk): medium dari kiri — Sari +
        // Darma, wajah di atas pita kata kunci.
        { pos: [-1.5, 4.5, 9.0], target: [1.0, -1.2, 0.0] },
        // shot 3 (mulai f2878, ekor senyap 95.2-98 dtk): wide penutup —
        // kebun pisang sore hangat, kedua karakter melambai.
        { pos: [0, 3.0, 12.0], target: [0.5, 1.0, -1.5] },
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
