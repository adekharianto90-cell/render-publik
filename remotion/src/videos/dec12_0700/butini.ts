// Dec12_0700 — Rumah Pak Wiryo beratap seng bergelombang di Kampung
// Sumberrejo (rumah TETAP di (0,0,-3,6), atap seng depan bergeser
// memuai-menyusut melawan paku), panel detail SENG + PAKU (rangka kayu
// + paku terlihat, lembaran bergeser — adegan penjelasan), tangga,
// senter warga, papan nama kampung, pohon mangga + jambu, bedeng bunga,
// pagar bambu, jalan batu, jemuran, RUMPUT HELAI (bilah individu, bukan
// kerucut). Cahaya: pagi hangat -> siang terik -> sore keemasan ->
// malam biru + bulan purnama + bintang, berubah per babak.
// Momen SPEKTAKULER: time-lapse seng memuai siang (lembaran memanjang
// bergeser + kilau panas) lalu menyusut malam bergeser melawan paku
// dengan cincin bunyi TEK menggema di atap.
// Seeded PRNG mulberry32 — JANGAN Math.random() (anti-kedip). Gerakan
// pose-to-pose tegas (transisi 30% pertama shot, tahan 70%), TANPA
// sway/drift. Mulut tertutup, tanpa lip-sync.
// update(): driveCam DULU baru faceCamera (jangan dibalik).
import * as THREE from "three";
import { STORY, FPS, TOTAL, SCENE_STARTS, SCENE_FRAMES } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";
import { type Outfit } from "../rian/toon";

export const BUTINI_FPS = FPS;
export const BUTINI_TOTAL = TOTAL;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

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

function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rnd = mulberry32(20261212);
function canvasTex(w: number, h: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  const g = c.getContext("2d")!;
  draw(g, w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function grassTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#58a83a"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 120; i++) {
      const x = rnd() * w, y = rnd() * h, r = 10 + rnd() * 36;
      g.fillStyle = `rgba(${60 + rnd() * 40},${150 + rnd() * 40},${45 + rnd() * 20},${0.2 + rnd() * 0.25})`;
      g.beginPath(); g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
    for (let i = 0; i < 400; i++) {
      g.fillStyle = `rgba(${50 + rnd() * 50},${120 + rnd() * 40},${35 + rnd() * 25},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 2 + rnd() * 4);
    }
    for (const c of ["#e85a7a", "#ffd21f", "#ffffff", "#e87a3a"]) {
      for (let i = 0; i < 12; i++) {
        g.fillStyle = c; g.beginPath();
        g.arc(rnd() * w, rnd() * h, 3 + rnd() * 3, 0, Math.PI * 2); g.fill();
      }
    }
  });
}
function stoneTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#8a7a62"; g.fillRect(0, 0, w, h);
    const sr = mulberry32(20261213);
    for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) {
      const ox = (y / 64) % 2 ? 32 : 0;
      const cx = x + ox + 32, cy = y + 32;
      const shade = 120 + sr() * 70;
      g.fillStyle = `rgb(${shade},${shade - 8 + sr() * 10},${shade - 20 + sr() * 10})`;
      g.beginPath(); g.ellipse(cx, cy, 28 + sr() * 6, 24 + sr() * 6, sr() * 0.6, 0, Math.PI * 2); g.fill();
      g.fillStyle = "rgba(255,255,240,0.25)";
      g.beginPath(); g.ellipse(cx - 8, cy - 8, 10, 7, -0.5, 0, Math.PI * 2); g.fill();
    }
  });
}
function woodTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#8a6a42"; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 42) {
      g.fillStyle = "rgba(60,40,20,0.5)"; g.fillRect(0, y, w, 4);
      g.fillStyle = "rgba(190,150,100,0.35)"; g.fillRect(0, y + 4, w, 3);
    }
    for (let i = 0; i < 80; i++) {
      g.fillStyle = `rgba(50,32,16,${0.12 + rnd() * 0.2})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 8 + rnd() * 20);
    }
  });
}
function plasterTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#e3d3ae"; g.fillRect(0, 0, w, h);
    const rb = mulberry32(20261215);
    for (let y = 0; y < h; y += 32) {
      const off = (y / 32) % 2 ? 32 : 0;
      for (let x = -64; x < w; x += 64) {
        g.fillStyle = `rgba(${170 + rb() * 30},${115 + rb() * 25},${75 + rb() * 20},${0.10 + rb() * 0.08})`;
        g.fillRect(x + off + 2, y + 2, 60, 28);
      }
      g.fillStyle = "rgba(120,80,50,0.4)"; g.fillRect(0, y, w, 3);
      for (let x = -64; x < w; x += 64) g.fillRect(x + off, y, 3, 32);
    }
  });
}
// Seng bergelombang: gelombang vertikal abu-perak + garis sambungan
// lembaran + bercak karat cokelat tipis + kepala paku berjajar.
function zincTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#9aa4a8"; g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 32) {
      const grad = g.createLinearGradient(x, 0, x + 32, 0);
      grad.addColorStop(0, "#6e787c"); grad.addColorStop(0.35, "#c8d2d6");
      grad.addColorStop(0.6, "#e8f0f2"); grad.addColorStop(1, "#5e686c");
      g.fillStyle = grad; g.fillRect(x, 0, 32, h);
    }
    // sambungan lembaran horizontal
    for (const y of [170, 341]) {
      g.fillStyle = "rgba(40,46,50,0.65)"; g.fillRect(0, y, w, 5);
      g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(0, y + 5, w, 3);
    }
    // karat
    const rr = mulberry32(20261220);
    for (let i = 0; i < 60; i++) {
      g.fillStyle = `rgba(${140 + rr() * 40},${80 + rr() * 25},40,${0.12 + rr() * 0.22})`;
      g.beginPath(); g.ellipse(rr() * w, rr() * h, 4 + rr() * 16, 3 + rr() * 8, rr() * 3, 0, Math.PI * 2); g.fill();
    }
    // kepala paku berjajar di garis sambungan
    for (const y of [150, 321, 492]) for (let x = 16; x < w; x += 64) {
      g.fillStyle = "#3a3f42"; g.beginPath(); g.arc(x, y, 6, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#d8e2e6"; g.beginPath(); g.arc(x - 2, y - 2, 2.2, 0, Math.PI * 2); g.fill();
    }
  });
}
function signTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#7a4a22"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e2c0"; g.lineWidth = 10; g.strokeRect(14, 14, w - 28, h - 28);
    g.fillStyle = "#fff6e0"; g.textAlign = "center";
    g.font = "900 72px sans-serif"; g.fillText("KAMPUNG", w / 2, 105);
    g.font = "900 64px sans-serif"; g.fillText("SUMBERREJO", w / 2, 190);
  });
}
function labelTexture(text: string): THREE.CanvasTexture {
  return canvasTex(512, 128, (g, w, h) => {
    g.fillStyle = "#3a2a1a"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#ffd21f"; g.textAlign = "center";
    g.font = "900 64px sans-serif"; g.fillText(text, w / 2, 88);
  });
}
function tekTexture(): THREE.CanvasTexture {
  return canvasTex(256, 128, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.font = "900 84px sans-serif"; g.textAlign = "center";
    g.lineWidth = 14; g.strokeStyle = "#111111"; g.strokeText("TEK!", w / 2, 92);
    g.fillStyle = "#ffd21f"; g.fillText("TEK!", w / 2, 92);
  });
}

// ---------------------------------------------------------------- karakter
// PAK WIRYO: pemilik rumah, 60-an, kemeja cokelat + peci hitam, stout, kumis putih.
// BU PAINEM: kebaya ungu, rambut hitam disanggul.
// MAS DEDI: muda, kaos biru, rambut hitam pendek.
// TUKANG: kemeja oranye + topi merah.
// CUCU: anak kecil kaos kuning skala 0,7. WARGA: kaos hijau.
const WIRYO_OUTFIT: Outfit = { jacket: "#7a5a3a", pants: "#3b3f52", boots: "#3a2a1a", hat: "cap", cap: "#222222", hair: "#e8e0d0", moustache: "#e8e0d0", build: "stout" };
const PAINEM_OUTFIT: Outfit = { jacket: "#8a4a9a", pants: "#4a2a52", boots: "#4a3426", hat: "hair", hair: "#1a1512" };
const DEDI_OUTFIT: Outfit = { jacket: "#2a6ab0", pants: "#2e3440", boots: "#3a2a1a", hat: "hair", hair: "#1a1512" };
const TUKANG_OUTFIT: Outfit = { jacket: "#e87a2a", pants: "#5a4028", boots: "#3a2a1a", hat: "cap", cap: "#e2453c" };
const CUCU_OUTFIT: Outfit = { jacket: "#e8b83a", pants: "#33507a", boots: "#4a3426", hat: "cap", cap: "#2a9a8a", build: "kid" };
const WARGA_OUTFIT: Outfit = { jacket: "#4a9a3a", pants: "#4a3a28", boots: "#3a2a1a", hat: "hair", hair: "#241a12" };
const SEED: Record<string, number> = { wiryo: 5, painem: 9, dedi: 7, tukang: 11, cucu: 4, warga: 13 };
const KICKS: Kick[] = [];

// ---------------------------------------------------------------- pohon
function buildTree(seed: number, fruitCol: [number, number]): THREE.Group {
  const g = new THREE.Group();
  const fronds: { mesh: THREE.Object3D; baseRx: number; phase: number }[] = [];
  g.userData.fronds = fronds;
  const trunk = mesh(new THREE.CylinderGeometry(0.22, 0.34, 3.4, 10), std(0x6a4a2e, 1));
  trunk.position.y = 1.7; g.add(trunk);
  const branch = mesh(new THREE.CylinderGeometry(0.08, 0.12, 1.6, 8), std(0x6a4a2e, 1));
  branch.position.set(0.7, 3.1, 0.3); branch.rotation.z = -0.7; g.add(branch);
  const greens = [0x3f8a2e, 0x4fae3a, 0x58b53e];
  const blobs: [number, number, number, number][] = [
    [0, 4.3, 0, 1.7], [-1.1, 3.9, 0.4, 1.2], [1.1, 4.0, -0.3, 1.25],
    [0.2, 3.8, 1.0, 1.1], [-0.3, 3.9, -1.0, 1.1], [0, 5.0, 0, 1.1],
  ];
  blobs.forEach(([x, y, z, s], i) => {
    const b = outlined(new THREE.SphereGeometry(s, 16, 12), std(greens[i % 3], 0.9), 1.03);
    b.position.set(x, y, z); g.add(b);
    fronds.push({ mesh: b, baseRx: 0, phase: seed + i * 2.3 });
  });
  const jr = mulberry32(seed + 99);
  for (let i = 0; i < 10; i++) {
    const fruit = mesh(new THREE.SphereGeometry(0.11, 10, 8), std(i % 2 ? fruitCol[0] : fruitCol[1], 0.85));
    fruit.scale.set(1, 1.15, 1);
    const a = jr() * Math.PI * 2;
    fruit.position.set(Math.cos(a) * (0.8 + jr() * 0.7), 3.5 + jr() * 1.1, Math.sin(a) * (0.8 + jr() * 0.7));
    g.add(fruit);
  }
  return g;
}

// ---------------------------------------------------------------- rumah seng
// Rumah TETAP (0,0,-3,6); dinding depan z=-1,6; bubungan y~4,7.
// Lembaran seng depan-kanan (looseSheet) bergeser melawan paku.
function buildHouse(): {
  group: THREE.Group; looseSheet: THREE.Group; frontRoof: THREE.Mesh;
  glassMat: THREE.MeshStandardMaterial; heatGlow: THREE.Mesh;
} {
  const g = new THREE.Group();
  const wall = mesh(new THREE.BoxGeometry(6.4, 3.0, 4.0), new THREE.MeshStandardMaterial({ map: plasterTexture(), roughness: 0.95 }));
  wall.position.y = 1.5; g.add(wall);
  // fondasi bata
  const base = mesh(new THREE.BoxGeometry(6.6, 0.35, 4.2), std(0x9a5a3a, 1));
  base.position.y = 0.17; g.add(base);
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  const door = mesh(new THREE.BoxGeometry(1.05, 2.15, 0.09), wood);
  door.position.set(-1.5, 1.12, 2.03); g.add(door);
  const knob = mesh(new THREE.SphereGeometry(0.05, 8, 6), std(0xd8b25a, 0.4));
  knob.position.set(-1.12, 1.1, 2.1); g.add(knob);
  const glassMat = new THREE.MeshStandardMaterial({ color: 0x9fb8c8, roughness: 0.12, metalness: 0.1, emissive: 0x000000 });
  for (const wx of [0.6, 2.2]) {
    const frame = mesh(new THREE.BoxGeometry(1.15, 1.15, 0.09), std(0x6a4a2a, 0.9));
    frame.position.set(wx, 1.75, 2.0); g.add(frame);
    const glass = mesh(new THREE.PlaneGeometry(0.95, 0.95), glassMat);
    glass.position.set(wx, 1.75, 2.06); g.add(glass);
    const crossV = mesh(new THREE.BoxGeometry(0.06, 0.95, 0.03), std(0x6a4a2a, 0.9));
    crossV.position.set(wx, 1.75, 2.08); g.add(crossV);
    const crossH = mesh(new THREE.BoxGeometry(0.95, 0.06, 0.03), std(0x6a4a2a, 0.9));
    crossH.position.set(wx, 1.75, 2.08); g.add(crossH);
  }
  // teras: lantai + 2 tiang + bangku + pot bunga
  const terrace = mesh(new THREE.BoxGeometry(6.4, 0.14, 1.1), std(0xb8a888, 1));
  terrace.position.set(0, 0.07, 2.55); g.add(terrace);
  for (const px of [-2.9, 2.9]) {
    const post = mesh(new THREE.CylinderGeometry(0.07, 0.08, 2.9, 8), wood);
    post.position.set(px, 1.45, 3.0); g.add(post);
  }
  const bench = mesh(new THREE.BoxGeometry(1.5, 0.09, 0.4), wood);
  bench.position.set(-2.2, 0.5, 2.6); g.add(bench);
  for (const bx of [-2.8, -1.6]) {
    const leg = mesh(new THREE.BoxGeometry(0.09, 0.5, 0.36), wood);
    leg.position.set(bx, 0.25, 2.6); g.add(leg);
  }
  for (const [px, col] of [[1.4, 0xe85a7a], [1.95, 0xffd21f], [-0.4, 0xe87a3a]] as const) {
    const pot = mesh(new THREE.CylinderGeometry(0.17, 0.13, 0.3, 12), std(0xb85a32, 0.95));
    pot.position.set(px, 0.29, 2.75); g.add(pot);
    const bloom = outlined(new THREE.SphereGeometry(0.2, 12, 8), std(0x4fae3a, 0.9), 1.04);
    bloom.position.set(px, 0.58, 2.75); g.add(bloom);
    const fl = mesh(new THREE.SphereGeometry(0.07, 8, 6), std(col, 0.8));
    fl.position.set(px, 0.76, 2.85); g.add(fl);
  }
  // atap seng bergelombang: bidang depan + belakang + bubungan
  const zincTex = zincTexture();
  zincTex.wrapS = zincTex.wrapT = THREE.RepeatWrapping;
  zincTex.repeat.set(3, 1);
  const zincMat = new THREE.MeshStandardMaterial({ map: zincTex, roughness: 0.45, metalness: 0.55 });
  const frontRoof = mesh(new THREE.BoxGeometry(7.4, 0.09, 3.1), zincMat);
  frontRoof.position.set(0, 3.82, 1.15);
  frontRoof.rotation.x = 0.62;
  g.add(frontRoof);
  const backRoof = mesh(new THREE.BoxGeometry(7.4, 0.09, 3.1), zincMat);
backRoof.position.set(0, 3.82, -1.15);
  backRoof.rotation.x = -0.62;
  g.add(backRoof);
  const ridge = mesh(new THREE.CylinderGeometry(0.13, 0.13, 7.4, 10), std(0x7e888c, 0.5));
  ridge.rotation.z = Math.PI / 2;
  ridge.position.set(0, 4.72, 0);
  g.add(ridge);
  // lisplang kayu tepi atap depan
  const eave = mesh(new THREE.BoxGeometry(7.4, 0.16, 0.07), wood);
  eave.position.set(0, 2.94, 2.32);
  g.add(eave);
  // lembaran seng LONGGAR di atap depan kanan — bergeser melawan paku
  const looseSheet = new THREE.Group();
  const sheetTex = zincTexture();
  const sheet = mesh(new THREE.BoxGeometry(2.3, 0.05, 2.2),
    new THREE.MeshStandardMaterial({ map: sheetTex, roughness: 0.4, metalness: 0.6, color: 0xf2f6f8 }));
  looseSheet.add(sheet);
  // paku menonjol di lembaran (kepala paku 3D)
  for (const [nx, nz] of [[-0.9, -0.8], [0, -0.8], [0.9, -0.8], [-0.9, 0.8], [0, 0.8], [0.9, 0.8]] as const) {
    const nail = mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.09, 8), std(0x33383c, 0.4));
    nail.position.set(nx, 0.06, nz);
    looseSheet.add(nail);
  }
  looseSheet.position.set(1.9, 3.9, 1.05);
  looseSheet.rotation.x = 0.62;
  g.add(looseSheet);
  // kilau panas di atas atap (siang terik)
  const heatGlow = mesh(new THREE.PlaneGeometry(6.8, 2.6),
    new THREE.MeshBasicMaterial({ color: 0xffa83a, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide }));
  heatGlow.position.set(0, 4.15, 1.05);
  heatGlow.rotation.x = 0.62;
  g.add(heatGlow);
  g.position.set(0, 0, -3.6);
  return { group: g, looseSheet, frontRoof, glassMat, heatGlow };
}

// Panel detail penjelasan: rangka kayu + lembaran seng bergelombang +
// paku TETAP; lembaran bergeser melawan paku (adegan 8-13).
function buildDetail(): { group: THREE.Group; sheet: THREE.Group; arrowL: THREE.Group; arrowR: THREE.Group } {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  const back = mesh(new THREE.BoxGeometry(2.9, 2.1, 0.1), std(0x3a2a1a, 1));
  back.position.y = 1.25; g.add(back);
  // rangka kayu (kasau horizontal) terlihat di celah atas/bawah lembaran
  for (const by of [0.55, 1.25, 1.95]) {
    const beam = mesh(new THREE.BoxGeometry(2.8, 0.18, 0.14), wood);
    beam.position.set(0, by, 0.1); g.add(beam);
  }
  for (const bx of [-1.25, 1.25]) {
    const post = mesh(new THREE.BoxGeometry(0.16, 2.1, 0.14), wood);
    post.position.set(bx, 1.25, 0.1); g.add(post);
  }
  // lembaran seng (bergeser)
  const sheet = new THREE.Group();
  const zincMat = new THREE.MeshStandardMaterial({ map: zincTexture(), roughness: 0.4, metalness: 0.6 });
  const plate = mesh(new THREE.BoxGeometry(2.35, 1.3, 0.06), zincMat);
  plate.position.y = 1.25; sheet.add(plate);
  sheet.position.z = 0.22;
  g.add(sheet);
  // paku TETAP menembus lembaran (tidak ikut bergeser)
  for (const [nx, ny] of [[-0.85, 1.95], [0, 1.95], [0.85, 1.95], [-0.85, 0.55], [0, 0.55], [0.85, 0.55]] as const) {
    const nail = mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.22, 10), std(0x2c3034, 0.35));
    nail.rotation.x = Math.PI / 2;
    nail.position.set(nx, ny, 0.3); g.add(nail);
    const head = mesh(new THREE.SphereGeometry(0.075, 10, 8), std(0xd8b25a, 0.35));
    head.position.set(nx, ny, 0.42); g.add(head);
  }
  // panah merah arah gerak lembaran
  const mkArrow = (dir: number): THREE.Group => {
    const a = new THREE.Group();
    const shaft = mesh(new THREE.BoxGeometry(0.55, 0.11, 0.06), basic(0xe23a2a));
    a.add(shaft);
    const tip = mesh(new THREE.ConeGeometry(0.16, 0.34, 10), basic(0xe23a2a));
    tip.rotation.z = dir > 0 ? -Math.PI / 2 : Math.PI / 2;
    tip.position.x = dir * 0.42; a.add(tip);
    a.position.set(dir * 0.78, 2.42, 0.25); a.scale.setScalar(0.8);
    return a;
  };
  const arrowL = mkArrow(-1);
  const arrowR = mkArrow(1);
  g.add(arrowL, arrowR);
  // label terbaca
  const label = mesh(new THREE.PlaneGeometry(2.2, 0.55),
    new THREE.MeshBasicMaterial({ map: labelTexture("SENG + PAKU") }));
  label.position.set(0, 2.85, 0.1); g.add(label);
  // kaki penyangga
  for (const lx of [-1.1, 1.1]) {
    const leg = mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.5, 8), wood);
    leg.position.set(lx, 0.1, 0); g.add(leg);
  }
  g.position.set(4.7, 0, -1.4);
  g.rotation.y = -0.32;
  return { group: g, sheet, arrowL, arrowR };
}

function buildLadder(): THREE.Group {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  for (const sx of [-0.28, 0.28]) {
    const rail = mesh(new THREE.CylinderGeometry(0.045, 0.05, 3.6, 8), wood);
    rail.position.set(sx, 1.8, 0); g.add(rail);
  }
  for (let i = 0; i < 8; i++) {
    const rung = mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.56, 8), wood);
    rung.rotation.z = Math.PI / 2;
    rung.position.set(0, 0.35 + i * 0.42, 0); g.add(rung);
  }
  g.position.set(2.7, 0, -0.55);
  g.rotation.x = -0.32; // bersandar ke tepi atap
  return g;
}

function buildSign(): THREE.Group {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  for (const sx of [-0.85, 0.85]) {
    const post = mesh(new THREE.CylinderGeometry(0.06, 0.07, 1.7, 8), wood);
    post.position.set(sx, 0.85, 0); g.add(post);
  }
  const board = mesh(new THREE.BoxGeometry(2.3, 1.15, 0.08), wood);
  board.position.y = 1.55; g.add(board);
  const face = mesh(new THREE.PlaneGeometry(2.2, 1.05),
    new THREE.MeshStandardMaterial({ map: signTexture(), roughness: 0.9 }));
  face.position.set(0, 1.55, 0.1); g.add(face);
  g.position.set(-1.85, 0, 4.2);
  g.rotation.y = 0.15;
  g.scale.setScalar(0.65);
  return g;
}

function buildFence(): THREE.Group {
  const g = new THREE.Group();
  const len = 17;
  const n = 14;
  for (let i = 0; i <= n; i++) {
    const post = mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.05, 8), std(0x9a7a42, 0.95));
    post.position.set(-len / 2 + (i * len) / n, 0.52, 0); g.add(post);
  }
  for (const y of [0.42, 0.85]) {
    const rail = mesh(new THREE.CylinderGeometry(0.035, 0.035, len, 8), std(0xb08a4a, 0.95));
    rail.rotation.z = Math.PI / 2;
    rail.position.set(0, y, 0); g.add(rail);
  }
  g.position.set(0, 0, 7.4);
  return g;
}

const FLOWER_COLS = [0xe85a7a, 0xffd21f, 0xffffff, 0xe87a3a, 0xd23a2a, 0x9a5ac8];
type FlowerRef = { group: THREE.Group; baseRz: number; phase: number };
function buildFlowerBed(cx: number, cz: number, seed: number): { group: THREE.Group; refs: FlowerRef[] } {
  const g = new THREE.Group();
  const refs: FlowerRef[] = [];
  const r = mulberry32(seed);
  const soil = mesh(new THREE.BoxGeometry(1.7, 0.12, 0.8), std(0x4a3220, 1));
  soil.position.set(0, 0.06, 0); g.add(soil);
  for (let i = 0; i < 7; i++) {
    const fx = (r() - 0.5) * 1.4, fz = (r() - 0.5) * 0.55, h = 0.3 + r() * 0.14;
    const col = FLOWER_COLS[i % FLOWER_COLS.length];
    const f = new THREE.Group();
    f.position.set(fx, 0.1, fz);
    const stem = mesh(new THREE.CylinderGeometry(0.018, 0.024, h, 6), std(0x3f8a2e, 0.9));
    stem.position.y = h / 2; f.add(stem);
    const leaf = mesh(new THREE.SphereGeometry(0.07, 8, 6), std(0x4a9a34, 0.9));
    leaf.scale.set(1.6, 0.25, 0.8); leaf.position.set(0.07, h * 0.55, 0); leaf.rotation.z = -0.4; f.add(leaf);
    const bloom = new THREE.Group();
    bloom.position.y = h + 0.02;
    for (let k = 0; k < 5; k++) {
      const pa = (k / 5) * Math.PI * 2;
      const petal = mesh(new THREE.SphereGeometry(0.05, 8, 6), std(col, 0.8));
      petal.scale.set(1, 0.55, 1);
      petal.position.set(Math.cos(pa) * 0.06, 0, Math.sin(pa) * 0.06);
      bloom.add(petal);
    }
    const center = mesh(new THREE.SphereGeometry(0.045, 8, 6), std(col === 0xffd21f ? 0xe87a3a : 0xffd21f, 0.8));
    center.position.y = 0.015; bloom.add(center);
    f.add(bloom); g.add(f);
    refs.push({ group: f, baseRz: 0, phase: cx + cz + i * 1.3 });
  }
  g.position.set(cx, 0, cz);
  return { group: g, refs };
}

// RUMPUT HELAI: bilah individu ramping meruncing (BUKAN kerucut).
function bladeGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(0.09, 1, 1, 3);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i) + 0.5;
    pos.setX(i, pos.getX(i) * (1 - y * 0.85));
    pos.setZ(i, pos.getZ(i) + y * y * 0.14);
  }
  geo.computeVertexNormals();
  return geo;
}
const BLADE_GEO = bladeGeometry();
const BLADE_MAT = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, side: THREE.DoubleSide });
type BladeSeed = { x: number; z: number; h: number; ry: number; tilt: number; phase: number };
function buildBlades(seeds: BladeSeed[]): THREE.InstancedMesh {
  const m = new THREE.InstancedMesh(BLADE_GEO, BLADE_MAT, seeds.length);
  const dummy = new THREE.Object3D();
  seeds.forEach((s, i) => {
    dummy.position.set(s.x, s.h / 2, s.z);
    dummy.rotation.set(s.tilt, s.ry, 0);
    dummy.scale.set(1, s.h, 1);
    dummy.updateMatrix();
    m.setMatrixAt(i, dummy.matrix);
    m.setColorAt(i, new THREE.Color(i % 2 ? 0x58b53e : 0x4fae3a));
  });
  m.instanceMatrix.needsUpdate = true;
  if (m.instanceColor) m.instanceColor.needsUpdate = true;
  return m;
}

// Geseran lembaran seng per adegan (-1 menyusut .. +1 memuai penuh).
function sheetShift(sceneId: number, u: number): number {
  switch (sceneId) {
    case 2: return lerp(0.3, 1, u);        // siang sangat panas: memuai
    case 3: case 4: case 5: case 6: case 7: return lerp(0.6, -1, Math.min(1, u * 1.4)); // malam menyusut
    case 9: return lerp(-0.4, 1, u);       // penjelasan memuai
    case 10: case 11: return lerp(1, -1, u); // menyusut melawan paku
    case 12: return lerp(1, -1, u);        // panas -> bunyi keras
    case 13: return lerp(-0.3, 0, u);      // paku dikencangkan
    case 14: case 15: return 0;
    default: return 0.2;
  }
}

type LightParams = { bg: number; hemi: number; hemiGround: number; hemiInt: number; sun: number; sunInt: number; amb: number; ambInt: number };
const LIGHTS: Record<string, LightParams> = {
  pagi: { bg: 0xf2d8a0, hemi: 0xffe8c0, hemiGround: 0x5a6a3a, hemiInt: 1.15, sun: 0xffd890, sunInt: 1.5, amb: 0xe8d0a8, ambInt: 0.55 },
  siang: { bg: 0x7ec8e8, hemi: 0xdff4ff, hemiGround: 0x4a6a38, hemiInt: 1.2, sun: 0xffffff, sunInt: 1.65, amb: 0xcfe8f0, ambInt: 0.6 },
  sore: { bg: 0xe9b96f, hemi: 0xffe0b0, hemiGround: 0x5a6a3a, hemiInt: 1.1, sun: 0xffb85a, sunInt: 1.4, amb: 0xd8b890, ambInt: 0.5 },
  malam: { bg: 0x16264a, hemi: 0x8a9ac8, hemiGround: 0x1a2438, hemiInt: 0.95, sun: 0xc8d8f0, sunInt: 0.55, amb: 0x3a4a68, ambInt: 0.72 },
};

type SwayRef = { mesh: THREE.Object3D; baseRx: number; phase: number };
type CloudRef = { mesh: THREE.Mesh; baseX: number; phase: number };

function buildDunia() {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xffe8c0, 0x5a6a3a, 1.15);
  const sun = new THREE.DirectionalLight(0xffd890, 1.5);
  sun.position.set(8, 6, 4);
  const amb = new THREE.AmbientLight(0xe8d0a8, 0.55);
  root.add(hemi, sun, amb);

  const sunDisc = mesh(new THREE.SphereGeometry(0.9, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffe9a8, fog: false }));
  sunDisc.position.set(9, 5.5, -14); root.add(sunDisc);
  const moonDisc = mesh(new THREE.SphereGeometry(1.05, 20, 14), new THREE.MeshBasicMaterial({ color: 0xf2ead8, fog: false }));
  moonDisc.position.set(5.2, 8.0, -13); root.add(moonDisc);
  // bintang malam
  const stars = new THREE.Group();
  const sr = mulberry32(20261221);
  for (let i = 0; i < 70; i++) {
    const st = mesh(new THREE.SphereGeometry(0.05 + sr() * 0.05, 6, 4), new THREE.MeshBasicMaterial({ color: 0xffffff, fog: false }));
    st.position.set(-13 + sr() * 26, 5.5 + sr() * 6, -14 - sr() * 2);
    stars.add(st);
  }
  root.add(stars);
  const clouds = new THREE.Group();
  const cloudRefs: CloudRef[] = [];
  for (const [x, y, z, s, c] of [
    [-6, 8.0, -12, 2.2, 0xfff2dd], [-1, 9.0, -13, 2.8, 0xffe8c8], [3, 7.6, -12.5, 2.0, 0xfff2dd],
    [-11, 7.0, -11, 1.8, 0xfff2dd], [11, 6.8, -11, 1.6, 0xffe8c8],
  ] as const) {
    const cloud = mesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.95, fog: false }));
    cloud.scale.set(s, s * 0.32, s * 0.55);
    cloud.position.set(x, y, z);
    clouds.add(cloud);
    cloudRefs.push({ mesh: cloud, baseX: x, phase: x * 0.7 });
  }
  root.add(clouds);
  for (const [x, z, s, c] of [[-9, -13, 4.5, 0x5a7a48], [1, -14, 5.5, 0x4a6a42], [10, -13, 4.0, 0x5a7a48]] as const) {
    const hill = mesh(new THREE.SphereGeometry(1, 20, 12), std(c, 1));
    hill.scale.set(s, s * 0.35, s * 0.5);
    hill.position.set(x, 0, z); root.add(hill);
  }
  // rumah tetangga jauh kiri-kanan (bg)
  for (const [hx, hz, ry] of [[-10.5, -7.5, 0.35], [10.5, -7.0, -0.3]] as const) {
    const nb = new THREE.Group();
    const w = mesh(new THREE.BoxGeometry(4.2, 2.6, 3.4), new THREE.MeshStandardMaterial({ map: plasterTexture(), roughness: 0.95 }));
    w.position.y = 1.3; nb.add(w);
    const zincMat = new THREE.MeshStandardMaterial({ map: zincTexture(), roughness: 0.5, metalness: 0.5 });
    for (const s of [-1, 1]) {
      const slab = mesh(new THREE.BoxGeometry(4.8, 0.09, 2.2), zincMat);
      slab.position.set(0, 3.25, s * 0.85);
      slab.rotation.x = s * 0.55; nb.add(slab);
    }
    nb.position.set(hx, 0, hz); nb.rotation.y = ry;
    root.add(nb);
  }

  const baseTex = grassTexture();
  baseTex.wrapS = baseTex.wrapT = THREE.RepeatWrapping;
  baseTex.repeat.set(2, 2);
  const base = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: baseTex, roughness: 0.95 }));
  base.rotation.x = -Math.PI / 2; root.add(base);
  const roadTex = stoneTexture();
  roadTex.wrapS = roadTex.wrapT = THREE.RepeatWrapping;
  roadTex.repeat.set(3, 1);
  const road = mesh(new THREE.PlaneGeometry(28, 3.6), new THREE.MeshStandardMaterial({ map: roadTex, roughness: 0.95 }));
  road.rotation.x = -Math.PI / 2;
  road.position.set(0, 0.02, 5.4); root.add(road);
  // jalan setapak ke teras
  const path = mesh(new THREE.PlaneGeometry(1.4, 4.6), new THREE.MeshStandardMaterial({ map: roadTex, roughness: 0.95 }));
  path.rotation.x = -Math.PI / 2;
  path.position.set(-1.5, 0.025, 1.6); root.add(path);

  const house = buildHouse();
  root.add(house.group);
  const windowLight = new THREE.PointLight(0xffc878, 0, 9, 1.5);
  windowLight.position.set(0.8, 1.8, -0.9); root.add(windowLight);

  const detail = buildDetail();
  root.add(detail.group);
  const ladder = buildLadder();
  root.add(ladder);
  root.add(buildSign());

  // jemuran kiri halaman
  const jemuran = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  for (const sx of [-1.3, 1.3]) {
    const post = mesh(new THREE.CylinderGeometry(0.045, 0.055, 1.9, 8), wood);
    post.position.set(sx, 0.95, 0); jemuran.add(post);
  }
  const line = mesh(new THREE.CylinderGeometry(0.012, 0.012, 2.6, 6), std(0x444444, 0.8));
  line.rotation.z = Math.PI / 2; line.position.y = 1.82; jemuran.add(line);
  for (const [cx, col] of [[-0.85, 0xe2453c], [-0.25, 0xf4f1ea], [0.35, 0x2a6ab0], [0.9, 0xffd21f]] as const) {
    const cloth = mesh(new THREE.BoxGeometry(0.48, 0.62, 0.03), std(col, 0.9));
    cloth.position.set(cx, 1.48, 0); jemuran.add(cloth);
  }
  jemuran.position.set(-5.6, 0, -1.8);
  jemuran.rotation.y = 0.4;
  root.add(jemuran);

  // cincin bunyi TEK di atap + label TEK!
  const tekRings: THREE.Mesh[] = [];
  for (const [tx, ty, tz] of [[1.9, 4.05, -2.35], [-1.4, 4.35, -2.75], [0.4, 3.55, -1.95]] as const) {
    const ring = mesh(new THREE.TorusGeometry(0.42, 0.045, 8, 28),
      new THREE.MeshBasicMaterial({ color: 0xffd21f, transparent: true, opacity: 0.9, fog: false }));
    ring.position.set(tx, ty, tz);
    ring.rotation.x = 0.62;
    root.add(ring);
    tekRings.push(ring);
  }
  const tekLabel = mesh(new THREE.PlaneGeometry(1.5, 0.75),
    new THREE.MeshBasicMaterial({ map: tekTexture(), transparent: true, fog: false }));
  tekLabel.position.set(2.0, 4.95, -2.3);
  root.add(tekLabel);

  // berkas senter (kerucut tembus pandang) ke atap
  const beams: THREE.Mesh[] = [];
  for (const [bx, by, bz, rx, len] of [[2.3, 3.3, -1.7, 2.36, 3.2], [1.15, 2.65, -0.3, 2.09, 4.6]] as const) {
    const beam = mesh(new THREE.ConeGeometry(0.7, len, 16, 1, true),
      new THREE.MeshBasicMaterial({ color: 0xffe9a8, transparent: true, opacity: 0.18, depthWrite: false, side: THREE.DoubleSide }));
    beam.position.set(bx, by, bz);
    beam.rotation.x = rx;
    root.add(beam);
    beams.push(beam);
  }

  const mango = buildTree(21, [0xe8b83a, 0xe87a2a]);
  mango.position.set(6.8, 0, -4.6); root.add(mango);
  const jambu = buildTree(31, [0xe8a8b8, 0xd88a9a]);
  jambu.position.set(-6.8, 0, -4.8); jambu.scale.setScalar(0.92); root.add(jambu);

  const flowers: FlowerRef[] = [];
  for (const [bx, bz, bs] of [[-4.2, 2.6, 20261218], [3.9, 2.8, 20261219], [-5.8, 0.4, 20261222], [5.6, 0.6, 20261223]] as const) {
    const bed = buildFlowerBed(bx, bz, bs);
    root.add(bed.group);
    for (const r of bed.refs) flowers.push(r);
  }

  const grassSeeds: BladeSeed[] = [];
  const gr = mulberry32(20261224);
  for (let i = 0; i < 240; i++) {
    let x: number, z: number;
    if (i % 2 === 0) { x = -8.5 + gr() * 17; z = 3.4 + gr() * 0.9; }
    else {
      x = -8.5 + gr() * 17; z = -1.2 + gr() * 4.2;
      if (Math.abs(x) < 3.6 && z < -0.6) continue; // bukan di rumah/teras
      if (Math.abs(x - 4.7) < 1.8 && Math.abs(z + 1.4) < 1.2) continue; // bukan di panel
      if (Math.abs(x + 1.5) < 0.9) continue; // bukan di setapak
    }
    grassSeeds.push({ x, z, h: 0.25 + gr() * 0.22, ry: gr() * Math.PI * 2, tilt: (gr() - 0.5) * 0.3, phase: i * 1.7 });
  }
  const grassBlades = buildBlades(grassSeeds);
  root.add(grassBlades);
  for (const [x, z, s, c] of [[-6.4, -3.4, 0.72, 0x4fae3a], [7.8, -3.6, 0.78, 0x3f9a2e], [-6.6, 3.6, 0.6, 0x58b53e], [7.9, 3.7, 0.66, 0x4aa832]] as const) {
    const bush = outlined(new THREE.SphereGeometry(s, 16, 12), std(c, 0.9), 1.04);
    bush.position.set(x, s * 0.55, z); root.add(bush);
    const top = outlined(new THREE.SphereGeometry(s * 0.6, 14, 10), std(c, 0.9), 1.04);
    top.position.set(x + s * 0.25, s * 0.95, z); root.add(top);
  }
  root.add(buildFence());

  const fronds: SwayRef[] = [];
  for (const t of [mango, jambu]) for (const r of ((t.userData.fronds ?? []) as SwayRef[])) fronds.push(r);

  return { root, hemi, sun, amb, house, detail, ladder, clouds, fronds, cloudRefs, flowers, grassBlades, grassSeeds, sunDisc, moonDisc, stars, windowLight, tekRings, tekLabel, beams };
}

export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xf2d8a0);
  private chars: Record<string, RianChar>;
  private dunia: ReturnType<typeof buildDunia>;
  private dummy = new THREE.Object3D();

  constructor() {
    this.dunia = buildDunia();
    this.root.add(this.dunia.root);
    this.chars = {
      wiryo: new RianChar(WIRYO_OUTFIT, 5),
      painem: new RianChar(PAINEM_OUTFIT, 9),
      dedi: new RianChar(DEDI_OUTFIT, 7),
      tukang: new RianChar(TUKANG_OUTFIT, 11),
      cucu: new RianChar(CUCU_OUTFIT, 4),
      warga: new RianChar(WARGA_OUTFIT, 13),
    };
    for (const c of Object.values(this.chars)) this.root.add(c.group);
  }

  private setLight(kind: string) {
    const W = this.dunia;
    const L = LIGHTS[kind] ?? LIGHTS.pagi;
    this.background.set(L.bg);
    W.hemi.color.set(L.hemi);
    W.hemi.groundColor.set(L.hemiGround);
    W.hemi.intensity = L.hemiInt;
    W.sun.color.set(L.sun);
    W.sun.intensity = L.sunInt;
    W.amb.color.set(L.amb);
    W.amb.intensity = L.ambInt;
    (W.sunDisc.material as THREE.MeshBasicMaterial).color.set(
      kind === "siang" ? 0xfffbe8 : kind === "sore" ? 0xffb85a : 0xffe9a8);
    W.sunDisc.visible = kind !== "malam";
    W.sunDisc.position.set(kind === "siang" ? 2 : kind === "sore" ? 10 : 9, kind === "siang" ? 10 : kind === "sore" ? 3.2 : 5.5, -14);
    W.moonDisc.visible = kind === "malam";
    for (const c of W.clouds.children) {
      const m = (c as THREE.Mesh).material as THREE.MeshBasicMaterial;
      m.color.set(kind === "malam" ? 0x4a5a7a : 0xfff2dd);
      m.opacity = kind === "malam" ? 0.55 : 0.95;
    }
    W.stars.visible = kind === "malam";
    W.windowLight.intensity = kind === "malam" ? 2.8 : 0;
    // jendela menyala hangat di malam
    W.house.glassMat.color.set(kind === "malam" ? 0xffc878 : 0x9fb8c8);
    W.house.glassMat.emissive.set(kind === "malam" ? 0xcc7a20 : 0x000000);
    // kilau panas hanya siang terik
    (W.house.heatGlow.material as THREE.MeshBasicMaterial).opacity = 0;
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    this.setLight(scene.light);
    const W = this.dunia;

    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    driveCam(cam, plan, t, f, KICKS);

    for (const c of Object.values(this.chars)) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.chars[spec.key];
      if (!c) continue;
      c.group.visible = true;
      c.group.scale.setScalar(spec.scale ?? 1);
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? 1.2);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      if (spec.sit) pose.opts.mode = "sit";
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY;
      c.faceCamera(cam.position);
    }

    // ---- SENG MEMUAI-MENYUSUT: lembaran longgar + panel detail bergeser
    // melawan paku tetap; skala x sedikit berubah (memanjang 1 mm
    // divisualkan membesar supaya terbaca).
    const shift = sheetShift(sceneId, u);
    W.house.looseSheet.position.x = 1.9 + shift * 0.14;
    W.house.looseSheet.scale.x = 1 + shift * 0.03;
    W.detail.sheet.position.x = shift * 0.2;
    W.detail.sheet.scale.x = 1 + shift * 0.045;
    // panah: memuai -> panah keluar menyala; menyusut -> panah ke dalam
    const expanding = shift > 0.15;
    const contracting = shift < -0.15;
    W.detail.arrowL.visible = expanding || contracting;
    W.detail.arrowR.visible = expanding || contracting;
    if (contracting) { W.detail.arrowL.rotation.y = Math.PI; W.detail.arrowR.rotation.y = Math.PI; }
    else { W.detail.arrowL.rotation.y = 0; W.detail.arrowR.rotation.y = 0; }

    // ---- BUNYI TEK: cincin mengembang + label TEK! berdenyut tegas
    // di adegan malam berbunyi (3,4,6,11) dan penyusutan (10).
    const tekOn = sceneId === 3 || sceneId === 4 || sceneId === 6 || sceneId === 10 || sceneId === 11;
    for (let i = 0; i < W.tekRings.length; i++) {
      const ring = W.tekRings[i];
      ring.visible = tekOn;
      if (tekOn) {
        const k = ((f * 0.03 + i * 0.33) % 1 + 1) % 1;
        ring.scale.setScalar(0.4 + k * 1.1);
        (ring.material as THREE.MeshBasicMaterial).opacity = 0.95 * (1 - k);
      }
    }
    W.tekLabel.visible = tekOn;
    if (tekOn) {
      const pop = 1 + 0.12 * Math.sin(f * 0.35);
      W.tekLabel.scale.setScalar(pop);
    }

    // ---- SENTER: berkas ke atap adegan 5 (Dedi naik) + 6 (warga)
    W.beams[0].visible = sceneId === 5;
    W.beams[1].visible = sceneId === 6;

    // ---- props per adegan
    W.detail.group.visible = scene.prop === "detail";
    W.ladder.visible = sceneId === 5 || sceneId === 13;

    // ---- ANGIN: bunga, daun, awan, rumput helai
    const gust = 0.6 + 0.4 * Math.sin(f * 0.006);
    for (const fl of W.flowers) fl.group.rotation.z = fl.baseRz + 0.05 * gust * Math.sin(f * 0.11 + fl.phase);
    for (const fr of W.fronds) fr.mesh.rotation.y = 0.03 * gust * Math.sin(f * 0.09 + fr.phase);
    for (const c of W.cloudRefs) c.mesh.position.x = c.baseX + 0.9 * Math.sin(f * 0.002 + c.phase);
    for (let i = 0; i < W.grassSeeds.length; i++) {
      const s = W.grassSeeds[i];
      this.dummy.position.set(s.x, s.h / 2, s.z);
      this.dummy.rotation.set(s.tilt + 0.09 * gust * Math.sin(f * 0.11 + s.phase), s.ry, 0);
      this.dummy.scale.set(1, s.h, 1);
      this.dummy.updateMatrix();
      W.grassBlades.setMatrixAt(i, this.dummy.matrix);
    }
    W.grassBlades.instanceMatrix.needsUpdate = true;
    void TOTAL;
  }
}
