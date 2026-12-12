// Dec12_1900 — Ladang kacang tanah Bu Marni, Kampung Wonosari.
// Tanaman kacang bentuk nyata: daun majemuk (tangkai + 4 anak daun oval
// berpasangan), bunga kuning kecil di atas tanah, ginofor (tangkai tipis
// seperti jarum) memanjang menusuk tanah, polong bertekstur jaring di
// bawah tanah pada muka potongan melintang bedeng tengah (cross-section
// tanah berlapis). Petak kanan kering retak: ginofor membentur tanah
// keras dan gagal berpolong. Gaya hibrida: karakter flat RianChar;
// lingkungan bertekstur fg/mg/bg; cahaya pagi -> siang -> sore keemasan
// -> malam biru + bulan. Seeded PRNG mulberry32 — JANGAN Math.random().
// Gerakan pose-to-pose tegas, TANPA sway lambat karakter. Mulut tertutup.
// update(): driveCam DULU baru faceCamera (perbaikan bug faceCamera).
import * as THREE from "three";
import { STORY, FPS, TOTAL, SCENE_STARTS, SCENE_FRAMES } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";
import { type Outfit } from "../rian/toon";

export const BUTINI_FPS = FPS;
export const BUTINI_TOTAL = TOTAL;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const std = (color: number, rough = 0.95) =>
  new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0 });
const mesh = (geo: THREE.BufferGeometry, mat: THREE.Material) => new THREE.Mesh(geo, mat);

function outlined(geo: THREE.BufferGeometry, mat: THREE.Material, s = 1.06): THREE.Group {
  const g = new THREE.Group();
  const m = new THREE.Mesh(geo, mat);
  const h = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0x111111, side: THREE.BackSide }));
  h.scale.setScalar(s);
  g.add(h); g.add(m);
  return g;
}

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
      g.fillStyle = `rgba(${60 + rnd() * 40},${150 + rnd() * 40},${45 + rnd() * 20},${0.2 + rnd() * 0.25})`;
      g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 10 + rnd() * 36, 6 + rnd() * 22, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
    for (let i = 0; i < 400; i++) {
      g.fillStyle = `rgba(${50 + rnd() * 50},${120 + rnd() * 40},${35 + rnd() * 25},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 2 + rnd() * 4);
    }
    for (const c of ["#e85a7a", "#ffd21f", "#ffffff"]) {
      for (let i = 0; i < 10; i++) {
        g.fillStyle = c; g.beginPath(); g.arc(rnd() * w, rnd() * h, 3 + rnd() * 3, 0, Math.PI * 2); g.fill();
      }
    }
  });
}
function dirtTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#8a6a42"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 500; i++) {
      g.fillStyle = `rgba(${70 + rnd() * 60},${55 + rnd() * 45},${35 + rnd() * 25},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 2 + rnd() * 4);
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
  });
}
function plasterTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#d8cbb0"; g.fillRect(0, 0, w, h);
    const rb = mulberry32(20261213);
    for (let y = 0; y < h; y += 32) {
      const off = (y / 32) % 2 ? 32 : 0;
      for (let x = -64; x < w; x += 64) {
        g.fillStyle = `rgba(${170 + rb() * 30},${115 + rb() * 25},${75 + rb() * 20},${0.10 + rb() * 0.08})`;
        g.fillRect(x + off + 2, y + 2, 60, 28);
      }
      g.fillStyle = "rgba(120,80,50,0.4)"; g.fillRect(0, y, w, 3);
    }
  });
}
function roofTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#b84a28"; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 32) {
      for (let x = 0; x < w; x += 32) {
        g.fillStyle = `rgba(${205 + rnd() * 35},${95 + rnd() * 25},${45 + rnd() * 15},0.6)`;
        g.beginPath(); g.arc(x + 16, y + 16, 14, 0, Math.PI * 2); g.fill();
      }
      g.fillStyle = "rgba(70,25,12,0.55)"; g.fillRect(0, y + 28, w, 4);
    }
  });
}
// Muka potongan tanah berlapis: topsoil gelap lembap, cokelat, oker,
// kerikil + akar halus — cross-section bedeng tengah.
function soilProfileTexture(): THREE.CanvasTexture {
  return canvasTex(512, 160, (g, w, h) => {
    const bands: [number, string][] = [[0, "#3a2817"], [0.28, "#5a3d22"], [0.55, "#7a5630"], [0.8, "#96703e"], [1, "#a8844e"]];
    for (let i = 0; i < bands.length - 1; i++) {
      g.fillStyle = bands[i][1];
      g.fillRect(0, bands[i][0] * h, w, (bands[i + 1][0] - bands[i][0]) * h + 2);
    }
    const r = mulberry32(20261214);
    for (let i = 0; i < 900; i++) {
      g.fillStyle = `rgba(${40 + r() * 90},${28 + r() * 60},${14 + r() * 34},${0.25 + r() * 0.4})`;
      g.fillRect(r() * w, r() * h, 2 + r() * 5, 2 + r() * 4);
    }
    // kerikil terang di lapisan bawah
    for (let i = 0; i < 60; i++) {
      g.fillStyle = `rgba(210,190,160,${0.5 + r() * 0.4})`;
      g.beginPath(); g.ellipse(r() * w, h * (0.62 + r() * 0.36), 3 + r() * 6, 2 + r() * 4, r() * 3, 0, Math.PI * 2); g.fill();
    }
    // akar halus menjalar dari atas
    g.strokeStyle = "rgba(220,200,165,0.55)"; g.lineWidth = 1.6;
    for (let i = 0; i < 26; i++) {
      let x = r() * w, y = 0;
      g.beginPath(); g.moveTo(x, y);
      while (y < h * (0.4 + r() * 0.5)) { y += 8 + r() * 10; x += (r() - 0.5) * 16; g.lineTo(x, y); }
      g.stroke();
    }
  });
}
// Tanah kering retak petak kemarau.
function crackedTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#b08a58"; g.fillRect(0, 0, w, h);
    const r = mulberry32(20261215);
    for (let i = 0; i < 500; i++) {
      g.fillStyle = `rgba(${140 + r() * 60},${105 + r() * 40},${60 + r() * 30},${0.3 + r() * 0.4})`;
      g.fillRect(r() * w, r() * h, 3 + r() * 8, 2 + r() * 5);
    }
    g.strokeStyle = "rgba(58,38,20,0.85)"; g.lineWidth = 3;
    for (let i = 0; i < 34; i++) {
      let x = r() * w, y = r() * h;
      g.beginPath(); g.moveTo(x, y);
      for (let k = 0; k < 5; k++) { x += (r() - 0.5) * 90; y += (r() - 0.5) * 50; g.lineTo(x, y); }
      g.stroke();
    }
  });
}
// Kulit polong kacang: cokelat muda + jaring urat (tekstur khas kacang tanah).
function podTexture(): THREE.CanvasTexture {
  return canvasTex(128, 128, (g, w, h) => {
    g.fillStyle = "#c8a068"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "rgba(122,84,42,0.75)"; g.lineWidth = 2;
    for (let x = -h; x < w + h; x += 11) {
      g.beginPath(); g.moveTo(x, 0); g.lineTo(x + h, h); g.stroke();
      g.beginPath(); g.moveTo(x + h, 0); g.lineTo(x, h); g.stroke();
    }
    const r = mulberry32(20261216);
    for (let i = 0; i < 120; i++) {
      g.fillStyle = `rgba(90,60,30,${0.15 + r() * 0.25})`;
      g.fillRect(r() * w, r() * h, 2, 2);
    }
  });
}
function signTexture(text: string, sub: string): THREE.CanvasTexture {
  return canvasTex(512, 160, (g, w, h) => {
    g.fillStyle = "#a83226"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "#ffffff"; g.lineWidth = 8; g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#ffffff"; g.textAlign = "center";
    g.font = "900 52px 'DejaVu Sans', Arial, sans-serif";
    g.fillText(text, w / 2, 72);
    g.font = "700 34px 'DejaVu Sans', Arial, sans-serif";
    g.fillText(sub, w / 2, 122);
  });
}

// ---------------------------------------------------------------- karakter
const MARNI_OUTFIT: Outfit = { jacket: "#7a4a8a", pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: "#9a5aa8", hair: "#e8e0d0", build: "stout" };
const SUROTO_OUTFIT: Outfit = { jacket: "#5a7a3a", pants: "#3b3f52", boots: "#3a2a1a", hat: "cap", cap: "#c8a83a", hair: "#2a1e14", moustache: "#2a1e14", build: "stout" };
const PENYULUH_OUTFIT: Outfit = { jacket: "#3a6a8a", pants: "#2e3440", boots: "#3a2a1a", hat: "cap", cap: "#284a66", hair: "#1a1512" };
const CUCU_OUTFIT: Outfit = { jacket: "#e2453c", pants: "#33507a", boots: "#4a3426", hat: "cap", cap: "#2a7a4a", build: "kid" };
const SEED: Record<string, number> = { marni: 7, suroto: 9, penyuluh: 12, cucu: 14 };
const KICKS: Kick[] = [];

// ---------------------------------------------------------------- pohon bg
function buildTree(seed: number, fruitCol: number): THREE.Group {
  const g = new THREE.Group();
  const fronds: { mesh: THREE.Object3D; baseRx: number; phase: number }[] = [];
  g.userData.fronds = fronds;
  const trunk = mesh(new THREE.CylinderGeometry(0.2, 0.32, 3.2, 10), std(0x5a3a22, 1));
  trunk.position.y = 1.6; g.add(trunk);
  const greens = [0x2f7a24, 0x3f9a2e, 0x4fae3a];
  const blobs: [number, number, number, number][] = [
    [0, 4.0, 0, 1.6], [-1.0, 3.6, 0.3, 1.1], [1.0, 3.7, -0.2, 1.15], [0, 4.7, 0, 1.0], [0.2, 3.5, 0.9, 1.0],
  ];
  blobs.forEach(([x, y, z, s], i) => {
    const b = outlined(new THREE.SphereGeometry(s, 16, 12), std(greens[i % 3], 0.9), 1.03);
    b.position.set(x, y, z); g.add(b);
    fronds.push({ mesh: b, baseRx: 0, phase: seed + i * 1.9 });
  });
  const mr = mulberry32(seed + 7);
  for (let i = 0; i < 8; i++) {
    const fruit = mesh(new THREE.SphereGeometry(0.12, 10, 8), std(fruitCol, 0.85));
    fruit.scale.set(1, 1.25, 1);
    const a = mr() * Math.PI * 2;
    fruit.position.set(Math.cos(a) * (0.9 + mr() * 0.6), 3.2 + mr() * 1.0, Math.sin(a) * (0.9 + mr() * 0.6));
    g.add(fruit);
  }
  return g;
}

// Polong kacang: dua tonjolan + lekukan tengah, kulit berjaring.
const POD_MAT = new THREE.MeshStandardMaterial({ map: podTexture(), roughness: 0.9 });
function buildPod(s = 1): THREE.Group {
  const g = new THREE.Group();
  for (const dy of [-0.11, 0.11]) {
    const b = mesh(new THREE.SphereGeometry(0.13, 12, 10), POD_MAT);
    b.scale.set(0.82, 1.05, 0.82);
    b.position.y = dy;
    g.add(b);
  }
  const waist = mesh(new THREE.TorusGeometry(0.085, 0.028, 8, 14), std(0xa87e4e, 0.9));
  waist.rotation.x = Math.PI / 2;
  g.add(waist);
  const tip = mesh(new THREE.ConeGeometry(0.035, 0.09, 8), std(0xa87e4e, 0.9));
  tip.position.y = -0.27; tip.rotation.x = Math.PI;
  g.add(tip);
  g.scale.setScalar(s);
  return g;
}

// Ayam kampung: badan putih, jengger merah, paruh oranye — mematuk tanah.
function buildChicken(): { group: THREE.Group; head: THREE.Group } {
  const g = new THREE.Group();
  const body = outlined(new THREE.SphereGeometry(0.26, 14, 10), std(0xf2ead8, 0.9), 1.04);
  body.scale.set(1.25, 0.95, 0.9); body.position.y = 0.38; g.add(body);
  const tail = mesh(new THREE.ConeGeometry(0.14, 0.42, 8), std(0xd8c8a8, 0.9));
  tail.position.set(-0.34, 0.55, 0); tail.rotation.z = 0.9; g.add(tail);
  const head = new THREE.Group(); head.position.set(0.3, 0.55, 0);
  const skull = mesh(new THREE.SphereGeometry(0.13, 12, 10), std(0xf2ead8, 0.9));
  skull.position.y = 0.1; head.add(skull);
  const comb = mesh(new THREE.SphereGeometry(0.07, 8, 6), std(0xd23a2a, 0.8));
  comb.scale.set(1.2, 0.7, 0.4); comb.position.set(0, 0.24, 0); head.add(comb);
  const beak = mesh(new THREE.ConeGeometry(0.05, 0.16, 8), std(0xe87a2a, 0.8));
  beak.rotation.z = -Math.PI / 2; beak.position.set(0.16, 0.08, 0); head.add(beak);
  for (const s of [-1, 1]) {
    const eye = mesh(new THREE.SphereGeometry(0.02, 6, 6), std(0x111111, 0.6));
    eye.position.set(0.08, 0.14, s * 0.11); head.add(eye);
  }
  g.add(head);
  for (const s of [-1, 1]) {
    const leg = mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.24, 6), std(0xe8a83a, 0.9));
    leg.position.set(0.05, 0.12, s * 0.1); g.add(leg);
  }
  return { group: g, head };
}

// Cangkul penyuluh/petani.
function buildHoe(): THREE.Group {
  const g = new THREE.Group();
  const handle = mesh(new THREE.CylinderGeometry(0.03, 0.035, 1.25, 8), std(0x9a7a42, 0.9));
  handle.position.y = 0.62; handle.rotation.z = 0.35; g.add(handle);
  const blade = mesh(new THREE.BoxGeometry(0.34, 0.2, 0.04), std(0x6a7078, 0.5));
  blade.position.set(0.28, 0.1, 0); blade.rotation.z = 0.5; g.add(blade);
  return g;
}

// Keranjang panen anyaman + polong menumpuk.
function buildBasket(): THREE.Group {
  const g = new THREE.Group();
  const tex = canvasTex(128, 96, (gg, w, h) => {
    for (let y = 0; y < h; y += 12) { gg.fillStyle = (y / 12) % 2 ? "#c8a86a" : "#a8844a"; gg.fillRect(0, y, w, 12); }
    for (let x = 0; x < w; x += 16) { gg.fillStyle = "rgba(90,60,30,0.35)"; gg.fillRect(x, 0, 2, h); }
  });
  const body = mesh(new THREE.CylinderGeometry(0.42, 0.3, 0.44, 14, 1, true),
    new THREE.MeshStandardMaterial({ map: tex, roughness: 0.95, side: THREE.DoubleSide }));
  body.position.y = 0.22; g.add(body);
  const bottom = mesh(new THREE.CircleGeometry(0.3, 14), std(0xa8844a, 0.95));
  bottom.rotation.x = -Math.PI / 2; bottom.position.y = 0.02; g.add(bottom);
  const r = mulberry32(20261217);
  for (let i = 0; i < 9; i++) {
    const pod = buildPod(0.85);
    pod.position.set((r() - 0.5) * 0.5, 0.42 + r() * 0.1, (r() - 0.5) * 0.5);
    pod.rotation.set(r() * 3, r() * 3, r() * 3);
    g.add(pod);
  }
  return g;
}

function buildFence(len: number): THREE.Group {
  const g = new THREE.Group();
  const n = Math.max(2, Math.round(len / 1.2));
  for (let i = 0; i <= n; i++) {
    const post = mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.1, 8), std(0x9a7a42, 0.95));
    post.position.set(-len / 2 + (i * len) / n, 0.55, 0); g.add(post);
  }
  for (const y of [0.45, 0.9]) {
    const rail = mesh(new THREE.CylinderGeometry(0.035, 0.035, len, 8), std(0xb08a4a, 0.95));
    rail.rotation.z = Math.PI / 2; rail.position.y = y; g.add(rail);
  }
  return g;
}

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

function buildHouse(x: number, z: number, rotY: number): THREE.Group {
  const g = new THREE.Group();
  const wall = mesh(new THREE.BoxGeometry(5.0, 3.0, 4.0), new THREE.MeshStandardMaterial({ map: plasterTexture(), roughness: 0.95 }));
  wall.position.y = 1.5; g.add(wall);
  const door = mesh(new THREE.BoxGeometry(1.0, 2.1, 0.08), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 }));
  door.position.set(-1.2, 1.05, 2.02); g.add(door);
  const winFrame = mesh(new THREE.BoxGeometry(1.2, 1.2, 0.08), std(0x6a4a2a, 0.9));
  winFrame.position.set(1.2, 1.7, 2.0); g.add(winFrame);
  const glass = mesh(new THREE.PlaneGeometry(1.0, 1.0), new THREE.MeshStandardMaterial({ color: 0x9fb8c8, roughness: 0.12, metalness: 0.1 }));
  glass.position.set(1.2, 1.7, 2.05); g.add(glass);
  const roofMat = new THREE.MeshStandardMaterial({ map: roofTexture(), roughness: 0.95 });
  for (const s of [-1, 1]) {
    const slab = mesh(new THREE.BoxGeometry(5.8, 0.12, 2.6), roofMat);
    slab.position.set(0, 3.5, s * 1.05); slab.rotation.x = s * 0.42; g.add(slab);
  }
  const ridge = mesh(new THREE.BoxGeometry(5.8, 0.14, 0.24), std(0x8a3a20));
  ridge.position.set(0, 3.9, 0); g.add(ridge);
  g.position.set(x, 0, z); g.rotation.y = rotY;
  return g;
}

// ---------------------------------------------------------------- dunia
type LightParams = { bg: number; hemi: number; hemiGround: number; hemiInt: number; sun: number; sunInt: number; amb: number; ambInt: number };
const LIGHTS: Record<string, LightParams> = {
  pagi: { bg: 0xf2d8a0, hemi: 0xffe8c0, hemiGround: 0x5a6a3a, hemiInt: 1.15, sun: 0xffd890, sunInt: 1.5, amb: 0xe8d0a8, ambInt: 0.55 },
  siang: { bg: 0x7ec8e8, hemi: 0xdff4ff, hemiGround: 0x4a6a38, hemiInt: 1.2, sun: 0xffffff, sunInt: 1.6, amb: 0xcfe8f0, ambInt: 0.6 },
  sore: { bg: 0xe9b96f, hemi: 0xffe0b0, hemiGround: 0x5a6a3a, hemiInt: 1.1, sun: 0xffb85a, sunInt: 1.4, amb: 0xd8b890, ambInt: 0.5 },
  malam: { bg: 0x1a2a4a, hemi: 0x8a9ac8, hemiGround: 0x1a2438, hemiInt: 0.95, sun: 0xc8d8f0, sunInt: 0.55, amb: 0x3a4a68, ambInt: 0.7 },
};
type SwayRef = { mesh: THREE.Object3D; baseRx: number; phase: number };
type CloudRef = { mesh: THREE.Mesh; baseX: number; phase: number };

// Posisi tanaman kacang di bedeng (x, z, yDasar, skala, layu?)
type PlantSpot = { x: number; z: number; y: number; s: number; wilt: boolean };
function plantSpots(): PlantSpot[] {
  const spots: PlantSpot[] = [];
  const r = mulberry32(20261218);
  // bedeng belakang dua baris
  for (const z of [-4.7, -3.7]) {
    for (let x = -6.2; x <= 6.2; x += 1.05) {
      spots.push({ x: x + (r() - 0.5) * 0.3, z: z + (r() - 0.5) * 0.25, y: 0.32, s: 0.9 + r() * 0.35, wilt: false });
    }
  }
  // bedeng kiri subur
  for (let x = -4.9; x <= -2.3; x += 0.85) {
    spots.push({ x, z: -2.0 + (r() - 0.5) * 0.3, y: 0.42, s: 1.0 + r() * 0.3, wilt: false });
  }
  // petak kanan KERING: tanaman jarang + layu
  for (let x = 2.5; x <= 4.9; x += 1.2) {
    spots.push({ x, z: -2.0 + (r() - 0.5) * 0.3, y: 0.42, s: 0.62 + r() * 0.15, wilt: true });
  }
  // bedeng tengah (cross-section) tanaman pendamping di atasnya
  for (const x of [-1.35, 1.25]) {
    spots.push({ x, z: -2.15, y: 0.95, s: 1.05, wilt: false });
  }
  return spots;
}

// Daun majemuk kacang: tangkai + 4 anak daun oval (2 pasang) per daun,
// 7 daun per tanaman — semua InstancedMesh (anak daun, tangkai, bunga).
function buildPeanutField(spots: PlantSpot[]): THREE.Group {
  const g = new THREE.Group();
  const r = mulberry32(20261219);
  const leafMats: THREE.Matrix4[] = [];
  const leafCols: THREE.Color[] = [];
  const stemMats: THREE.Matrix4[] = [];
  const flowerMats: THREE.Matrix4[] = [];
  const dummy = new THREE.Object3D();
  const greens = [0x3f9a2e, 0x4fae3a, 0x58b53e, 0x2f8a24];
  for (const p of spots) {
    const leaves = p.wilt ? 4 : 7;
    for (let i = 0; i < leaves; i++) {
      const a = (i / leaves) * Math.PI * 2 + r() * 0.7;
      const tilt = p.wilt ? 0.95 : 0.45 + r() * 0.35; // layu: daun terkulai
      const len = (0.34 + r() * 0.14) * p.s;
      const dir = new THREE.Vector3(Math.cos(a) * Math.sin(tilt), Math.cos(tilt), Math.sin(a) * Math.sin(tilt));
      const base = new THREE.Vector3(p.x, p.y, p.z);
      const tip = base.clone().addScaledVector(dir, len);
      // tangkai daun
      dummy.position.copy(base).addScaledVector(dir, len / 2);
      dummy.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().normalize());
      dummy.scale.set(1, len, 1);
      dummy.updateMatrix();
      stemMats.push(dummy.matrix.clone());
      // 4 anak daun: 2 pasang di ujung tangkai
      for (const [along, side] of [[0.72, -1], [0.72, 1], [1.0, -1], [1.0, 1]] as const) {
        const c = base.clone().addScaledVector(dir, len * along);
        const perp = new THREE.Vector3(-Math.sin(a), 0, Math.cos(a));
        c.addScaledVector(perp, side * 0.09 * p.s);
        c.y += 0.02;
        dummy.position.copy(c);
        dummy.rotation.set(-0.5 + (p.wilt ? 0.7 : 0), -a + side * 0.5, side * 0.35);
        const ls = (0.85 + r() * 0.4) * p.s;
        dummy.scale.set(ls, ls, ls);
        dummy.updateMatrix();
        leafMats.push(dummy.matrix.clone());
        leafCols.push(new THREE.Color(p.wilt ? 0x9aa84a : greens[Math.floor(r() * greens.length)]));
      }
    }
    // bunga kuning kecil di ketiak daun bawah (di atas tanah)
    if (!p.wilt && r() < 0.75) {
      const n = 1 + Math.floor(r() * 2);
      for (let i = 0; i < n; i++) {
        const a = r() * Math.PI * 2;
        dummy.position.set(p.x + Math.cos(a) * 0.22 * p.s, p.y + 0.16 * p.s, p.z + Math.sin(a) * 0.22 * p.s);
        dummy.rotation.set(0.4, a, 0);
        dummy.scale.setScalar(p.s);
        dummy.updateMatrix();
        flowerMats.push(dummy.matrix.clone());
      }
    }
  }
  const leafGeo = new THREE.SphereGeometry(0.11, 10, 8);
  leafGeo.scale(1.35, 0.22, 0.85); // anak daun oval pipih
  const leafMesh = new THREE.InstancedMesh(leafGeo,
    new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85 }), leafMats.length);
  leafMats.forEach((m, i) => { leafMesh.setMatrixAt(i, m); leafMesh.setColorAt(i, leafCols[i]); });
  leafMesh.instanceMatrix.needsUpdate = true;
  if (leafMesh.instanceColor) leafMesh.instanceColor.needsUpdate = true;
  g.add(leafMesh);
  const stemGeo = new THREE.CylinderGeometry(0.014, 0.02, 1, 6);
  const stemMesh = new THREE.InstancedMesh(stemGeo, std(0x4a7a2e, 0.9), stemMats.length);
  stemMats.forEach((m, i) => stemMesh.setMatrixAt(i, m));
  stemMesh.instanceMatrix.needsUpdate = true;
  g.add(stemMesh);
  // bunga kacang: mahkota kuning kupu-kupu kecil
  const flowerGeo = new THREE.SphereGeometry(0.055, 10, 8);
  flowerGeo.scale(1.3, 0.75, 0.55);
  const flowerMesh = new THREE.InstancedMesh(flowerGeo,
    new THREE.MeshStandardMaterial({ color: 0xffc81f, roughness: 0.7, emissive: 0x664d00 }), flowerMats.length);
  flowerMats.forEach((m, i) => flowerMesh.setMatrixAt(i, m));
  flowerMesh.instanceMatrix.needsUpdate = true;
  g.add(flowerMesh);
  return g;
}

function buildDunia() {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xffe8c0, 0x5a6a3a, 1.15);
  const sun = new THREE.DirectionalLight(0xffd890, 1.5);
  sun.position.set(8, 6, 4);
  const amb = new THREE.AmbientLight(0xe8d0a8, 0.55);
  root.add(hemi, sun, amb);

  const sunDisc = mesh(new THREE.SphereGeometry(0.9, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffe9a8, fog: false }));
  sunDisc.position.set(9, 5.5, -14); root.add(sunDisc);
  const moonDisc = mesh(new THREE.SphereGeometry(0.7, 20, 14), new THREE.MeshBasicMaterial({ color: 0xf2ead8, fog: false }));
  moonDisc.position.set(-10, 10, -4); root.add(moonDisc);
  const clouds = new THREE.Group();
  const cloudRefs: CloudRef[] = [];
  for (const [x, y, z, s, c] of [
    [-6, 8.0, -12, 2.2, 0xfff2dd], [-1, 9.0, -13, 2.8, 0xffe8c8], [4, 7.5, -12.5, 2.0, 0xfff2dd],
    [8, 8.5, -12, 2.4, 0xffe8c8], [-10, 7.0, -11, 1.8, 0xfff2dd], [10, 7.0, -11, 1.6, 0xffe8c8],
  ] as const) {
    const cloud = mesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.95, fog: false }));
    cloud.scale.set(s, s * 0.32, s * 0.55);
    cloud.position.set(x, y, z);
    clouds.add(cloud);
    cloudRefs.push({ mesh: cloud, baseX: x, phase: x * 0.7 });
  }
  root.add(clouds);
  for (const [x, z, s, c] of [[-8, -13, 4.5, 0x5a7a48], [2, -14, 5.5, 0x4a6a42], [10, -13, 4.0, 0x5a7a48]] as const) {
    const hill = mesh(new THREE.SphereGeometry(1, 20, 12), std(c, 1));
    hill.scale.set(s, s * 0.24, s * 0.5);
    hill.position.set(x, 0, z);
    root.add(hill);
  }

  const baseTex = grassTexture();
  baseTex.wrapS = baseTex.wrapT = THREE.RepeatWrapping;
  baseTex.repeat.set(2, 2);
  const base = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: baseTex, roughness: 0.95 }));
  base.rotation.x = -Math.PI / 2;
  root.add(base);
  const roadTex = dirtTexture();
  roadTex.wrapS = roadTex.wrapT = THREE.RepeatWrapping;
  roadTex.repeat.set(3, 1);
  const road = mesh(new THREE.PlaneGeometry(28, 4.5), new THREE.MeshStandardMaterial({ map: roadTex, roughness: 0.95 }));
  road.rotation.x = -Math.PI / 2;
  road.position.set(0, 0.02, 4.4);
  root.add(road);

  // ---- BEDENG tanah gembur: belakang (2 baris) + kiri subur ----
  const soilMat = std(0x5a3d22, 1);
  const soilTopMat = std(0x6a4a2a, 1);
  const bed = (cx: number, cz: number, w: number, h: number, d: number, mat: THREE.Material) => {
    const b = mesh(new THREE.BoxGeometry(w, h, d), mat);
    b.position.set(cx, h / 2, cz);
    root.add(b);
    // guludan memanjang di atas bedeng
    const ridge = mesh(new THREE.CylinderGeometry(d * 0.32, d * 0.32, w, 10), soilTopMat);
    ridge.rotation.z = Math.PI / 2;
    ridge.scale.set(1, 1, 0.55);
    ridge.position.set(cx, h - 0.02, cz);
    root.add(ridge);
    return b;
  };
  bed(0, -4.7, 13.5, 0.32, 0.95, soilMat);
  bed(0, -3.7, 13.5, 0.32, 0.95, soilMat);
  bed(-3.6, -2.0, 3.4, 0.42, 1.05, soilMat);
  // petak KERING kanan: tanah pucat retak
  const dryTex = crackedTexture();
  const dryBed = mesh(new THREE.BoxGeometry(3.4, 0.42, 1.05),
    new THREE.MeshStandardMaterial({ map: dryTex, roughness: 1 }));
  dryBed.position.set(3.6, 0.21, -2.0);
  root.add(dryBed);
  const dryTop = mesh(new THREE.PlaneGeometry(3.4, 1.05),
    new THREE.MeshStandardMaterial({ map: dryTex, roughness: 1 }));
  dryTop.rotation.x = -Math.PI / 2;
  dryTop.position.set(3.6, 0.425, -2.0);
  root.add(dryTop);

  // ---- BEDENG TENGAH CROSS-SECTION: muka depan = potongan tanah ----
  const heroBed = mesh(new THREE.BoxGeometry(3.4, 0.95, 1.1), soilMat);
  heroBed.position.set(0, 0.475, -2.0);
  root.add(heroBed);
  const profile = mesh(new THREE.PlaneGeometry(3.4, 0.95),
    new THREE.MeshStandardMaterial({ map: soilProfileTexture(), roughness: 1 }));
  profile.position.set(0, 0.475, -1.44);
  root.add(profile);
  // bingkai kayu potongan tanah (seperti galian pengamatan penyuluh)
  const frameMat = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  for (const [w, h, x, y] of [[3.56, 0.09, 0, 0.99], [3.56, 0.09, 0, -0.02], [0.09, 1.05, -1.74, 0.48], [0.09, 1.05, 1.74, 0.48]] as const) {
    const bar = mesh(new THREE.BoxGeometry(w, h, 0.07), frameMat);
    bar.position.set(x, y, -1.42);
    root.add(bar);
  }
  // polong-polong tertanam di muka potongan + tangkai ginofor ke permukaan
  const podSpots: [number, number, number][] = [
    [-1.25, 0.34, 0.5], [-0.75, 0.52, -0.4], [-0.3, 0.28, 0.9],
    [0.85, 0.4, -0.7], [1.3, 0.3, 0.4], [0.45, 0.6, 1.2],
  ];
  for (const [px, py, rz] of podSpots) {
    const pod = buildPod(0.78);
    pod.position.set(px, py, -1.36);
    pod.rotation.z = rz;
    root.add(pod);
    const peg = mesh(new THREE.CylinderGeometry(0.016, 0.016, 0.95 - py, 6), std(0xc8b088, 0.9));
    peg.position.set(px + Math.sin(rz) * 0.1, (0.95 + py) / 2 + 0.08, -1.4);
    peg.rotation.z = rz * 0.35;
    root.add(peg);
  }
  // ginofor GAGAL di petak kering: tangkai membengkok di atas tanah keras
  const bentPts: THREE.Vector3[] = [];
  for (let i = 0; i <= 10; i++) {
    const t = i / 10;
    bentPts.push(new THREE.Vector3(3.3 + t * 0.55, 0.78 - Math.sin(t * Math.PI * 0.85) * 0.34, -1.62));
  }
  const bent = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(bentPts), 20, 0.022, 6), std(0xd8c098, 0.9));
  root.add(bent);
  const bentTip = mesh(new THREE.SphereGeometry(0.045, 8, 6), std(0xb89a68, 0.9));
  bentTip.position.set(3.85, 0.47, -1.62);
  root.add(bentTip);

  // ---- tanaman kacang seluruh ladang ----
  root.add(buildPeanutField(plantSpots()));

  // ---- TANAMAN HERO di atas bedeng tengah: bunga kuning besar +
  // ginofor animasi menusuk muka potongan -> polong membengkak ----
  const hero = new THREE.Group();
  hero.position.set(-0.35, 0.95, -2.1);
  const hr = mulberry32(20261220);
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2 + hr() * 0.5;
    const tilt = 0.5 + hr() * 0.35;
    const len = 0.55 + hr() * 0.2;
    const dir = new THREE.Vector3(Math.cos(a) * Math.sin(tilt), Math.cos(tilt), Math.sin(a) * Math.sin(tilt));
    const stem = mesh(new THREE.CylinderGeometry(0.02, 0.028, len, 6), std(0x4a7a2e, 0.9));
    stem.position.copy(dir).multiplyScalar(len / 2);
    stem.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().normalize());
    hero.add(stem);
    for (const [along, side] of [[0.72, -1], [0.72, 1], [1.0, -1], [1.0, 1]] as const) {
      const leaf = mesh(new THREE.SphereGeometry(0.15, 10, 8), std(i % 2 ? 0x4fae3a : 0x3f9a2e, 0.85));
      leaf.scale.set(1.35, 0.22, 0.85);
      const c = dir.clone().multiplyScalar(len * along);
      c.x += -Math.sin(a) * side * 0.13;
      c.z += Math.cos(a) * side * 0.13;
      leaf.position.copy(c);
      leaf.rotation.set(-0.5, -a + side * 0.5, side * 0.35);
      hero.add(leaf);
    }
  }
  // bunga hero kuning mencolok di sisi depan tanaman
  const heroFlower = new THREE.Group();
  heroFlower.position.set(0.28, 0.42, 0.42);
  for (const s of [-1, 1]) {
    const petal = mesh(new THREE.SphereGeometry(0.11, 10, 8),
      new THREE.MeshStandardMaterial({ color: 0xffc81f, roughness: 0.65, emissive: 0x775a00 }));
    petal.scale.set(1.25, 0.8, 0.45);
    petal.position.set(s * 0.09, 0.03, 0);
    petal.rotation.z = s * 0.5;
    heroFlower.add(petal);
  }
  const keel = mesh(new THREE.SphereGeometry(0.06, 8, 6), std(0xe87a2a, 0.7));
  keel.position.set(0, -0.05, 0.03);
  heroFlower.add(keel);
  heroFlower.scale.setScalar(0.72);
  hero.add(heroFlower);
  root.add(hero);
  // jalur ginofor hero: dari bunga (dunia -0,07,1,37,-1,68) turun
  // melengkung ke muka potongan lalu masuk tanah ke polong hero.
  const ginoPts: THREE.Vector3[] = [];
  const g0 = new THREE.Vector3(-0.07, 1.34, -1.66);
  const g1 = new THREE.Vector3(0.12, 1.02, -1.5);
  const g2 = new THREE.Vector3(0.3, 0.72, -1.42);
  const g3 = new THREE.Vector3(0.38, 0.42, -1.38);
  const curve = new THREE.CubicBezierCurve3(g0, g1, g2, g3);
  for (let i = 0; i <= 24; i++) ginoPts.push(curve.getPoint(i / 24));
  const ginoDots: THREE.Mesh[] = [];
  for (const p of ginoPts) {
    const d = mesh(new THREE.SphereGeometry(0.028, 8, 6),
      new THREE.MeshStandardMaterial({ color: 0xe8d8a8, roughness: 0.8, emissive: 0x554411 }));
    d.position.copy(p);
    root.add(d);
    ginoDots.push(d);
  }
  const heroPod = buildPod(1.12);
  heroPod.position.set(0.4, 0.3, -1.34);
  heroPod.rotation.z = 0.35;
  root.add(heroPod);
  // kilau emas di ujung ginofor (momen spektakuler)
  const glowGroup = new THREE.Group();
  const glowDots: THREE.Mesh[] = [];
  for (let i = 0; i < 18; i++) {
    const dot = mesh(new THREE.SphereGeometry(0.05, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffd21f, fog: false }));
    glowGroup.add(dot);
    glowDots.push(dot);
  }
  glowGroup.position.set(0.38, 0.55, -1.3);
  root.add(glowGroup);

  // ---- rumah + pohon bg + papan nama kampung ----
  const house = buildHouse(-6.9, -6.6, 0.25);
  root.add(house);
  const windowLight = new THREE.PointLight(0xffc878, 0, 8, 1.5);
  windowLight.position.set(-5.0, 1.7, -4.2);
  root.add(windowLight);
  const mango = buildTree(21, 0xe8b83a);
  mango.position.set(6.3, 0, -5.3);
  root.add(mango);
  const tree2 = buildTree(33, 0xe87a2a);
  tree2.position.set(-6.4, 0, -4.5);
  tree2.scale.setScalar(0.85);
  root.add(tree2);
  const sign = new THREE.Group();
  const signBoard = mesh(new THREE.BoxGeometry(1.35, 0.34, 0.06),
    new THREE.MeshStandardMaterial({ map: signTexture("KACANG TANAH", "Kampung Wonosari"), roughness: 0.9 }));
  signBoard.position.y = 0.17;
  sign.add(signBoard);
  sign.position.set(-1.02, 1.02, -1.4);
  root.add(sign);

  // ---- rumput helai tepi jalan + sela bedeng ----
  const grassSeeds: BladeSeed[] = [];
  const gr = mulberry32(20261221);
  for (let i = 0; i < 220; i++) {
    let x: number, z: number;
    if (i % 2 === 0) { x = -8 + gr() * 16; z = 6.8 + gr() * 1.1; }
    else { x = -8 + gr() * 16; z = -0.9 + gr() * 1.4; if (Math.abs(x) < 2.1) continue; }
    grassSeeds.push({ x, z, h: 0.25 + gr() * 0.22, ry: gr() * Math.PI * 2, tilt: (gr() - 0.5) * 0.3, phase: i * 1.7 });
  }
  const grassBlades = buildBlades(grassSeeds);
  root.add(grassBlades);
  for (const [x, z, s, c] of [[-6.4, 6.9, 0.6, 0x58b53e], [7.8, 7.0, 0.66, 0x4aa832], [7.6, -1.2, 0.7, 0x3f9a2e]] as const) {
    const bush = outlined(new THREE.SphereGeometry(s, 16, 12), std(c, 0.9), 1.04);
    bush.position.set(x, s * 0.55, z);
    root.add(bush);
  }
  const fence = buildFence(16);
  fence.position.set(0, 0, 7.8);
  root.add(fence);

  // ---- props: keranjang panen, karung, ayam, cangkul, tanaman cabutan ----
  const basket = buildBasket();
  basket.position.set(-2.75, 0, 0.7);
  root.add(basket);
  const sack = outlined(new THREE.SphereGeometry(0.42, 12, 10), std(0xc8b088, 0.95), 1.03);
  sack.scale.set(0.72, 0.85, 0.72);
  sack.position.set(-3.55, 0.34, 0.2);
  sack.visible = false;
  root.add(sack);
  const chicken = buildChicken();
  chicken.group.position.set(2.7, 0, 0.3);
  chicken.group.rotation.y = -0.6;
  chicken.group.scale.setScalar(0.85);
  root.add(chicken.group);
  const hoe = buildHoe();
  hoe.position.set(0.98, 0, 0.8);
  hoe.scale.setScalar(1.2);
  hoe.rotation.y = 0.5;
  root.add(hoe);
  // tanaman utuh dicabut penyuluh: daun di atas, polong bergantungan
  const pulled = new THREE.Group();
  const pr = mulberry32(20261222);
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    const stem = mesh(new THREE.CylinderGeometry(0.016, 0.022, 0.5, 6), std(0x4a7a2e, 0.9));
    stem.position.set(Math.cos(a) * 0.14, 0.32, Math.sin(a) * 0.14);
    stem.rotation.set(Math.sin(a) * 0.6, 0, -Math.cos(a) * 0.6);
    pulled.add(stem);
    const leaf = mesh(new THREE.SphereGeometry(0.13, 10, 8), std(0x4fae3a, 0.85));
    leaf.scale.set(1.35, 0.22, 0.85);
    leaf.position.set(Math.cos(a) * 0.3, 0.55, Math.sin(a) * 0.3);
    leaf.rotation.y = -a;
    pulled.add(leaf);
  }
  for (let i = 0; i < 7; i++) {
    const a = pr() * Math.PI * 2;
    const peg = mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.3, 6), std(0xc8b088, 0.9));
    peg.position.set(Math.cos(a) * 0.16, -0.12, Math.sin(a) * 0.16);
    peg.rotation.set(Math.sin(a) * 0.5, 0, -Math.cos(a) * 0.5);
    pulled.add(peg);
    const pod = buildPod(0.95);
    pod.position.set(Math.cos(a) * 0.24, -0.34, Math.sin(a) * 0.24);
    pod.rotation.z = (pr() - 0.5) * 1.2;
    pulled.add(pod);
  }
  pulled.position.set(2.52, 1.12, 0.35);
  root.add(pulled);

  const fronds: SwayRef[] = [];
  for (const t of [mango, tree2]) {
    for (const r of ((t.userData.fronds ?? []) as SwayRef[])) fronds.push(r);
  }
  return {
    root, hemi, sun, amb, sunDisc, moonDisc, clouds, cloudRefs, fronds,
    grassBlades, grassSeeds, windowLight, chicken, hoe, pulled,
    ginoDots, heroPod, heroFlower, glowGroup, glowDots,
  };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xf2d8a0);
  private marni: RianChar;
  private suroto: RianChar;
  private penyuluh: RianChar;
  private cucu: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private dummy = new THREE.Object3D();

  constructor() {
    this.dunia = buildDunia();
    this.root.add(this.dunia.root);
    this.marni = new RianChar(MARNI_OUTFIT, 7);
    this.suroto = new RianChar(SUROTO_OUTFIT, 9);
    this.penyuluh = new RianChar(PENYULUH_OUTFIT, 12);
    this.cucu = new RianChar(CUCU_OUTFIT, 14);
    this.root.add(this.marni.group, this.suroto.group, this.penyuluh.group, this.cucu.group);
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "marni": return this.marni;
      case "suroto": return this.suroto;
      case "penyuluh": return this.penyuluh;
      case "cucu": return this.cucu;
      default: return null;
    }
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
      kind === "siang" ? 0xfffbe8 : kind === "sore" ? 0xffb85a : kind === "malam" ? 0x8a86a8 : 0xffe9a8);
    W.sunDisc.visible = kind !== "malam";
    W.sunDisc.position.set(kind === "siang" ? 2 : kind === "sore" ? -10 : 10, kind === "siang" ? 10 : kind === "sore" ? 3.2 : 5.5, -14);
    W.moonDisc.visible = kind === "malam";
    W.windowLight.intensity = kind === "malam" ? 2.6 : 0;
    W.clouds.visible = kind !== "malam";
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

    for (const c of [this.marni, this.suroto, this.penyuluh, this.cucu]) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      c.group.scale.setScalar(spec.scale ?? 1);
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      if (spec.sit) pose.opts.mode = "sit";
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY;
      c.faceCamera(cam.position);
    }

    // ---- GINOFOR hero: progres per adegan ----
    // S2 bunga baru mekar (ujung baru muncul), S4 tangkai menusuk tanah,
    // S8 SPEKTAKULER ginofor memanjang penuh + polong membengkak,
    // adegan lain polong sudah terbentuk.
    let ginoU = 1;
    let podS = 1;
    if (sceneId === 2) { ginoU = 0.18; podS = 0.25; }
    else if (sceneId === 3) { ginoU = 0.3; podS = 0.3; }
    else if (sceneId === 4) { ginoU = 0.35 + 0.65 * smooth(u); podS = 0.35 + 0.65 * smooth(u); }
    else if (sceneId === 8) { ginoU = smooth(u * 1.15); podS = 0.2 + 0.8 * smooth((u - 0.45) / 0.55); }
    else if (sceneId === 9) { ginoU = 1; podS = 1 + 0.12 * Math.sin(f * 0.15); }
    W.ginoDots.forEach((d, i) => {
      d.visible = i / (W.ginoDots.length - 1) <= ginoU;
      const tip = Math.abs(i / (W.ginoDots.length - 1) - ginoU) < 0.06;
      d.scale.setScalar(tip && (sceneId === 4 || sceneId === 8) ? 1.9 : 1);
    });
    W.heroPod.scale.setScalar(1.12 * Math.max(0.05, podS));
    W.heroPod.visible = podS > 0.22;
    W.heroFlower.visible = sceneId !== 11;
    // kilau emas saat ginofor menusuk (S4 + S8 spektakuler + S9)
    const glowing = sceneId === 4 || sceneId === 8 || sceneId === 9;
    W.glowGroup.visible = glowing;
    if (glowing) {
      const tipIdx = Math.min(W.ginoDots.length - 1, Math.floor(ginoU * (W.ginoDots.length - 1)));
      W.glowGroup.position.copy(W.ginoDots[tipIdx].position);
      W.glowGroup.position.z += 0.12;
      for (let i = 0; i < W.glowDots.length; i++) {
        const k = i / W.glowDots.length;
        const ang = k * Math.PI * 4 + f * 0.05;
        const r = 0.14 + k * 0.5;
        W.glowDots[i].position.set(Math.cos(ang) * r, Math.sin(ang * 0.5) * 0.3 + k * 0.45, Math.sin(ang) * r * 0.5);
        W.glowDots[i].scale.setScalar(0.7 + 0.3 * Math.sin(f * 0.25 + i));
      }
    }

    // ---- ayam mematuk (hanya S3, tuduhan Pak Suroto) ----
    W.chicken.group.visible = sceneId === 3;
    if (sceneId === 3) {
      const peck = Math.max(0, Math.sin(f * 0.22)) ** 3;
      W.chicken.head.rotation.z = -0.85 * peck;
      W.chicken.group.position.x = 2.7 + 0.35 * Math.sin(f * 0.008);
    }
    // ---- props per adegan ----
    W.hoe.visible = scene.prop === "cangkul";
    W.pulled.visible = scene.prop === "tanaman";
    if (W.pulled.visible) {
      W.pulled.rotation.y = 0.25 * Math.sin(f * 0.03);
      W.pulled.position.y = 1.12 + 0.04 * Math.sin(f * 0.06);
    }

    // ---- angin: daun pohon, awan, rumput helai ----
    const gust = 0.6 + 0.4 * Math.sin(f * 0.006);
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
