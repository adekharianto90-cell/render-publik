// Dec01_0700 — Rumah Mbah Sastro, slot 07:00 Senin 1 Des 2026.
// Varian Nov30_1600: dunia three.js (butini.ts) + komposisi
// (Dec01_0700.tsx) mengikuti pola nov30_1600/; yang berbeda hanya STORY
// + captions + VO ini. Dunia BUKAN kebun: rumah kampung Mbah Sastro —
// fasad kayu + jendela berdaun penutup (prop misteri: terbuka vs
// tertutup), teras, pagar, halaman, langit fajar (gelap -> biru ->
// keemasan), bunga-bunga kecil di ambang jendela (makin banyak di
// adegan 8, karangan bunga di adegan 9), papan "RUMAH MBAH SASTRO".
// STYLE (dikunci dari referensi Bu Tini + analisis @kononkatanyaya):
//   - Karakter: flat 2D cutout RianChar (kepala bulat SANGAT besar,
//     badan kecil, mata titik, outline hitam TEBAL, warna flat hangat,
//     mulut TERTUTUP (tanpa lip-sync).
//   - Seeded PRNG mulberry32 (seed 20261205) — JANGAN pakai Math.random()
//     tanpa seed di mana pun (anti-kedip, terbukti 28 Nov 2026).
import * as THREE from "three";
import { STORY, FPS, SCENE_FRAMES, CAPTIONS, TOTAL, type PropKind, type PropState } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";
import { ELDER, RIAN, KID, townsfolk } from "../rian/toon";

export const BUTINI_FPS = FPS;
export const BUTINI_SCENE_FRAMES = SCENE_FRAMES;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };

const std = (color: number, rough = 0.95) =>
  new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0 });
const basic = (color: number) => new THREE.MeshBasicMaterial({ color });

// Inverted-hull outline. Bu Tini outlines are THICK (see reference frames),
// so character parts use s = 1.07-1.09, props 1.03-1.05.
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
// Deterministic PRNG (mulberry32). NEVER use rnd() for world building:
// Remotion renders frames in parallel across several browser pages
// (--concurrency 2), and each page would roll DIFFERENT random textures —
// consecutive frames then alternate between two texture sets and the video
// visibly FLICKERS (measured 28 Nov 2026 on BuTini1900: frame luminance
// alternating 36.52 / 37.46 / 36.52 / 37.48 ...). A single module-level
// seeded generator makes every page build byte-identical textures.
function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rnd = mulberry32(20261205);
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

function woodTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#5a3a22";
    g.fillRect(0, 0, w, h);
    // plank seams (horizontal) + grain
    for (let p = 0; p < 4; p++) {
      const y = p * (h / 4);
      g.fillStyle = "#4a2e1a";
      g.fillRect(0, y, w, 3);
      g.fillStyle = "#6b4a2e";
      g.fillRect(0, y + 3, w, 5);
    }
    for (let i = 0; i < 90; i++) {
      g.strokeStyle = `rgba(40,22,10,${0.12 + rnd() * 0.2})`;
      g.lineWidth = 1 + rnd() * 2;
      const y = rnd() * h;
      g.beginPath();
      g.moveTo(0, y);
      g.bezierCurveTo(w * 0.3, y + (rnd() - 0.5) * 8, w * 0.7, y + (rnd() - 0.5) * 8, w, y);
      g.stroke();
    }
  });
}

// Halaman + tanah: hijau dengan bercak tanah cokelat + bintik rumput.
function grassTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#5a7a3a";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 12 + rnd() * 42;
      g.fillStyle = `rgba(${110 + rnd() * 30},${80 + rnd() * 20},${45 + rnd() * 15},${0.2 + rnd() * 0.25})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 900; i++) {
      g.fillStyle = `rgba(${60 + rnd() * 50},${120 + rnd() * 60},${40 + rnd() * 30},${0.25 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 4);
    }
  });
}

// Papan nama rumah (aturan TEKS JELAS, pengguna 28 Nov 2026): papan kayu,
// teks putih tebal satu baris — harus TERBACA di shot wide.
function signRumahTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 160, (g, w, h) => {
    g.fillStyle = "#5a3a22";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 8;
    g.strokeRect(6, 6, w - 12, h - 12);
    g.fillStyle = "#ffffff";
    g.font = "900 72px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("RUMAH MBAH SASTRO", w / 2, h / 2 + 4);
  });
}

function crescentTexture(): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 256;
  const g = c.getContext("2d")!;
  g.clearRect(0, 0, 256, 256);
  const glow = g.createRadialGradient(128, 128, 20, 128, 128, 120);
  glow.addColorStop(0, "rgba(245,240,220,0.55)");
  glow.addColorStop(1, "rgba(245,240,220,0)");
  g.fillStyle = glow;
  g.fillRect(0, 0, 256, 256);
  g.globalCompositeOperation = "source-over";
  g.beginPath();
  g.arc(118, 128, 62, 0, Math.PI * 2);
  g.fillStyle = "#f2ecd8";
  g.fill();
  g.globalCompositeOperation = "destination-out";
  g.beginPath();
  g.arc(150, 112, 56, 0, Math.PI * 2);
  g.fill();
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// ---------------------------------------------------------------- characters
// RIANSHORT CHARACTERS (restyle 28 Nov 2026). Karakter adalah RianChar cards
// yang digambar rian/toon.ts bodyFront — kode yang sama dengan yang menggambar
// Rian (lihat ../nov30_rian/rianChar.ts). Outfit menjaga identitas tiap orang.
// Dunia, props, papan nama, caption, naskah, judul, durasi dan VO mengikuti
// video Jendela 28 Nov (diterjemahkan ke gaya 30 Nov).
const ANAK_OUTFIT = { ...KID }; // anak kecil: kaos oranye, topi merah, build kid
const PEMUDA_OUTFIT = { ...RIAN }; // pemuda: kaos putih, rambut hitam pendek
const TETANGGA_OUTFIT = townsfolk(0); // tetangga: jaket biru + topi tinggi
const SASTRO_OUTFIT = { ...ELDER }; // Mbah Sastro: rambut + kumis putih, stout, jaket bata
const WARGA_OUTFIT = townsfolk(2); // warga: jaket hijau + topi tinggi
const SARI_OUTFIT = townsfolk(1); // warga perempuan: bonnet + gaun
const DIMAS_OUTFIT = townsfolk(4); // warga: jaket teal + topi tinggi
const SEED: Record<string, number> = { anak: 3, pemuda: 7, tetangga: 5, sastro: 6, warga: 1, sari: 2, dimas: 4 }; // head-shape seeds (1..7 = distinct bean heads)
const KICKS: Kick[] = [[50, 0.6]]; // 7-frame impact kick di beat twist (adegan 6, detik 50: "Ternyata bukan hantu")

// ---------------------------------------------------------------- props
function buildFlower(petal: number): THREE.Group {
  // small flat flower: 5 petals + yellow centre (no stem — sits on the sill)
  const g = new THREE.Group();
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2;
    const p = mesh(new THREE.SphereGeometry(0.07, 10, 8), std(petal, 0.85));
    p.scale.set(1, 1, 0.45);
    p.position.set(Math.cos(a) * 0.09, 0, Math.sin(a) * 0.09);
    g.add(p);
  }
  const c = mesh(new THREE.SphereGeometry(0.055, 10, 8), std(0xffd21f, 0.8));
  c.position.y = 0.02;
  g.add(c);
  return g;
}

function buildTree(seed: number): THREE.Group {
  // mango-style ball-cluster tree: trunk + green spheres, flat colours
  const g = new THREE.Group();
  const trunk = outlined(new THREE.CylinderGeometry(0.16, 0.22, 1.6, 10), std(0x5d4128), 1.08);
  trunk.position.y = 0.8;
  g.add(trunk);
  const greens = [0x5a9a52, 0x63995a, 0x4a8a44];
  const blobs: [number, number, number, number][] = [
    [0, 2.1, 0, 0.95], [-0.7, 1.7, 0.1, 0.65], [0.7, 1.75, -0.1, 0.68],
    [0.1, 2.6, 0, 0.6], [-0.3, 2.3, 0.4, 0.55],
  ];
  blobs.forEach(([x, y, z, r], i) => {
    const b = outlined(new THREE.SphereGeometry(r, 18, 14), std(greens[(i + seed) % greens.length], 0.9), 1.04);
    b.position.set(x, y, z);
    g.add(b);
  });
  return g;
}

function buildFence(): THREE.Group {
  const g = new THREE.Group();
  for (let i = 0; i < 11; i++) {
    const x = -2.5 + i * 0.5;
    const slat = outlined(new THREE.BoxGeometry(0.18, 1.05, 0.06), std(0x8a6a42), 1.05);
    slat.position.set(x, 0.55, 0);
    const tip = mesh(new THREE.ConeGeometry(0.13, 0.22, 4), std(0x8a6a42));
    tip.position.set(x, 1.18, 0);
    tip.rotation.y = Math.PI / 4;
    g.add(slat, tip);
  }
  for (const y of [0.35, 0.85]) {
    const rail = mesh(new THREE.BoxGeometry(5.2, 0.1, 0.05), std(0x6b4a2f));
    rail.position.set(0, y, -0.05);
    g.add(rail);
  }
  return g;
}

function buildBench(): THREE.Group {
  const g = new THREE.Group();
  const top = outlined(new THREE.BoxGeometry(1.8, 0.12, 0.5), std(0x8a6a42), 1.03);
  top.position.y = 0.45;
  g.add(top);
  for (const sx of [-0.75, 0.75]) {
    const leg = mesh(new THREE.BoxGeometry(0.14, 0.45, 0.4), std(0x6b4a2f));
    leg.position.set(sx, 0.22, 0);
    g.add(leg);
  }
  return g;
}

function buildLantern(): THREE.Group {
  const g = new THREE.Group();
  const bodyL = mesh(new THREE.CylinderGeometry(0.11, 0.13, 0.26, 12), std(0x3a3a3a, 0.6));
  bodyL.position.y = 0.13;
  const glow = mesh(
    new THREE.SphereGeometry(0.13, 12, 10),
    new THREE.MeshBasicMaterial({ color: 0xffd98a, fog: false })
  );
  glow.position.y = 0.13;
  const cap = mesh(new THREE.ConeGeometry(0.13, 0.1, 12), std(0x2a2a2a, 0.6));
  cap.position.y = 0.31;
  const light = new THREE.PointLight(0xffc86a, 3, 4, 2);
  light.position.y = 0.2;
  g.add(bodyL, glow, cap, light);
  return g;
}

function buildCandy(): THREE.Group {
  // pink wrapped candy (scene 7, in Mbah Sastro's hand at the window)
  const g = new THREE.Group();
  const mid = mesh(new THREE.SphereGeometry(0.09, 12, 10), std(0xf27bb0, 0.7));
  g.add(mid);
  for (const sx of [-1, 1]) {
    const twist = mesh(new THREE.ConeGeometry(0.05, 0.12, 8), std(0xf7a8cc, 0.7));
    twist.rotation.z = sx * Math.PI / 2;
    twist.position.x = sx * 0.13;
    g.add(twist);
  }
  return g;
}

// The house. Origin = centre of the front wall at ground level, so the
// front face is the z=0 plane and the window sits at local (0, 1.6, 0).
// Layout diadaptasi dari video Jendela 28 Nov (jendela.ts): dinding depan
// dibangun dari potongan dengan LUBANG jendela asli, supaya Mbah Sastro
// bisa berdiri di dalam rumah (adegan 7) dan terlihat lewat jendela.
type HouseParts = {
  group: THREE.Group;
  shutterL: THREE.Group;
  shutterR: THREE.Group;
  windowGlow: THREE.Mesh;
  sillFlowers: THREE.Group[];
  singleFlower: THREE.Group;
  ringFlowers: THREE.Group[];
};
function buildHouse(): HouseParts {
  const group = new THREE.Group();
  const wallMat = std(0x8a6a42);
  const mkWall = (w: number, h: number, d: number, x: number, y: number, z: number) => {
    const m = outlined(new THREE.BoxGeometry(w, h, d), wallMat, 1.02);
    m.position.set(x, y, z);
    group.add(m);
  };
  mkWall(0.15, 2.8, 2.4, -1.725, 1.4, -1.2); // left wall
  mkWall(0.15, 2.8, 2.4, 1.725, 1.4, -1.2); // right wall
  mkWall(3.6, 2.8, 0.15, 0, 1.4, -2.325); // back wall
  // front wall pieces around the window hole (hole: x -0.75..0.75, y 0.94..2.26)
  mkWall(3.6, 0.94, 0.15, 0, 0.47, -0.075); // below window
  mkWall(3.6, 0.54, 0.15, 0, 2.53, -0.075); // above window
  mkWall(1.05, 1.32, 0.15, -1.275, 1.6, -0.075); // left of window
  mkWall(1.05, 1.32, 0.15, 1.275, 1.6, -0.075); // right of window
  // gable roof: triangular prism, ridge along x
  const tri = new THREE.Shape();
  tri.moveTo(-2.1, 0);
  tri.lineTo(2.1, 0);
  tri.lineTo(0, 1.3);
  tri.closePath();
  const roofGeo = new THREE.ExtrudeGeometry(tri, { depth: 2.9, bevelEnabled: false });
  const roof = outlined(roofGeo, std(0x7a4a30), 1.02);
  roof.position.set(0, 2.8, -2.65);
  group.add(roof);
  // papan nama "RUMAH MBAH SASTRO" di dinding depan, di atas jendela
  const boardFrame = mesh(new THREE.BoxGeometry(2.9, 0.48, 0.06), std(0x4a2e18));
  boardFrame.position.set(0, 2.55, 0.04);
  group.add(boardFrame);
  const board = mesh(new THREE.PlaneGeometry(2.8, 0.42), new THREE.MeshStandardMaterial({ map: signRumahTexture(), roughness: 0.85 }));
  board.position.set(0, 2.55, 0.08);
  group.add(board);
  // door (front-left, always closed — nobody lives here any more)
  const door = mesh(new THREE.BoxGeometry(0.7, 1.5, 0.08), std(0x4a3220));
  door.position.set(-1.35, 0.75, 0.02);
  const knob = mesh(new THREE.SphereGeometry(0.05, 10, 8), std(0xd8b25a, 0.6));
  knob.position.set(-1.1, 0.75, 0.08);
  group.add(door, knob);
  // interior backdrop, seen through the open window (warm cream — daylight
  // inside; the night glow plane covers it in scene 2)
  const backdrop = mesh(
    new THREE.BoxGeometry(1.6, 1.4, 0.04),
    new THREE.MeshBasicMaterial({ color: 0xe8d8b8 })
  );
  backdrop.position.set(0, 1.6, -2.2);
  group.add(backdrop);
  // warm glow plane (scene 2 only) — sits just inside the window hole
  const windowGlow = mesh(
    new THREE.BoxGeometry(1.44, 1.26, 0.04),
    new THREE.MeshBasicMaterial({ color: 0xff9a3c })
  );
  windowGlow.position.set(0, 1.6, 0.01);
  windowGlow.visible = false;
  group.add(windowGlow);
  // window frame + sill
  const frameMat = std(0x5d4128);
  for (const [w, h, x, y] of [
    [1.74, 0.12, 0, 2.26],
    [1.74, 0.12, 0, 0.94],
    [0.12, 1.44, -0.81, 1.6],
    [0.12, 1.44, 0.81, 1.6],
  ] as const) {
    const bar = mesh(new THREE.BoxGeometry(w, h, 0.1), frameMat);
    bar.position.set(x, y, 0.06);
    group.add(bar);
  }
  const sill = outlined(new THREE.BoxGeometry(1.9, 0.12, 0.4), std(0x6b4a2f), 1.03);
  sill.position.set(0, 0.88, 0.18);
  group.add(sill);
  // hinged shutters: pivot groups at the outer edges of the opening.
  // rotation.y = 0 closed; open = -1.9 (left) / +1.9 (right).
  const mkShutter = (side: -1 | 1) => {
    const pivot = new THREE.Group();
    pivot.position.set(side * 0.75, 1.6, 0.08);
    const panel = outlined(new THREE.BoxGeometry(0.72, 1.3, 0.06), std(0xe8e4d8, 0.85), 1.03);
    panel.position.x = -side * 0.36;
    pivot.add(panel);
    const bar = mesh(new THREE.BoxGeometry(0.6, 0.08, 0.08), std(0x5d4128));
    bar.position.set(-side * 0.36, 0, 0.05);
    pivot.add(bar);
    group.add(pivot);
    return pivot;
  };
  const shutterL = mkShutter(-1);
  const shutterR = mkShutter(1);
  // sill flowers (scene 8): 12 along the sill + 8 in a second row above +
  // 6 in a third row, so the flower mass rises above the villagers' heads
  const petalCols = [0xf27bb0, 0xffd21f, 0x9a7bd8, 0x7ba8e8, 0xff8a5a, 0xf27bb0];
  const sillFlowers: THREE.Group[] = [];
  for (let i = 0; i < 12; i++) {
    const fl = buildFlower(petalCols[i % petalCols.length]);
    fl.position.set(-0.77 + i * 0.14, 1.0, 0.24);
    fl.visible = false;
    group.add(fl);
    sillFlowers.push(fl);
  }
  for (let i = 0; i < 8; i++) {
    const fl = buildFlower(petalCols[(i + 2) % petalCols.length]);
    fl.position.set(-0.56 + i * 0.16, 1.26, 0.22);
    fl.visible = false;
    group.add(fl);
    sillFlowers.push(fl);
  }
  for (let i = 0; i < 6; i++) {
    const fl = buildFlower(petalCols[(i + 4) % petalCols.length]);
    fl.position.set(-0.45 + i * 0.18, 1.52, 0.2);
    fl.visible = false;
    group.add(fl);
    sillFlowers.push(fl);
  }
  // the single flower the child places (scene 6)
  const singleFlower = buildFlower(0xf27bb0);
  singleFlower.position.set(0.35, 1.0, 0.24);
  singleFlower.visible = false;
  group.add(singleFlower);
  // flower ring around the window (scene 9) — hugs the frame (rx 0.92 /
  // ry 0.82, 16 flowers) and sits in front of the shutters (z 0.32); the
  // scene opens the window only 0.7 so the swung shutters stay clear of
  // the ring (lesson from the 28 Nov version)
  const ringFlowers: THREE.Group[] = [];
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2;
    const fl = buildFlower(petalCols[i % petalCols.length]);
    fl.position.set(Math.cos(a) * 0.92, 1.6 + Math.sin(a) * 0.82, 0.32);
    fl.visible = false;
    group.add(fl);
    ringFlowers.push(fl);
  }
  return { group, shutterL, shutterR, windowGlow, sillFlowers, singleFlower, ringFlowers };
}

// ---------------------------------------------------------------- mystery prop
// The mystery prop is the WINDOW itself (part of the house, not a small
// movable prop like the coffee basket in nov30_1600). Its state lives in
// story.ts (propState: "terbuka" | "tertutup" | "membuka") and update()
// below turns it into a shutter angle every frame:
//   "terbuka"  -> open 1 (scene 9: 0.7, so the shutters clear the ring)
//   "tertutup" -> open 0
//   "membuka"  -> open smooth((u - 0.4) / 0.45): opens slowly mid-scene
export type PropHandle = {
  group: THREE.Group;
  apply: (state: PropState, digitalTime?: string | null) => void;
};

// ---------------------------------------------------------------- dunia
// Layout (units): tanah y=0; rumah di (0, 0, -2.0), fasad menghadap +z;
// karakter berdiri di tanah z ~ -0.15 (belakang) atau z ~ 2.2 (depan,
// bila dua karakter berdampingan — pola anti-tembus); pagar di z=2.0;
// bangku + lentera di (0.9..1.2, 0, 1.0); pohon di latar belakang.
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; bulbInt: number; amb: number; ambInt: number;
  moon: boolean; sunDisc: boolean; sunDiscPos: [number, number, number]; fireflies: boolean;
};
const LIGHTS: Record<string, LightParams> = {
  pagi: { bg: 0xf2cf9e, hemi: 0xfff2d8, hemiGround: 0x3a4a2a, hemiInt: 1.15, sun: 0xffe8c0, sunInt: 1.25, bulbInt: 1.2, amb: 0x8a7a68, ambInt: 0.45, moon: false, sunDisc: true, sunDiscPos: [5.5, 5.5, -13.5], fireflies: false },
  malam: { bg: 0x1a2a4a, hemi: 0x5a6a8a, hemiGround: 0x141a14, hemiInt: 0.55, sun: 0x8a9ac0, sunInt: 0.45, bulbInt: 3.2, amb: 0x2a3648, ambInt: 0.5, moon: true, sunDisc: false, sunDiscPos: [4.5, 2.2, -13.5], fireflies: true },
  fajar: { bg: 0xe8a87e, hemi: 0xffd9b0, hemiGround: 0x3a4a2a, hemiInt: 1.6, sun: 0xffd9a0, sunInt: 1.1, bulbInt: 0.8, amb: 0xfff0d8, ambInt: 0.4, moon: false, sunDisc: true, sunDiscPos: [4.5, 2.2, -13.5], fireflies: false },
  subuh: { bg: 0x24344f, hemi: 0x4a5a8a, hemiGround: 0x141a1e, hemiInt: 0.7, sun: 0x7a8ab0, sunInt: 0.5, bulbInt: 3.0, amb: 0x2a3648, ambInt: 0.45, moon: true, sunDisc: false, sunDiscPos: [4.5, 2.2, -13.5], fireflies: true },
  warm: { bg: 0xffe9b8, hemi: 0xffe8c0, hemiGround: 0x4a5a3a, hemiInt: 1.8, sun: 0xfff2d0, sunInt: 1.5, bulbInt: 0.6, amb: 0xfff0d8, ambInt: 0.5, moon: false, sunDisc: true, sunDiscPos: [6.5, 7.5, -13.5], fireflies: false },
};

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  moon: THREE.Mesh;
  stars: THREE.Points;
  sunDisc: THREE.Mesh;
  fireflies: THREE.Points;
  fireflyBase: Float32Array;
  house: HouseParts;
  fence: THREE.Group;
  bench: THREE.Group;
  lantern: THREE.Group;
  candy: THREE.Group;
} {
  const root = new THREE.Group();

  const hemi = new THREE.HemisphereLight(0xfff2d8, 0x3a4a2a, 1.15);
  const sun = new THREE.DirectionalLight(0xffe8c0, 1.25);
  sun.position.set(6, 3, 6);
  const amb = new THREE.AmbientLight(0x8a7a68, 0.45);
  root.add(hemi, sun, amb);

  // halaman rumput + jalan tanah dari pagar ke rumah
  const grass = grassTexture();
  grass.wrapS = grass.wrapT = THREE.RepeatWrapping;
  grass.repeat.set(2, 2);
  const ground = mesh(new THREE.CircleGeometry(40, 32), new THREE.MeshStandardMaterial({ map: grass, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  root.add(ground);
  const path = mesh(new THREE.PlaneGeometry(1.6, 6.0), std(0x8a6a4a, 1));
  path.rotation.x = -Math.PI / 2;
  path.position.set(0, 0.01, 0.5);
  root.add(path);

  // bulan sabit + bintang (malam/subuh) + piringan matahari (pagi/fajar)
  const moon = mesh(
    new THREE.PlaneGeometry(2.6, 2.6),
    new THREE.MeshBasicMaterial({ map: crescentTexture(), transparent: true, fog: false, depthWrite: false })
  );
  moon.position.set(-3.4, 7.0, -13.5);
  root.add(moon);
  const starGeo = new THREE.BufferGeometry();
  const starPos = new Float32Array(120 * 3);
  for (let i = 0; i < 120; i++) {
    starPos[i * 3] = -16 + rnd() * 32;
    starPos[i * 3 + 1] = 2.5 + rnd() * 10;
    starPos[i * 3 + 2] = -12 - rnd() * 3;
  }
  starGeo.setAttribute("position", new THREE.BufferAttribute(starPos, 3));
  const stars = new THREE.Points(starGeo, new THREE.PointsMaterial({ color: 0xffffff, size: 2.2, sizeAttenuation: false, transparent: true, opacity: 0.85, fog: false }));
  root.add(stars);
  const sunDisc = mesh(
    new THREE.CircleGeometry(1.1, 32),
    new THREE.MeshBasicMaterial({ color: 0xffe9b0, transparent: true, opacity: 0.9, fog: false })
  );
  sunDisc.position.set(5.5, 5.5, -13.5);
  root.add(sunDisc);

  // kunang-kunang (malam/subuh saja)
  const nF = 24;
  const fireflyBase = new Float32Array(nF * 3);
  const fp = new Float32Array(nF * 3);
  for (let i = 0; i < nF; i++) {
    fireflyBase[i * 3] = -6 + rnd() * 12;
    fireflyBase[i * 3 + 1] = 0.6 + rnd() * 2.4;
    fireflyBase[i * 3 + 2] = -4 + rnd() * 7;
    fp.set(fireflyBase.subarray(i * 3, i * 3 + 3), i * 3);
  }
  const fGeo = new THREE.BufferGeometry();
  fGeo.setAttribute("position", new THREE.BufferAttribute(fp, 3));
  const fireflies = new THREE.Points(
    fGeo,
    new THREE.PointsMaterial({ color: 0xd8f26a, size: 5, sizeAttenuation: false, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })
  );
  root.add(fireflies);

  // pohon + semak (latar di semua adegan)
  const treeSpots: [number, number, number][] = [
    [-4.6, -4.5, 1], [4.6, -4.8, 2], [-5.8, -1.5, 3], [5.8, -2, 4], [3.6, -6.5, 5],
  ];
  for (const [x, z, seed] of treeSpots) {
    const tr = buildTree(seed);
    tr.position.set(x, 0, z);
    root.add(tr);
  }
  for (const [x, z, s] of [[-2.8, -3.2, 0.55], [2.9, -3.4, 0.6], [-3.4, 1.8, 0.5]] as const) {
    const bush = outlined(new THREE.SphereGeometry(s, 16, 12), std(0x4a8a44, 0.9), 1.04);
    bush.position.set(x, s * 0.55, z);
    root.add(bush);
  }

  // rumah (tetap di satu tempat di semua adegan — kamera yang bergerak)
  const house = buildHouse();
  house.group.position.set(0, 0, -2.0);
  root.add(house.group);

  // pagar (adegan 4), bangku + lentera (adegan 3), permen (adegan 7)
  const fence = buildFence();
  fence.position.set(0, 0, 2.0);
  root.add(fence);
  const bench = buildBench();
  bench.position.set(0.9, 0, 1.0);
  root.add(bench);
  const lantern = buildLantern();
  lantern.position.set(1.2, 0.45, 1.0);
  root.add(lantern);
  const candy = buildCandy();
  candy.position.set(0.1, 1.35, -1.85);
  root.add(candy);

  return { root, hemi, sun, amb, moon, stars, sunDisc, fireflies, fireflyBase, house, fence, bench, lantern, candy };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xf2cf9e);
  private anak: RianChar;
  private pemuda: RianChar;
  private tetangga: RianChar;
  private sastro: RianChar;
  private warga: RianChar;
  private sari: RianChar;
  private dimas: RianChar;
  private props: Record<PropKind, PropHandle>;
  private dunia: ReturnType<typeof buildDunia>;
  private camTarget = new THREE.Vector3();
  private lastScene = -1;
  private tmpColorA = new THREE.Color();
  private tmpColorB = new THREE.Color();

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);

    // karakter (dibangun sekali, dipose per adegan)
    this.anak = new RianChar(ANAK_OUTFIT, 3);
    this.pemuda = new RianChar(PEMUDA_OUTFIT, 7);
    this.tetangga = new RianChar(TETANGGA_OUTFIT, 5);
    this.sastro = new RianChar(SASTRO_OUTFIT, 6);
    this.warga = new RianChar(WARGA_OUTFIT, 1);
    this.sari = new RianChar(SARI_OUTFIT, 2);
    this.dimas = new RianChar(DIMAS_OUTFIT, 4);
    for (const c of [this.anak, this.pemuda, this.tetangga, this.sastro, this.warga, this.sari, this.dimas]) {
      root.add(c.group);
    }

    // prop misteri = jendela rumah. Handle-nya kosong secara geometri
    // (daun jendela adalah anak dari grup rumah) — apply() hanya mencatat
    // state; sudut daun dihitung per frame di update() dari state + u.
    this.props = {
      jendela: {
        group: new THREE.Group(),
        apply: () => { /* state dipakai langsung dari story.ts di update() */ },
      },
    };
    void this.props;
  }

  private charByKey(key: string): RianChar {
    switch (key) {
      case "anak": return this.anak;
      case "pemuda": return this.pemuda;
      case "tetangga": return this.tetangga;
      case "sastro": return this.sastro;
      case "warga": return this.warga;
      case "sari": return this.sari;
      case "dimas": return this.dimas;
      default: return this.pemuda;
    }
  }

  private setLight(kind: string, blendK = 0) {
    // blendK 0..1: lerp dari `kind` menuju "fajar" (dipakai adegan 3:
    // malam -> fajar saat jendela terbuka sendiri).
    const W = this.dunia;
    const A = LIGHTS[kind] ?? LIGHTS.pagi;
    const B = LIGHTS.fajar;
    const k = clamp01(blendK);
    const mixN = (a: number, b: number) => lerp(a, b, k);
    this.background.lerpColors(this.tmpColorA.set(A.bg), this.tmpColorB.set(B.bg), k);
    W.hemi.color.lerpColors(this.tmpColorA.set(A.hemi), this.tmpColorB.set(B.hemi), k);
    W.hemi.groundColor.lerpColors(this.tmpColorA.set(A.hemiGround), this.tmpColorB.set(B.hemiGround), k);
    W.hemi.intensity = mixN(A.hemiInt, B.hemiInt);
    W.sun.color.lerpColors(this.tmpColorA.set(A.sun), this.tmpColorB.set(B.sun), k);
    W.sun.intensity = mixN(A.sunInt, B.sunInt);
    W.amb.color.lerpColors(this.tmpColorA.set(A.amb), this.tmpColorB.set(B.amb), k);
    W.amb.intensity = mixN(A.ambInt, B.ambInt);
    W.moon.visible = k < 0.5 ? A.moon : B.moon;
    W.stars.visible = k < 0.5 ? A.moon : B.moon;
    W.sunDisc.visible = k < 0.5 ? A.sunDisc : B.sunDisc;
    W.sunDisc.position.set(...(k < 0.5 ? A.sunDiscPos : B.sunDiscPos));
    W.fireflies.visible = k < 0.5 ? A.fireflies : B.fireflies;
    void this.camTarget;
  }

  private setWindow(open: number) {
    // open 0 = daun tertutup, 1 = terayun penuh ke luar
    this.dunia.house.shutterL.rotation.y = -1.9 * open;
    this.dunia.house.shutterR.rotation.y = 1.9 * open;
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f % SCENE_FRAMES;
    const u = t / SCENE_FRAMES;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    // adegan 3: malam -> fajar (jendela terbuka sendiri saat fajar)
    const dawnK = sceneId === 3 ? smooth((u - 0.5) / 0.35) : 0;
    this.setLight(scene.light, dawnK);

    // kunang-kunang bergerak (deterministik dari frame — tanpa random)
    const fpos = (this.dunia.fireflies.geometry.getAttribute("position") as THREE.BufferAttribute).array as Float32Array;
    for (let i = 0; i < fpos.length / 3; i++) {
      fpos[i * 3] = this.dunia.fireflyBase[i * 3] + Math.sin(f * 0.02 + i * 1.7) * 0.5;
      fpos[i * 3 + 1] = this.dunia.fireflyBase[i * 3 + 1] + Math.sin(f * 0.013 + i * 2.3) * 0.3;
      fpos[i * 3 + 2] = this.dunia.fireflyBase[i * 3 + 2] + Math.cos(f * 0.017 + i) * 0.4;
    }
    (this.dunia.fireflies.geometry.getAttribute("position") as THREE.BufferAttribute).needsUpdate = true;

    // Rian camera: long shots (~7 s), one mid-scene reframe at 55%
    // (glide if small, cut if big), slow exponential push-in, 7-frame
    // kicks at the twist. See ../nov30_rian/rianCam.ts.
    const sceneLen = Math.min(SCENE_FRAMES, TOTAL - (sceneId - 1) * SCENE_FRAMES);
    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // characters (Rian cards, drawn per frame from the pose keyframes)
    for (const c of [this.anak, this.pemuda, this.tetangga, this.sastro, this.warga, this.sari, this.dimas]) {
      c.group.visible = false;
    }
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      c.group.visible = true;
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY; // NO slow sinusoidal bob (user, 28 Nov 2026): poses change fast and hold, feet planted
      c.faceCamera(cam.position);
    }

    // jendela (prop misteri): state per adegan, dianimasikan per frame
    let open = 1;
    if (scene.propState === "tertutup") open = 0;
    else if (scene.propState === "membuka") open = smooth((u - 0.4) / 0.45);
    else if (sceneId === 9) open = 0.7; // karangan bunga: daun tidak boleh menabrak ring
    this.setWindow(open);
    this.dunia.house.windowGlow.visible = sceneId === 2;

    // bunga di ambang: satu kuntum (adegan 6, muncul setelah diletakkan),
    // memenuhi ambang satu demi satu (adegan 8), tetap penuh + karangan
    // bunga (adegan 9)
    this.dunia.house.singleFlower.visible = sceneId === 6 && u >= 0.55;
    this.dunia.house.sillFlowers.forEach((fl, i) => {
      fl.visible = sceneId === 8 ? u > i / 26 : sceneId === 9;
    });
    this.dunia.house.ringFlowers.forEach((fl) => {
      fl.visible = sceneId === 9;
    });

    // pagar (adegan 4), bangku + lentera (adegan 3), permen (adegan 7)
    this.dunia.fence.visible = sceneId === 4;
    this.dunia.bench.visible = sceneId === 3;
    this.dunia.lantern.visible = sceneId === 3;
    this.dunia.candy.visible = sceneId === 7;

    driveCam(cam, plan, t, f, KICKS);
    void this.lastScene;
    this.lastScene = sceneId;
  }
}
