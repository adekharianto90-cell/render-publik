// Dec07_0700 — Kebun pisang desa: rumpun pisang berdaun robek mengikuti
// urat, rumput HELAI DEMI HELAI, pagar bambu, pohon kelapa, parit bening,
// saung bata, jalan tanah, papan nama "KEBUN PISANG SUKAMAJU".
// PROP KUNCI: DAUN PISANG HERO — daunnya dibuat seperti daun asli: tulang
// tengah (midrib) + urat SEJAJAR + robekan mengikuti urat. Daun HERO
// dibangun dari SEGMEN (strip di kiri-kanan midrib): utuh di adegan 2
// (semalam, kilas balik), robek di adegan lain, dan di adegan 10 (angin
// kencang, spektakuler) segmen MENYEBAR + tangkai MEMUNTIR mengikuti u.
// RUMPUT HELAI DEMI HELAI: bilah segitiga ramping individu (BUKAN kerucut),
// hijau terang jenuh palet RibutApaSih; bergoyang mengikuti angin di
// adegan 7/10 (aturan Ruang Perintah id 5 — dunia bergerak, bukan karakter).
// Aturan Ruang Perintah 1 Des id 4/5/7/9/10/12/14 diterapkan sejak awal:
// id 4 dinding bata saung bertekstur + gradasi; id 7 ruas bambu + riak
// parit; id 9 tulang tengah daun; id 10 air parit BENING + kerikil di
// dasar; id 14 kelapa LONJONG + tandan pisang melengkung.
// Gaya hibrida 2 Des: karakter flat RianChar; lingkungan bertekstur
// (rumput, tanah, bambu) + depth fg/mg/bg; cahaya berubah per babak:
// pagi hangat (1) -> MALAM biru + bulan (2, kilas balik semalam) ->
// pagi (3-5) -> siang terik (6-7) -> sore keemasan (8-10) -> hangat (11).
// Seeded PRNG mulberry32 (seed 20261207) — JANGAN pakai Math.random()
// (anti-kedip). Gerakan karakter pose-to-pose tegas dan cepat
// (poseOpts: transisi selesai di 30% pertama shot, tahan 70% sisanya),
// TANPA sway/drift sinus lambat. Mulut tertutup, tanpa lip-sync.
// update() memanggil driveCam DULU baru loop karakter faceCamera
// (perbaikan bug faceCamera — jangan dibalik).
import * as THREE from "three";
import { STORY, FPS, TOTAL, SCENE_STARTS, SCENE_FRAMES, type PropKind } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";
import { type Outfit } from "../rian/toon";

export const BUTINI_FPS = FPS;
export const BUTINI_TOTAL = TOTAL;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };

const std = (color: number, rough = 0.95) =>
  new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0 });
const basic = (color: number) => new THREE.MeshBasicMaterial({ color });

function outlined(geo: THREE.BufferGeometry, mat: THREE.Material, s = 1.06): THREE.Group {
  const g = new THREE.Group();
  const m = new THREE.Mesh(geo, mat);
  const h = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0x111111, side: THREE.BackSide }));
  h.scale.setScalar(s);
  g.add(h);
  g.add(m);
  return g;
}
const mesh = (geo: THREE.BufferGeometry, mat: THREE.Material) => new THREE.Mesh(geo, mat);

// ---------------------------------------------------------------- seeded random
function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rnd = mulberry32(20261207);
function canvasTex(w: number, h: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const g = c.getContext("2d")!;
  draw(g, w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function grassTexture(): THREE.CanvasTexture {
  // tanah kebun: hijau terang jenuh (palet RibutApaSih) + bercak + helai
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#4a7a34";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 46; i++) {
      const x = rnd() * w, y = rnd() * h, r = 12 + rnd() * 42;
      g.fillStyle = `rgba(${40 + rnd() * 30},${90 + rnd() * 40},${30 + rnd() * 20},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 26; i++) {
      const x = rnd() * w, y = rnd() * h, r = 10 + rnd() * 30;
      g.fillStyle = `rgba(${90 + rnd() * 40},${130 + rnd() * 40},${40 + rnd() * 20},${0.2 + rnd() * 0.25})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 900; i++) {
      g.fillStyle = `rgba(${50 + rnd() * 40},${110 + rnd() * 50},${35 + rnd() * 25},${0.25 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 4);
    }
  });
}

function soilTexture(): THREE.CanvasTexture {
  // jalan setapak tanah kering: cokelat terang + bercak
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#8a6a42";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 50; i++) {
      const x = rnd() * w, y = rnd() * h, r = 14 + rnd() * 46;
      g.fillStyle = `rgba(${140 + rnd() * 40},${105 + rnd() * 30},${60 + rnd() * 20},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 700; i++) {
      g.fillStyle = `rgba(${160 + rnd() * 60},${125 + rnd() * 40},${70 + rnd() * 25},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 4);
    }
  });
}

function strawTexture(): THREE.CanvasTexture {
  // atap jerami saung: kuning keemasan + garis-garis serat
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#c8a452";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 120; i++) {
      g.fillStyle = `rgba(${120 + rnd() * 60},${90 + rnd() * 40},${30 + rnd() * 20},${0.3 + rnd() * 0.4})`;
      const x = rnd() * w;
      g.fillRect(x, 0, 2 + rnd() * 2, h);
    }
    for (let y = 0; y < h; y += 42) {
      g.fillStyle = "rgba(90,65,25,0.5)";
      g.fillRect(0, y, w, 4);
    }
  });
}

function woodTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#8a6a42";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 42) {
      g.fillStyle = "rgba(60,40,20,0.5)";
      g.fillRect(0, y, w, 4);
      g.fillStyle = "rgba(190,150,100,0.35)";
      g.fillRect(0, y + 4, w, 3);
    }
    for (let i = 0; i < 80; i++) {
      g.fillStyle = `rgba(50,32,16,${0.12 + rnd() * 0.2})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 8 + rnd() * 20);
    }
  });
}

function bambooTexture(): THREE.CanvasTexture {
  // bilah bambu: kuning kehijauan + ruas gelap (id 7: bambu berdetail ruas)
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#c8b25a";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 60; i++) {
      g.fillStyle = `rgba(${150 + rnd() * 50},${130 + rnd() * 40},${60 + rnd() * 30},${0.25 + rnd() * 0.3})`;
      const x = rnd() * w;
      g.fillRect(x, 0, 3 + rnd() * 4, h);
    }
    for (let y = 0; y < h; y += 64) {
      g.fillStyle = "rgba(90,70,25,0.6)";
      g.fillRect(0, y, w, 6);
    }
  });
}

function brickTexture(): THREE.CanvasTexture {
  // ATURAN 1 Des id 4: dinding bata bertekstur — bata terakota + adukan
  // + gradasi warna per bata.
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#c8b8a0";
    g.fillRect(0, 0, w, h);
    const bw = 64, bh = 32;
    for (let row = 0; row < h / bh; row++) {
      const off = (row % 2) * (bw / 2);
      for (let col = -1; col < w / bw + 1; col++) {
        const shade = 150 + rnd() * 50;
        g.fillStyle = `rgb(${shade},${80 + rnd() * 25},${55 + rnd() * 20})`;
        g.fillRect(col * bw + off + 3, row * bh + 3, bw - 6, bh - 6);
        g.fillStyle = `rgba(255,220,180,${0.08 + rnd() * 0.12})`;
        g.fillRect(col * bw + off + 3, row * bh + 3, bw - 6, 8);
      }
    }
  });
}

// Papan nama kebun (aturan TEKS JELAS): teks putih tebal, harus TERBACA
// di shot wide adegan 1.
function signTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 384, (g, w, h) => {
    g.fillStyle = "#3d5a2e";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 8;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 96px 'DejaVu Sans', sans-serif";
    g.fillText("KEBUN PISANG", w / 2, 130);
    g.font = "700 54px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffd21f";
    g.fillText("SUKAMAJU", w / 2, 270);
  });
}

// Papan diagram URAT (adegan 6): harus TERBACA UTUH di shot lebar.
// Font mengikuti pola Dec06 yang terverifikasi (judul 92px, baris 58px,
// kotak kuning 46px pada kanvas 1024x640).
function diagramUratTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#fdf6d8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#3d5a2e";
    g.lineWidth = 10;
    g.strokeRect(12, 12, w - 24, h - 24);
    // gambar daun pisang: elips hijau + tulang tengah + urat sejajar
    g.fillStyle = "#4a8a3c";
    g.beginPath();
    g.ellipse(200, 300, 90, 180, 0.15, 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 8;
    g.beginPath();
    g.moveTo(200, 125);
    g.lineTo(200, 475);
    g.stroke();
    g.lineWidth = 4;
    for (let i = 0; i < 9; i++) {
      const y = 160 + i * 36;
      g.beginPath();
      g.moveTo(200, y);
      g.lineTo(140, y + 22);
      g.moveTo(200, y);
      g.lineTo(260, y + 22);
      g.stroke();
    }
    g.fillStyle = "#2e5a2e";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 92px 'DejaVu Sans', sans-serif";
    g.fillText("URAT DAUN", 650, 110);
    g.font = "900 58px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#1a5a8a";
    g.fillText("SEJAJAR  →  ROBEK", 650, 250);
    g.fillStyle = "#b05a1a";
    g.fillText("TIDAK BERCABANG", 650, 340);
    g.fillStyle = "#ffd21f";
    g.fillRect(360, 430, 580, 130);
    g.strokeStyle = "#2e5a2e";
    g.lineWidth = 6;
    g.strokeRect(360, 430, 580, 130);
    g.fillStyle = "#2e5a2e";
    g.font = "900 46px 'DejaVu Sans', sans-serif";
    g.fillText("TULANG TENGAH → TEPI", 650, 497);
  });
}

// Papan diagram LAYAR (adegan 7): daun lebar = layar kapal.
function layarTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#fdf6d8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#3d5a2e";
    g.lineWidth = 10;
    g.strokeRect(12, 12, w - 24, h - 24);
    // gambar layar kapal: segitiga putih + tiang + ombak
    g.fillStyle = "#f2f2f2";
    g.strokeStyle = "#2e5a2e";
    g.lineWidth = 6;
    g.beginPath();
    g.moveTo(200, 140);
    g.lineTo(200, 470);
    g.lineTo(330, 470);
    g.closePath();
    g.fill();
    g.stroke();
    g.strokeStyle = "#1a5a8a";
    g.lineWidth = 8;
    g.beginPath();
    for (let x = 100; x <= 330; x += 30) {
      g.moveTo(x, 500);
      g.quadraticCurveTo(x + 15, 480, x + 30, 500);
    }
    g.stroke();
    g.fillStyle = "#2e5a2e";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 92px 'DejaVu Sans', sans-serif";
    g.fillText("DAUN = LAYAR", 650, 110);
    g.font = "900 58px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#1a5a8a";
    g.fillText("ANGIN KENCANG →", 650, 250);
    g.fillStyle = "#b05a1a";
    g.fillText("POHON TUMBANG", 650, 340);
    g.fillStyle = "#ffd21f";
    g.fillRect(360, 430, 580, 130);
    g.strokeStyle = "#2e5a2e";
    g.lineWidth = 6;
    g.strokeRect(360, 430, 580, 130);
    g.fillStyle = "#2e5a2e";
    g.font = "900 46px 'DejaVu Sans', sans-serif";
    g.fillText("ROBEK = ANGIN LOLOS", 650, 497);
  });
}

// Papan diagram SEGMEN (adegan 8): robekan membagi daun jadi segmen.
function diagramSegmenTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#fdf6d8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#3d5a2e";
    g.lineWidth = 10;
    g.strokeRect(12, 12, w - 24, h - 24);
    // gambar daun tersegmentasi: elips hijau + garis robek vertikal
    g.fillStyle = "#4a8a3c";
    g.beginPath();
    g.ellipse(200, 300, 90, 180, 0.15, 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = "#fdf6d8";
    g.lineWidth = 10;
    for (let i = 0; i < 5; i++) {
      const y = 180 + i * 60;
      g.beginPath();
      g.moveTo(130, y);
      g.lineTo(270, y);
      g.stroke();
    }
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 8;
    g.beginPath();
    g.moveTo(200, 125);
    g.lineTo(200, 475);
    g.stroke();
    g.fillStyle = "#2e5a2e";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 78px 'DejaVu Sans', sans-serif";
    g.fillText("SEGMENT-SEGMENT", 600, 110);
    g.font = "900 58px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#1a5a8a";
    g.fillText("SEPERTI ANAK DAUN", 650, 250);
    g.fillStyle = "#b05a1a";
    g.fillText("ANGIN LOLOS", 650, 340);
    g.fillStyle = "#ffd21f";
    g.fillRect(360, 430, 580, 130);
    g.strokeStyle = "#2e5a2e";
    g.lineWidth = 6;
    g.strokeRect(360, 430, 580, 130);
    g.fillStyle = "#2e5a2e";
    g.font = "900 46px 'DejaVu Sans', sans-serif";
    g.fillText("DAUN TETAP HIDUP", 650, 497);
  });
}

// ---------------------------------------------------------------- karakter
// SARI: anak 9 thn, kaos merah muda + celana pendek biru, skala 0,75.
// PAK DARMA: petani pisang 55 thn, kemeja batik hijau, sarung gelap,
// rambut + kumis abu-abu, stout, caping kerucut 3D (pola Dec04_0700).
const SARI_OUTFIT: Outfit = { jacket: "#e85a7a", pants: "#3b5b9a", boots: "#4a3426", hat: "hair", hair: "#1a1512", build: "kid" };
const DARMA_OUTFIT: Outfit = { jacket: "#4a7a3a", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#8a8a8a", moustache: "#8a8a8a", build: "stout" };
const SEED: Record<string, number> = { sari: 7, darma: 21 };
// Kick 7 frame di awal adegan 7 (twist, 53,34 dtk) dan adegan 10
// (spektakuler, 83,46 dtk).
const KICKS: Kick[] = [[53.34, 0.5], [83.46, 0.6]];

// ---------------------------------------------------------------- daun pisang
// Daun pisang HERO: tulang tengah (midrib, id 9) + 8 segmen per sisi.
// Segmen = strip tipis yang bisa MENYEBAR + TERKULAI saat robek:
// torn 0 = utuh (segmen rapat, datar), torn 1 = robek penuh (celah +
// terkulai bervariasi per segmen). Angin (wind 0..1) menambah sebaran
// + memuntir tangkai (rotasi Y daun).
type LeafSeg = { mesh: THREE.Mesh; side: number; droop: number; spread: number; z0: number; zShift: number };
type HeroLeaf = {
  group: THREE.Group;
  baseRotY: number;
  baseTilt: number;
  segs: LeafSeg[];
};
const LEAF_LEN = 2.2;

function buildHeroLeaf(seed: number): HeroLeaf {
  const group = new THREE.Group();
  const leafRnd = mulberry32(20261207 + seed * 97);
  // tangkai daun (petiole): lentur, memuntir mengikuti angin
  const petiole = mesh(new THREE.CylinderGeometry(0.035, 0.05, 0.5, 8), std(0x7a9a4a, 0.9));
  petiole.rotation.x = Math.PI / 2 - 0.15;
  petiole.position.set(0, 0.02, -0.2);
  group.add(petiole);
  // tulang tengah (midrib): TIPIS + hijau daun (r1: midrib 0,035 pucat
  // mendominasi, daun terbaca seperti kipas bambu — bukan daun pisang)
  const midrib = mesh(new THREE.CylinderGeometry(0.018, 0.025, LEAF_LEN, 8), std(0x8ab84a, 0.9));
  midrib.rotation.x = Math.PI / 2;
  midrib.position.set(0, 0, LEAF_LEN / 2);
  group.add(midrib);
  const segs: LeafSeg[] = [];
  // r1: segmen 0,36x0,26 terlalu kecil/gelap — daun terurai jadi strip.
  // r2: segmen 0,52x0,34 (tumpang tindih 0,12), hijau lebih terang,
  // supaya daun terbaca sebagai SATU helai daun pisang yang robek.
  const segGeo = new THREE.PlaneGeometry(0.52, 0.34);
  for (let i = 0; i < 8; i++) {
    for (const side of [-1, 1]) {
      const m = new THREE.Mesh(
        segGeo,
        new THREE.MeshStandardMaterial({
          color: i % 2 ? 0x55a03f : 0x4a8a3c, roughness: 0.85, side: THREE.DoubleSide,
        }),
      );
      // segmen ke-i: z 0,25..2,05; makin ke ujung makin sempit (daun meruncing)
      const z = 0.28 + i * 0.22;
      const taper = 1 - (i / 8) * 0.45;
      m.scale.set(taper, 1, 1);
      m.rotation.x = -Math.PI / 2;
      m.position.set(side * 0.27 * taper, 0, z);
      group.add(m);
      segs.push({
        mesh: m, side,
        droop: 0.15 + leafRnd() * 0.45, // sudut terkulai saat robek (rad)
        spread: 0.04 + leafRnd() * 0.08, // celah antar segmen saat robek (m)
        z0: z, zShift: (i % 2 ? 1 : -1) * (0.03 + leafRnd() * 0.05),
      });
    }
  }
  return { group, baseRotY: 0, baseTilt: 0, segs };
}

function applyLeafTorn(leaf: HeroLeaf, torn: number, wind: number) {
  // segmen: robek -> terkulai (rotasi Z per sisi) + celah (geser Z) +
  // ujung sedikit menekuk ke bawah (rotasi X).
  for (const s of leaf.segs) {
    const m = s.mesh;
    m.rotation.z = s.side * (0.02 + torn * s.droop + wind * 0.12);
    m.rotation.x = -Math.PI / 2 - torn * 0.08 - wind * 0.05;
    m.position.y = -torn * s.droop * 0.12 - wind * 0.04;
    m.position.z = s.z0 + torn * s.zShift;
  }
  // tangkai memuntir mengikuti angin (id: petiole lentur memuntir)
  leaf.group.rotation.y = leaf.baseRotY + wind * 0.22 * (leaf.baseRotY > 0 ? 1 : -1);
  leaf.group.rotation.x = leaf.baseTilt + wind * 0.08;
}

function buildBananaPlant(seed: number, hero: boolean): { group: THREE.Group; heroLeaves: HeroLeaf[] } {
  const g = new THREE.Group();
  const trunk = mesh(new THREE.CylinderGeometry(0.16, 0.2, 2.2, 10), std(0x7a9a4a, 0.9));
  trunk.position.y = 1.1;
  g.add(trunk);
  const heroLeaves: HeroLeaf[] = [];
  if (hero) {
    // 5 daun HERO tersegmentasi (robek mengikuti urat)
    const angles = [0.3, 1.2, 2.2, 3.6, 5.0];
    for (let i = 0; i < 5; i++) {
      const leaf = buildHeroLeaf(i + 1);
      leaf.baseRotY = angles[i];
      leaf.baseTilt = 0.38 + (i % 3) * 0.12;
      leaf.group.position.set(0, 2.3, 0);
      leaf.group.scale.setScalar(0.85 + (i % 3) * 0.12);
      leaf.group.rotation.y = angles[i];
      leaf.group.rotation.x = leaf.baseTilt;
      g.add(leaf.group);
      heroLeaves.push(leaf);
    }
  } else {
    // daun latar: elips pipih utuh (pola Dec06), 7 daun lebih rimbun
    for (let i = 0; i < 7; i++) {
      const a = (i / 7) * Math.PI * 2 + seed;
      const leaf = outlined(new THREE.SphereGeometry(1, 14, 10), std(0x4a8a3c, 0.85), 1.03);
      leaf.scale.set(0.32, 0.05, 1.45);
      leaf.position.set(Math.cos(a) * 0.9, 2.4, Math.sin(a) * 0.9);
      leaf.rotation.y = -a;
      leaf.rotation.x = 0.55;
      g.add(leaf);
    }
  }
  // ATURAN 1 Des id 14: tandan pisang — buah melengkung ke atas dari
  // tangkai, kuning kehijauan, seperti pisang asli.
  const stalk = mesh(new THREE.CylinderGeometry(0.03, 0.045, 0.32, 6), std(0x6a8a3a, 0.9));
  stalk.position.set(0, 2.08, 0);
  g.add(stalk);
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2 + 0.3;
    const fruit = mesh(new THREE.TorusGeometry(0.17, 0.05, 8, 12, 2.1), std(i % 2 ? 0xe8d840 : 0xd8c832, 0.9));
    fruit.position.set(Math.cos(a) * 0.2, 2.0, Math.sin(a) * 0.2);
    fruit.rotation.y = -a;
    fruit.rotation.z = -Math.PI / 2 - 0.35;
    g.add(fruit);
  }
  return { group: g, heroLeaves };
}

// ---------------------------------------------------------------- props
function buildSaung(): THREE.Group {
  // saung petani: tiang kayu + dinding bata (id 4) + lantai + atap jerami
  const g = new THREE.Group();
  const floor = mesh(new THREE.BoxGeometry(2.4, 0.12, 2.0), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 1 }));
  floor.position.y = 0.35;
  g.add(floor);
  // dinding bata rendah di sisi belakang (tekstur bata + gradasi, id 4)
  const wall = mesh(new THREE.BoxGeometry(2.4, 1.1, 0.12), new THREE.MeshStandardMaterial({ map: brickTexture(), roughness: 1 }));
  wall.position.set(0, 0.9, -0.95);
  g.add(wall);
  for (const [x, z] of [[-1.1, -0.9], [1.1, -0.9], [-1.1, 0.9], [1.1, 0.9]] as const) {
    const post = mesh(new THREE.CylinderGeometry(0.07, 0.08, 2.2, 8), std(0x5d4128));
    post.position.set(x, 1.1, z);
    g.add(post);
  }
  const roofMat = new THREE.MeshStandardMaterial({ map: strawTexture(), roughness: 1 });
  for (const s of [-1, 1]) {
    const slab = mesh(new THREE.BoxGeometry(3.0, 0.08, 1.5), roofMat);
    slab.position.set(0, 2.55, s * 0.6);
    slab.rotation.x = s * 0.5;
    g.add(slab);
  }
  const ridge = mesh(new THREE.BoxGeometry(3.0, 0.1, 0.18), std(0x8a6a2a));
  ridge.position.set(0, 2.85, 0);
  g.add(ridge);
  const bench = mesh(new THREE.BoxGeometry(1.2, 0.08, 0.4), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 1 }));
  bench.position.set(0, 0.55, 0.4);
  g.add(bench);
  // keranjang pisang di dalam saung
  const basket = mesh(new THREE.CylinderGeometry(0.32, 0.26, 0.3, 12), std(0xa87f4a, 1));
  basket.position.set(0.7, 0.55, -0.4);
  g.add(basket);
  return g;
}

function buildSign(): THREE.Group {
  const g = new THREE.Group();
  for (const x of [-1.35, 1.35]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 2.0, 10), std(0x5d4128));
    post.position.set(x, 1.0, -0.1);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(3.0, 1.1, 0.08), std(0x4a2e18));
  frame.position.set(0, 1.75, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(2.9, 1.0),
    new THREE.MeshStandardMaterial({ map: signTexture(), roughness: 0.85 })
  );
  board.position.set(0, 1.75, 0.05);
  g.add(board);
  return g;
}

function buildDiagram(tex: THREE.CanvasTexture): THREE.Group {
  // papan diagram 3,4 x 2,0 m (pola Dec06 yang terverifikasi terbaca)
  const g = new THREE.Group();
  for (const x of [-1.55, 1.55]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 2.2, 10), std(0x5d4128));
    post.position.set(x, 1.1, -0.1);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(3.6, 2.2, 0.1), std(0x4a2e18));
  frame.position.set(0, 1.6, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(3.4, 2.0),
    new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 })
  );
  board.position.set(0, 1.6, 0.06);
  g.add(board);
  return g;
}

function buildCoconutTree(seed: number): THREE.Group {
  const g = new THREE.Group();
  const trunk = mesh(new THREE.CylinderGeometry(0.14, 0.22, 4.2, 10), std(0x6a4a2e, 1));
  trunk.position.y = 2.1;
  trunk.rotation.z = 0.06;
  g.add(trunk);
  // pelepah kelapa: 10 pelepah, panjang + sempit + terkulai (pola Dec06)
  for (let i = 0; i < 10; i++) {
    const a = (i / 10) * Math.PI * 2 + seed;
    const frond = outlined(new THREE.SphereGeometry(1, 12, 8), std(i % 2 ? 0x3a7a35 : 0x2f6b2f, 0.9), 1.03);
    frond.scale.set(0.26, 0.06, 1.25);
    frond.position.set(Math.cos(a) * 0.85, 4.25 - (i % 2) * 0.12, Math.sin(a) * 0.85);
    frond.rotation.y = -a;
    frond.rotation.x = 0.45;
    g.add(frond);
  }
  // ATURAN 1 Des id 14: kelapa LONJONG seperti buah asli
  for (let i = 0; i < 3; i++) {
    const nut = mesh(new THREE.SphereGeometry(0.14, 10, 8), std(0x7a5a30, 0.9));
    nut.scale.set(1, 1.3, 1);
    nut.rotation.z = (i - 1) * 0.12;
    nut.position.set(0.2 - i * 0.2, 4.0, 0.15);
    g.add(nut);
  }
  return g;
}

function buildPagarBambu(): THREE.Group {
  // pagar bambu di tepi kebun (belakang + sisi kiri/kanan): tiang tegak
  // MENYENTUH tanah + 2 bilah horizontal tersambung utuh. Tekstur bambu
  // membawa ruas gelap (id 7: bambu berdetail ruas).
  const g = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ map: bambooTexture(), roughness: 0.9 });
  const addRun = (x0: number, z0: number, x1: number, z1: number) => {
    const dx = x1 - x0, dz = z1 - z0;
    const len = Math.hypot(dx, dz);
    const n = Math.max(2, Math.round(len / 1.5) + 1);
    const ang = Math.atan2(dx, dz);
    for (let i = 0; i < n; i++) {
      const t = i / (n - 1);
      const post = mesh(new THREE.CylinderGeometry(0.06, 0.07, 1.4, 8), mat);
      post.position.set(x0 + dx * t, 0.7, z0 + dz * t);
      g.add(post);
    }
    for (const y of [0.55, 1.05]) {
      const rail = mesh(new THREE.CylinderGeometry(0.05, 0.05, len, 8), mat);
      rail.position.set((x0 + x1) / 2, y, (z0 + z1) / 2);
      rail.rotation.order = "YXZ";
      rail.rotation.y = ang;
      rail.rotation.x = Math.PI / 2;
      g.add(rail);
    }
  };
  addRun(-9, -6.5, 9, -6.5);
  addRun(-9, -6.5, -9, 2.0);
  addRun(9, -6.5, 9, 2.0);
  return g;
}

// ---------------------------------------------------------------- dunia
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
  sunDisc: number; sunDiscOp: number;
  sunPos: [number, number, number]; sunDiscPos: [number, number, number]; sunDiscScale: number;
  cloudOp: number;
};
const LIGHTS: Record<string, LightParams> = {
  pagi: { bg: 0xf2d8a0, hemi: 0xfff0d0, hemiGround: 0x5a4a30, hemiInt: 1.3, sun: 0xffdf90, sunInt: 1.6, amb: 0xc0a880, ambInt: 0.55, sunDisc: 0xffd970, sunDiscOp: 0.95, sunPos: [8, 6, 2], sunDiscPos: [7, 4.5, -13.5], sunDiscScale: 1.4, cloudOp: 0.85 },
  malam: { bg: 0x1a2a4a, hemi: 0x8aa0c0, hemiGround: 0x1a2030, hemiInt: 1.25, sun: 0xaac0e0, sunInt: 1.0, amb: 0x4a5a7a, ambInt: 0.75, sunDisc: 0xe8eefc, sunDiscOp: 1.0, sunPos: [-4, 8, 3], sunDiscPos: [-5, 8.0, -13.5], sunDiscScale: 1.3, cloudOp: 0.35 },
  siang: { bg: 0x9fd8f0, hemi: 0xffffff, hemiGround: 0x4a5a3a, hemiInt: 1.4, sun: 0xffffff, sunInt: 1.9, amb: 0xaac0d0, ambInt: 0.5, sunDisc: 0xfff8d0, sunDiscOp: 1.0, sunPos: [2, 12, 3], sunDiscPos: [2, 9.5, -13.5], sunDiscScale: 1.0, cloudOp: 0.85 },
  sore: { bg: 0xe8b078, hemi: 0xffe0b0, hemiGround: 0x5a4028, hemiInt: 1.25, sun: 0xffc070, sunInt: 1.6, amb: 0xb09070, ambInt: 0.55, sunDisc: 0xffb050, sunDiscOp: 0.95, sunPos: [-8, 6, 2], sunDiscPos: [-7, 4.5, -13.5], sunDiscScale: 1.4, cloudOp: 0.85 },
  hangat: { bg: 0xe8c890, hemi: 0xfff4e0, hemiGround: 0x5a5a3a, hemiInt: 1.25, sun: 0xffe8b0, sunInt: 1.5, amb: 0xa8b0a0, ambInt: 0.5, sunDisc: 0xffe9b0, sunDiscOp: 0.9, sunPos: [6, 8, 3], sunDiscPos: [5.5, 5.5, -13.5], sunDiscScale: 1.0, cloudOp: 0.85 },
};

// Rumput HELAI DEMI HELAI: bilah segitiga ramping individu (BUKAN kerucut
// hijau) — bentuk rumput asli, hijau terang jenuh palet RibutApaSih.
const BLADE_GEO = (() => {
  const shape = new THREE.Shape();
  shape.moveTo(-0.025, 0);
  shape.lineTo(0.025, 0);
  shape.lineTo(0, 1);
  shape.closePath();
  return new THREE.ShapeGeometry(shape, 4);
})();

type Blade = { mesh: THREE.Mesh; baseTilt: number; phase: number };

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  sunDisc: THREE.Mesh;
  clouds: THREE.Mesh[];
  sign: THREE.Group;
  diagramUrat: THREE.Group;
  layar: THREE.Group;
  diagramSegmen: THREE.Group;
  heroLeaves: HeroLeaf[];
  blades: Blade[];
  windStreaks: THREE.Mesh[];
  flyLeaves: THREE.Mesh[];
  ripples: THREE.Mesh[];
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xfff0d0, 0x5a4a30, 1.3);
  const sun = new THREE.DirectionalLight(0xffdf90, 1.6);
  sun.position.set(8, 6, 2);
  const amb = new THREE.AmbientLight(0xc0a880, 0.55);
  root.add(hemi, sun, amb);
  // matahari / bulan di langit (warna + posisi diatur per cahaya)
  const sunDisc = mesh(
    new THREE.CircleGeometry(1.1, 32),
    new THREE.MeshBasicMaterial({ color: 0xffd970, transparent: true, opacity: 0.95, fog: false })
  );
  sunDisc.position.set(7, 4.5, -13.5);
  sunDisc.scale.setScalar(1.4);
  root.add(sunDisc);
  // awan (4 gumpalan putih pipih) — opacity diredupkan di malam hari
  const clouds: THREE.Mesh[] = [];
  for (const [x, y, z, s] of [[-6, 7.5, -12, 1.6], [-1, 8.5, -13, 2.0], [4, 7.0, -12.5, 1.4], [8, 8.0, -12, 1.8]] as const) {
    const cloud = mesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.85, fog: false }));
    cloud.scale.set(s, s * 0.35, s * 0.6);
    cloud.position.set(x, y, z);
    root.add(cloud);
    clouds.push(cloud);
  }
  // bukit hijau di kejauhan (bg)
  for (const [x, z, s, c] of [[-8, -13, 4.5, 0x6a8a5a], [2, -14, 5.5, 0x5a7a4e], [10, -13, 4.0, 0x6a8a5a]] as const) {
    const hill = mesh(new THREE.SphereGeometry(1, 20, 12), std(c, 1));
    hill.scale.set(s, s * 0.35, s * 0.5);
    hill.position.set(x, 0, z);
    root.add(hill);
  }

  // tanah kebun berumput (fg) + jalan setapak tanah kering
  const tex = grassTexture();
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  const ground = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  root.add(ground);
  const path = mesh(new THREE.PlaneGeometry(2.2, 9), new THREE.MeshStandardMaterial({ map: soilTexture(), roughness: 1 }));
  path.rotation.x = -Math.PI / 2;
  path.position.set(3.0, 0.015, 2.0);
  root.add(path);

  // parit irigasi (id 10: air BENING, kerikil + daun di dasar; id 7: riak)
  const parit = new THREE.Group();
  const bed = mesh(new THREE.PlaneGeometry(7, 0.7), std(0x6a5a42, 1));
  bed.rotation.x = -Math.PI / 2;
  bed.position.set(-2.5, 0.01, 3.8);
  parit.add(bed);
  for (let i = 0; i < 16; i++) {
    const px = -5.5 + rnd() * 6;
    const pz = 3.5 + rnd() * 0.6;
    const peb = mesh(new THREE.SphereGeometry(0.05 + rnd() * 0.05, 8, 6), std(i % 2 ? 0x8a8a80 : 0x6a6a60, 1));
    peb.scale.y = 0.5;
    peb.position.set(px, 0.02, pz);
    parit.add(peb);
  }
  const water = mesh(
    new THREE.PlaneGeometry(7, 0.7),
    new THREE.MeshStandardMaterial({ color: 0x5a8a7a, transparent: true, opacity: 0.4, roughness: 0.15 })
  );
  water.rotation.x = -Math.PI / 2;
  water.position.set(-2.5, 0.05, 3.8);
  parit.add(water);
  const ripples: THREE.Mesh[] = [];
  for (let i = 0; i < 2; i++) {
    const ring = mesh(
      new THREE.TorusGeometry(0.16 + i * 0.05, 0.012, 6, 24),
      new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.18 })
    );
    ring.rotation.x = -Math.PI / 2;
    ring.position.set(-4 + i * 3.0, 0.06, 3.8);
    parit.add(ring);
    ripples.push(ring);
  }
  root.add(parit);

  // pagar bambu di tepi kebun
  root.add(buildPagarBambu());

  // saung (bg kanan) + papan nama (kiri) + papan diagram (tengah belakang)
  const saung = buildSaung();
  saung.position.set(5.0, 0, -5.0);
  saung.rotation.y = -0.25;
  root.add(saung);
  const sign = buildSign();
  sign.position.set(1.5, 0, -3.4);
  sign.rotation.y = -0.1;
  root.add(sign);
  const diagramUrat = buildDiagram(diagramUratTexture());
  diagramUrat.position.set(1.2, 0, -3.8);
  root.add(diagramUrat);
  const layar = buildDiagram(layarTexture());
  layar.position.set(1.2, 0, -3.8);
  root.add(layar);
  const diagramSegmen = buildDiagram(diagramSegmenTexture());
  diagramSegmen.position.set(1.2, 0, -3.8);
  root.add(diagramSegmen);

  // rumpun pisang: HERO (tersegmentasi, robek mengikuti urat) + latar
  const hero = buildBananaPlant(1, true);
  hero.group.position.set(-2.8, 0, -1.2);
  root.add(hero.group);
  const banana2 = buildBananaPlant(2, false);
  banana2.group.position.set(6.0, 0, -4.0);
  root.add(banana2.group);
  const banana3 = buildBananaPlant(3, false);
  banana3.group.position.set(-6.0, 0, -3.5);
  root.add(banana3.group);
  const sucker = buildBananaPlant(4, false);
  sucker.group.position.set(4.5, 0, -3.5);
  sucker.group.scale.setScalar(0.55);
  root.add(sucker.group);
  const sucker2 = buildBananaPlant(5, false);
  sucker2.group.position.set(-5.0, 0, 2.5);
  sucker2.group.scale.setScalar(0.5);
  root.add(sucker2.group);

  // pohon kelapa (bg)
  const coco1 = buildCoconutTree(1);
  coco1.position.set(-6.5, 0, -4.0);
  root.add(coco1);
  const coco2 = buildCoconutTree(3);
  coco2.position.set(6.8, 0, -3.0);
  root.add(coco2);
  const coco3 = buildCoconutTree(5);
  coco3.position.set(-7.5, 0, 1.5);
  coco3.scale.setScalar(0.9);
  root.add(coco3);
  // semak + bunga liar (id 16: bunga di halaman)
  for (const [x, z, s, c] of [[-6.2, -0.5, 0.6, 0x3a7a35], [5.8, -1.0, 0.65, 0x2f6b2f], [-5.4, 3.0, 0.5, 0x4a8a44], [5.2, 3.2, 0.55, 0x558f42]] as const) {
    const bush = outlined(new THREE.SphereGeometry(s, 16, 12), std(c, 0.9), 1.04);
    bush.position.set(x, s * 0.55, z);
    root.add(bush);
  }
  const flowerCols = [0xe85a7a, 0xffd21f, 0xffffff, 0xe87a3a];
  for (let i = 0; i < 12; i++) {
    const fx = -5 + rnd() * 10;
    const fz = -1 + rnd() * 4;
    const stem = mesh(new THREE.CylinderGeometry(0.015, 0.02, 0.3, 6), std(0x4a7a34, 0.9));
    stem.position.set(fx, 0.15, fz);
    root.add(stem);
    const bloom = mesh(new THREE.SphereGeometry(0.06, 8, 6), std(flowerCols[i % flowerCols.length], 0.8));
    bloom.position.set(fx, 0.32, fz);
    root.add(bloom);
  }

  // RUMPUT HELAI DEMI HELAI (bilah individu ramping, BUKAN kerucut):
  // 70 helai, hijau terang jenuh palet RibutApaSih, tinggi 0,25-0,45 m.
  // Helai TIDAK BOLEH tumbuh < 1,0 m dari kaki karakter (pola Dec06).
  const CHAR_SPOTS: ReadonlyArray<readonly [number, number]> = [
    [-1.2, 0.6], [-1.0, 0.5], [-1.4, 0.8], [-0.8, 0.4], [-0.6, 0.4],
    [-1.6, 0.2], [-1.2, 0.5], [-1.0, 0.5], [-1.3, 0.6], [-1.6, -0.4],
    [0.2, 0.6],
    [2.2, -0.8], [2.0, -0.8], [2.2, -0.6], [2.4, -0.9], [1.9, -0.8],
    [1.9, -0.9], [2.0, -0.9], [2.1, -0.7], [1.6, -1.0],
  ];
  const blades: Blade[] = [];
  const rndBlade = mulberry32(20261208);
  for (let i = 0; i < 70; i++) {
    const gx = -6.5 + rndBlade() * 13;
    const gz = -1.0 + rndBlade() * 6.2;
    const h = 0.25 + rndBlade() * 0.2;
    if (CHAR_SPOTS.some(([cx, cz]) => Math.hypot(gx - cx, gz - cz) < 1.0)) continue;
    const mat = new THREE.MeshStandardMaterial({
      color: i % 2 ? 0x46a832 : 0x5cbf3a, roughness: 0.9, side: THREE.DoubleSide,
    });
    const blade = mesh(BLADE_GEO, mat);
    blade.scale.set(1, h, 1);
    blade.position.set(gx, 0, gz);
    const tilt = (rndBlade() - 0.5) * 0.3;
    blade.rotation.z = tilt;
    blade.rotation.y = rndBlade() * Math.PI;
    root.add(blade);
    blades.push({ mesh: blade, baseTilt: tilt, phase: rndBlade() * Math.PI * 2 });
  }

  // garis angin (streak putih tembus pandang) — adegan 7 ringan, 10 kuat
  const windStreaks: THREE.Mesh[] = [];
  for (let i = 0; i < 10; i++) {
    const streak = mesh(
      new THREE.PlaneGeometry(0.9, 0.05),
      new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false })
    );
    streak.position.set(0, 1.5 + (i % 4) * 0.5, -3 + (i % 5) * 1.2);
    root.add(streak);
    windStreaks.push(streak);
  }
  // daun kering beterbangan — adegan 10 saja
  const flyLeaves: THREE.Mesh[] = [];
  for (let i = 0; i < 8; i++) {
    const fl = mesh(
      new THREE.PlaneGeometry(0.22, 0.14),
      new THREE.MeshStandardMaterial({ color: i % 2 ? 0xc8a452 : 0xa87f4a, roughness: 0.9, side: THREE.DoubleSide })
    );
    root.add(fl);
    flyLeaves.push(fl);
  }

  return { root, hemi, sun, amb, sunDisc, clouds, sign, diagramUrat, layar, diagramSegmen, heroLeaves: hero.heroLeaves, blades, windStreaks, flyLeaves, ripples };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xf2d8a0);
  private sari: RianChar;
  private darma: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;
  private dummy = new THREE.Object3D();

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);
    this.sari = new RianChar(SARI_OUTFIT, 7);
    this.darma = new RianChar(DARMA_OUTFIT, 21);
    root.add(this.sari.group, this.darma.group);
    // caping Pak Darma: kerucut jerami + tepian — anak dari grup karakter
    // (pola Dec04_0700 Pak Jono / Dec06 Kakek Karso), ikut menghadap kamera.
    const caping = new THREE.Group();
    const cone = mesh(new THREE.ConeGeometry(0.37, 0.26, 20), std(0xd8b25a, 0.9));
    cone.position.y = 0.13;
    caping.add(cone);
    const rim = mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.03, 20), std(0xb8923f, 0.9));
    rim.position.y = 0.0;
    caping.add(rim);
    const knob = mesh(new THREE.SphereGeometry(0.045, 10, 8), std(0x8a6a2a, 0.9));
    knob.position.y = 0.27;
    caping.add(knob);
    caping.position.y = 1.68; // puncak kepala (RIAN_HEAD_Y 1,44 + radius ~0,26)
    this.darma.group.add(caping);
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "sari": return this.sari;
      case "darma": return this.darma;
      default: return null;
    }
  }

  private setLight(kind: string) {
    const W = this.dunia;
    const A = LIGHTS[kind] ?? LIGHTS.pagi;
    this.background.set(A.bg);
    W.hemi.color.set(A.hemi);
    W.hemi.groundColor.set(A.hemiGround);
    W.hemi.intensity = A.hemiInt;
    W.sun.color.set(A.sun);
    W.sun.intensity = A.sunInt;
    W.sun.position.set(...A.sunPos);
    W.amb.color.set(A.amb);
    W.amb.intensity = A.ambInt;
    (W.sunDisc.material as THREE.MeshBasicMaterial).color.set(A.sunDisc);
    (W.sunDisc.material as THREE.MeshBasicMaterial).opacity = A.sunDiscOp;
    W.sunDisc.position.set(...A.sunDiscPos);
    W.sunDisc.scale.setScalar(A.sunDiscScale);
    for (const c of W.clouds) (c.material as THREE.MeshBasicMaterial).opacity = A.cloudOp;
  }

  /** Robekan + angin per adegan. torn 0 = daun utuh (adegan 2, semalam),
   *  1 = robek penuh; adegan 10 robekan MELEBAR mengikuti u (angin).
   *  wind 0 = tenang, 1 = angin kencang. */
  private tornWind(sceneId: number, u: number): { torn: number; wind: number } {
    if (sceneId === 2) return { torn: 0, wind: 0.05 };
    if (sceneId === 7) return { torn: 1, wind: 0.35 };
    if (sceneId === 10) return { torn: 0.4 + 0.6 * u, wind: 0.2 + 0.8 * u };
    return { torn: 1, wind: 0.08 };
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    this.setLight(scene.light);

    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // driveCam DULU, baru karakter: faceCamera memakai cam.position.
    driveCam(cam, plan, t, f, KICKS);

    for (const c of [this.sari, this.darma]) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      c.group.scale.setScalar(spec.scale ?? 1);
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY;
      c.faceCamera(cam.position);
    }

    // ---- DAUN PISANG HERO: robekan + angin ----
    const { torn, wind } = this.tornWind(sceneId, u);
    for (const leaf of this.dunia.heroLeaves) applyLeafTorn(leaf, torn, wind);

    // ---- rumput helai bergoyang mengikuti angin (id 5, dunia saja) ----
    for (const b of this.dunia.blades) {
      b.mesh.rotation.z = b.baseTilt + wind * 0.12 * Math.sin(f * 0.3 + b.phase);
    }

    // ---- garis angin + daun kering beterbangan ----
    const showWind = sceneId === 7 || sceneId === 10;
    for (let i = 0; i < this.dunia.windStreaks.length; i++) {
      const s = this.dunia.windStreaks[i];
      s.visible = showWind;
      if (showWind) {
        // melintas dari barat (-x) ke timur (+x), deterministik dari u
        const x = -8 + ((u * 14 + i * 1.7) % 16);
        s.position.set(x, 1.5 + (i % 4) * 0.5, -3 + (i % 5) * 1.2);
        (s.material as THREE.MeshBasicMaterial).opacity = sceneId === 10 ? 0.4 : 0.2;
      }
    }
    for (let i = 0; i < this.dunia.flyLeaves.length; i++) {
      const fl = this.dunia.flyLeaves[i];
      fl.visible = sceneId === 10;
      if (sceneId === 10) {
        const x = -7 + ((u * 10 + i * 2.3) % 14);
        const y = 1 + ((i * 0.7 + u * 2) % 2);
        fl.position.set(x, y, -2 + (i % 4) * 1.1);
        fl.rotation.set(u * 6 + i, i * 0.8, u * 4);
      }
    }

    // ---- riak parit (id 7): denyut halus deterministik ----
    for (let i = 0; i < this.dunia.ripples.length; i++) {
      const r = this.dunia.ripples[i];
      const k = 1 + 0.08 * Math.sin(f * 0.05 + i * 1.3);
      r.scale.setScalar(k);
    }

    // ---- props per adegan ----
    this.dunia.sign.visible = scene.prop === "papan";
    this.dunia.diagramUrat.visible = scene.prop === "diagramUrat";
    this.dunia.layar.visible = scene.prop === "layar";
    this.dunia.diagramSegmen.visible = scene.prop === "diagramSegmen";

    void this.lastScene;
    this.lastScene = sceneId;
    void TOTAL;
    void this.dummy;
  }
}
