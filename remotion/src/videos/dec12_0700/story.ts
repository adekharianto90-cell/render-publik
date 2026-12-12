// Dec12_0700 — "Kenapa Atap Seng Berbunyi Sendiri Tengah Malam,
// Padahal Tidak Ada yang Naik? #viral"
// Slot 07:00 Sabtu 12 Desember 2026, channel @qennanmusic.
// FINAL — TOTAL 3090 frame = 103.0 dtk (VO Bodi asli 99.86 dtk, span kata 0.00-99.86 dtk).
// VO di repo hanya placeholder bisu public/vo-dec12-0700.mp3; VO asli
// di-mux belakangan.
// Gaya hibrida: karakter flat RianChar (kepala bulat besar, badan
// kecil, mata titik, outline hitam tebal, warna flat, mulut tertutup
// tanpa lip-sync); lingkungan bertekstur + depth fg/mg/bg; kamera
// multi-shot hard cut tiap ~2,5-3,5 dtk + push-in pelan di SETIAP shot
// (driveCam), tanpa over-shoulder; caption dua lapis (narasi bawah
// kotak hitam semi-transparan maks 28 karakter; kata kunci kinetik
// BESAR 3,0 dtk, jangkar kata asli VO, puncak tanpa wajah tertutup).
// Karakter: PAK WIRYO (pemilik rumah seng, peci, stout) + BU PAINEM
// (kebaya ungu) + MAS DEDI (naik tangga bawa senter) + TUKANG BANGUNAN
// (kemeja oranye, menjelaskan pemuaian) + CUCU (skala 0,7) + WARGA.
// Dunia: rumah kampung ATAP SENG BERGELOMBANG pusat cerita (0,0,-3,6;
// lembaran longgar bergeser memuai-menyusut melawan paku), panel detail
// SENG + PAKU (rangka kayu + paku tetap, lembaran bergeser), tangga,
// berkas senter, papan KAMPUNG SUMBERREJO, jemuran, pohon mangga +
// jambu, bedeng bunga, pagar bambu, jalan batu, RUMPUT HELAI.
// Cahaya: pagi (S1, S13) -> siang terik (S2, S9, S12) -> sore (S8, S15)
// -> malam biru + bulan + bintang + jendela menyala (S3-S7, S10-S11, S14).
// SPEKTAKULER: time-lapse seng memuai siang (S9, kilau panas +
// lembaran memanjang) -> menyusut malam bergeser melawan paku dengan
// cincin TEK menggema (S10-S11).
// ANTI-TEMBUS: jarak kepala >= 1,40 m (scripts/audit-dec12-0700.ts).
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 3090;
export const DEC12_0700_FRAMES = TOTAL;

// start_frame tiap adegan dari vo_words_12des_0700.json (FINAL): [0, 276, 442, 664, 843, 1036, 1255, 1449, 1592, 1813, 2000, 2167, 2317, 2467, 2719].
export const SCENE_STARTS = [0, 276, 442, 664, 843, 1036, 1255, 1449, 1592, 1813, 2000, 2167, 2317, 2467, 2719];
export const SCENE_FRAMES = [246, 138, 198, 179, 173, 201, 170, 143, 197, 171, 142, 129, 150, 233, 371];

export type PropKind = "none" | "detail";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string;
  x: number;
  y?: number;
  z?: number;
  ry?: number;
  expr?: Expr;
  action?: string;
  scale?: number;
  sit?: boolean;
};
export type CamDef = { pos: [number, number, number]; target: [number, number, number]; push?: number; noPush?: boolean };
export type SceneDef = {
  id: number;
  name: string;
  light: LightKind;
  chars: CharSpec[];
  prop: PropKind;
  cam: CamDef;
  shots?: CamDef[];
  multi?: boolean;
};

// Rumah seng TETAP (0,0,-3,6), bubungan y 4,7, tepi atap depan z -1,3.
// Panel detail SENG+PAKU (4,7,0,-1,4). Papan kampung (-4,7,0,1,6).
// Tangga (2,7,0,-0,55) bersandar ke tepi atap. Jalan batu z 5,4.
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Atap Seng Berbunyi Sendiri Tengah Malam, Padahal Tidak Ada yang Naik? #viral",
  voFile: "vo-dec12-0700.mp3",
  scenes: [
    {
      id: 1, name: "pagi: aturan aneh Kampung Sumberrejo; atap seng berbunyi tengah malam", light: "pagi",
      chars: [
        { key: "wiryo", x: -1.2, z: 1.4, expr: "calm", action: "point" },
        { key: "painem", x: -2.55, z: 1.9, expr: "calm", action: "idle" },
      ],
      prop: "none",
      cam: { pos: [-0.6, 2.9, 15.0], target: [-0.6, 1.9, -1.5], push: 0.05 },
      multi: true,
      shots: [
        // WIDE pagi: papan KAMPUNG SUMBERREJO + rumah seng + halaman
        { pos: [-0.6, 2.9, 15.0], target: [-0.6, 1.9, -1.5], push: 0.05 },
        // MEDIUM Pak Wiryo menunjuk atap (aturan orang tua)
        { pos: [1.3, 1.9, 5.4], target: [-1.2, 1.15, 1.4], push: 0.05 },
        // CLOSE-UP atap seng bergelombang — TANPA wajah (puncak keyword
        // BERBUNYI TENGAH MALAM jatuh di shot ini)
        { pos: [-2.6, 4.6, 3.8], target: [0.8, 3.7, -2.5], push: 0.05 },
      ],
    },
    {
      id: 2, name: "siang terik: rumah Pak Wiryo paling sering, setelah siang sangat panas", light: "siang",
      chars: [
        { key: "wiryo", x: -1.2, z: 1.4, expr: "worried", action: "leanIn" },
        { key: "painem", x: -2.55, z: 1.9, expr: "calm", action: "idle" },
      ],
      prop: "none",
      cam: { pos: [0, 2.9, 15.0], target: [0, 2.0, -1.5], push: 0.05 },
      multi: true,
      shots: [
        // WIDE siang terik: matahari tegak, rumah seng berkilau panas
        { pos: [0, 2.9, 15.0], target: [0, 2.0, -1.5], push: 0.05 },
        // CLOSE-UP seng menyerap panas (kilau oranye di atap)
        { pos: [3.4, 4.5, 3.4], target: [1.0, 3.8, -2.6], push: 0.05 },
      ],
    },
    {
      id: 3, name: "malam jam sebelas: tek, tek lagi, seolah orang berjalan di atap", light: "malam",
      chars: [
        { key: "wiryo", x: -1.2, z: 1.4, expr: "shock", action: "point" },
        { key: "painem", x: -2.55, z: 1.9, expr: "worried", action: "leanIn" },
      ],
      prop: "none",
      cam: { pos: [0, 2.9, 15.0], target: [0, 2.0, -1.5], push: 0.05 },
      multi: true,
      shots: [
        // WIDE malam biru + bulan + jendela menyala
        { pos: [0, 2.9, 15.0], target: [0, 2.0, -1.5], push: 0.05 },
        // CLOSE-UP atap malam: cincin TEK! menggema, tidak ada orang
        { pos: [-2.6, 4.6, 3.8], target: [0.8, 3.7, -2.5], push: 0.05 },
        // MEDIUM Pak Wiryo terkejut menunjuk atap
        { pos: [1.3, 1.9, 5.4], target: [-1.2, 1.15, 1.4], push: 0.05 },
      ],
    },
    {
      id: 4, name: "malam: Bu Painem menghitung dua puluh bunyi, halaman kosong tanpa kucing", light: "malam",
      chars: [
        { key: "painem", x: -2.4, z: 1.7, expr: "shock", action: "point" },
        { key: "wiryo", x: -0.4, z: 1.3, expr: "worried", action: "idle" },
      ],
      prop: "none",
      cam: { pos: [0, 3.1, 15.0], target: [0, 2.7, -1.8], push: 0.05 },
      multi: true,
      shots: [
        // WIDE tinggi: kepala di bawah pita keyword DUA PULUH BUNYI
        // (jangkar "dua" awal adegan, puncak di shot ini)
        { pos: [0, 3.1, 15.0], target: [0, 2.7, -1.8], push: 0.05 },
        // MEDIUM Bu Painem menghitung dengan jari menunjuk atap
        { pos: [0.2, 1.9, 5.6], target: [-2.4, 1.15, 1.7], push: 0.05 },
      ],
    },
    {
      id: 5, name: "malam: Mas Dedi naik tangga membawa senter, bunyi berpindah sisi lain", light: "malam",
      chars: [
        { key: "dedi", x: 2.7, y: 1.45, z: -0.95, expr: "suspicious", action: "point" },
        { key: "wiryo", x: -0.8, z: 1.6, expr: "worried", action: "leanIn" },
      ],
      prop: "none",
      cam: { pos: [0.4, 2.9, 15.0], target: [0.4, 2.0, -1.5], push: 0.05 },
      multi: true,
      shots: [
        // WIDE: tangga bersandar ke atap, berkas senter ke seng
        { pos: [0.4, 2.9, 15.0], target: [0.4, 2.0, -1.5], push: 0.05 },
        // MEDIUM Mas Dedi di tangga menyorot atap
        { pos: [1.0, 2.8, 4.8], target: [2.7, 2.3, -0.95], push: 0.05 },
      ],
    },
    {
      id: 6, name: "malam: bunyi sangat keras, cucu menangis, warga berkumpul bawa senter", light: "malam",
      chars: [
        { key: "painem", x: -2.6, z: 1.9, expr: "worried", action: "idle" },
        { key: "wiryo", x: -1.15, z: 1.4, expr: "shock", action: "point" },
        { key: "cucu", x: 0.1, z: 2.1, expr: "sad", action: "shakeHead", scale: 0.7 },
        { key: "warga", x: 1.55, z: 1.7, expr: "worried", action: "point" },
        { key: "dedi", x: 2.95, z: 2.1, expr: "worried", action: "idle" },
      ],
      prop: "none",
      cam: { pos: [0, 2.9, 15.5], target: [0, 2.0, -1.5], push: 0.05 },
      multi: true,
      shots: [
        // WIDE warga berkumpul di halaman malam, senter ke atap
        { pos: [0, 2.9, 15.5], target: [0, 2.0, -1.5], push: 0.05 },
        // MEDIUM cucu menangis di samping Pak Wiryo
        { pos: [2.2, 1.8, 7.0], target: [-0.7, 1.0, 1.8], push: 0.05 },
        // CLOSE-UP atap: TEK! keras menggema
        { pos: [-2.6, 4.6, 3.8], target: [0.8, 3.7, -2.5], push: 0.05 },
      ],
    },
    {
      id: 7, name: "malam: warga berbisik rumah diganggu, menyarankan orang pintar", light: "malam",
      chars: [
        { key: "wiryo", x: -1.2, z: 1.4, expr: "worried", action: "armsCrossed" },
        { key: "painem", x: -2.55, z: 1.9, expr: "worried", action: "leanIn" },
        { key: "warga", x: 0.6, z: 1.8, expr: "suspicious", action: "leanIn" },
      ],
      prop: "none",
      cam: { pos: [-0.4, 2.9, 15.0], target: [-0.4, 2.0, -1.5], push: 0.05 },
      multi: true,
      shots: [
        // WIDE malam: warga berbisik di halaman
        { pos: [-0.4, 2.9, 15.0], target: [-0.4, 2.0, -1.5], push: 0.05 },
        // MEDIUM Pak Wiryo cemas, Bu Painem berbisik
        { pos: [1.2, 1.9, 7.2], target: [-1.9, 1.15, 1.6], push: 0.05 },
      ],
    },
    {
      id: 8, name: "sore: tukang bangunan menjelaskan sambil menunjuk seng melengkung", light: "sore",
      chars: [
        { key: "tukang", x: 3.1, z: 0.7, expr: "calm", action: "point" },
        { key: "wiryo", x: 1.2, z: 1.5, expr: "calm", action: "nod" },
      ],
      prop: "detail",
      cam: { pos: [2.0, 2.1, 8.4], target: [2.4, 1.3, -0.4], push: 0.05 },
      multi: true,
      shots: [
        // TWO-SHOT tukang menunjuk panel SENG + PAKU, Pak Wiryo mengangguk
        { pos: [2.0, 2.1, 8.4], target: [2.4, 1.3, -0.4], push: 0.05 },
        // CLOSE-UP panel detail: rangka kayu + paku + lembaran seng
        { pos: [4.7, 1.9, 5.4], target: [4.7, 1.5, -1.4], push: 0.05 },
      ],
    },
    {
      id: 9, name: "SIANG SPEKTAKULER: seng menyerap panas memuai memanjang satu milimeter", light: "siang",
      chars: [
        { key: "tukang", x: 3.1, z: 0.7, expr: "calm", action: "point" },
        { key: "wiryo", x: 1.2, z: 1.5, expr: "calm", action: "nod" },
      ],
      prop: "detail",
      cam: { pos: [4.7, 1.9, 5.4], target: [4.7, 1.5, -1.4], push: 0.05 },
      multi: true,
      shots: [
        // CLOSE-UP panel: lembaran MEMANJANG bergeser, panah merah keluar
        { pos: [4.7, 1.9, 5.4], target: [4.7, 1.5, -1.4], push: 0.05 },
        // CLOSE-UP atap siang terik: kilau panas, seng memuai
        { pos: [3.4, 4.5, 3.4], target: [1.0, 3.8, -2.6], push: 0.05 },
        // TWO-SHOT tukang menjelaskan, Pak Wiryo paham
        { pos: [2.0, 2.1, 8.4], target: [2.4, 1.3, -0.4], push: 0.05 },
      ],
    },
    {
      id: 10, name: "MALAM SPEKTAKULER: seng menyusut lagi bergeser melawan paku dan rangka", light: "malam",
      chars: [
        { key: "tukang", x: 3.1, z: 0.7, expr: "calm", action: "point" },
        { key: "wiryo", x: 1.2, z: 1.5, expr: "shock", action: "leanIn" },
      ],
      prop: "detail",
      cam: { pos: [2.0, 2.1, 8.4], target: [2.4, 1.3, -0.4], push: 0.05 },
      multi: true,
      shots: [
        // TWO-SHOT penjelasan malam: udara mendingin
        { pos: [2.0, 2.1, 8.4], target: [2.4, 1.3, -0.4], push: 0.05 },
        // CLOSE-UP panel: lembaran MENYUSUT melawan paku tetap — TANPA
        // wajah (puncak keyword SENG MENYUSUT LAGI di shot ini)
        { pos: [4.7, 1.9, 5.4], target: [4.7, 1.5, -1.4], push: 0.05 },
      ],
    },
    {
      id: 11, name: "malam: gesekan kecil berbunyi tek menggema ke seluruh rumah", light: "malam",
      chars: [
        { key: "wiryo", x: 1.2, z: 1.5, expr: "shock", action: "point" },
        { key: "painem", x: -0.8, z: 1.8, expr: "worried", action: "leanIn" },
      ],
      prop: "detail",
      cam: { pos: [4.7, 1.9, 5.4], target: [4.7, 1.5, -1.4], push: 0.05 },
      multi: true,
      shots: [
        // CLOSE-UP panel: gesekan lembaran melawan paku = TEK!
        { pos: [4.7, 1.9, 5.4], target: [4.7, 1.5, -1.4], push: 0.05 },
        // WIDE rumah malam: bunyi menggema ke seluruh rumah
        { pos: [0, 2.9, 15.0], target: [0, 2.0, -1.5], push: 0.05 },
      ],
    },
    {
      id: 12, name: "siang: semakin panas siang, semakin keras bunyi penyusutan malam", light: "siang",
      chars: [
        { key: "wiryo", x: -1.2, z: 1.4, expr: "calm", action: "point" },
        { key: "painem", x: -2.55, z: 1.9, expr: "calm", action: "nod" },
      ],
      prop: "none",
      cam: { pos: [3.4, 4.5, 3.4], target: [1.0, 3.8, -2.6], push: 0.05 },
      multi: true,
      shots: [
        // CLOSE-UP seng siang paling panas, kilau penuh
        { pos: [3.4, 4.5, 3.4], target: [1.0, 3.8, -2.6], push: 0.05 },
        // WIDE siang: Pak Wiryo menunjuk matahari/atap
        { pos: [0, 2.9, 15.0], target: [0, 2.0, -1.5], push: 0.05 },
      ],
    },
    {
      id: 13, name: "pagi: Pak Wiryo mengencangkan paku longgar, memberi celah gerak", light: "pagi",
      chars: [
        { key: "wiryo", x: 2.7, y: 1.45, z: -0.95, expr: "calm", action: "pukul" },
        { key: "painem", x: 0.6, z: 1.7, expr: "smile", action: "idle" },
      ],
      prop: "detail",
      cam: { pos: [0.6, 2.9, 15.0], target: [0.6, 2.0, -1.5], push: 0.05 },
      multi: true,
      shots: [
        // WIDE pagi: tangga + Pak Wiryo memperbaiki atap
        { pos: [0.6, 2.9, 15.0], target: [0.6, 2.0, -1.5], push: 0.05 },
        // MEDIUM Pak Wiryo di tangga memalu paku longgar
        { pos: [1.0, 2.8, 4.8], target: [2.7, 2.3, -0.95], push: 0.05 },
      ],
    },
    {
      id: 14, name: "malam berikutnya: bunyi hampir hilang, warga tertawa, logam bernapas", light: "malam",
      chars: [
        { key: "wiryo", x: -1.2, z: 1.4, expr: "smile", action: "wave" },
        { key: "painem", x: -2.55, z: 1.9, expr: "smile", action: "idle" },
        { key: "warga", x: 0.6, z: 1.8, expr: "smile", action: "wave" },
        { key: "dedi", x: 2.4, z: 2.0, expr: "smile", action: "idle" },
      ],
      prop: "none",
      cam: { pos: [0, 2.9, 15.5], target: [0, 2.0, -1.5], push: 0.05 },
      multi: true,
      shots: [
        // WIDE malam tenang: warga tertawa di halaman
        { pos: [0, 2.9, 15.5], target: [0, 2.0, -1.5], push: 0.05 },
        // MEDIUM Pak Wiryo tersenyum lega
        { pos: [1.2, 1.9, 5.6], target: [-1.2, 1.15, 1.4], push: 0.05 },
        // WIDE tinggi atap tenang — kepala di bawah pita keyword
        // LOGAM BERNAPAS (jangkar "logam" akhir adegan, puncak di sini)
        { pos: [0, 3.2, 15.0], target: [0, 2.9, -1.9], push: 0.05 },
      ],
    },
    {
      id: 15, name: "penutup sore: benda biasa bekerja diam-diam + pertanyaan komentar", light: "sore",
      chars: [
        { key: "wiryo", x: -1.2, z: 1.4, expr: "smile", action: "wave" },
        { key: "painem", x: -2.55, z: 1.9, expr: "smile", action: "wave" },
        { key: "cucu", x: 0.2, z: 2.1, expr: "smile", action: "wave", scale: 0.7 },
        { key: "dedi", x: 1.9, z: 1.8, expr: "smile", action: "wave" },
      ],
      prop: "none",
      cam: { pos: [0, 2.9, 15.5], target: [0, 2.0, -1.5], push: 0.05 },
      multi: true,
      shots: [
        // WIDE sore keemasan: keluarga di halaman rumah seng
        { pos: [0, 2.9, 15.5], target: [0, 2.0, -1.5], push: 0.05 },
        // MEDIUM Pak Wiryo menyapa penonton (pertanyaan komentar)
        { pos: [1.2, 1.9, 5.6], target: [-1.2, 1.15, 1.4], push: 0.05 },
        // CLOSE-UP atap seng sore: logam bernapas mengikuti suhu
        { pos: [3.4, 4.5, 3.4], target: [1.0, 3.8, -2.6], push: 0.05 },
        // WIDE penutup: semua melambai, kampung sore
        { pos: [0, 3.0, 16.0], target: [0, 2.0, -1.5], push: 0.05 },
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
