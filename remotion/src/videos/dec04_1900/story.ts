// Dec04_1900 — "Kenapa Cicak Bisa Menempel di Langit-Langit, Padahal Tidak Punya Lem? #viral".
// Kamis 4 Desember 2026, 19:00 WIB, channel @qennanmusic.
// Gaya 2 Des (panduan-gaya-ributapasih.md): karakter tetap RianShort
// (kepala bulat besar, badan kecil, mata titik, outline hitam tebal,
// warna flat, mulut tertutup tanpa lip-sync); kamar desa bertekstur
// (lantai kayu, dinding plester, plafon + balok, jendela + bulan,
// lampu gantung hangat) + depth fg/mg/bg; kamera ganti tiap adegan;
// hard cut; pencahayaan malam biru gelap, bulan BERUBAH per babak
// (malam: bulan tinggi -> tengah: bulan turun -> akhir: bulan rendah +
// lampu hangat dominan); caption dua lapis (narasi bawah + kata kunci
// kinetik besar).
// FINAL (30 Nov 2026): VO Bodi asli 91,07 dtk, 224/224 kata,
// span 0,00-90,68 dtk, ekor 3,32 dtk. TOTAL 2820 frame = 94 dtk.
// SCENE_STARTS / SCENE_FRAMES dari word timings ASLI
// (vo_words_4des_1900_corrected.json, beats_1900.json FINAL).
// ADEGAN BERVARIASI: batas adegan = start_frame tiap kalimat pertama;
// jeda antar adegan masuk ke adegan BERIKUTNYA.
//   S1  0-238    hook: kamar malam, Gilang menatap cicak terbalik di plafon
//   S2  238-437  cicak berjalan santai, kepala di bawah (gravitasi tak berlaku)
//   S3  437-670  Gilang yakin lem super; Ayah tersenyum, "coba perhatikan"
//   S4  670-832  Pertama: tidak ada bekas lem di dinding (cicak di dinding)
//   S5  832-1022 Kedua: menempel di kaca jendela, tergelincir di wajan berminyak
//   S6  1022-1234 Ketiga: kaki diangkat seperti dikupas (dinding, close-up)
//   S7  1234-1447 Gilang mengintip dari dekat (berdiri di kasur, dekat lampu)
//   S8  1447-1898 TWIST: van der Waals + lima ratus ribu rambut (shot-2: kaki makro)
//   S9  1898-2305 SPEKTAKULER: zoom ekstrem telapak kaki, hutan setae bercahaya
//   S10 2305-2642 penutup: tidak punya lem, jutaan pengait, jaga dari nyamuk
//   S11 2642-2820 Gilang menoleh ke kamera: "cicak paling suka di mana?"
// SATU RUANG (kamar Gilang, x -4..4, z -4..5, plafon y 3,4). Cicak HERO:
// di plafon (S1-S3, S7-S8, S10-S11), di dinding belakang (S4, S6),
// di kaca jendela (S5 shot-1) lalu di wajan berminyak (S5 shot-2),
// kaki MAKRO bercahaya (S8 shot-2 + S9).
// Karakter: PAK AGUS (42 th, ayah, batik cokelat, kumis) + GILANG (9 th,
// piyama biru, skala grup 0,62 — kepala y = 1,44 x 0,62 = 0,89).
// Semua karakter HARUS BERGERAK di tiap adegan (pose-to-pose tegas dan
// cepat, tahan di pose akhir; HINDARI sway/drift sinus lambat — aturan
// pengguna 28 Nov 2026). TIDAK ADA over-shoulder shot (planShots menolak
// shot berisiko). ANTI-TEMBUS: jarak kepala 3D antar karakter >= 1,40
// (scan: scripts/scan-dec04-1900-heads.mjs — kepala Gilang y=0,89 r=0,16;
// kepala Agus y=1,44 r=0,26).
// CATATAN planShots (multi, 1 Des 2026): tiap adegan multi:true memakai
// SEMUA shot non-risky berurutan, potongan merata tiap ~2-4 dtk
// (tiap shot >= 60 frame). shots[0] HARUS sama dengan cam.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export type PropKind = "gecko" | "none";
export type PropState = "tampil" | "sembunyi" | "muncul";
export type LightKind = "malam" | "tengah" | "akhir";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // agus | gilang
  x: number;
  y?: number;
  z?: number; // default -0.15 (belakang); 2.6-3.0 = depan (dekat kamera)
  ry?: number; // RianChar: diabaikan (billboard faceCamera); dipakai scan saja
  scale?: number; // gilang = 0.62 (anak 9 tahun); kepala y = 1.44 x skala
  expr?: Expr;
  action?: string; // RianChar: idle | point | nod | shakeHead | armsCrossed | wave | leanIn | celup | lookClock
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
  multi?: boolean; // live-action 1 Des 2026: pakai SEMUA shot non-risky, potong tiap ~2-4 dtk
};

// Batas adegan (FINAL, dari beats_1900.json). Adegan terakhir
// sampai frame 2820 (TOTAL).
export const SCENE_STARTS = [0, 238, 437, 670, 832, 1022, 1234, 1447, 1898, 2305, 2642];
export const SCENE_FRAMES = [238, 199, 233, 162, 190, 212, 213, 451, 407, 337, 178];

// Layout kamar (absolut): lantai y=0; dinding belakang z=-4 (jendela +
// kasur + plakat); plafon y=3,4; kamera selalu dari selatan (z>0).
export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Kenapa Cicak Bisa Menempel di Langit-Langit, Padahal Tidak Punya Lem? #viral",
  voFile: "vo-dec04-1900.mp3",
  scenes: [
    {
      id: 1, name: "hook: kamar malam, Gilang menatap cicak terbalik di plafon", light: "malam",
      chars: [
        { key: "gilang", x: -1.6, z: -1.4, expr: "worried", action: "leanIn" },
      ],
      prop: "gecko", propState: "tampil", digitalTime: null, clockTime: null,
      // medium-wide kamar dari selatan, target NAIK ke plafon: kasur +
      // plakat KAMAR GILANG (kiri), jendela + bulan (kanan), lampu gantung,
      // dan CICAK di plafon (x -0,6..0,9) kini ~26% lebar frame — bukan
      // lagi titik kecil. noPush: framing ronde 1 sudah pas di 11 m,
      // di 9 m + target y 2,4 cicak tetap terbaca tanpa kehilangan Gilang.
      // MULTI (3 shot, potong f79/f159): shot-1 close-up Gilang ("takut
      // gelap... ada cicak"), shot-2 close-up cicak terbalik (keyword
      // TERBALIK f173-263, cicak x 0,5..0,9 di jendela shot ini).
      // Ronde 2: shot-2 target y 3,3 -> 2,7 — di f199 keyword menutupi
      // badan cicak; cicak kini di atas keyword.
      cam: { pos: [-0.2, 2.1, 9.0], target: [-0.2, 2.4, -1.0], push: 0.05, noPush: true },
      multi: true,
      shots: [
        { pos: [-0.2, 2.1, 9.0], target: [-0.2, 2.4, -1.0], push: 0.05, noPush: true },
        { pos: [-1.6, 1.2, 3.0], target: [-1.6, 1.0, -1.4], push: 0.05, noPush: true },
        { pos: [0.7, 1.6, 5.0], target: [0.7, 2.7, 1.6], push: 0.05, noPush: true },
      ],
    },
    {
      id: 2, name: "cicak berjalan santai, kepala di bawah, gravitasi tak berlaku", light: "malam",
      chars: [],
      prop: "gecko", propState: "tampil", digitalTime: null, clockTime: null,
      // low-angle dari bawah: kamera rendah menatap plafon, cicak
      // berjalan terbalik melintas frame. DIGESER ke x 0,5 + DITARIK
      // ke z 5,2 (kamera 1 Des: di z 4,2 kepala cicak terpotong tepi
      // kanan di akhir jalur, x 0,8; kabel lampu juga membelah badan
      // cicak di x 0,3 — dari x 0,5 kabel bergeser ke kiri cicak).
      // MULTI (3 shot, potong f304/f371 — cicak x -0,2..0,8): shot-1
      // tracking dari kiri, shot-2 push-in dari kanan (kepala di bawah).
      // Shot-0 target y 2,7 (ronde 2): ekor keyword TERBALIK (f238-263)
      // menutupi cicak bila target y 3,3 — cicak kini di atas keyword.
      cam: { pos: [0.5, 1.2, 5.2], target: [0.5, 2.7, 1.6], push: 0.05, noPush: true },
      multi: true,
      shots: [
        { pos: [0.5, 1.2, 5.2], target: [0.5, 2.7, 1.6], push: 0.05, noPush: true },
        { pos: [-0.6, 1.4, 5.2], target: [0.3, 3.3, 1.6], push: 0.05, noPush: true },
        { pos: [0.9, 1.3, 4.6], target: [0.7, 3.3, 1.55], push: 0.05, noPush: true },
      ],
    },
    {
      id: 3, name: "Gilang yakin lem super; Ayah tersenyum, coba perhatikan", light: "malam",
      chars: [
        { key: "gilang", x: -1.2, z: -1.2, expr: "worried", action: "point" },
        { key: "agus", x: 1.4, z: -0.9, expr: "smile", action: "nod" },
      ],
      prop: "gecko", propState: "tampil", digitalTime: null, clockTime: null,
      // two-shot dari selatan: Gilang menunjuk ke atas, Agus mengangguk
      // sambil tersenyum; cicak di plafon di atas mereka. DITARIK ke
      // 11,75 m (ronde 1: di 7,5 m push-in 26% memotong setengah wajah
      // Agus + plakat di akhir adegan). noPush (kamera 1 Des): push-in
      // lama mendorong cicak keluar tepi kanan di akhir adegan; target
      // y 1,35 menjaga cicak tetap di frame saat "coba perhatikan".
      // MULTI (3 shot, potong f515/f592): shot-1 close-up Agus tersenyum
      // ("Ayahnya hanya tersenyum"), shot-2 close-up cicak di plafon
      // (x 1,1..1,3 — "coba perhatikan baik-baik").
      cam: { pos: [0.1, 1.95, 11.75], target: [0.1, 1.35, -1.0], push: 0.05, noPush: true },
      multi: true,
      shots: [
        { pos: [0.1, 1.95, 11.75], target: [0.1, 1.35, -1.0], push: 0.05, noPush: true },
        { pos: [1.4, 1.5, 3.2], target: [1.4, 1.4, -0.9], push: 0.05, noPush: true },
        { pos: [1.2, 1.6, 5.0], target: [1.2, 3.3, 1.5], push: 0.05, noPush: true },
      ],
    },
    {
      id: 4, name: "Pertama: tidak ada bekas lem di dinding", light: "malam",
      chars: [
        { key: "gilang", x: -1.8, z: -0.8, expr: "calm", action: "point" },
        { key: "agus", x: 1.2, z: -0.6, expr: "calm", action: "leanIn" },
      ],
      prop: "gecko", propState: "tampil", digitalTime: null, clockTime: null,
      // CLOSE-UP dinding belakang: cicak menempel di dinding bersih
      // (x -0,2, y 2,0) kini ~32% lebar frame — narator menyebut
      // "tidak ada bekas lengket di dinding", jadi dinding + cicak
      // yang jadi subjek, bukan wide kamar 12,25 m (kamera 1 Des:
      // cicak hanya bintik ~5% frame). Target y 1,4 (kamera 1 Des
      // v2: target y 2,0 menaruh cicak tepat di tengah frame, di
      // belakang kata kunci "TIDAK ADA LEM"; v3: target y 1,4 masih
      // menaruh cicak di belakang teks — target y 1,15 mengangkat
      // cicak ke atas kata kunci). Gilang/Agus keluar frame (di luar
      // FOV horizontal 13,4 deg) — bersih, tanpa terpotong.
      // MULTI (2 shot, potong f751): shot-1 lebih dekat dari kanan
      // ("tidak ada jejak lem sama sekali", cicak + dinding bersih).
      cam: { pos: [-0.2, 1.7, 2.0], target: [-0.2, 1.15, -3.92], push: 0.05, noPush: true },
      multi: true,
      shots: [
        { pos: [-0.2, 1.7, 2.0], target: [-0.2, 1.15, -3.92], push: 0.05, noPush: true },
        { pos: [0.3, 1.8, 0.8], target: [-0.2, 1.4, -3.92], push: 0.05, noPush: true },
      ],
    },
    {
      id: 5, name: "Kedua: menempel di kaca jendela, tergelincir di wajan berminyak", light: "tengah",
      chars: [
        { key: "gilang", x: 0.4, z: -1.6, expr: "suspicious", action: "leanIn" },
        { key: "agus", x: 3.0, z: -1.2, expr: "calm", action: "point" },
      ],
      prop: "gecko", propState: "tampil", digitalTime: null, clockTime: null,
      // medium di antara dua objek (adegan 190f = SATU shot, jadi kaca
      // + wajan harus muat bersama): cicak di kaca jendela (1,4, 2,1)
      // lalu di wajan berminyak (2,15, 0,9). DOLLY-IN 9,4 m -> 5,5 m
      // + target ke titik tengah keduanya (kamera 1 Des: dari 13,2 m
      // cicak di kaca kecil, cicak di wajan nyaris tak terbaca).
      // noPush: push-in lama akan memotong Agus/Gilang di tepi.
      // MULTI (2 shot, potong f927 — cicak pindah kaca->wajan di f936,
      // u 0,55): shot-1 close-up wajan berminyak + Agus menunjuk
      // ("tergelincir di permukaan berminyak"). Ronde 2: ditarik ke
      // z 3,0 + target x 2,5 — di z 2,0 Agus terpotong setengah di
      // tepi kanan (f974).
      cam: { pos: [1.7, 1.7, 5.5], target: [1.7, 1.55, -2.9], push: 0.05, noPush: true },
      multi: true,
      shots: [
        { pos: [1.7, 1.7, 5.5], target: [1.7, 1.55, -2.9], push: 0.05, noPush: true },
        { pos: [2.5, 1.4, 3.0], target: [2.5, 0.9, -1.95], push: 0.05, noPush: true },
      ],
    },
    {
      id: 6, name: "Ketiga: kaki diangkat seperti dikupas dari dinding", light: "tengah",
      chars: [],
      prop: "gecko", propState: "tampil", digitalTime: null, clockTime: null,
      // CLOSE-UP cicak di dinding, dari samping-kiri: badan miring
      // terkelupas dari dinding (peel), kaki depan terangkat — sudut
      // 3/4 membuat kupasan terbaca, bukan foreshortening. DOLLY-IN
      // 4,6 m -> z 0,2 (kamera 1 Des: dari 8,6 m kaki cicak tak
      // terbaca; cicak kini ~40% lebar frame). Tanpa karakter.
      // MULTI (3 shot, potong f1093/f1163): shot-1 dari kanan (kupasan
      // dari sisi berlawanan, peel u 0,3-0,8), shot-2 low angle dari
      // bawah ("mengupas kakinya dari dinding").
      cam: { pos: [-1.4, 2.5, 0.2], target: [-0.5, 2.8, -3.92], push: 0.05, noPush: true },
      multi: true,
      shots: [
        { pos: [-1.4, 2.5, 0.2], target: [-0.5, 2.8, -3.92], push: 0.05, noPush: true },
        { pos: [0.6, 2.6, 0.2], target: [-0.5, 2.8, -3.92], push: 0.05, noPush: true },
        { pos: [-0.5, 1.6, 0.6], target: [-0.5, 2.8, -3.92], push: 0.05, noPush: true },
      ],
    },
    {
      id: 7, name: "Gilang mengintip dari dekat, cicak melangkah pelan dekat lampu", light: "tengah",
      chars: [
        { key: "gilang", x: -2.6, y: 0.55, z: -2.2, expr: "suspicious", action: "leanIn" },
        { key: "agus", x: 1.2, z: -0.6, expr: "calm", action: "point" },
      ],
      prop: "gecko", propState: "tampil", digitalTime: null, clockTime: null,
      // medium-wide mengintip: Gilang berdiri di atas kasur (y 0,55)
      // membungkuk ke arah lampu + cicak di plafon; Agus menunjuk dari
      // bawah. DITARIK ke 11,5 m + noPush (kamera 1 Des: push-in 32%
      // selama 213f mendorong Gilang + Agus setengah keluar tepi kiri/
      // kanan; target y 2,2 mengangkat lampu + cicak ke tengah-atas).
      // MULTI (3 shot, potong f1305/f1376): shot-1 close-up cicak dekat
      // lampu (keyword RAMBUT HALUS f1298-1388 — cicak besar di atas
      // keyword), shot-2 close-up cicak dari kanan ("ratusan ujung
      // yang lebih halus", cicak x 0,4..0,5). Ronde 2: target y 3,3
      // -> 2,7 di kedua close-up — di f1340 keyword menutupi hampir
      // seluruh badan cicak; cicak kini naik ke pita kosong antara
      // balok dan keyword.
      cam: { pos: [-0.7, 2.0, 11.5], target: [-0.7, 2.2, -0.8], push: 0.05, noPush: true },
      multi: true,
      shots: [
        { pos: [-0.7, 2.0, 11.5], target: [-0.7, 2.2, -0.8], push: 0.05, noPush: true },
        { pos: [0.3, 1.7, 5.0], target: [0.3, 2.7, 1.6], push: 0.05, noPush: true },
        { pos: [1.4, 1.8, 5.0], target: [0.45, 2.7, 1.6], push: 0.05, noPush: true },
      ],
    },
    {
      id: 8, name: "TWIST: van der Waals + lima ratus ribu rambut halus", light: "akhir",
      chars: [
        { key: "gilang", x: -1.2, z: -1.2, expr: "shock", action: "point" },
        { key: "agus", x: 1.4, z: -0.9, expr: "smile", action: "point" },
      ],
      prop: "gecko", propState: "tampil", digitalTime: null, clockTime: null,
      // wide kamar + lampu hangat kuat, lalu close-up kaki MAKRO
      // (hutan setae bercahaya) di plafon. Shot-0 DOLLY-IN 10,5 m ->
      // 8,5 m + target y 2,2 (kamera 1 Des: dari 10,5 m cicak hanya
      // bintik saat narator menyebut "rambut menempel sedekat molekul"
      // + "gaya van der Waals"; kini cicak ~27% lebar frame, Gilang +
      // Agus tetap utuh). Shot-2 kaki makro DITARIK 4,6 m -> 5,2 m
      // (kamera 1 Des: jari terpotong tepi kanan di f1850).
      // MULTI (4 shot, potong f1560/f1673/f1785 — kaki makro HANYA di
      // shot-1, butini: macroOn = S8 && shotIdx===1): shot-2 close-up
      // cicak ("menjumlah jadi kuat sekali"), shot-3 close-up cicak
      // dari kiri (keyword LIMA RATUS RIBU f1754-1844 — "satu kaki
      // cicak punya... menahan tubuhnya berkali-kali lipat").
      // Ronde 2: shot-1 makro ditarik z 5,2 -> 5,6 + target x 1,1
      // (di f1616 kipas jari terpotong tepi kanan); shot-2/shot-3
      // target y -> 2,7 (di f1841 keyword LIMA RATUS RIBU menutupi
      // cicak; ekor VAN DER WAALS f1618-1708 juga menyentuh shot-2).
      cam: { pos: [-0.2, 2.0, 8.5], target: [-0.2, 2.2, -0.5], push: 0.05, noPush: true },
      multi: true,
      shots: [
        { pos: [-0.2, 2.0, 8.5], target: [-0.2, 2.2, -0.5], push: 0.05, noPush: true },
        { pos: [1.1, 1.5, 5.6], target: [1.1, 3.3, 1.6], push: 0.05, noPush: true },
        { pos: [0.4, 1.5, 5.0], target: [0.4, 2.7, 1.6], push: 0.05, noPush: true },
        { pos: [-0.6, 1.8, 5.2], target: [0.4, 2.7, 1.6], push: 0.05, noPush: true },
      ],
    },
    {
      id: 9, name: "SPEKTAKULER: zoom ekstrem telapak kaki, hutan setae bercahaya", light: "akhir",
      chars: [],
      prop: "gecko", propState: "tampil", digitalTime: null, clockTime: null,
      // TANPA karakter: zoom ekstrem kaki makro di plafon — setae menyala
      // satu per satu (u<0,7) lalu terkelupas dari satu sisi (u>=0,7).
      // Kaki makro di x 1,1 (di luar garis lampu); DITARIK 4,8 m -> 5,6 m
      // (kamera 1 Des: kaki meluber — jari kanan + tungkai kiri
      // terpotong tepi di f1950/f2150; kini ~70% lebar frame, utuh).
      // MULTI (4 shot, potong f2000/f2102/f2203 — peel u>=0,7 jatuh di
      // shot-3): shot-2 dari kiri-bawah, shot-3 dari kiri-atas; jarak
      // dijaga ~5 m supaya jari tidak terpotong. Ronde 2: semua shot
      // z 5,6 -> 6,2 — di f1949/f2051/f2152/f2254 kipas jari menyentuh
      // tepi kanan frame (setae ujung terpotong).
      cam: { pos: [1.3, 1.2, 6.2], target: [1.3, 3.35, 1.6], push: 0.05, noPush: true },
      multi: true,
      shots: [
        { pos: [1.3, 1.2, 6.2], target: [1.3, 3.35, 1.6], push: 0.05, noPush: true },
        { pos: [2.4, 1.7, 6.2], target: [1.3, 3.35, 1.6], push: 0.05, noPush: true },
        { pos: [0.0, 1.0, 6.2], target: [1.1, 3.2, 1.6], push: 0.05, noPush: true },
        { pos: [-0.2, 2.2, 6.2], target: [1.1, 3.2, 1.6], push: 0.05, noPush: true },
      ],
    },
    {
      id: 10, name: "penutup: tidak punya lem, jutaan pengait, jaga dari nyamuk", light: "akhir",
      chars: [
        { key: "gilang", x: -1.8, z: -1.6, expr: "calm", action: "idle" },
        { key: "agus", x: 2.2, z: -0.6, expr: "smile", action: "nod" },
      ],
      prop: "gecko", propState: "tampil", digitalTime: null, clockTime: null,
      // medium hangat: Gilang di sisi kasur, Agus mengangguk, cicak di
      // plafon + nyamuk berdengung di dekat lampu; lalu close-up lampu
      // + nyamuk + cicak di atasnya. Shot-0 DOLLY-IN 11,5 m -> 9,5 m
      // + target x 0,2 / y 2,2 (kamera 1 Des: dari 11,5 m cicak hanya
      // bintik saat "jutaan pengait" 79,38-82,38 dtk; kini ~24% lebar
      // frame, Gilang + Agus tetap utuh).
      // MULTI (3 shot, potong f2417/f2530 — urutan disusun ulang ikut
      // narasi): shot-1 close-up cicak di plafon (keyword JUTAAN
      // PENGAIT f2381-2471), shot-2 close-up lampu + nyamuk + cicak
      // ("menjaga kamar Gilang dari nyamuk"). Ronde 2: shot-1 target
      // y 3,3 -> 2,7 — di f2440 keyword menutupi cicak.
      cam: { pos: [0.2, 2.0, 9.5], target: [0.2, 2.2, -0.5], push: 0.05, noPush: true },
      multi: true,
      shots: [
        { pos: [0.2, 2.0, 9.5], target: [0.2, 2.2, -0.5], push: 0.05, noPush: true },
        { pos: [0.4, 1.6, 5.0], target: [0.35, 2.7, 1.6], push: 0.05, noPush: true },
        { pos: [-0.2, 2.3, 5.4], target: [-0.2, 3.35, 1.6], push: 0.05, noPush: true },
      ],
    },
    {
      id: 11, name: "Gilang menoleh ke kamera: cicak paling suka di mana?", light: "akhir",
      chars: [
        { key: "gilang", x: 0.2, z: -0.8, expr: "smile", action: "wave" },
        { key: "agus", x: -2.2, z: -0.6, expr: "smile", action: "nod" },
      ],
      prop: "gecko", propState: "tampil", digitalTime: null, clockTime: null,
      // MEDIUM Gilang melambai ke kamera (keyword DI MANA? di jendela
      // ini); cicak tetap di plafon di atasnya, jendela + bulan di
      // kanan. DOLLY-IN 10,5 m -> 6,0 m + target ke Gilang (kamera
      // 1 Des: dari 10,5 m Gilang melambai kecil di kanan, Agus besar
      // di kiri — penanya justru bukan subjek). Agus keluar frame;
      // ini adegan Gilang bertanya ke kamera. noPush.
      // MULTI (2 shot, potong f2731): shot-1 wide penutup — Gilang +
      // Agus + cicak + jendela/bulan ("cicak paling suka di mana?").
      // Ronde 2: kamera/target digeser ke kanan (x 0,2/0,0 -> 0,6/0,4)
      // — di f2775 Agus hanya tampak selintir di tepi kiri; kini Agus
      // sepenuhnya di luar frame (seperti shot-0), tanpa selintir.
      cam: { pos: [0.2, 1.6, 6.0], target: [0.2, 1.8, -0.8], push: 0.05, noPush: true },
      multi: true,
      shots: [
        { pos: [0.2, 1.6, 6.0], target: [0.2, 1.8, -0.8], push: 0.05, noPush: true },
        { pos: [0.6, 1.8, 8.0], target: [0.4, 2.0, -0.8], push: 0.05, noPush: true },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENE_STARTS[SCENE_STARTS.length - 1] + SCENE_FRAMES[SCENE_FRAMES.length - 1]; // 2820 frame = 94 dtk (FINAL)
export const sceneAt = (f: number): number => {
  let s = 1;
  for (let i = 0; i < SCENE_STARTS.length; i++) if (f >= SCENE_STARTS[i]) s = i + 1;
  return Math.min(SCENES.length, s);
};
export { CAPTIONS, captionAt, KEYWORDS, keywordAt };
