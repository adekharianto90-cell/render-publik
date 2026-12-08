// Dec04_1230 — bengkel gerabah + beranda rumah Pak Harto, SIANG -> TERIK -> SORE.
// Satu zona (x=0): rumah di belakang (dinding depan z -2,2; atap genteng
// bubung y 3,7 z -3,7, lis y 2,55 z -1,4); halaman tanah z -1..4,6;
// pagar bambu z 4,6; jalan tanah z 5,2..7; sawah di seberang jalan
// (z 7,4..9,8, padi setinggi ~1 m, pucuknya tampak di atas pagar dari
// kamera yang melihat ke arah gerbang); bangku kendi (2,6, 0, 1,8),
// meja kecil (3,4, 0, 0,4), meja putar gerabah (-3,8, 0, 0,4),
// rak kendi (-4,3, 0, -1,85), tungku (-6,8, 0, -2,2),
// pohon mangga (5,0, -1,0), pohon pisang (-6,5, 0,5).
// REVISI r1: bangku kendi PINDAH dari (0,8, 0,8) ke (2,6, 1,8) — kendi
// tidak lagi sejajar di belakang kepala Bagas dari kamera depan.
// KENDI — kendi tanah liat 3D primitif (badan bulat + leher + cerat +
// gagang), pahlawan cerita. Varian: kendi biasa (terakota), kendi
// plastik (plastik bening menutup mulut), kendi cat (merah mengkilap).
// Uap: 12 gumpalan putih transparan yang naik dari dinding kendi
// (intensitas per adegan, terkuat di adegan 13); tetesan air berkilau
// di dinding kendi (menyusut di adegan 9); tuang adegan 15 (kendi
// miring + aliran air + gelas terisi + uap dari gelas).
// Karakter: BAGAS (12 tahun, RianChar build kid, kaos putih) + PAK HARTO
// (60 tahun, RianChar build stout, rambut + kumis abu-abu, jaket bata).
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
  // halaman tanah desa siang: cokelat-tanah + bercak rumput hijau di tepi
  const rnd = mulberry32(20261204);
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
  // papan "BENGKEL GERABAH" — teks HARUS terbaca utuh di shot lebar
  return canvasTex(512, 128, (g, w, h) => {
    g.fillStyle = "#2e6b34";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 6;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 46px 'DejaVu Sans', sans-serif";
    g.fillText("BENGKEL GERABAH", w / 2, h / 2 + 2);
  });
}

// Papan diagram PORI (adegan 7): teks HARUS terbaca utuh — papan 3,2 m
// difoto dari ~7 m dengan noPush.
function boardPoriTexture(): THREE.CanvasTexture {
  const rnd = mulberry32(1707);
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5a3a22";
    g.lineWidth = 10;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#2a2a2a";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 72px 'DejaVu Sans', sans-serif";
    g.fillText("PORI-PORI KECIL", w / 2, 70);
    // bidang tanah liat penuh titik pori
    g.fillStyle = "#c88a5a";
    g.fillRect(120, 130, 784, 240);
    g.fillStyle = "#5a3a22";
    for (let i = 0; i < 90; i++) {
      g.beginPath();
      g.arc(140 + rnd() * 744, 150 + rnd() * 200, 4 + rnd() * 7, 0, Math.PI * 2);
      g.fill();
    }
    // panah: air meresap -> menguap
    g.strokeStyle = "#2e6b8a";
    g.lineWidth = 16;
    g.beginPath(); g.moveTo(200, 430); g.lineTo(824, 430); g.stroke();
    g.fillStyle = "#2e6b8a";
    g.beginPath(); g.moveTo(824, 430); g.lineTo(780, 408); g.lineTo(780, 452); g.closePath(); g.fill();
    g.fillStyle = "#2a2a2a";
    g.font = "900 56px 'DejaVu Sans', sans-serif";
    g.fillText("AIR MERESAP & MENGUAP", w / 2, 500);
    g.fillStyle = "#c0353a";
    g.font = "900 54px 'DejaVu Sans', sans-serif";
    g.fillText("TANAH LIAT BERPORI", w / 2, 575);
  });
}

// Papan diagram DERAJAT (adegan 10): "2-5 DERAJAT LEBIH DINGIN".
function boardDerajatTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5a3a22";
    g.lineWidth = 10;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#c0353a";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 110px 'DejaVu Sans', sans-serif";
    g.fillText("2-5 DERAJAT", w / 2, 100);
    g.fillStyle = "#2a2a2a";
    g.font = "900 72px 'DejaVu Sans', sans-serif";
    g.fillText("LEBIH DINGIN", w / 2, 195);
    // termometer: tabung + panah turun
    g.fillStyle = "#ffffff";
    g.strokeStyle = "#2a2a2a";
    g.lineWidth = 8;
    g.beginPath(); g.roundRect(430, 260, 70, 220, 35); g.fill(); g.stroke();
    g.beginPath(); g.arc(465, 500, 52, 0, Math.PI * 2); g.fill(); g.stroke();
    g.fillStyle = "#2e6b8a";
    g.fillRect(448, 380, 34, 100);
    g.beginPath(); g.arc(465, 500, 36, 0, Math.PI * 2); g.fill();
    // panah turun di kanan termometer
    g.strokeStyle = "#2e6b8a";
    g.lineWidth = 18;
    g.beginPath(); g.moveTo(620, 280); g.lineTo(620, 470); g.stroke();
    g.fillStyle = "#2e6b8a";
    g.beginPath(); g.moveTo(620, 500); g.lineTo(588, 452); g.lineTo(652, 452); g.closePath(); g.fill();
    g.fillStyle = "#2a2a2a";
    g.font = "900 54px 'DejaVu Sans', sans-serif";
    g.fillText("DARI UDARA SEKITAR", w / 2, 585);
  });
}

// ---------------------------------------------------------------- kendi
// Kendi tanah liat 3D primitif: badan bulat + leher + cerat + gagang.
// Tinggi total ~0,66 (alas y=0). Kepala kendi (mulut) di y ~0,64.
// Tetesan air: 10 bola kecil berkilau di dinding badan.
export type KendiParts = {
  group: THREE.Group;
  droplets: THREE.Mesh[];
};

const CLAY = 0xa86a4a;
const CLAY_DARK = 0x8a5238;

function buildKendi(color: number, glossy: boolean): KendiParts {
  const group = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({
    color, roughness: glossy ? 0.25 : 0.95, metalness: glossy ? 0.05 : 0,
  });
  // kaki
  const foot = mesh(new THREE.CylinderGeometry(0.13, 0.15, 0.06, 14), std(CLAY_DARK, 0.95));
  foot.position.y = 0.03;
  group.add(foot);
  // badan bulat
  const body = outlined(new THREE.SphereGeometry(0.28, 20, 16), mat, 1.03);
  body.scale.set(1, 0.92, 1);
  body.position.y = 0.28;
  group.add(body);
  // leher + bibir
  const neck = mesh(new THREE.CylinderGeometry(0.085, 0.115, 0.18, 14), mat);
  neck.position.y = 0.57;
  group.add(neck);
  const rim = mesh(new THREE.TorusGeometry(0.088, 0.02, 8, 16), mat);
  rim.rotation.x = Math.PI / 2;
  rim.position.y = 0.66;
  group.add(rim);
  // cerat (mengarah +x, miring ke atas)
  const spout = mesh(new THREE.CylinderGeometry(0.032, 0.045, 0.17, 10), mat);
  spout.position.set(0.27, 0.44, 0);
  spout.rotation.z = -0.85;
  group.add(spout);
  const spoutTip = mesh(new THREE.CylinderGeometry(0.036, 0.036, 0.03, 10), std(CLAY_DARK, 0.95));
  spoutTip.position.set(0.335, 0.50, 0);
  spoutTip.rotation.z = -0.85;
  group.add(spoutTip);
  // gagang (setengah torus di sisi -x)
  const handle = mesh(new THREE.TorusGeometry(0.11, 0.022, 8, 16, Math.PI), mat);
  handle.position.set(-0.28, 0.42, 0);
  handle.rotation.z = Math.PI / 2;
  group.add(handle);
  // tetesan air berkilau di dinding badan
  const droplets: THREE.Mesh[] = [];
  const dropMat = new THREE.MeshStandardMaterial({ color: 0xbfe8ff, roughness: 0.15, metalness: 0.1 });
  const dropR = mulberry32(777);
  for (let i = 0; i < 10; i++) {
    const a = dropR() * Math.PI * 2;
    const y = 0.14 + dropR() * 0.28;
    // titik di permukaan bola (r 0,28, pusat y 0,28, skala y 0,92)
    const rr = 0.28 * Math.sqrt(Math.max(0.05, 1 - ((y - 0.28) / (0.28 * 0.92)) ** 2));
    const d = mesh(new THREE.SphereGeometry(0.02 + dropR() * 0.012, 8, 8), dropMat);
    d.scale.set(1, 1.35, 0.6);
    d.position.set(Math.cos(a) * rr, y, Math.sin(a) * rr);
    d.lookAt(d.position.x * 2, y, d.position.z * 2);
    group.add(d);
    droplets.push(d);
  }
  return { group, droplets };
}

function buildPlasticCover(): THREE.Group {
  // plastik bening menutup mulut kendi: kubah transparan + ikat karet
  const g = new THREE.Group();
  const plastic = new THREE.Mesh(
    new THREE.SphereGeometry(0.16, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2),
    new THREE.MeshStandardMaterial({ color: 0xe8f4ff, roughness: 0.2, metalness: 0, transparent: true, opacity: 0.45 }),
  );
  plastic.position.y = 0.62;
  g.add(plastic);
  const band = mesh(new THREE.TorusGeometry(0.155, 0.012, 8, 16), std(0xc0353a, 0.6));
  band.rotation.x = Math.PI / 2;
  band.position.y = 0.62;
  g.add(band);
  return g;
}

function buildGlass(): { group: THREE.Group; water: THREE.Mesh } {
  const g = new THREE.Group();
  const glassMat = new THREE.MeshStandardMaterial({ color: 0xcfe8f2, roughness: 0.15, metalness: 0, transparent: true, opacity: 0.45 });
  const cup = mesh(new THREE.CylinderGeometry(0.085, 0.07, 0.22, 16), glassMat);
  cup.position.y = 0.11;
  g.add(cup);
  const water = mesh(
    new THREE.CylinderGeometry(0.072, 0.062, 0.16, 14),
    new THREE.MeshStandardMaterial({ color: 0x7ec8e8, roughness: 0.1, metalness: 0, transparent: true, opacity: 0.85 }),
  );
  water.position.y = 0.10;
  water.scale.y = 0.12; // hampir kosong di awal adegan 15
  g.add(water);
  return { group: g, water };
}

function buildBench(): THREE.Group {
  // bangku kayu rendah untuk kendi pahlawan (atas y 0,75)
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  const top = mesh(new THREE.BoxGeometry(1.6, 0.08, 0.7), wood);
  top.position.y = 0.71;
  g.add(top);
  for (const [x, z] of [[-0.7, -0.28], [0.7, -0.28], [-0.7, 0.28], [0.7, 0.28]] as const) {
    const leg = mesh(new THREE.BoxGeometry(0.08, 0.68, 0.08), wood);
    leg.position.set(x, 0.34, z);
    g.add(leg);
  }
  return g;
}

function buildSmallTable(): THREE.Group {
  // meja kecil untuk kendi plastik / kendi cat (atas y 0,78)
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  const top = mesh(new THREE.BoxGeometry(0.9, 0.06, 0.9), wood);
  top.position.y = 0.75;
  g.add(top);
  for (const [x, z] of [[-0.38, -0.38], [0.38, -0.38], [-0.38, 0.38], [0.38, 0.38]] as const) {
    const leg = mesh(new THREE.BoxGeometry(0.07, 0.72, 0.07), wood);
    leg.position.set(x, 0.36, z);
    g.add(leg);
  }
  return g;
}

function buildWheel(): THREE.Group {
  // meja putar gerabah: meja + roda + gumpalan tanah liat + bangku kecil
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  const table = mesh(new THREE.BoxGeometry(1.1, 0.08, 1.1), wood);
  table.position.y = 0.72;
  g.add(table);
  for (const [x, z] of [[-0.48, -0.48], [0.48, -0.48], [-0.48, 0.48], [0.48, 0.48]] as const) {
    const leg = mesh(new THREE.BoxGeometry(0.08, 0.7, 0.08), wood);
    leg.position.set(x, 0.35, z);
    g.add(leg);
  }
  const wheel = mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.06, 20), std(0x5d4128, 0.8));
  wheel.position.y = 0.79;
  g.add(wheel);
  const clay = mesh(new THREE.SphereGeometry(0.16, 14, 10), std(0x9a6a4a, 1));
  clay.scale.set(1, 0.75, 1);
  clay.position.y = 0.94;
  g.add(clay);
  // bangku kecil pembuat gerabah
  const stool = mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.06, 14), wood);
  stool.position.set(0.85, 0.42, 0.5);
  g.add(stool);
  const stoolLeg = mesh(new THREE.CylinderGeometry(0.05, 0.07, 0.4, 8), wood);
  stoolLeg.position.set(0.85, 0.2, 0.5);
  g.add(stoolLeg);
  return g;
}

function buildRack(): THREE.Group {
  // rak kayu 2 susun dengan kendi mini + mangkuk gerabah
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  for (const x of [-0.7, 0.7]) {
    const post = mesh(new THREE.BoxGeometry(0.08, 1.9, 0.08), wood);
    post.position.set(x, 0.95, 0);
    g.add(post);
  }
  for (const y of [0.55, 1.25, 1.85]) {
    const shelf = mesh(new THREE.BoxGeometry(1.6, 0.06, 0.5), wood);
    shelf.position.set(0, y, 0);
    g.add(shelf);
  }
  const minis: [number, number, number][] = [[-0.45, 0.58, 0], [0.1, 0.58, 0], [0.5, 0.58, 0], [-0.2, 1.28, 0], [0.35, 1.28, 0]];
  minis.forEach(([x, y, z], i) => {
    const k = buildKendi(i % 2 ? 0x9a5a3a : CLAY, false);
    k.group.scale.setScalar(0.5);
    k.group.position.set(x, y, z);
    k.droplets.forEach((d) => { d.visible = false; });
    g.add(k.group);
  });
  for (const [x, y] of [[-0.5, 1.88], [0.15, 1.88]] as const) {
    const bowl = mesh(new THREE.SphereGeometry(0.14, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), std(0x8a5a3a, 0.95));
    bowl.rotation.x = Math.PI;
    bowl.position.set(x, y + 0.13, 0);
    g.add(bowl);
  }
  return g;
}

function buildKiln(): THREE.Group {
  // tungku pembakaran gerabah: bata + kubah + lubang api
  const g = new THREE.Group();
  const brick = std(0x9a5a3a, 1);
  const base = mesh(new THREE.CylinderGeometry(0.75, 0.85, 1.0, 16), brick);
  base.position.y = 0.5;
  g.add(base);
  const dome = mesh(new THREE.SphereGeometry(0.75, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), brick);
  dome.position.y = 1.0;
  g.add(dome);
  const mouth = mesh(new THREE.CircleGeometry(0.28, 16), basic(0x1a0f08));
  mouth.position.set(0, 0.55, 0.86);
  g.add(mouth);
  const chim = mesh(new THREE.CylinderGeometry(0.12, 0.16, 0.6, 10), brick);
  chim.position.set(0, 1.85, 0);
  g.add(chim);
  // bara api di mulut tungku (emissive-ish dasar)
  const fire = mesh(new THREE.CircleGeometry(0.16, 12), basic(0xe8892e));
  fire.position.set(0, 0.5, 0.87);
  g.add(fire);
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
  // teras kayu + 2 anak tangga di depan pintu (teras diperlebar ke x -4,6
  // supaya rak kendi (-4,3) berdiri di atasnya)
  const deck = mesh(new THREE.BoxGeometry(4.8, 0.12, 1.2), woodMat);
  deck.position.set(-2.2, 0.06, -1.6);
  g.add(deck);
  for (const [w, y, z] of [[1.4, 0.05, -0.85], [1.0, 0.14, -0.95]] as const) {
    const step = mesh(new THREE.BoxGeometry(w, 0.1, 0.3), std(0x7a6a58, 1));
    step.position.set(-3.4, y, z);
    g.add(step);
  }
  // papan nama "BENGKEL GERABAH" di tengah dinding atas — terbaca utuh di wide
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

function buildSteam(count: number, seed: number): { group: THREE.Group; mats: THREE.MeshBasicMaterial[]; puffs: THREE.Mesh[] } {
  // gumpalan uap: bola putih transparan, posisi + fase seeded deterministik
  const group = new THREE.Group();
  const rnd = mulberry32(seed);
  const mats: THREE.MeshBasicMaterial[] = [];
  const puffs: THREE.Mesh[] = [];
  for (let i = 0; i < count; i++) {
    const m = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false });
    const p = mesh(new THREE.SphereGeometry(0.045 + rnd() * 0.035, 10, 8), m);
    p.userData.phase = rnd();
    p.userData.ax = (rnd() - 0.5) * 0.5;
    p.userData.az = (rnd() - 0.5) * 0.35;
    p.userData.drift = (rnd() - 0.5) * 0.12;
    group.add(p);
    mats.push(m);
    puffs.push(p);
  }
  return { group, mats, puffs };
}

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  kendiHero: KendiParts;
  kendiPlastik: THREE.Group;
  kendiCat: KendiParts;
  glass: THREE.Group;
  glassWater: THREE.Mesh;
  stream: THREE.Mesh;
  steamHero: ReturnType<typeof buildSteam>;
  steamGlass: ReturnType<typeof buildSteam>;
  boardPori: THREE.Group;
  boardDerajat: THREE.Group;
  sunDisc: THREE.Mesh;
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x8a7a5a, 1.15);
  const sun = new THREE.DirectionalLight(0xfff2d0, 1.7);
  sun.position.set(6, 10, 6);
  const amb = new THREE.AmbientLight(0x8090a0, 0.5);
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

  // matahari (cakram) + awan
  const sunDisc = mesh(new THREE.CircleGeometry(0.9, 32), new THREE.MeshBasicMaterial({ color: 0xfff6c8, fog: false }));
  sunDisc.position.set(7, 9, -13);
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
  // rumpun rumput + bunga + batu (seeded, dijauhi dari jalur karakter)
  const tuftR = mulberry32(1414);
  for (let i = 0; i < 16; i++) {
    const x = -9 + tuftR() * 18;
    const z = tuftR() < 0.5 ? -0.8 + tuftR() * 1.2 : 3.6 + tuftR() * 1.4;
    if (Math.abs(x) < 4 && z > 0 && z < 5.0) continue; // jalur karakter + gerbang
    if (Math.abs(x + 3.8) < 1.0 && Math.abs(z - 0.4) < 1.0) continue; // meja putar
    if (Math.abs(x - 2.6) < 1.4 && Math.abs(z - 1.8) < 1.0) continue; // bangku kendi
    if (Math.abs(x - 3.4) < 0.9 && Math.abs(z - 0.4) < 0.9) continue; // meja kecil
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
    // r1: batu tidak boleh di jalur karakter / area bangku & meja
    if (sx > -3 && sx < 3.5 && sz > 0.5 && sz < 5.0) continue;
    const stone = mesh(new THREE.SphereGeometry(0.12 + tuftR() * 0.12, 10, 8), std(0x9a9a92, 1));
    stone.scale.y = 0.55;
    stone.position.set(sx, 0.05, sz);
    root.add(stone);
  }

  // bengkel gerabah: meja putar + rak + tungku
  const wheel = buildWheel();
  wheel.position.set(-3.8, 0, 0.4);
  root.add(wheel);
  const rack = buildRack();
  rack.position.set(-4.3, 0.06, -1.85);
  root.add(rack);
  const kiln = buildKiln();
  kiln.position.set(-6.8, 0, -2.2);
  root.add(kiln);

  // bangku kendi pahlawan + meja kecil (r1: bangku di kanan-depan)
  const bench = buildBench();
  bench.position.set(2.6, 0, 1.8);
  root.add(bench);
  const smallTable = buildSmallTable();
  smallTable.position.set(3.4, 0, 0.4);
  root.add(smallTable);

  // kendi pahlawan di bangku (x 2,35 — cerat mengarah +x ke gelas)
  const kendiHero = buildKendi(CLAY, false);
  kendiHero.group.position.set(2.35, 0.75, 1.8);
  root.add(kendiHero.group);
  // kendi plastik di meja kecil (adegan 5)
  const kendiPlastik = new THREE.Group();
  const kp = buildKendi(CLAY, false);
  kp.droplets.forEach((d) => { d.visible = false; });
  kendiPlastik.add(kp.group);
  const cover = buildPlasticCover();
  kendiPlastik.add(cover);
  kendiPlastik.position.set(3.4, 0.78, 0.4);
  root.add(kendiPlastik);
  // kendi cat mengkilap di meja kecil (adegan 6 + 11)
  const kendiCat = buildKendi(0xc0353a, true);
  kendiCat.droplets.forEach((d) => { d.visible = false; });
  kendiCat.group.position.set(3.4, 0.78, 0.4);
  root.add(kendiCat.group);
  // gelas di bangku (adegan 15-16)
  const { group: glass, water: glassWater } = buildGlass();
  glass.position.set(2.95, 0.75, 1.8);
  root.add(glass);
  // aliran air tuang (adegan 15): silinder pendek tepat dari ujung cerat
  // (2,85, 1,09) ke mulut gelas (2,95, 0,97) — r1: panjang 0,18, bukan 0,30
  const streamMat = new THREE.MeshStandardMaterial({ color: 0x7ec8e8, roughness: 0.1, transparent: true, opacity: 0 });
  const stream = mesh(new THREE.CylinderGeometry(0.02, 0.024, 0.18, 8), streamMat);
  stream.position.set(2.9, 1.03, 1.8);
  // r3: +0,7 (BUKAN -0,7) — ujung +Y silinder harus mengarah ke cerat
  // (kiri-atas) dan ujung -Y ke mulut gelas (kanan-bawah); dengan -0,7
  // aliran melayang di udara, tidak menyentuh cerat maupun gelas (r2 f2430).
  stream.rotation.z = 0.7;
  stream.scale.y = 0.01;
  root.add(stream);

  // uap dari dinding kendi (12 gumpalan di sekitar badan kendi)
  const steamHero = buildSteam(12, 4242);
  steamHero.group.position.set(2.35, 0.8, 1.8);
  root.add(steamHero.group);
  // uap dari gelas (4 gumpalan kecil)
  const steamGlass = buildSteam(4, 5151);
  steamGlass.group.position.set(2.95, 0.95, 1.8);
  steamGlass.puffs.forEach((p) => { p.scale.setScalar(0.7); });
  root.add(steamGlass.group);

  // papan diagram (r1: x -1,4 supaya kendi tidak menutupi teks)
  const boardPori = buildBoard(boardPoriTexture());
  boardPori.position.set(-1.4, 0, 0.7);
  root.add(boardPori);
  const boardDerajat = buildBoard(boardDerajatTexture());
  boardDerajat.position.set(-1.4, 0, 0.7);
  root.add(boardDerajat);

  return { root, hemi, sun, amb, kendiHero, kendiPlastik, kendiCat, glass, glassWater, stream, steamHero, steamGlass, boardPori, boardDerajat, sunDisc };
}

// ---------------------------------------------------------------- shot plan lokal
// 2 shot per adegan, hard cut di 50% (tanpa glide) — memenuhi "kamera
// berpindah tiap 2-4 detik". Shot ke-2 dipilih yang aman via shotRisky;
// kalau semua berisiko, tetap di shot 1 (jangan pernah potong ke framing
// yang diketahui buruk — pelajaran rianCam.ts).
// MULTI mode (scene.multi, rework live-action 1 Des 2026 — cabang yang
// sama seperti planShots di rianCam.ts, tapi hard cut tanpa glide):
// SEMUA shot non-risky dipakai berurutan, potongan merata supaya tiap
// shot ~2-4 dtk (tidak pernah < 60 frame).
function planShotsDec04(scene: SceneDef, sceneLen: number): ShotPlan[] {
  const shots = scene.shots ?? [scene.cam];
  if (shots.length < 2) return [{ shot: shots[0], start: 0, len: sceneLen }];
  if (scene.multi) {
    const safe = [shots[0]];
    for (let i = 1; i < shots.length; i++) {
      if (!shotRisky(shots[i], scene.chars)) safe.push(shots[i]);
    }
    if (safe.length < 2) return [{ shot: shots[0], start: 0, len: sceneLen }];
    const n = Math.min(safe.length, Math.max(2, Math.floor(sceneLen / 60)));
    const used = safe.slice(0, n);
    const plans: ShotPlan[] = [];
    for (let k = 0; k < n; k++) {
      const start = k === 0 ? 0 : Math.round((sceneLen * k) / n);
      const end = k === n - 1 ? sceneLen : Math.round((sceneLen * (k + 1)) / n);
      plans.push({ shot: used[k], start, len: end - start });
    }
    return plans;
  }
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
// BAGAS (12 tahun): build kid (kepala y ~1,07 — dipakai scan geometri),
// kaos putih, celana biru.
// PAK HARTO (60 tahun): build stout (kepala y ~1,44), rambut + kumis
// abu-abu, jaket bata, celana gelap — pembuat gerabah.
const BAGAS_OUTFIT: Outfit = { jacket: "#f4f1ea", pants: "#3b5b9a", boots: "#7a4a2a", hat: "hair", hair: "#2a1a12", skin: "#f5c9a0", build: "kid" };
const HARTO_OUTFIT: Outfit = { jacket: "#b5653f", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#e8e0d0", moustache: "#e8e0d0", skin: "#e8b98a", build: "stout" };
const SEED: Record<string, number> = { bagas: 12, harto: 60 };
const KICKS: Kick[] = [
  [66.08, 0.5], // kata "KULKAS TANPA LISTRIK" — adegan 12 (VO asli)
  [71.2, 0.6], // puncak uap mengepul — adegan 13 SPEKTAKULER
];

// Intensitas uap per adegan (0 = tidak ada, 1 = penuh).
const STEAM: Record<number, number> = {
  2: 0.15, 4: 0.2, 8: 0.35, 9: 0.5, 12: 0.6, 13: 1.0, 14: 0.4, 15: 0.5, 16: 0.3,
};
// Tetesan air terlihat di adegan ini (di adegan 9 menyusut = menguap).
const DROPLET_SCENES = new Set([2, 4, 8, 9, 13]);

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x79b8e8);
  private bagas: RianChar;
  private harto: RianChar;
  private dunia: ReturnType<typeof buildDunia>;

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);

    this.bagas = new RianChar(BAGAS_OUTFIT, 12);
    root.add(this.bagas.group);
    this.harto = new RianChar(HARTO_OUTFIT, 60);
    root.add(this.harto.group);
    void TOTAL;
    void SCENE_FRAMES;
  }

  private charByKey(key: string): RianChar | null {
    if (key === "bagas") return this.bagas;
    if (key === "harto") return this.harto;
    return null;
  }

  private updateSteam(steam: ReturnType<typeof buildSteam>, intensity: number, u: number, height: number) {
    const { puffs, mats } = steam;
    for (let i = 0; i < puffs.length; i++) {
      const p = puffs[i];
      const ph = (u * 1.1 + (p.userData.phase as number)) % 1;
      p.position.set(
        (p.userData.ax as number) + (p.userData.drift as number) * ph,
        ph * height,
        (p.userData.az as number) + (p.userData.drift as number) * ph * 0.5,
      );
      const s = 0.4 + ph * 0.8;
      // r3: gumpalan dipipihkan (y 0,7x) + lebih transparan — di close-up
      // r2 (f2160/f2430) uap bulat sempurna terbaca seperti gelembung sabun.
      p.scale.set(s, s * 0.7, s);
      mats[i].opacity = intensity * 0.35 * Math.sin(ph * Math.PI);
    }
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;

    // ---- cahaya per babak: siang (1-11) -> terik (12-13) -> sore (14-16) ----
    if (scene.light === "siang") {
      this.background.set(0x79b8e8);
      this.dunia.hemi.color.set(0xbfd9ff);
      this.dunia.hemi.groundColor.set(0x8a7a5a);
      this.dunia.hemi.intensity = 1.15;
      this.dunia.sun.color.set(0xfff2d0);
      this.dunia.sun.intensity = 1.7;
      this.dunia.sun.position.set(6, 10, 6);
      this.dunia.amb.intensity = 0.5;
      this.dunia.sunDisc.position.set(7, 9, -13);
      (this.dunia.sunDisc.material as THREE.MeshBasicMaterial).color.set(0xfff6c8);
      this.dunia.sunDisc.scale.setScalar(1);
    } else if (scene.light === "terik") {
      // r1: terik DIPERKUAT supaya beda jelas dari siang (langit lebih
      // terang, matahari lebih besar + menyilaukan, cahaya lebih keras)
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
    } else {
      this.background.set(0xf2b879);
      this.dunia.hemi.color.set(0xffd9a0);
      this.dunia.hemi.groundColor.set(0x6a5a48);
      this.dunia.hemi.intensity = 1.0;
      this.dunia.sun.color.set(0xffb060);
      this.dunia.sun.intensity = 1.4;
      this.dunia.sun.position.set(-7, 4, 5);
      this.dunia.amb.intensity = 0.45;
      this.dunia.sunDisc.position.set(-8, 5.5, -13);
      (this.dunia.sunDisc.material as THREE.MeshBasicMaterial).color.set(0xffcf7a);
      this.dunia.sunDisc.scale.setScalar(1);
    }

    // ---- kamera: driveCam DULU, baru karakter faceCamera ----
    const plan = planShotsDec04(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));
    driveCam(cam, plan, t, f, KICKS);

    // ---- Bagas + Pak Harto (RianChar) ----
    for (const c of [this.bagas, this.harto]) c.group.visible = false;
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

    // ---- Bagas berjalan di adegan 1: gerbang (1,0, 4,2) -> beranda (0,2, 2,6) ----
    if (sceneId === 1) {
      const w = smooth(clamp01(u / 0.6));
      this.bagas.group.position.set(lerp(1.0, 0.2, w), 0, lerp(4.2, 2.6, w));
      // langkah kaki: bob kecil pose-to-pose (bukan sway) — naik-turun
      // 2 langkah tegas selama berjalan, lalu diam
      const step = w < 1 ? Math.abs(Math.sin(w * Math.PI * 2)) * 0.04 : 0;
      this.bagas.group.position.y += step;
      this.bagas.faceCamera(cam.position);
    }

    // ---- kendi pahlawan: tetesan + uap + tuang ----
    const kendi = this.dunia.kendiHero;
    const showDrops = DROPLET_SCENES.has(sceneId);
    const dropScale = sceneId === 9 ? 1 - 0.7 * smooth(u) : 1;
    kendi.droplets.forEach((d) => {
      d.visible = showDrops;
      d.scale.set(1, 1.35 * dropScale, 0.6);
    });
    const steamI = STEAM[sceneId] ?? 0;
    this.updateSteam(this.dunia.steamHero, steamI, u, 1.1);
    // uap dari gelas (adegan 15-16, setelah dituang)
    const glassSteamI = sceneId === 15 ? 0.55 * smooth(clamp01((u - 0.5) / 0.3)) : sceneId === 16 ? 0.5 : 0;
    this.updateSteam(this.dunia.steamGlass, glassSteamI, u, 0.5);
    // tuang adegan 15: kendi miring u 0,15-0,35, tahan, kembali u 0,85-1,0
    if (sceneId === 15) {
      const p = smooth(clamp01((u - 0.15) / 0.2)) * (1 - smooth(clamp01((u - 0.85) / 0.15)));
      kendi.group.rotation.z = -0.38 * p;
      const sm = this.dunia.stream.material as THREE.MeshStandardMaterial;
      sm.opacity = 0.85 * p;
      this.dunia.stream.scale.y = Math.max(0.01, p);
      const ws = 0.12 + 0.88 * smooth(clamp01((u - 0.3) / 0.5));
      this.dunia.glassWater.scale.y = ws;
      this.dunia.glassWater.position.y = 0.03 + 0.08 * ws;
    } else {
      kendi.group.rotation.z = 0;
      (this.dunia.stream.material as THREE.MeshStandardMaterial).opacity = 0;
      this.dunia.stream.scale.y = 0.01;
      this.dunia.glassWater.scale.y = sceneId === 16 ? 1 : 0.12;
      this.dunia.glassWater.position.y = sceneId === 16 ? 0.11 : 0.04;
    }

    // ---- props per adegan ----
    this.dunia.kendiPlastik.visible = sceneId === 5;
    this.dunia.kendiCat.group.visible = sceneId === 6 || sceneId === 11;
    this.dunia.glass.visible = sceneId === 15 || sceneId === 16;
    this.dunia.boardPori.visible = scene.prop === "boardPori";
    this.dunia.boardDerajat.visible = scene.prop === "boardDerajat";
  }
}
