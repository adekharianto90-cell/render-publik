// Dec12_1230 — Kebun cabai Bu Sari: POHON CABAI RAWIT UTAMA tetap di
// (-0,5, 0, -2,0) daun hijau runcing + buah cabai merah memanjang
// menggantung; burung kutilang (badan, sayap, ekor panjang, jambul)
// mematuk cabai; bedeng cabai bermulsa, rumah kampung, pagar bambu,
// jalan batu, pohon mangga/jambu, rumput helai, papan reseptor guru
// sains, jaring sebagian pohon, mangkuk tes hijau/merah, lumpang tumbuk.
// Seeded PRNG mulberry32 — JANGAN Math.random(). Gerakan pose-to-pose
// tegas, tanpa sway lambat karakter. Mulut tertutup, tanpa lip-sync.
// update(): driveCam DULU, baru faceCamera (jangan dibalik).
import * as THREE from "three";
import { STORY, FPS, TOTAL, SCENE_STARTS, SCENE_FRAMES } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";
import { type Outfit } from "../rian/toon";

export const BUTINI_FPS = FPS;
export const BUTINI_TOTAL = TOTAL;
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const std = (color: number, rough = 0.95) => new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0 });
const mesh = (geo: THREE.BufferGeometry, mat: THREE.Material) => new THREE.Mesh(geo, mat);
function outlined(geo: THREE.BufferGeometry, mat: THREE.Material, s = 1.05): THREE.Group {
  const g = new THREE.Group();
  const h = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0x111111, side: THREE.BackSide }));
  h.scale.setScalar(s);
  g.add(h, new THREE.Mesh(geo, mat));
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
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  draw(c.getContext("2d")!, w, h);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; return tex;
}
const grassTexture = () => canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = "#58a83a"; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 140; i++) {
    g.fillStyle = `rgba(${60 + rnd() * 40},${150 + rnd() * 40},${45 + rnd() * 20},${0.2 + rnd() * 0.25})`;
    g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 10 + rnd() * 36, 8 + rnd() * 20, rnd() * 3, 0, Math.PI * 2); g.fill();
  }
  for (const c of ["#e85a7a", "#ffd21f", "#ffffff"]) for (let i = 0; i < 12; i++) {
    g.fillStyle = c; g.beginPath(); g.arc(rnd() * w, rnd() * h, 3 + rnd() * 3, 0, Math.PI * 2); g.fill();
  }
});
const stoneTexture = () => canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = "#8a7a62"; g.fillRect(0, 0, w, h);
  const sr = mulberry32(20261213);
  for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) {
    const cx = x + ((y / 64) % 2 ? 32 : 0) + 32, cy = y + 32, sh = 120 + sr() * 70;
    g.fillStyle = `rgb(${sh},${sh - 8},${sh - 20})`;
    g.beginPath(); g.ellipse(cx, cy, 28, 24, 0, 0, Math.PI * 2); g.fill();
  }
});
const woodTexture = () => canvasTex(256, 256, (g, w, h) => {
  g.fillStyle = "#8a6a42"; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 42) { g.fillStyle = "rgba(60,40,20,0.5)"; g.fillRect(0, y, w, 4); }
  for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(50,32,16,${0.12 + rnd() * 0.2})`; g.fillRect(rnd() * w, rnd() * h, 3, 14); }
});
const plasterTexture = () => canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = "#d8cbb0"; g.fillRect(0, 0, w, h);
  const rb = mulberry32(20261215);
  for (let y = 0; y < h; y += 32) {
    const off = (y / 32) % 2 ? 32 : 0;
    for (let x = -64; x < w; x += 64) {
      g.fillStyle = `rgba(${170 + rb() * 30},${115 + rb() * 25},75,${0.10 + rb() * 0.08})`;
      g.fillRect(x + off + 2, y + 2, 60, 28);
    }
    g.fillStyle = "rgba(120,80,50,0.4)"; g.fillRect(0, y, w, 3);
  }
});
const roofTexture = () => canvasTex(256, 256, (g, w, h) => {
  g.fillStyle = "#b84a28"; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 32) for (let x = 0; x < w; x += 32) {
    g.fillStyle = `rgba(${205 + rnd() * 35},${95 + rnd() * 25},45,0.6)`;
    g.beginPath(); g.arc(x + 16, y + 16, 14, 0, Math.PI * 2); g.fill();
  }
});
// Papan reseptor: kiri MANUSIA menyala merah, kanan BURUNG tenang biru.
const boardTexture = () => canvasTex(512, 384, (g, w, h) => {
  g.fillStyle = "#f4ecd8"; g.fillRect(0, 0, w, h);
  g.fillStyle = "#f8d8c8"; g.fillRect(14, 14, 232, 300);
  g.fillStyle = "#cfe4f4"; g.fillRect(266, 14, 232, 300);
  g.fillStyle = "#3a2a1a"; g.font = "bold 34px sans-serif"; g.textAlign = "center";
  g.fillText("MANUSIA", 130, 58); g.fillText("BURUNG", 382, 58);
  // reseptor manusia: mangkuk merah menyala + api
  g.strokeStyle = "#c0353a"; g.lineWidth = 16;
  g.beginPath(); g.arc(130, 180, 62, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke();
  g.fillStyle = "#e2453c";
  for (const [x, y, r] of [[130, 120, 30], [95, 140, 20], [165, 140, 20]] as const) {
    g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
  }
  g.fillStyle = "#ffd21f"; g.beginPath(); g.arc(130, 128, 16, 0, Math.PI * 2); g.fill();
  // reseptor burung: mangkuk biru beda bentuk, molekul memantul
  g.strokeStyle = "#2a6ab8"; g.lineWidth = 16;
  g.beginPath(); g.moveTo(320, 200); g.lineTo(382, 150); g.lineTo(444, 200); g.stroke();
  g.fillStyle = "#e2453c"; g.beginPath(); g.arc(430, 105, 20, 0, Math.PI * 2); g.fill();
  g.strokeStyle = "#2a6ab8"; g.lineWidth = 7;
  g.beginPath(); g.moveTo(392, 140); g.quadraticCurveTo(420, 95, 448, 92); g.stroke();
  g.fillStyle = "#c0353a"; g.font = "bold 30px sans-serif";
  g.fillText("TERBAKAR!", 130, 282);
  g.fillStyle = "#2a6ab8"; g.fillText("MEMANTUL", 382, 282);
  g.fillStyle = "#3a2a1a"; g.font = "bold 27px sans-serif";
  g.fillText("CAPSAICIN = SINYAL PANAS", 256, 356);
});
const netTexture = () => {
  const t = canvasTex(256, 256, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.strokeStyle = "rgba(240,240,230,0.9)"; g.lineWidth = 3;
    for (let i = 0; i <= w; i += 32) {
      g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke();
      g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke();
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 2); return t;
};

// ---------------------------------------------------------------- karakter
const SARI: Outfit = { jacket: "#2e7a4a", pants: "#5a3a4a", boots: "#4a3426", hat: "hair", hair: "#1a1512" };
const HADI: Outfit = { jacket: "#3b5b9a", pants: "#3b3f52", boots: "#3a2a1a", hat: "cap", cap: "#c8a83a", hair: "#3a2a1a", moustache: "#3a2a1a", build: "stout" };
const GURU: Outfit = { jacket: "#f4f1ea", pants: "#33507a", boots: "#4a3426", hat: "hair", hair: "#1a1512" };
const ANAK1: Outfit = { jacket: "#e8b83a", pants: "#33507a", boots: "#4a3426", hat: "cap", cap: "#e2453c", build: "kid" };
const ANAK2: Outfit = { jacket: "#e87a3a", pants: "#5a4028", boots: "#4a3426", hat: "cap", cap: "#2a6ab0", build: "kid" };
const SEED: Record<string, number> = { sari: 9, hadi: 5, guru: 7, anak1: 4, anak2: 13 };
const KICKS: Kick[] = [];

// ---------------------------------------------------------------- cabai
// Daun cabai nyata: bentuk oval runcing (pointed leaf), bukan kerucut/bola.
function leafGeometry(): THREE.BufferGeometry {
  const s = new THREE.Shape();
  s.moveTo(0, 0);
  s.quadraticCurveTo(0.09, 0.10, 0, 0.30);
  s.quadraticCurveTo(-0.09, 0.10, 0, 0);
  return new THREE.ShapeGeometry(s, 6);
}
const LEAF_GEO = leafGeometry();
const LEAF_MATS = [0x2f7a24, 0x3f9a2e, 0x4fae3a, 0x35852a].map(
  (c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85, side: THREE.DoubleSide }));
// Buah cabai rawit: memanjang meruncing ke ujung bawah (lathe), menggantung.
function chiliGeometry(): THREE.BufferGeometry {
  const pts: THREE.Vector2[] = [
    new THREE.Vector2(0.001, -0.17), new THREE.Vector2(0.022, -0.13),
    new THREE.Vector2(0.042, -0.05), new THREE.Vector2(0.05, 0.03),
    new THREE.Vector2(0.042, 0.10), new THREE.Vector2(0.02, 0.13),
  ];
  return new THREE.LatheGeometry(pts, 12);
}
const CHILI_GEO = chiliGeometry();
const CHILI_RED = new THREE.MeshStandardMaterial({ color: 0xd8232a, roughness: 0.35 });
const CHILI_GREEN = new THREE.MeshStandardMaterial({ color: 0x3f9a2e, roughness: 0.45 });
const CHILI_ORANGE = new THREE.MeshStandardMaterial({ color: 0xe87a2a, roughness: 0.4 });
function buildChiliFruit(mat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  g.add(mesh(CHILI_GEO, mat));
  const calyx = mesh(new THREE.ConeGeometry(0.045, 0.05, 8), std(0x2f7a24, 0.9));
  calyx.position.y = 0.14; calyx.rotation.x = Math.PI; g.add(calyx);
  const stem = mesh(new THREE.CylinderGeometry(0.012, 0.016, 0.12, 6), std(0x3f7a2e, 0.9));
  stem.position.set(0.02, 0.20, 0); stem.rotation.z = -0.35; g.add(stem);
  // kilau putih tipis di badan cabai merah
  const shine = mesh(new THREE.SphereGeometry(0.009, 6, 6), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.5 }));
  shine.scale.set(0.7, 2.4, 0.7); shine.position.set(-0.032, -0.02, 0.032); g.add(shine);
  return g;
}
// Pohon cabai: batang bercabang + daun runcing + cabai menggantung.
function buildChiliPlant(seed: number, big: boolean): THREE.Group {
  const g = new THREE.Group();
  const r = mulberry32(seed);
  const H = big ? 1.55 : 1.05;
  const trunkMat = std(0x4a6a34, 0.95);
  const trunk = mesh(new THREE.CylinderGeometry(0.035, 0.06, H * 0.55, 8), trunkMat);
  trunk.position.y = H * 0.27; g.add(trunk);
  const branches: [number, number, number][] = [];
  const nb = big ? 7 : 5;
  for (let i = 0; i < nb; i++) {
    const a = (i / nb) * Math.PI * 2 + r() * 0.6;
    const tilt = 0.5 + r() * 0.45;
    const len = H * (0.42 + r() * 0.2);
    const br = mesh(new THREE.CylinderGeometry(0.016, 0.03, len, 6), trunkMat);
    br.position.set(Math.cos(a) * len * 0.22, H * 0.5 + len * 0.32, Math.sin(a) * len * 0.22);
    br.rotation.set(Math.sin(a) * tilt, 0, -Math.cos(a) * tilt);
    g.add(br);
    branches.push([Math.cos(a) * len * 0.48, H * 0.5 + len * 0.62, Math.sin(a) * len * 0.48]);
  }
  branches.push([0, H, 0]);
  const nLeaf = big ? 44 : 26;
  for (let i = 0; i < nLeaf; i++) {
    const b = branches[Math.floor(r() * branches.length)];
    const leaf = mesh(LEAF_GEO, LEAF_MATS[i % LEAF_MATS.length]);
    leaf.position.set(b[0] + (r() - 0.5) * 0.55, b[1] + (r() - 0.5) * 0.4, b[2] + (r() - 0.5) * 0.55);
    leaf.rotation.set(-0.6 - r() * 0.9, r() * Math.PI * 2, (r() - 0.5) * 0.8);
    const sc = (big ? 1.25 : 1.0) * (0.85 + r() * 0.5);
    leaf.scale.set(sc, sc, sc);
    g.add(leaf);
  }
  const nFruit = big ? 17 : 10;
  for (let i = 0; i < nFruit; i++) {
    const b = branches[Math.floor(r() * branches.length)];
    const mat = i % 6 === 5 ? CHILI_GREEN : i % 6 === 4 ? CHILI_ORANGE : CHILI_RED;
    const fruit = buildChiliFruit(mat);
    fruit.position.set(b[0] + (r() - 0.5) * 0.6, b[1] - 0.12 - r() * 0.25, b[2] + (r() - 0.5) * 0.6);
    fruit.rotation.set((r() - 0.5) * 0.5, r() * Math.PI, (r() - 0.5) * 0.5);
    const sc = (big ? 1.35 : 1.1) * (0.9 + r() * 0.35);
    fruit.scale.setScalar(sc);
    g.add(fruit);
  }
  // bunga cabai putih kecil
  for (let i = 0; i < (big ? 6 : 3); i++) {
    const b = branches[Math.floor(r() * branches.length)];
    const fl = mesh(new THREE.SphereGeometry(0.035, 8, 6), std(0xffffff, 0.8));
    fl.scale.set(1, 0.6, 1);
    fl.position.set(b[0] + (r() - 0.5) * 0.5, b[1] + 0.05, b[2] + (r() - 0.5) * 0.5);
    g.add(fl);
  }
  return g;
}
const HERO_POS: [number, number, number] = [-0.5, 0, -2.0];

// ---------------------------------------------------------------- burung kutilang
// Bentuk burung nyata: badan lonjong, dada krem, kepala hitam berjambul,
// pipi putih, paruh runcing, sayap pipih di sisi, ekor panjang.
function buildBird(): { group: THREE.Group; head: THREE.Group } {
  const g = new THREE.Group();
  const body = mesh(new THREE.SphereGeometry(0.16, 16, 12), std(0x6a5138, 0.9));
  body.scale.set(0.85, 0.95, 1.35); body.position.set(0, 0.24, 0); body.rotation.x = -0.35;
  g.add(body);
  const belly = mesh(new THREE.SphereGeometry(0.13, 14, 10), std(0xf0e6d2, 0.9));
  belly.scale.set(0.8, 0.9, 1.15); belly.position.set(0, 0.20, 0.07); belly.rotation.x = -0.35;
  g.add(belly);
  // sayap pipih cokelat gelap dengan garis terang
  for (const sx of [-1, 1]) {
    const wing = mesh(new THREE.SphereGeometry(0.13, 12, 8), std(0x4a3826, 0.9));
    wing.scale.set(0.28, 0.75, 1.5); wing.position.set(sx * 0.13, 0.28, -0.03); wing.rotation.x = 0.25;
    g.add(wing);
    const stripe = mesh(new THREE.SphereGeometry(0.1, 10, 6), std(0xc8b090, 0.9));
    stripe.scale.set(0.18, 0.3, 1.2); stripe.position.set(sx * 0.16, 0.30, -0.05); stripe.rotation.x = 0.25;
    g.add(stripe);
  }
  // ekor panjang pipih menjuntai ke belakang-bawah
  const tail = mesh(new THREE.BoxGeometry(0.11, 0.025, 0.42), std(0x3a2c1e, 0.9));
  tail.position.set(0, 0.16, -0.34); tail.rotation.x = 0.5;
  g.add(tail);
  const tailTip = mesh(new THREE.BoxGeometry(0.11, 0.028, 0.07), std(0xf0e6d2, 0.9));
  tailTip.position.set(0, 0.065, -0.51); tailTip.rotation.x = 0.5;
  g.add(tailTip);
  // kaki + cengkeraman ranting
  for (const sx of [-1, 1]) {
    const leg = mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.12, 6), std(0x3a2c1e, 0.9));
    leg.position.set(sx * 0.05, 0.06, 0.03); g.add(leg);
    const foot = mesh(new THREE.TorusGeometry(0.035, 0.01, 6, 10, Math.PI * 1.4), std(0x3a2c1e, 0.9));
    foot.position.set(sx * 0.05, 0.005, 0.03); foot.rotation.set(0, Math.PI / 2, 0.6); g.add(foot);
  }
  // kepala: hitam, jambul tegak ke belakang, pipi putih, paruh runcing
  const head = new THREE.Group();
  head.position.set(0, 0.42, 0.15);
  const skull = mesh(new THREE.SphereGeometry(0.115, 16, 12), std(0x241c14, 0.85));
  skull.scale.set(0.9, 1, 1.05); head.add(skull);
  const crest = mesh(new THREE.ConeGeometry(0.055, 0.22, 8), std(0x241c14, 0.85));
  crest.scale.set(0.45, 1, 1); crest.position.set(0, 0.14, -0.05); crest.rotation.x = -0.55;
  head.add(crest);
  for (const sx of [-1, 1]) {
    const cheek = mesh(new THREE.SphereGeometry(0.055, 10, 8), std(0xffffff, 0.85));
    cheek.scale.set(0.45, 0.85, 1); cheek.position.set(sx * 0.085, -0.035, 0.02); head.add(cheek);
    const eye = mesh(new THREE.SphereGeometry(0.018, 8, 6), new THREE.MeshBasicMaterial({ color: 0x0a0a0a }));
    eye.position.set(sx * 0.075, 0.035, 0.085); head.add(eye);
  }
  const throat = mesh(new THREE.SphereGeometry(0.06, 10, 8), std(0xffffff, 0.85));
  throat.scale.set(0.9, 0.8, 0.7); throat.position.set(0, -0.08, 0.06); head.add(throat);
  const beak = mesh(new THREE.ConeGeometry(0.032, 0.16, 8), std(0x2a2018, 0.8));
  beak.rotation.x = Math.PI / 2 + 0.35; beak.position.set(0, -0.01, 0.16); head.add(beak);
  // semburat kuning di bawah ekor (ciri kutilang)
  const vent = mesh(new THREE.SphereGeometry(0.05, 8, 6), std(0xf2c83a, 0.85));
  vent.position.set(0, 0.13, -0.16); g.add(vent);
  g.add(head);
  return { group: g, head };
}

// ---------------------------------------------------------------- pohon besar & rumah
function buildRoundTree(seed: number, fruitColor: number): THREE.Group {
  const g = new THREE.Group();
  const fronds: { mesh: THREE.Object3D; baseRx: number; phase: number }[] = [];
  g.userData.fronds = fronds;
  const trunk = mesh(new THREE.CylinderGeometry(0.2, 0.32, 3.2, 10), std(0x5a3a22, 1));
  trunk.position.y = 1.6; g.add(trunk);
  const greens = [0x2f7a24, 0x3f9a2e, 0x4fae3a];
  const blobs: [number, number, number, number][] = [[0, 4.1, 0, 1.65], [-1.05, 3.6, 0.3, 1.15], [1.05, 3.7, -0.2, 1.2], [0, 4.8, 0, 1.05], [0.2, 3.6, 0.95, 1.0]];
  blobs.forEach(([x, y, z, s], i) => {
    const b = outlined(new THREE.SphereGeometry(s, 16, 12), std(greens[i % 3], 0.9), 1.03);
    b.position.set(x, y, z); g.add(b);
    fronds.push({ mesh: b, baseRx: 0, phase: seed + i * 1.9 });
  });
  const r = mulberry32(seed + 7);
  for (let i = 0; i < 9; i++) {
    const fruit = mesh(new THREE.SphereGeometry(0.12, 10, 8), std(fruitColor, 0.85));
    fruit.scale.set(1, 1.2, 1);
    const a = r() * Math.PI * 2;
    fruit.position.set(Math.cos(a) * (0.8 + r() * 0.6), 3.2 + r() * 1.0, Math.sin(a) * (0.8 + r() * 0.6));
    g.add(fruit);
  }
  return g;
}
function buildHouse(x: number, z: number, rotY: number): THREE.Group {
  const g = new THREE.Group();
  const wall = mesh(new THREE.BoxGeometry(5.0, 3.0, 4.0), new THREE.MeshStandardMaterial({ map: plasterTexture(), roughness: 0.95 }));
  wall.position.y = 1.5; g.add(wall);
  const door = mesh(new THREE.BoxGeometry(1.0, 2.1, 0.08), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 }));
  door.position.set(-1.2, 1.05, 2.02); g.add(door);
  const winFrame = mesh(new THREE.BoxGeometry(1.2, 1.2, 0.08), std(0x6a4a2a, 0.9));
  winFrame.position.set(1.2, 1.7, 2.0); g.add(winFrame);
  const glass = mesh(new THREE.PlaneGeometry(1.0, 1.0), new THREE.MeshStandardMaterial({ color: 0x9fb8c8, roughness: 0.12 }));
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
function buildFence(): THREE.Group {
  const g = new THREE.Group();
  for (let i = 0; i <= 14; i++) {
    const post = mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.1, 8), std(0x9a7a42, 0.95));
    post.position.set(-8.4 + i * 1.2, 0.55, 0); g.add(post);
  }
  for (const y of [0.45, 0.9]) {
    const rail = mesh(new THREE.CylinderGeometry(0.035, 0.035, 17, 8), std(0xb08a4a, 0.95));
    rail.rotation.z = Math.PI / 2; rail.position.set(0, y, 0); g.add(rail);
  }
  g.position.set(0, 0, 7.6);
  return g;
}
// rumput helai individu (bukan kerucut)
function bladeGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(0.09, 1, 1, 3);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i) + 0.5;
    pos.setX(i, pos.getX(i) * (1 - y * 0.85));
    pos.setZ(i, pos.getZ(i) + y * y * 0.14);
  }
  geo.computeVertexNormals(); return geo;
}
const BLADE_GEO = bladeGeometry();
type BladeSeed = { x: number; z: number; h: number; ry: number; tilt: number; phase: number };
function buildBlades(seeds: BladeSeed[]): THREE.InstancedMesh {
  const m = new THREE.InstancedMesh(BLADE_GEO, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, side: THREE.DoubleSide }), seeds.length);
  const dummy = new THREE.Object3D();
  seeds.forEach((s, i) => {
    dummy.position.set(s.x, s.h / 2, s.z);
    dummy.rotation.set(s.tilt, s.ry, 0);
    dummy.scale.set(1, s.h, 1);
    dummy.updateMatrix(); m.setMatrixAt(i, dummy.matrix);
    m.setColorAt(i, new THREE.Color(i % 2 ? 0x58b53e : 0x4fae3a));
  });
  m.instanceMatrix.needsUpdate = true;
  if (m.instanceColor) m.instanceColor.needsUpdate = true;
  return m;
}
const FLOWER_COLS = [0xe85a7a, 0xffd21f, 0xffffff, 0xe87a3a, 0xd23a2a];
type FlowerRef = { group: THREE.Group; phase: number };
function buildFlowerBed(cx: number, cz: number, seed: number): { group: THREE.Group; refs: FlowerRef[] } {
  const g = new THREE.Group(); const refs: FlowerRef[] = []; const r = mulberry32(seed);
  const soil = mesh(new THREE.BoxGeometry(1.7, 0.12, 0.8), std(0x4a3220, 1));
  soil.position.y = 0.06; g.add(soil);
  for (let i = 0; i < 7; i++) {
    const f = new THREE.Group();
    f.position.set((r() - 0.5) * 1.4, 0.1, (r() - 0.5) * 0.55);
    const h = 0.3 + r() * 0.14;
    const stem = mesh(new THREE.CylinderGeometry(0.018, 0.024, h, 6), std(0x3f8a2e, 0.9));
    stem.position.y = h / 2; f.add(stem);
    for (let k = 0; k < 5; k++) {
      const petal = mesh(new THREE.SphereGeometry(0.05, 8, 6), std(FLOWER_COLS[i % 5], 0.8));
      petal.scale.set(1, 0.55, 1);
      petal.position.set(Math.cos((k / 5) * Math.PI * 2) * 0.06, h + 0.02, Math.sin((k / 5) * Math.PI * 2) * 0.06);
      f.add(petal);
    }
    const center = mesh(new THREE.SphereGeometry(0.045, 8, 6), std(0xffd21f, 0.8));
    center.position.y = h + 0.04; f.add(center);
    g.add(f); refs.push({ group: f, phase: cx + i * 1.3 });
  }
  g.position.set(cx, 0, cz);
  return { group: g, refs };
}

// ---------------------------------------------------------------- props
function buildBoard(): THREE.Group {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  for (const sx of [-1, 1]) {
    const leg = mesh(new THREE.CylinderGeometry(0.04, 0.05, 1.35, 8), wood);
    leg.position.set(sx * 0.45, 0.67, 0); leg.rotation.z = sx * 0.12; g.add(leg);
  }
  const board = mesh(new THREE.BoxGeometry(1.35, 1.0, 0.05), wood);
  board.position.y = 1.3; g.add(board);
  const face = mesh(new THREE.PlaneGeometry(1.25, 0.92), new THREE.MeshStandardMaterial({ map: boardTexture(), roughness: 0.9 }));
  face.position.set(0, 1.3, 0.03); g.add(face);
  g.position.set(3.35, 0, -0.9); g.rotation.y = -0.25;
  return g;
}
// meja tes: mangkuk cabai hijau vs merah + lumpang tumbuk + jagung + gelas
function buildTesTable(): THREE.Group {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  const top = mesh(new THREE.BoxGeometry(1.5, 0.07, 0.7), wood);
  top.position.y = 0.55; g.add(top);
  for (const [x, z] of [[-0.65, -0.28], [0.65, -0.28], [-0.65, 0.28], [0.65, 0.28]] as const) {
    const leg = mesh(new THREE.CylinderGeometry(0.035, 0.04, 0.55, 8), wood);
    leg.position.set(x, 0.27, z); g.add(leg);
  }
  const bowl = (x: number, mat: THREE.Material, n: number, seed: number) => {
    const b = mesh(new THREE.CylinderGeometry(0.24, 0.15, 0.13, 14, 1, true),
      new THREE.MeshStandardMaterial({ color: 0x8a5a34, roughness: 0.9, side: THREE.DoubleSide }));
    b.position.set(x, 0.65, 0.05); g.add(b);
    const r = mulberry32(seed);
    for (let i = 0; i < n; i++) {
      const f = buildChiliFruit(mat);
      f.position.set(x + (r() - 0.5) * 0.22, 0.72 + r() * 0.05, 0.05 + (r() - 0.5) * 0.18);
      f.rotation.set(Math.PI / 2 + (r() - 0.5), r() * Math.PI, 0);
      f.scale.setScalar(0.85); g.add(f);
    }
  };
  bowl(-0.42, CHILI_GREEN, 6, 31);
  bowl(0.05, CHILI_RED, 6, 32);
  // lumpang batu + cabai tumbuk merah + biji jagung kuning
  const mortar = mesh(new THREE.CylinderGeometry(0.2, 0.15, 0.16, 14), std(0x7a7a72, 1));
  mortar.position.set(0.52, 0.66, 0.05); g.add(mortar);
  const mash = mesh(new THREE.CircleGeometry(0.16, 14), std(0xc0353a, 0.7));
  mash.rotation.x = -Math.PI / 2; mash.position.set(0.52, 0.745, 0.05); g.add(mash);
  const jr = mulberry32(33);
  for (let i = 0; i < 14; i++) {
    const corn = mesh(new THREE.SphereGeometry(0.028, 8, 6), std(0xf2c83a, 0.8));
    corn.scale.set(1, 0.8, 1.3);
    corn.position.set(0.52 + (jr() - 0.5) * 0.24, 0.76, 0.05 + (jr() - 0.5) * 0.24);
    g.add(corn);
  }
  const pestle = mesh(new THREE.CylinderGeometry(0.03, 0.045, 0.34, 8), std(0x6a6a62, 1));
  pestle.position.set(0.66, 0.82, -0.08); pestle.rotation.z = 0.7; g.add(pestle);
  // gelas air minum
  const glass = mesh(new THREE.CylinderGeometry(0.07, 0.055, 0.17, 12, 1, true),
    new THREE.MeshStandardMaterial({ color: 0xbfe0f0, roughness: 0.15, transparent: true, opacity: 0.55, side: THREE.DoubleSide }));
  glass.position.set(-0.68, 0.67, -0.18); g.add(glass);
  const water = mesh(new THREE.CylinderGeometry(0.062, 0.05, 0.12, 12),
    new THREE.MeshStandardMaterial({ color: 0x4a9ac8, roughness: 0.15, transparent: true, opacity: 0.85 }));
  water.position.set(-0.68, 0.65, -0.18); g.add(water);
  g.position.set(-0.9, 0, 0.6);
  return g;
}
function buildBasket(x: number, z: number): THREE.Group {
  const g = new THREE.Group();
  const body = mesh(new THREE.CylinderGeometry(0.34, 0.25, 0.36, 14, 1, true),
    new THREE.MeshStandardMaterial({ color: 0xb08a4a, roughness: 0.95, side: THREE.DoubleSide }));
  body.position.y = 0.18; g.add(body);
  const rim = mesh(new THREE.TorusGeometry(0.34, 0.025, 8, 20), std(0x8a6a34, 0.95));
  rim.rotation.x = Math.PI / 2; rim.position.y = 0.36; g.add(rim);
  const r = mulberry32(41);
  for (let i = 0; i < 9; i++) { // separuh penuh saja
    const f = buildChiliFruit(i % 4 === 3 ? CHILI_GREEN : CHILI_RED);
    f.position.set((r() - 0.5) * 0.4, 0.36 + r() * 0.06, (r() - 0.5) * 0.4);
    f.rotation.set(Math.PI / 2 + (r() - 0.5), r() * Math.PI, 0);
    g.add(f);
  }
  g.position.set(x, 0, z);
  return g;
}
// jaring di atas bedeng kiri (sebagian pohon), hero bebas
function buildNet(): THREE.Group {
  const g = new THREE.Group();
  const netMat = new THREE.MeshBasicMaterial({ map: netTexture(), transparent: true, opacity: 0.75, side: THREE.DoubleSide, depthWrite: false });
  const top = mesh(new THREE.PlaneGeometry(4.6, 1.9), netMat);
  top.rotation.x = -Math.PI / 2 + 0.12; top.position.set(-3.4, 1.75, -3.55); g.add(top);
  const front = mesh(new THREE.PlaneGeometry(4.6, 1.75), netMat);
  front.position.set(-3.4, 0.88, -2.62); g.add(front);
  for (const x of [-5.6, -3.4, -1.2]) {
    const pole = mesh(new THREE.CylinderGeometry(0.035, 0.04, 1.8, 8), std(0x9a7a42, 0.95));
    pole.position.set(x, 0.9, -2.62); g.add(pole);
    const pole2 = mesh(new THREE.CylinderGeometry(0.035, 0.04, 1.8, 8), std(0x9a7a42, 0.95));
    pole2.position.set(x, 0.9, -4.45); g.add(pole2);
  }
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
type BirdRef = { group: THREE.Group; head: THREE.Group; base: [number, number, number]; ry: number; phase: number };

function buildDunia() {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xffe8c0, 0x5a6a3a, 1.15);
  const sun = new THREE.DirectionalLight(0xffd890, 1.5);
  sun.position.set(8, 6, 4);
  const amb = new THREE.AmbientLight(0xe8d0a8, 0.55);
  root.add(hemi, sun, amb);
  const sunDisc = mesh(new THREE.SphereGeometry(0.95, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffe9a8, fog: false }));
  sunDisc.position.set(9, 5.5, -14); root.add(sunDisc);
  const moonDisc = mesh(new THREE.SphereGeometry(1.1, 20, 14), new THREE.MeshBasicMaterial({ color: 0xf2ead8, fog: false }));
  moonDisc.position.set(7, 8, -13); moonDisc.visible = false; root.add(moonDisc);
  const cloudRefs: { mesh: THREE.Mesh; baseX: number; phase: number }[] = [];
  for (const [x, y, z, s] of [[-6, 8, -12, 2.2], [-1, 9, -13, 2.8], [4, 7.5, -12.5, 2.0], [-10, 7, -11, 1.8], [10, 7, -11, 1.6]] as const) {
    const cloud = mesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: 0xfff2dd, transparent: true, opacity: 0.95, fog: false }));
    cloud.scale.set(s, s * 0.32, s * 0.55); cloud.position.set(x, y, z);
    root.add(cloud); cloudRefs.push({ mesh: cloud, baseX: x, phase: x * 0.7 });
  }
  for (const [x, z, s, c] of [[-8, -13, 4.5, 0x5a7a48], [2, -14, 5.5, 0x4a6a42], [10, -13, 4.0, 0x5a7a48]] as const) {
    const hill = mesh(new THREE.SphereGeometry(1, 20, 12), std(c, 1));
    hill.scale.set(s, s * 0.35, s * 0.5); hill.position.set(x, 0, z); root.add(hill);
  }
  // tanah + jalan batu
  const baseTex = grassTexture(); baseTex.wrapS = baseTex.wrapT = THREE.RepeatWrapping; baseTex.repeat.set(2, 2);
  const base = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: baseTex, roughness: 0.95 }));
  base.rotation.x = -Math.PI / 2; root.add(base);
  const roadTex = stoneTexture(); roadTex.wrapS = roadTex.wrapT = THREE.RepeatWrapping; roadTex.repeat.set(3, 1);
  const road = mesh(new THREE.PlaneGeometry(28, 4.5), new THREE.MeshStandardMaterial({ map: roadTex, roughness: 0.95 }));
  road.rotation.x = -Math.PI / 2; road.position.set(0, 0.02, 4.2); root.add(road);

  // ---- BEDENG CABAI bermulsa perak-hitam + tanaman ----
  const bed = (cx: number, cz: number, len: number) => {
    const soil = mesh(new THREE.BoxGeometry(len, 0.22, 1.15), std(0x4a3220, 1));
    soil.position.set(cx, 0.11, cz); root.add(soil);
    const mulch = mesh(new THREE.BoxGeometry(len, 0.05, 1.05),
      new THREE.MeshStandardMaterial({ color: 0x8f979c, roughness: 0.5, metalness: 0.25 }));
    mulch.position.set(cx, 0.235, cz); root.add(mulch);
  };
  bed(0, -3.55, 11); bed(-3.6, -2.0, 4.6); bed(3.4, -2.0, 5.2); bed(0, -0.55, 0.001);
  // pohon utama (hero) di bedeng tengah — alas tanah sendiri
  const heroBed = mesh(new THREE.CylinderGeometry(0.68, 0.78, 0.24, 18), std(0x4a3220, 1));
  heroBed.position.set(HERO_POS[0], 0.12, HERO_POS[2]); root.add(heroBed);
  const heroMulch = mesh(new THREE.CylinderGeometry(0.64, 0.64, 0.05, 18),
    new THREE.MeshStandardMaterial({ color: 0x8f979c, roughness: 0.5, metalness: 0.25 }));
  heroMulch.position.set(HERO_POS[0], 0.25, HERO_POS[2]); root.add(heroMulch);
  const hero = buildChiliPlant(1201, true);
  hero.position.set(HERO_POS[0], 0.27, HERO_POS[2]);
  root.add(hero);
  // tanaman bedeng belakang + samping
  let seed = 1210;
  for (const x of [-4.8, -3.4, -2.0, -0.6, 0.9, 2.3, 3.7, 5.0]) {
    const p = buildChiliPlant(seed++, false);
    p.position.set(x, 0.26, -3.55); p.rotation.y = x; root.add(p);
  }
  for (const [x, z] of [[-4.9, -2.0], [-3.7, -2.0], [-2.5, -2.0], [1.6, -2.0], [2.9, -2.0], [4.2, -2.0], [5.4, -2.0]] as const) {
    const p = buildChiliPlant(seed++, false);
    p.position.set(x, 0.26, z); p.rotation.y = x * 1.3; root.add(p);
  }
  // ajir bambu penyangga tanaman bedeng
  for (const x of [-4.8, -2.0, 0.9, 3.7, -3.7, 2.9]) {
    const stake = mesh(new THREE.CylinderGeometry(0.025, 0.03, 1.5, 6), std(0x9a7a42, 0.95));
    stake.position.set(x + 0.28, 0.75, x < -3 || x === 2.9 ? -2.0 : -3.55);
    root.add(stake);
  }
  // ---- BURUNG: hero + kawanan 19 (total 20) ----
  const birds: BirdRef[] = [];
  const addBird = (x: number, y: number, z: number, ry: number, scale: number, phase: number) => {
    const b = buildBird();
    b.group.position.set(x, y, z); b.group.rotation.y = ry; b.group.scale.setScalar(scale);
    root.add(b.group);
    birds.push({ group: b.group, head: b.head, base: [x, y, z], ry, phase });
    return b;
  };
  // hero di ranting pohon utama menghadap kamera, cabai merah di dekat paruh
  addBird(-0.42, 1.62, -1.78, 0.25, 1.3, 0);
  const heroChili = buildChiliFruit(CHILI_RED);
  heroChili.position.set(-0.28, 1.78, -1.55); heroChili.scale.setScalar(1.6); heroChili.rotation.z = 0.25;
  root.add(heroChili);
  const flockSpots: [number, number, number, number][] = [
    [-3.4, 1.3, -3.7, -0.3], [0.9, 1.25, -3.4, -0.5], [2.9, 1.22, -2.15, 0.2],
    [-2.0, 1.22, -3.4, 0.5], [3.7, 1.22, -3.4, -0.2], [-3.7, 1.25, -1.85, 0.4],
    [5.0, 1.28, -3.6, 0.6], [-4.8, 1.25, -3.4, 0.4], [1.6, 1.28, -1.85, -0.4],
    [-0.6, 1.32, -3.7, 0], [4.2, 1.3, -1.85, -0.6], [2.3, 1.3, -3.7, 0.3],
    [-2.5, 1.2, -2.15, 0.7], [5.4, 1.25, -2.1, -0.3],
    [-1.05, 1.35, -2.15, 0.7], [0.12, 1.4, -2.2, -0.6], [-0.55, 2.0, -2.1, 0.1],
    [-1.9, 0.02, -0.9, 0.6], [1.35, 0.02, -1.0, -0.5],
  ];
  flockSpots.forEach(([x, y, z, ry], i) => addBird(x, y, z, ry, 0.95, i * 1.7 + 1));

  // ---- molekul capsaicin (spektakuler reseptor) ----
  const molecules = new THREE.Group();
  const molRefs: THREE.Group[] = [];
  for (let i = 0; i < 7; i++) {
    const m = new THREE.Group();
    const core = mesh(new THREE.SphereGeometry(0.09, 12, 10),
      new THREE.MeshStandardMaterial({ color: 0xe2453c, roughness: 0.3, emissive: 0x7a1408 }));
    m.add(core);
    for (let k = 0; k < 6; k++) {
      const spike = mesh(new THREE.ConeGeometry(0.03, 0.11, 6), std(0xff8a3a, 0.5));
      const a = (k / 6) * Math.PI * 2;
      spike.position.set(Math.cos(a) * 0.11, Math.sin(a) * 0.11, 0);
      spike.rotation.z = a - Math.PI / 2;
      m.add(spike);
    }
    molecules.add(m); molRefs.push(m);
  }
  molecules.visible = false;
  root.add(molecules);
  // cincin kilau emas di pohon utama (fajar spektakuler)
  const glowRing = mesh(new THREE.TorusGeometry(1.05, 0.04, 8, 36),
    new THREE.MeshBasicMaterial({ color: 0xffd21f, transparent: true, opacity: 0 }));
  glowRing.rotation.x = Math.PI / 2; glowRing.position.set(HERO_POS[0], 1.55, HERO_POS[2]);
  root.add(glowRing);
  // biji tersebar + tunas baru jauh dari pohon induk
  const seeds: THREE.Mesh[] = [];
  for (let i = 0; i < 10; i++) {
    const s = mesh(new THREE.SphereGeometry(0.045, 8, 6), std(0xf2e2b8, 0.8));
    s.scale.set(1, 0.75, 1.3); s.visible = false; root.add(s); seeds.push(s);
  }
  const sprout = buildChiliPlant(1299, false);
  sprout.position.set(5.1, 0.05, -0.7); sprout.scale.setScalar(0.001);
  root.add(sprout);
  // keringat Pak Hadi (tetes biru, adegan kepedasan)
  const sweat: THREE.Mesh[] = [];
  for (let i = 0; i < 5; i++) {
    const d = mesh(new THREE.SphereGeometry(0.045, 8, 6), new THREE.MeshBasicMaterial({ color: 0x7ac8e8 }));
    d.scale.set(0.8, 1.3, 0.8); d.visible = false; root.add(d); sweat.push(d);
  }

  const board = buildBoard(); root.add(board);
  const tesTable = buildTesTable(); root.add(tesTable);
  const basket = buildBasket(-3.7, 1.7); root.add(basket);
  const net = buildNet(); net.visible = false; root.add(net);

  const mango = buildRoundTree(21, 0xe8b83a); mango.position.set(8.2, 0, -5.6); root.add(mango);
  const jambu = buildRoundTree(31, 0xe8a8b8); jambu.position.set(-8.6, 0, -6.0); jambu.scale.setScalar(0.85); root.add(jambu);
  const house = buildHouse(-9.5, -6.0, 0.3); root.add(house);
  const windowLight = new THREE.PointLight(0xffc878, 0, 8, 1.5);
  windowLight.position.set(-8.3, 1.7, -3.9); root.add(windowLight);
  const flowers: FlowerRef[] = [];
  for (const [bx, bz, bs] of [[-4.9, 1.3, 51], [4.3, 1.1, 52], [6.0, -1.2, 53], [-6.3, -1.6, 54]] as const) {
    const bedF = buildFlowerBed(bx, bz, bs);
    root.add(bedF.group); flowers.push(...bedF.refs);
  }
  const grassSeeds: BladeSeed[] = [];
  const gr = mulberry32(20261224);
  for (let i = 0; i < 220; i++) {
    let x: number, z: number;
    if (i % 2 === 0) { x = -8 + gr() * 16; z = 6.6 + gr() * 1.2; }
    else {
      x = -8 + gr() * 16; z = -6.5 + gr() * 7.0;
      if (z > -4.4 && z < -1.2 && Math.abs(x) < 6) continue; // bukan di bedeng
      if (Math.abs(x + 0.9) < 1.1 && Math.abs(z - 0.6) < 0.9) continue; // bukan di meja tes
    }
    grassSeeds.push({ x, z, h: 0.25 + gr() * 0.22, ry: gr() * Math.PI * 2, tilt: (gr() - 0.5) * 0.3, phase: i * 1.7 });
  }
  const grassBlades = buildBlades(grassSeeds); root.add(grassBlades);
  for (const [x, z, s, c] of [[-6.6, -4.6, 0.72, 0x4fae3a], [7.9, -5.2, 0.78, 0x3f9a2e], [-6.4, 6.8, 0.6, 0x58b53e], [7.8, 6.9, 0.66, 0x4aa832]] as const) {
    const bush = outlined(new THREE.SphereGeometry(s, 16, 12), std(c, 0.9), 1.04);
    bush.position.set(x, s * 0.55, z); root.add(bush);
  }
  root.add(buildFence());
  const fronds: SwayRef[] = [];
  for (const t of [mango, jambu]) for (const r of ((t.userData.fronds ?? []) as SwayRef[])) fronds.push(r);
  return { root, hemi, sun, amb, sunDisc, moonDisc, cloudRefs, hero, birds, molecules, molRefs, glowRing, seeds, sprout, sweat, board, tesTable, basket, net, flowers, grassBlades, grassSeeds, fronds, windowLight };
}

// ---------------------------------------------------------------- world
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
      sari: new RianChar(SARI, 9), hadi: new RianChar(HADI, 5), guru: new RianChar(GURU, 7),
      anak1: new RianChar(ANAK1, 4), anak2: new RianChar(ANAK2, 13),
    };
    for (const c of Object.values(this.chars)) this.root.add(c.group);
  }
  private setLight(kind: string) {
    const W = this.dunia; const L = LIGHTS[kind] ?? LIGHTS.pagi;
    this.background.set(L.bg);
    W.hemi.color.set(L.hemi); W.hemi.groundColor.set(L.hemiGround); W.hemi.intensity = L.hemiInt;
    W.sun.color.set(L.sun); W.sun.intensity = L.sunInt;
    W.amb.color.set(L.amb); W.amb.intensity = L.ambInt;
    (W.sunDisc.material as THREE.MeshBasicMaterial).color.set(
      kind === "siang" ? 0xfffbe8 : kind === "sore" ? 0xffb85a : 0xffe9a8);
    W.sunDisc.visible = kind !== "malam";
    W.sunDisc.position.set(kind === "siang" ? 2 : kind === "sore" ? 10 : 9,
      kind === "siang" ? 10 : kind === "sore" ? 3.2 : 4.2, -14);
    W.moonDisc.visible = kind === "malam";
    W.windowLight.intensity = kind === "malam" ? 2.6 : 0;
  }
  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = clamp01(t / sceneLen);
    this.setLight(scene.light);
    const W = this.dunia;
    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, plan[shotIdx].len));
    driveCam(cam, plan, t, f, KICKS); // DULU, baru faceCamera
    for (const c of Object.values(this.chars)) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.chars[spec.key];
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
    // ---- BURUNG: jumlah tampil per adegan; mematuk tegas pose-to-pose
    const birdCount = sceneId === 6 ? 20 : sceneId === 7 ? 6 : sceneId === 11 ? 4 : sceneId === 4 ? 2 : 1;
    W.birds.forEach((b, i) => {
      b.group.visible = i < birdCount;
      if (!b.group.visible) return;
      const ph = ((f * 0.045 + b.phase) % 1 + 1) % 1;
      const peck = ph < 0.25 ? ph / 0.25 : ph < 0.45 ? 1 : ph < 0.65 ? 1 - (ph - 0.45) / 0.2 : 0;
      b.head.rotation.x = peck * 0.55;
      b.group.position.y = b.base[1] + (sceneId === 6 ? 0.03 * Math.sin(f * 0.3 + b.phase * 3) : 0);
      b.group.rotation.y = b.ry + 0.12 * Math.sin(f * 0.05 + b.phase);
    });
    // pohon utama bergoyang saat kawanan datang (S6)
    W.hero.rotation.z = sceneId === 6 ? 0.035 * Math.sin(f * 0.35) : 0.006 * Math.sin(f * 0.08);
    W.hero.rotation.x = sceneId === 6 ? 0.02 * Math.sin(f * 0.28 + 1) : 0;
    (W.glowRing.material as THREE.MeshBasicMaterial).opacity =
      sceneId === 6 ? 0.45 + 0.3 * Math.sin(f * 0.15) : 0;
    // ---- MOLEKUL CAPSAICIN: S8 menempel menyala di sisi manusia papan;
    // S9 memantul menjauh dari sisi burung / paruh hero.
    W.molecules.visible = sceneId === 8 || sceneId === 9;
    if (W.molecules.visible) {
      W.molRefs.forEach((m, i) => {
        if (sceneId === 8) {
          const a = (i / W.molRefs.length) * Math.PI * 2 + f * 0.02;
          m.position.set(3.05 + Math.cos(a) * 0.13, 1.5 + Math.sin(a) * 0.13, -0.4); m.scale.setScalar(0.72);
        } else {
          const k = ((f * 0.02 + i * 0.16) % 1 + 1) % 1;
          m.position.set(lerp(3.95, 4.75, k), 1.5 + Math.sin(k * Math.PI) * 0.35 - i * 0.05, -0.4); m.scale.setScalar(0.72);
          m.rotation.z = f * 0.08 + i;
        }
      });
    }
    // ---- BIJI tersebar (S9-10): busur dari hero ke tunas jauh
    const seeding = sceneId === 9;
    W.seeds.forEach((s, i) => {
      s.visible = seeding;
      if (seeding) {
        const k = ((f * 0.008 + i * 0.11) % 1 + 1) % 1;
        s.position.set(lerp(-0.4, 5.1, k), 1.8 + Math.sin(k * Math.PI) * 1.5 - k * 1.65, lerp(-1.8, -0.7, k));
      }
    });
    const sproutK = sceneId >= 9 ? Math.min(1, 0.35 + u * 0.65) : 0.001;
    W.sprout.scale.setScalar(Math.max(0.001, sproutK * 0.55));
    // keringat Pak Hadi saat kepedasan (S2 shot2 / S3)
    W.sweat.forEach((d, i) => {
      d.visible = sceneId === 3 || sceneId === 2;
      if (d.visible) {
        const k = ((f * 0.03 + i * 0.22) % 1 + 1) % 1;
        d.position.set(0.8 + Math.sin(i * 2.4) * 0.34, 1.85 - k * 0.55, 0.85);
        d.scale.setScalar(0.7 + k * 0.6);
      }
    });
    // props per adegan
    W.board.visible = scene.prop === "papan";
    W.net.visible = scene.prop === "jaring";
    W.tesTable.visible = sceneId === 3 || sceneId === 4 || sceneId === 10;
    W.basket.visible = sceneId === 5 || sceneId === 11 || sceneId === 1;
    // angin: bunga, tajuk, awan, rumput helai
    const gust = 0.6 + 0.4 * Math.sin(f * 0.006);
    for (const fl of W.flowers) fl.group.rotation.z = 0.05 * gust * Math.sin(f * 0.11 + fl.phase);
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
