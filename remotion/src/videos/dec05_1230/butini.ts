// Dec05_1230 — halaman rumah Mbah Sari, SIANG TERIK sepanjang video.
// Satu zona (x=0): rumah di belakang (dinding depan z -2,2; atap genteng
// bubung y 3,7 z -3,7, lis y 2,55 z -1,4); halaman tanah z -1..4,6;
// pagar bambu z 4,6; jalan tanah z 5,2..7; sawah di seberang jalan
// (z 7,4..9,8, padi setinggi ~1 m, pucuknya tampak di atas pagar dari
// kamera yang melihat ke arah gerbang); bangku kayu (-3,6, 0, 1,2),
// pot tanaman di teras, sapu lidi bersandar (-4,2, 0, -1,9),
// pohon mangga (5,0, -1,0), pohon pisang (-6,5, 0,5).
// SARANG SEMUT di (-2,6, 0, -0,4) — gundukan tanah + lubang;
// GULA BATU di (1,2, 0, 2,0) — kubus putih; JALUR SEMUT melengkung
// sarang -> gula batu (CatmullRom): (-2,6,-0,4) (-1,6,0,1) (-0,4,0,6)
// (0,5,1,2) (1,0,1,7) (1,2,2,0). 26 semut berbaris dua arah di jalur;
// tabung cahaya keemasan di sepanjang jalur (glow per adegan, penuh di
// adegan 13) + 16 partikel kilau (adegan 13-14).
// SAPU LIDI: bersandar di dinding rumah, kecuali adegan 7 — Dimas menyapu
// jalur (sapu bergerak pose-to-pose, semut bubar menjauhi jalur).
// PAPAN FEROMON (adegan 8) + PAPAN ILMUWAN (adegan 11) di (-1,4, 0, 0,7).
// Karakter: DIMAS (10 tahun, RianChar build kid, kaos oranye, topi merah)
// + MBAH SARI (65 tahun, RianChar build adult, kebaya pink, rambut abu-abu).
// Gerakan pose-to-pose tegas dan cepat (poseOpts: transisi 30% awal shot,
// tahan 70%) — TANPA sway/drift sinus lambat. JANGAN pakai Math.random()
// di tekstur — seeded PRNG mulberry32.
// Kamera: planShots lokal (butini.ts) — 2 shot per adegan, hard cut di 50%,
// shot ke-2 dipilih yang aman via shotRisky; kalau semua berisiko, tetap
// di shot 1. driveCam DULU, baru karakter faceCamera.
import * as THREE from "three";
import { STORY, FPS, SCENE_STARTS, SCENE_FRAMES, TOTAL, type SceneDef } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { driveCam, shotRisky, type Kick, type ShotPlan } from "../nov30_rian/rianCam";
import { type Outfit } from "../rian/toon";

export const BUTINI_FPS = FPS;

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

function groundTexture(): THREE.CanvasTexture {
  // halaman tanah desa siang terik: cokelat-tanah + bercak rumput hijau di tepi
  const rnd = mulberry32(20261205);
  return canvasTex(1024, 768, (g, w, h) => {
    g.fillStyle = "#b99a68";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 90; i++) {
      const x = rnd() * w, y = rnd() * h, r = 12 + rnd() * 46;
      g.fillStyle = `rgba(${140 + rnd() * 40},${105 + rnd() * 30},${62 + rnd() * 22},${0.25 + rnd() * 0.3})`;
      g.beginPath(); g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
    for (let i = 0; i < 700; i++) {
      g.fillStyle = `rgba(${90 + rnd() * 60},${70 + rnd() * 40},${40 + rnd() * 25},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 3);
    }
    for (let i = 0; i < 160; i++) {
      const y = rnd() < 0.5 ? rnd() * 60 : h - rnd() * 60;
      g.fillStyle = `rgba(${70 + rnd() * 40},${120 + rnd() * 40},${50 + rnd() * 25},${0.5 + rnd() * 0.4})`;
      g.beginPath(); g.ellipse(rnd() * w, y, 6 + rnd() * 16, 4 + rnd() * 8, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
  });
}

function pathTexture(): THREE.CanvasTexture {
  // jalan tanah: lebih terang + jejak roda / batu kecil
  const rnd = mulberry32(304);
  return canvasTex(1024, 128, (g, w, h) => {
    g.fillStyle = "#c8ab7c";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) {
      g.fillStyle = `rgba(${120 + rnd() * 40},${95 + rnd() * 30},${60 + rnd() * 20},${0.3 + rnd() * 0.3})`;
      g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 8 + rnd() * 26, 4 + rnd() * 8, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
    for (const y of [h * 0.28, h * 0.72]) { // dua jejak roda
      g.fillStyle = "rgba(120,90,55,0.35)";
      g.fillRect(0, y - 5, w, 10);
    }
    for (let i = 0; i < 26; i++) {
      g.fillStyle = `rgba(${100 + rnd() * 50},${100 + rnd() * 40},${95 + rnd() * 30},0.7)`;
      g.beginPath(); g.arc(rnd() * w, rnd() * h, 2 + rnd() * 4, 0, Math.PI * 2); g.fill();
    }
  });
}

function paddyTexture(): THREE.CanvasTexture {
  // sawah: air hijau keruh + baris padi
  const rnd = mulberry32(1204);
  return canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = "#5a8a4a";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 200; i++) {
      g.fillStyle = `rgba(${60 + rnd() * 50},${110 + rnd() * 50},${50 + rnd() * 30},${0.3 + rnd() * 0.4})`;
      g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 8 + rnd() * 22, 5 + rnd() * 10, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
    g.fillStyle = "rgba(140,170,120,0.35)";
    for (let y = 0; y < h; y += 32) g.fillRect(0, y, w, 6);
  });
}

function roofTexture(): THREE.CanvasTexture {
  // genteng terakota: baris-baris lengkung
  const rnd = mulberry32(405);
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#b5502e";
    g.fillRect(0, 0, w, h);
    const rowH = 42, colW = 42;
    for (let y = 0; y < h + rowH; y += rowH) {
      for (let x = -colW; x < w + colW; x += colW) {
        const off = (Math.floor(y / rowH) % 2) * colW * 0.5;
        const shade = 150 + rnd() * 60;
        g.fillStyle = `rgb(${shade},${Math.round(shade * 0.42)},${Math.round(shade * 0.22)})`;
        g.beginPath(); g.arc(x + off, y, colW * 0.52, 0, Math.PI); g.fill();
        g.fillStyle = "rgba(60,20,8,0.55)";
        g.beginPath(); g.arc(x + off, y, colW * 0.52, 0, Math.PI); g.stroke();
      }
    }
    for (let y = 0; y < h; y += rowH) {
      g.fillStyle = "rgba(40,14,6,0.5)";
      g.fillRect(0, y, w, 3);
    }
  });
}

function wallTexture(): THREE.CanvasTexture {
  // dinding plester krem + noda + bata bawah
  const rnd = mulberry32(506);
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#f0e2c0";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) {
      g.fillStyle = `rgba(${180 + rnd() * 40},${150 + rnd() * 30},${100 + rnd() * 25},${0.15 + rnd() * 0.2})`;
      g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 20 + rnd() * 60, 12 + rnd() * 30, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
    g.fillStyle = "#a86a4a";
    g.fillRect(0, h - 90, w, 90);
    g.fillStyle = "rgba(60,30,15,0.5)";
    for (let y = h - 90; y < h; y += 22) g.fillRect(0, y, w, 3);
    for (let x = 0; x < w; x += 54) g.fillRect(x, h - 90, 3, 90);
  });
}

function woodTexture(): THREE.CanvasTexture {
  // papan kayu cokelat + serat
  const rnd = mulberry32(607);
  return canvasTex(256, 512, (g, w, h) => {
    g.fillStyle = "#8a5f36";
    g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 42) {
      g.fillStyle = "rgba(40,20,8,0.55)";
      g.fillRect(x, 0, 3, h);
      g.fillStyle = `rgba(${150 + rnd() * 40},${105 + rnd() * 25},${60 + rnd() * 18},0.5)`;
      g.fillRect(x + 3, 0, 36, h);
    }
    for (let i = 0; i < 60; i++) {
      g.fillStyle = `rgba(50,28,10,${0.15 + rnd() * 0.25})`;
      const x = rnd() * w;
      g.fillRect(x, rnd() * h, 1.5 + rnd() * 2, 20 + rnd() * 60);
    }
  });
}

function barkTexture(): THREE.CanvasTexture {
  const rnd = mulberry32(708);
  return canvasTex(256, 512, (g, w, h) => {
    g.fillStyle = "#5a4030";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 18) {
      g.fillStyle = "rgba(25,14,8,0.5)";
      g.fillRect(0, y, w, 4);
      g.fillStyle = "rgba(110,82,52,0.45)";
      g.fillRect(0, y + 4, w, 3);
    }
    for (let i = 0; i < 70; i++) {
      g.fillStyle = `rgba(25,15,8,${0.15 + rnd() * 0.3})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 6 + rnd() * 16);
    }
  });
}

function signTexture(): THREE.CanvasTexture {
  // papan "RUMAH MBAH SARI" — teks HARUS terbaca utuh di shot lebar
  return canvasTex(512, 128, (g, w, h) => {
    g.fillStyle = "#2e6b34";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 6;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 44px 'DejaVu Sans', sans-serif";
    g.fillText("RUMAH MBAH SARI", w / 2, h / 2 + 2);
  });
}

// Papan diagram FEROMON (adegan 8): teks HARUS terbaca utuh — papan 3,2 m
// difoto dari ~7 m dengan noPush.
function boardFeromonTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5a3a22";
    g.lineWidth = 10;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#2a2a2a";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 96px 'DejaVu Sans', sans-serif";
    g.fillText("FEROMON", w / 2, 80);
    g.fillStyle = "#c0353a";
    g.font = "900 56px 'DejaVu Sans', sans-serif";
    g.fillText("JEJAK BAU TAK TERLIHAT", w / 2, 160);
    // jalur bertitik: sarang -> gula batu
    g.strokeStyle = "#8a5a2a";
    g.lineWidth = 10;
    g.setLineDash([4, 18]);
    g.beginPath(); g.moveTo(150, 420); g.quadraticCurveTo(512, 300, 874, 420); g.stroke();
    g.setLineDash([]);
    // semut di jalur (titik-titik hitam)
    g.fillStyle = "#2a1a12";
    for (let i = 0; i < 9; i++) {
      const t = i / 8;
      const x = 150 + t * 724;
      const y = 420 - Math.sin(t * Math.PI) * 70;
      g.beginPath(); g.arc(x, y, 13, 0, Math.PI * 2); g.fill();
      g.beginPath(); g.arc(x + 22, y - 4, 9, 0, Math.PI * 2); g.fill();
    }
    // sarang (kiri) + gula batu (kanan)
    g.fillStyle = "#8a5a3a";
    g.beginPath(); g.arc(150, 470, 42, Math.PI, 0); g.fill();
    g.fillStyle = "#ffffff";
    g.strokeStyle = "#2a2a2a";
    g.lineWidth = 6;
    g.fillRect(824, 420, 80, 80);
    g.strokeRect(824, 420, 80, 80);
    g.fillStyle = "#2a2a2a";
    g.font = "900 48px 'DejaVu Sans', sans-serif";
    g.fillText("SARANG", 210, 545);
    g.fillText("GULA BATU", 864, 545);
    // panah: pramuka -> jejak -> semut lain
    g.fillStyle = "#2e6b8a";
    g.font = "900 44px 'DejaVu Sans', sans-serif";
    g.fillText("PRAMUKA  →  JEJAK  →  SEMUT LAIN", 530, 600);
  });
}

// Papan diagram ILMUWAN (adegan 11): "ILMUWAN MENIRU SEMUT".
function boardIlmuwanTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5a3a22";
    g.lineWidth = 10;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#2a2a2a";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 60px 'DejaVu Sans', sans-serif";
    g.fillText("ILMUWAN MENIRU SEMUT", w / 2, 75);
    // jalan raya dengan mobil (kiri) + komputer (kanan)
    g.fillStyle = "#3b3f52";
    g.fillRect(110, 180, 380, 220);
    g.fillStyle = "#f2e8c8";
    for (let y = 200; y < 380; y += 40) g.fillRect(285, y, 12, 22);
    g.fillStyle = "#e2453c";
    g.fillRect(150, 240, 90, 45);
    g.fillStyle = "#2e6b8a";
    g.fillRect(330, 310, 90, 45);
    g.fillStyle = "#2a2a2a";
    g.font = "900 44px 'DejaVu Sans', sans-serif";
    g.fillText("LALU LINTAS", 320, 455);
    // komputer
    g.fillStyle = "#5a5a6a";
    g.fillRect(580, 180, 320, 220);
    g.fillStyle = "#9fd4e8";
    g.fillRect(600, 200, 280, 140);
    g.fillStyle = "#2a2a2a";
    g.font = "900 44px 'DejaVu Sans', sans-serif";
    g.fillText("JALAN", 740, 250);
    g.fillText("TERCEPAT", 740, 300);
    g.fillStyle = "#3b3f52";
    g.fillRect(690, 340, 100, 40);
    g.fillRect(640, 380, 200, 20);
    g.fillStyle = "#2a2a2a";
    g.font = "900 44px 'DejaVu Sans', sans-serif";
    g.fillText("PROGRAM KOMPUTER", 760, 455);
    // panah penghubung
    g.strokeStyle = "#c0353a";
    g.lineWidth = 14;
    g.beginPath(); g.moveTo(500, 290); g.lineTo(570, 290); g.stroke();
    g.fillStyle = "#c0353a";
    g.beginPath(); g.moveTo(575, 290); g.lineTo(545, 268); g.lineTo(545, 312); g.closePath(); g.fill();
    g.fillStyle = "#2e6b8a";
    g.font = "900 48px 'DejaVu Sans', sans-serif";
    g.fillText("CARA SEMUT = JALAN TERCEPAT", 540, 540);
  });
}

// ---------------------------------------------------------------- semut + jalur
// Jalur semut: sarang (-2,6,-0,4) -> gula batu (1,2,2,0).
export const TRAIL_POINTS: [number, number, number][] = [
  [-2.6, 0.05, -0.4], [-1.6, 0.05, 0.1], [-0.4, 0.05, 0.6],
  [0.5, 0.05, 1.2], [1.0, 0.05, 1.7], [1.2, 0.05, 2.0],
];
export const NEST_POS: [number, number, number] = [-2.6, 0, -0.4];
export const SUGAR_POS: [number, number, number] = [1.2, 0, 2.0];

const ANT_MAT = new THREE.MeshStandardMaterial({ color: 0x1a0f08, roughness: 0.6, metalness: 0.1 });

function buildAnt(scale = 1): THREE.Group {
  // semut 3D primitif: perut + dada + kepala + 2 antena + 6 kaki.
  // Panjang total ~0,16 m (scale 1) — terbaca di close-up, tetap kecil di wide.
  const g = new THREE.Group();
  const abdomen = mesh(new THREE.SphereGeometry(0.05, 10, 8), ANT_MAT);
  abdomen.scale.set(1.5, 1, 1);
  abdomen.position.set(-0.06, 0.045, 0);
  g.add(abdomen);
  const thorax = mesh(new THREE.SphereGeometry(0.032, 10, 8), ANT_MAT);
  thorax.position.set(0, 0.05, 0);
  g.add(thorax);
  const head = mesh(new THREE.SphereGeometry(0.036, 10, 8), ANT_MAT);
  head.position.set(0.055, 0.055, 0);
  g.add(head);
  for (const s of [1, -1]) {
    const ant = mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.07, 5), ANT_MAT);
    ant.position.set(0.085, 0.075, s * 0.02);
    ant.rotation.z = -0.9;
    ant.rotation.x = s * 0.5;
    g.add(ant);
    for (const lx of [-0.05, 0, 0.05]) {
      const leg = mesh(new THREE.CylinderGeometry(0.0035, 0.0035, 0.06, 5), ANT_MAT);
      leg.position.set(lx, 0.03, s * 0.045);
      leg.rotation.x = s * 0.9;
      g.add(leg);
    }
  }
  g.scale.setScalar(scale);
  return g;
}

function buildNest(): THREE.Group {
  // gundukan sarang semut: tanah + lubang gelap + kerikil kecil
  const g = new THREE.Group();
  const mound = mesh(new THREE.SphereGeometry(0.5, 18, 12), std(0x8a6a45, 1));
  mound.scale.set(1, 0.42, 1);
  mound.position.y = 0.02;
  g.add(mound);
  // r1: lubang di PUNCAK gundukan (y 0,232 — permukaan puncak y ~0,23;
  // di r0 (y 0,2) lubang tenggelam di dalam gundukan, tak terlihat)
  const hole = mesh(new THREE.CircleGeometry(0.09, 14), basic(0x1a0f08));
  hole.rotation.x = -Math.PI / 2;
  hole.position.set(0.06, 0.232, 0.06);
  g.add(hole);
  const rnd = mulberry32(515);
  for (let i = 0; i < 8; i++) {
    const p = mesh(new THREE.SphereGeometry(0.03 + rnd() * 0.03, 8, 6), std(0x9a7a55, 1));
    const a = rnd() * Math.PI * 2;
    p.position.set(Math.cos(a) * (0.35 + rnd() * 0.25), 0.03, Math.sin(a) * (0.35 + rnd() * 0.25));
    p.scale.y = 0.6;
    g.add(p);
  }
  return g;
}

function buildSugar(): THREE.Group {
  // gula batu: kubus putih + remah kecil di sekitarnya
  const g = new THREE.Group();
  const cube = outlined(new THREE.BoxGeometry(0.3, 0.3, 0.3), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.35, metalness: 0 }), 1.04);
  cube.position.y = 0.15;
  cube.rotation.y = 0.5;
  g.add(cube);
  const rnd = mulberry32(616);
  for (let i = 0; i < 5; i++) {
    const c = mesh(new THREE.BoxGeometry(0.06, 0.05, 0.06), std(0xf2f2f2, 0.4));
    const a = rnd() * Math.PI * 2;
    c.position.set(Math.cos(a) * (0.25 + rnd() * 0.2), 0.025, Math.sin(a) * (0.25 + rnd() * 0.2));
    c.rotation.y = rnd() * 3;
    g.add(c);
  }
  return g;
}

function buildBroom(): THREE.Group {
  // sapu lidi: gagang bambu + kipas 12 lidi tipis
  const g = new THREE.Group();
  const handle = mesh(new THREE.CylinderGeometry(0.022, 0.026, 1.3, 8), std(0x8a6a3a, 0.9));
  handle.position.y = 0.65;
  g.add(handle);
  const lidiMat = std(0xc8a860, 1);
  for (let i = 0; i < 12; i++) {
    const a = (i / 12 - 0.5) * 0.9; // kipas melebar
    const lidi = mesh(new THREE.CylinderGeometry(0.006, 0.008, 0.55, 5), lidiMat);
    lidi.position.set(Math.sin(a) * 0.14, 0.14, Math.cos(a) * 0.02 - 0.02);
    lidi.rotation.z = -a * 0.9;
    lidi.rotation.x = 0.12;
    g.add(lidi);
  }
  const tie = mesh(new THREE.TorusGeometry(0.05, 0.012, 8, 12), std(0xc0353a, 0.7));
  tie.rotation.x = Math.PI / 2;
  tie.position.y = 0.32;
  g.add(tie);
  return g;
}

function buildBench(): THREE.Group {
  // bangku kayu rendah di tepi teras (atas y 0,45)
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  const top = mesh(new THREE.BoxGeometry(1.4, 0.07, 0.55), wood);
  top.position.y = 0.42;
  g.add(top);
  for (const [x, z] of [[-0.6, -0.2], [0.6, -0.2], [-0.6, 0.2], [0.6, 0.2]] as const) {
    const leg = mesh(new THREE.BoxGeometry(0.07, 0.4, 0.07), wood);
    leg.position.set(x, 0.2, z);
    g.add(leg);
  }
  return g;
}

function buildPot(): THREE.Group {
  // pot tanaman teras: pot tanah liat + rumpun hijau
  const g = new THREE.Group();
  const pot = mesh(new THREE.CylinderGeometry(0.22, 0.16, 0.3, 12), std(0xa86a4a, 1));
  pot.position.y = 0.15;
  g.add(pot);
  const plant = outlined(new THREE.SphereGeometry(0.24, 12, 10), std(0x3f7a32, 1), 1.04);
  plant.scale.set(1, 0.8, 1);
  plant.position.y = 0.45;
  g.add(plant);
  return g;
}

function buildBoard(tex: THREE.CanvasTexture): THREE.Group {
  const g = new THREE.Group();
  for (const x of [-1.75, 1.75]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 2.6, 10), std(0x5d4128));
    post.position.set(x, 1.3, -0.08);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(3.4, 2.15, 0.08), std(0x4a2e18));
  frame.position.set(0, 1.55, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(3.2, 2.0),
    new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 })
  );
  board.position.set(0, 1.55, 0.05);
  g.add(board);
  return g;
}

// ---------------------------------------------------------------- dunia
function buildHouse(): THREE.Group {
  const g = new THREE.Group();
  const wallMat = new THREE.MeshStandardMaterial({ map: wallTexture(), roughness: 0.95 });
  const roofMat = new THREE.MeshStandardMaterial({ map: roofTexture(), roughness: 0.9 });
  const woodMat = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  // dinding utama (x -4,75..0,75, y 0..2,6, z -5,2..-2,2)
  const walls = mesh(new THREE.BoxGeometry(5.5, 2.6, 3.0), wallMat);
  walls.position.set(-2.0, 1.3, -3.7);
  g.add(walls);
  // atap depan + belakang (kemiringan 26,6 deg = 0,4636 rad; bubung y 3,7
  // z -3,7; lis y 2,55 z -1,4 / -6,0)
  const slope = Math.atan2(1.15, 2.3);
  for (const s of [1, -1]) {
    const roof = mesh(new THREE.BoxGeometry(6.1, 0.14, 2.9), roofMat);
    roof.position.set(-2.0, 3.12, -3.7 + s * 1.15);
    roof.rotation.x = s * slope;
    g.add(roof);
  }
  // bubung atap
  const ridge = mesh(new THREE.BoxGeometry(6.1, 0.12, 0.3), std(0x8a3a20, 0.9));
  ridge.position.set(-2.0, 3.72, -3.7);
  g.add(ridge);
  // segitiga gable di kedua ujung
  const tri = new THREE.Shape();
  tri.moveTo(-1.5, 0);
  tri.lineTo(1.5, 0);
  tri.lineTo(0, 1.15);
  tri.closePath();
  const gableGeo = new THREE.ExtrudeGeometry(tri, { depth: 0.12, bevelEnabled: false });
  for (const x of [-5.0, 0.94]) {
    const gable = mesh(gableGeo, wallMat);
    gable.position.set(x, 2.6, -3.7);
    gable.rotation.y = Math.PI / 2;
    g.add(gable);
  }
  // pintu kayu (x -3,4) + kusen
  const door = mesh(new THREE.BoxGeometry(0.95, 1.95, 0.08), woodMat);
  door.position.set(-3.4, 0.98, -2.16);
  g.add(door);
  const knob = mesh(new THREE.SphereGeometry(0.04, 8, 8), std(0x3a2a18, 0.7));
  knob.position.set(-3.05, 0.98, -2.11);
  g.add(knob);
  // jendela (x -1,0): kusen + kaca + jeruji
  const winFrame = mesh(new THREE.BoxGeometry(1.2, 1.1, 0.08), woodMat);
  winFrame.position.set(-1.0, 1.5, -2.16);
  g.add(winFrame);
  const glass = mesh(new THREE.PlaneGeometry(1.0, 0.9), new THREE.MeshStandardMaterial({ color: 0x9fd4e8, roughness: 0.25, metalness: 0.1 }));
  glass.position.set(-1.0, 1.5, -2.11);
  g.add(glass);
  for (const [w, h, x, y] of [[0.06, 0.9, -1.0, 1.5], [1.0, 0.06, -1.0, 1.5]] as const) {
    const bar = mesh(new THREE.BoxGeometry(w, h, 0.02), woodMat);
    bar.position.set(x, y, -2.10);
    g.add(bar);
  }
  // teras kayu + 2 anak tangga di depan pintu
  const deck = mesh(new THREE.BoxGeometry(4.8, 0.12, 1.2), woodMat);
  deck.position.set(-2.2, 0.06, -1.6);
  g.add(deck);
  for (const [w, y, z] of [[1.4, 0.05, -0.85], [1.0, 0.14, -0.95]] as const) {
    const step = mesh(new THREE.BoxGeometry(w, 0.1, 0.3), std(0x7a6a58, 1));
    step.position.set(-3.4, y, z);
    g.add(step);
  }
  // papan nama "RUMAH MBAH SARI" di tengah dinding atas — terbaca utuh di wide
  const signBack = mesh(new THREE.BoxGeometry(2.4, 0.56, 0.06), std(0x2e6b34, 0.9));
  signBack.position.set(-2.0, 2.15, -2.16);
  g.add(signBack);
  const sign = mesh(
    new THREE.PlaneGeometry(2.3, 0.48),
    new THREE.MeshStandardMaterial({ map: signTexture(), roughness: 0.85 })
  );
  sign.position.set(-2.0, 2.15, -2.12);
  g.add(sign);
  return g;
}

function buildFence(): THREE.Group {
  // pagar bambu z 4,6, x -8..8, celah gerbang x 0,3..1,7
  const g = new THREE.Group();
  const rnd = mulberry32(909);
  const bamboo = (shade: number) => std(shade, 0.9);
  for (let x = -8; x <= 8; x += 0.28) {
    if (x > 0.3 && x < 1.7) continue;
    const h = 1.05 + rnd() * 0.15;
    const slat = mesh(new THREE.CylinderGeometry(0.035, 0.035, h, 7), bamboo(rnd() < 0.5 ? 0xc8a860 : 0xb89a52));
    slat.position.set(x, h / 2, 4.6);
    g.add(slat);
  }
  for (const y of [0.35, 0.9]) {
    const rail = mesh(new THREE.CylinderGeometry(0.04, 0.04, 16.4, 8), std(0x8a6a3a, 0.9));
    rail.rotation.z = Math.PI / 2;
    rail.position.set(0, y, 4.6);
    g.add(rail);
  }
  for (const x of [0.3, 1.7]) {
    const post = mesh(new THREE.CylinderGeometry(0.07, 0.08, 1.35, 8), std(0x6b4a2f, 0.9));
    post.position.set(x, 0.675, 4.6);
    g.add(post);
  }
  return g;
}

function buildMangoTree(): THREE.Group {
  const g = new THREE.Group();
  const trunk = mesh(
    new THREE.CylinderGeometry(0.2, 0.32, 2.8, 10),
    new THREE.MeshStandardMaterial({ map: barkTexture(), roughness: 1 })
  );
  trunk.position.y = 1.4;
  g.add(trunk);
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2 + 0.4;
    const branch = mesh(new THREE.CylinderGeometry(0.05, 0.09, 1.6, 8), std(0x3d2c1e, 1));
    branch.position.set(Math.cos(a) * 0.6, 3.0, Math.sin(a) * 0.6);
    branch.rotation.order = "YXZ";
    branch.rotation.y = -a + Math.PI / 2;
    branch.rotation.x = 1.0;
    g.add(branch);
  }
  const greens = [0x3a6b2e, 0x447a34, 0x2f5c26, 0x4d8a3a];
  const blobs: [number, number, number, number][] = [
    [0, 3.9, 0, 1.4], [-1.2, 3.4, 0.3, 1.0], [1.2, 3.5, -0.3, 1.05],
    [0.2, 4.6, 0.1, 0.9], [-0.5, 4.1, -0.7, 0.8], [0.6, 4.0, 0.8, 0.75],
  ];
  blobs.forEach(([x, y, z, rad], i) => {
    const b = outlined(new THREE.SphereGeometry(rad, 18, 14), std(greens[i % greens.length], 1), 1.03);
    b.position.set(x, y, z);
    g.add(b);
  });
  const fruitR = mulberry32(1212);
  for (let i = 0; i < 9; i++) {
    const f = outlined(new THREE.SphereGeometry(0.09, 10, 8), std(0xe8892e, 0.8), 1.1);
    const a = fruitR() * Math.PI * 2;
    f.position.set(Math.cos(a) * (0.7 + fruitR() * 0.7), 3.1 + fruitR() * 0.8, Math.sin(a) * (0.7 + fruitR() * 0.7));
    g.add(f);
  }
  return g;
}

function buildBanana(): THREE.Group {
  // pohon pisang: batang pendek + 5 daun besar melengkung
  const g = new THREE.Group();
  const stem = mesh(new THREE.CylinderGeometry(0.16, 0.22, 1.6, 10), std(0x7a9a4a, 0.9));
  stem.position.y = 0.8;
  g.add(stem);
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2 + 0.3;
    const leaf = mesh(new THREE.SphereGeometry(0.9, 12, 8), std(i % 2 ? 0x4d8a3a : 0x3f7a32, 0.95));
    leaf.scale.set(1.6, 0.12, 0.5);
    leaf.position.set(Math.cos(a) * 0.85, 1.9, Math.sin(a) * 0.85);
    leaf.rotation.y = -a;
    leaf.rotation.z = 0.35;
    g.add(leaf);
  }
  return g;
}

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  curve: THREE.CatmullRomCurve3;
  ants: THREE.Group[];
  pairAnts: THREE.Group;
  glowMat: THREE.MeshBasicMaterial;
  haloMat: THREE.MeshBasicMaterial;
  sparkles: { group: THREE.Group; mats: THREE.MeshBasicMaterial[]; puffs: THREE.Mesh[] };
  sugar: THREE.Group;
  broom: THREE.Group;
  boardFeromon: THREE.Group;
  boardIlmuwan: THREE.Group;
  sunDisc: THREE.Mesh;
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xe8f4ff, 0xa89a6e, 1.5);
  const sun = new THREE.DirectionalLight(0xfffdf0, 2.5);
  sun.position.set(4, 12, 4);
  const amb = new THREE.AmbientLight(0x8090a0, 0.65);
  root.add(hemi, sun, amb);

  // tanah halaman 22 x 16 (pusat z 1 -> z -7..9)
  const groundTex = groundTexture();
  const ground = mesh(new THREE.PlaneGeometry(22, 16), new THREE.MeshStandardMaterial({ map: groundTex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(0, 0, 1);
  root.add(ground);
  // jalan tanah
  const pathTex = pathTexture();
  pathTex.wrapS = THREE.RepeatWrapping;
  pathTex.repeat.set(3, 1);
  const path = mesh(new THREE.PlaneGeometry(22, 1.8), new THREE.MeshStandardMaterial({ map: pathTex, roughness: 1 }));
  path.rotation.x = -Math.PI / 2;
  path.position.set(0, 0.015, 6.1);
  root.add(path);
  // sawah di seberang jalan (z 7,4..9,8) + rumpun padi setinggi ~1 m
  const paddyTex = paddyTexture();
  paddyTex.wrapS = THREE.RepeatWrapping;
  paddyTex.repeat.set(3, 1);
  const paddy = mesh(new THREE.PlaneGeometry(20, 2.4), new THREE.MeshStandardMaterial({ map: paddyTex, roughness: 1 }));
  paddy.rotation.x = -Math.PI / 2;
  paddy.position.set(0, 0.02, 8.6);
  root.add(paddy);
  const riceR = mulberry32(2024);
  for (let i = 0; i < 60; i++) {
    const x = -9.5 + riceR() * 19;
    const z = 7.6 + riceR() * 2.0;
    const tuft = mesh(new THREE.ConeGeometry(0.14 + riceR() * 0.08, 0.85 + riceR() * 0.35, 6), std(i % 2 ? 0x4d8a3a : 0x6a9a3a, 1));
    tuft.position.set(x, 0.45, z);
    tuft.rotation.z = (riceR() - 0.5) * 0.25;
    root.add(tuft);
  }

  // matahari (cakram) + awan — siang terik: cakram besar menyilaukan
  const sunDisc = mesh(new THREE.CircleGeometry(0.9, 32), new THREE.MeshBasicMaterial({ color: 0xfffbe0, fog: false }));
  sunDisc.position.set(5, 11, -13);
  sunDisc.scale.setScalar(1.6);
  root.add(sunDisc);
  const cloudR = mulberry32(1313);
  for (let i = 0; i < 4; i++) {
    const cloud = new THREE.Group();
    const cx = -9 + i * 6 + cloudR() * 2;
    for (let j = 0; j < 3; j++) {
      const puff = mesh(new THREE.SphereGeometry(0.9 + cloudR() * 0.6, 12, 10),
        new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1 }));
      puff.scale.y = 0.55;
      puff.position.set(j * 1.1 - 1.1, cloudR() * 0.3, 0);
      cloud.add(puff);
    }
    cloud.position.set(cx, 8.5 + cloudR() * 1.5, -9 - cloudR() * 3);
    root.add(cloud);
  }

  // bukit latar + rumah tetangga siluet
  for (const [x, z, s] of [[-10, -12, 1], [9, -13, 1.2]] as const) {
    const hill = mesh(new THREE.SphereGeometry(6, 20, 14), std(0x5a8a4a, 1));
    hill.scale.set(s, 0.32, 0.5);
    hill.position.set(x, -0.4, z);
    root.add(hill);
  }
  for (const [x, z] of [[-8, -9.5], [7.5, -10]] as const) {
    const h = new THREE.Group();
    const b = mesh(new THREE.BoxGeometry(2.2, 1.4, 1.8), std(0xc8a888, 1));
    b.position.y = 0.7;
    h.add(b);
    const r = mesh(new THREE.ConeGeometry(1.7, 0.9, 4), std(0x8a4a2e, 1));
    r.position.y = 1.85;
    r.rotation.y = Math.PI / 4;
    r.scale.set(1.15, 1, 0.95);
    h.add(r);
    h.position.set(x, 0, z);
    root.add(h);
  }

  root.add(buildHouse());
  root.add(buildFence());
  const mango = buildMangoTree();
  mango.position.set(5.0, 0, -1.0);
  root.add(mango);
  const banana = buildBanana();
  banana.position.set(-6.5, 0, 0.5);
  root.add(banana);
  // semak
  for (const [x, z, s] of [[-5.5, 3.0, 1], [6.5, 3.5, 1.1], [-7.0, -2.0, 0.9], [7.8, 0.5, 1]] as const) {
    const bush = outlined(new THREE.SphereGeometry(0.7, 14, 10), std(0x3a6b2e, 1), 1.04);
    bush.scale.set(s, s * 0.7, s);
    bush.position.set(x, 0.35, z);
    root.add(bush);
  }
  // rumpun rumput + bunga + batu (seeded; dijauhi dari jalur karakter,
  // jalur semut, bangku, dan papan)
  const tuftR = mulberry32(1414);
  for (let i = 0; i < 16; i++) {
    const x = -9 + tuftR() * 18;
    const z = tuftR() < 0.5 ? -0.8 + tuftR() * 1.2 : 3.6 + tuftR() * 1.4;
    if (Math.abs(x) < 4 && z > 0 && z < 5.0) continue; // jalur karakter + gerbang
    if (Math.abs(x + 3.6) < 1.2 && Math.abs(z - 1.2) < 1.0) continue; // bangku
    if (Math.abs(x + 1.4) < 2.0 && Math.abs(z - 0.7) < 1.2) continue; // papan
    const tuft = mesh(new THREE.ConeGeometry(0.13, 0.5 + tuftR() * 0.35, 6), std(i % 2 ? 0x4d8a3a : 0x3f7a32, 1));
    tuft.position.set(x, 0.25, z);
    tuft.rotation.z = (tuftR() - 0.5) * 0.3;
    root.add(tuft);
  }
  for (let i = 0; i < 8; i++) {
    const x = (i % 2 ? 4.5 : -5.5) + tuftR() * 1.5;
    const z = 3.8 + tuftR() * 1.0;
    const stem = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.3, 6), std(0x3f7a32, 1));
    stem.position.set(x, 0.15, z);
    root.add(stem);
    const bloom = mesh(new THREE.SphereGeometry(0.06, 8, 8), basic([0xe86a8a, 0xffd21f, 0xffffff][i % 3]));
    bloom.position.set(x, 0.32, z);
    root.add(bloom);
  }
  for (let i = 0; i < 7; i++) {
    const sx = -8 + tuftR() * 16;
    const sz = -0.5 + tuftR() * 5;
    // batu tidak boleh di jalur karakter / area bangku & meja / jalur semut
    if (sx > -3 && sx < 3.5 && sz > 0.5 && sz < 5.0) continue;
    if (sx > -3.2 && sx < 1.8 && sz > -1 && sz < 2.6) continue; // koridor jalur semut
    const stone = mesh(new THREE.SphereGeometry(0.12 + tuftR() * 0.12, 10, 8), std(0x9a9a92, 1));
    stone.scale.y = 0.55;
    stone.position.set(sx, 0.05, sz);
    root.add(stone);
  }

  // bangku kayu + pot tanaman di teras
  const bench = buildBench();
  bench.position.set(-3.6, 0, 1.2);
  root.add(bench);
  const pot1 = buildPot();
  pot1.position.set(-4.6, 0, -1.2);
  root.add(pot1);
  const pot2 = buildPot();
  pot2.position.set(0.2, 0, -1.6);
  root.add(pot2);

  // ---- sarang, gula batu, jalur semut ----
  const nest = buildNest();
  nest.position.set(NEST_POS[0], NEST_POS[1], NEST_POS[2]);
  root.add(nest);
  const sugar = buildSugar();
  sugar.position.set(SUGAR_POS[0], SUGAR_POS[1], SUGAR_POS[2]);
  root.add(sugar);

  const curve = new THREE.CatmullRomCurve3(
    TRAIL_POINTS.map(([x, y, z]) => new THREE.Vector3(x, y, z)),
  );
  // tabung cahaya keemasan (glow) + halo lebar di sepanjang jalur
  const glowMat = new THREE.MeshBasicMaterial({ color: 0xffc21f, transparent: true, opacity: 0, depthWrite: false });
  const glow = mesh(new THREE.TubeGeometry(curve, 64, 0.055, 8, false), glowMat);
  root.add(glow);
  const haloMat = new THREE.MeshBasicMaterial({ color: 0xffd76a, transparent: true, opacity: 0, depthWrite: false });
  const halo = mesh(new THREE.TubeGeometry(curve, 64, 0.13, 8, false), haloMat);
  root.add(halo);

  // 26 semut berbaris dua arah
  const ants: THREE.Group[] = [];
  for (let i = 0; i < 26; i++) {
    const a = buildAnt(i % 5 === 0 ? 1.25 : 1);
    a.userData.p0 = i / 26;
    a.userData.dir = i % 2 === 0 ? 1 : -1;
    a.userData.seed = mulberry32(900 + i)();
    root.add(a);
    ants.push(a);
  }
  // pasangan semut berpapasan (adegan 6): dua semut besar berhadapan di
  // tengah jalur (0,2, 0,9), antena saling menyentuh
  const pairAnts = new THREE.Group();
  // r1: dipisah 0,42 m + skala 1,5 (r0: jarak 0,17 m, skala 1,9 —
  // kedua semut bertumpuk jadi gumpalan di ECU); yaw dihitung untuk
  // model menghadap +x: yaw = atan2(-dz, dx) ke arah lawan
  const pa1 = buildAnt(1.5);
  pa1.position.set(0.0, 0, 0.8);
  pa1.rotation.y = -0.44;
  const pa2 = buildAnt(1.5);
  pa2.position.set(0.42, 0, 1.0);
  pa2.rotation.y = 2.7;
  pairAnts.add(pa1, pa2);
  pairAnts.visible = false;
  root.add(pairAnts);

  // partikel kilau di sepanjang jalur (adegan 13-14)
  const sparkGroup = new THREE.Group();
  const sparkMats: THREE.MeshBasicMaterial[] = [];
  const sparkPuffs: THREE.Mesh[] = [];
  const spR = mulberry32(777);
  for (let i = 0; i < 16; i++) {
    const m = new THREE.MeshBasicMaterial({ color: 0xffe98a, transparent: true, opacity: 0, depthWrite: false });
    const p = mesh(new THREE.SphereGeometry(0.05 + spR() * 0.04, 8, 8), m);
    const t = (i + 0.5) / 16;
    const pt = curve.getPoint(t);
    p.position.set(pt.x, 0.12 + spR() * 0.25, pt.z);
    p.userData.phase = spR();
    sparkGroup.add(p);
    sparkMats.push(m);
    sparkPuffs.push(p);
  }
  root.add(sparkGroup);

  // sapu lidi (posisi diatur per adegan di update)
  const broom = buildBroom();
  root.add(broom);

  // papan diagram (posisi -1,4, 0, 0,7)
  const boardFeromon = buildBoard(boardFeromonTexture());
  boardFeromon.position.set(-1.4, 0, 0.7);
  root.add(boardFeromon);
  const boardIlmuwan = buildBoard(boardIlmuwanTexture());
  boardIlmuwan.position.set(-1.4, 0, 0.7);
  root.add(boardIlmuwan);

  return { root, hemi, sun, amb, curve, ants, pairAnts, glowMat, haloMat, sparkles: { group: sparkGroup, mats: sparkMats, puffs: sparkPuffs }, sugar, broom, boardFeromon, boardIlmuwan, sunDisc };
}

// ---------------------------------------------------------------- shot plan lokal
// 2 shot per adegan, hard cut di 50% (tanpa glide) — memenuhi "kamera
// berpindah tiap 2-4 detik". Shot ke-2 dipilih yang aman via shotRisky;
// kalau semua berisiko, tetap di shot 1 (jangan pernah potong ke framing
// yang diketahui buruk — pelajaran rianCam.ts).
function planShotsDec05(scene: SceneDef, sceneLen: number): ShotPlan[] {
  const shots = scene.shots ?? [scene.cam];
  if (shots.length < 2) return [{ shot: shots[0], start: 0, len: sceneLen }];
  const reframeAt = Math.round(sceneLen * 0.5);
  let idx = -1;
  for (let i = 1; i < shots.length; i++) {
    if (!shotRisky(shots[i], scene.chars)) { idx = i; break; }
  }
  if (idx < 0) return [{ shot: shots[0], start: 0, len: sceneLen }];
  return [
    { shot: shots[0], start: 0, len: reframeAt },
    { shot: shots[idx], start: reframeAt, len: sceneLen - reframeAt },
  ];
}

// ---------------------------------------------------------------- characters
// DIMAS (10 tahun): build kid (kepala y ~1,07 — dipakai scan geometri),
// kaos oranye, topi merah.
// MBAH SARI (65 tahun): build adult (kepala y ~1,44), rambut abu-abu,
// kebaya pink, rok — nenek Dimas.
const DIMAS_OUTFIT: Outfit = { jacket: "#f08a2c", pants: "#3b5b9a", boots: "#7a4a2a", hat: "cap", cap: "#e2453c", hair: "#1a1512", skin: "#f5c9a0", build: "kid" };
const SARI_OUTFIT: Outfit = { jacket: "#c25a7a", pants: "#4a4a52", boots: "#4a3426", hat: "hair", hair: "#e8e0d0", skin: "#e8b98a", dress: "#c25a7a", build: "adult" };
const SEED: Record<string, number> = { dimas: 10, sari: 65 };
const KICKS: Kick[] = [
  [57.32, 0.5], // kata "FEROMON" — adegan 8 (VO asli)
  [88.94, 0.6], // puncak peta bercahaya — adegan 13 SPEKTAKULER
];

// Intensitas glow jalur per adegan (0 = tidak ada, 1 = penuh).
const GLOW: Record<number, number> = {
  1: 0.15, 2: 0.5, 3: 0.5, 4: 0.5, 5: 0.55, 6: 0.55, 7: 0.1, 8: 0.45,
  9: 0.75, 10: 0.25, 11: 0.6, 12: 0.6, 13: 1.0, 14: 0.6,
};

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xa8dcf8);
  private dimas: RianChar;
  private sari: RianChar;
  private dunia: ReturnType<typeof buildDunia>;

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);

    this.dimas = new RianChar(DIMAS_OUTFIT, 10);
    root.add(this.dimas.group);
    this.sari = new RianChar(SARI_OUTFIT, 65);
    root.add(this.sari.group);
    void TOTAL;
    void SCENE_FRAMES;
  }

  private charByKey(key: string): RianChar | null {
    if (key === "dimas") return this.dimas;
    if (key === "sari") return this.sari;
    return null;
  }

  private updateAnts(sceneId: number, f: number, u: number) {
    const { curve, ants } = this.dunia;
    // bubar di adegan 7: setelah sapuan (u > 0,35) semut menjauhi jalur
    const scatter = sceneId === 7 ? smooth(clamp01((u - 0.35) / 0.3)) : 0;
    // menguap di adegan 10: sepertiga semut menjauh dari jalur
    const wander = sceneId === 10 ? smooth(u) : 0;
    const p = new THREE.Vector3();
    const tan = new THREE.Vector3();
    for (let i = 0; i < ants.length; i++) {
      const a = ants[i];
      const dir = a.userData.dir as number;
      const p0 = a.userData.p0 as number;
      const seed = a.userData.seed as number;
      // semut berjalan pelan di jalur: 1 putaran penuh ~25 dtk
      let s = (p0 + dir * f * 0.0013) % 1;
      if (s < 0) s += 1;
      curve.getPointAt(s, p);
      curve.getTangentAt(s, tan);
      // arah hadap mengikuti arah jalan — model semut menghadap +x,
      // jadi yaw = atan2(-fz, fx) (r0: atan2(tx, tz) untuk model +z,
      // semut berjalan menyamping 90 deg dari jalur)
      const fx = dir > 0 ? tan.x : -tan.x;
      const fz = dir > 0 ? tan.z : -tan.z;
      const yaw = Math.atan2(-fz, fx);
      // offset tegak lurus jalur saat bubar / menguap
      let off = 0;
      if (scatter > 0) off = (seed < 0.5 ? -1 : 1) * scatter * (0.5 + seed * 0.7);
      else if (wander > 0 && i % 3 === 0) off = (seed < 0.5 ? -1 : 1) * wander * 0.8;
      const nx = -tan.z, nz = tan.x;
      a.position.set(p.x + nx * off, 0, p.z + nz * off);
      a.rotation.y = yaw;
      // semut yang bubar terlihat panik: sedikit lebih cepat (diwakili
      // posisi, bukan animasi kaki — semut primitif tanpa kaki animasi)
      a.visible = true;
    }
    // pasangan berpapasan hanya di adegan 6
    this.dunia.pairAnts.visible = sceneId === 6;
  }

  private updateGlow(sceneId: number, u: number, f: number) {
    let g = GLOW[sceneId] ?? 0;
    // adegan 7: glow ikut memudar setelah sapuan
    if (sceneId === 7) g *= 1 - 0.8 * smooth(clamp01((u - 0.4) / 0.3));
    this.dunia.glowMat.opacity = g * 0.85;
    this.dunia.haloMat.opacity = g * 0.35;
    // kilau: penuh di adegan 13, lembut di adegan 14
    const sparkI = sceneId === 13 ? 1 : sceneId === 14 ? 0.45 : 0;
    const { puffs, mats } = this.dunia.sparkles;
    for (let i = 0; i < puffs.length; i++) {
      const ph = ((f * 0.02 + (puffs[i].userData.phase as number)) % 1);
      const s = 0.6 + 0.7 * Math.sin(ph * Math.PI);
      puffs[i].scale.setScalar(Math.max(0.2, s));
      mats[i].opacity = sparkI * 0.9 * Math.sin(ph * Math.PI);
    }
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;

    // ---- cahaya: TERIK sepanjang video (siang terik, langit biru cerah,
    // matahari tinggi, bayangan pendek tajam) ----
    this.background.set(0xa8dcf8);
    this.dunia.hemi.color.set(0xe8f4ff);
    this.dunia.hemi.groundColor.set(0xa89a6e);
    this.dunia.hemi.intensity = 1.5;
    this.dunia.sun.color.set(0xfffdf0);
    this.dunia.sun.intensity = 2.5;
    this.dunia.sun.position.set(4, 12, 4);
    this.dunia.amb.intensity = 0.65;
    this.dunia.sunDisc.position.set(5, 11, -13);
    (this.dunia.sunDisc.material as THREE.MeshBasicMaterial).color.set(0xfffbe0);
    this.dunia.sunDisc.scale.setScalar(1.6);

    // ---- kamera: driveCam DULU, baru karakter faceCamera ----
    const plan = planShotsDec05(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));
    driveCam(cam, plan, t, f, KICKS);

    // ---- Dimas + Mbah Sari (RianChar) ----
    for (const c of [this.dimas, this.sari]) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? 0);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY;
      c.faceCamera(cam.position);
    }

    // ---- Dimas berjalan di adegan 1: gerbang (1,0, 4,2) -> (0,6, 2,8) ----
    if (sceneId === 1) {
      const w = smooth(clamp01(u / 0.5));
      this.dimas.group.position.set(lerp(1.0, 0.6, w), 0, lerp(4.2, 2.8, w));
      // langkah kaki: bob kecil pose-to-pose (bukan sway) — naik-turun
      // 2 langkah tegas selama berjalan, lalu diam
      const step = w < 1 ? Math.abs(Math.sin(w * Math.PI * 2)) * 0.04 : 0;
      this.dimas.group.position.y += step;
      this.dimas.faceCamera(cam.position);
    }

    // ---- gula batu jatuh di adegan 1: dari tangan (y 1,3) ke tanah ----
    if (sceneId === 1) {
      const fall = smooth(clamp01((u - 0.1) / 0.2));
      this.dunia.sugar.position.set(lerp(0.8, SUGAR_POS[0], fall), lerp(1.3, 0, fall), lerp(2.6, SUGAR_POS[2], fall));
      this.dunia.sugar.rotation.y = 0.5 * (1 - fall);
    } else {
      this.dunia.sugar.position.set(SUGAR_POS[0], SUGAR_POS[1], SUGAR_POS[2]);
      this.dunia.sugar.rotation.y = 0;
    }

    // ---- semut + glow + kilau ----
    this.updateAnts(sceneId, f, u);
    this.updateGlow(sceneId, u, f);

    // ---- sapu lidi ----
    if (sceneId === 7) {
      // Dimas menyapu: sapu di depan Dimas (0,6, 2,2), ujung lidi di tanah
      // di atas jalur; gerakan menyapu pose-to-pose: 3 sapuan tegas
      // (angkat - sapu - tahan), bukan goyangan sinus.
      const ph = (u * 3) % 1;
      const sweep = ph < 0.5 ? smooth(ph / 0.5) : 1 - smooth((ph - 0.5) / 0.5);
      // r1: sapu dijangkar di kaki Dimas (x 0,55-0,8, z 2,0) — di r0
      // sapu melayang sampai x 0,35-0,85 dan terlepas dari tangannya
      this.dunia.broom.position.set(lerp(0.55, 0.8, sweep), 0, 2.0);
      this.dunia.broom.rotation.set(0.5, -0.3 + sweep * 0.3, 0.35);
    } else {
      // bersandar di dinding rumah
      this.dunia.broom.position.set(-4.2, 0, -1.9);
      this.dunia.broom.rotation.set(-0.12, 0, 0.35);
    }

    // ---- props per adegan ----
    this.dunia.boardFeromon.visible = scene.prop === "boardFeromon";
    this.dunia.boardIlmuwan.visible = scene.prop === "boardIlmuwan";
  }
}
