// Dec01_1230 — dapur rumah Bu Tini pagi hari, slot 12:30 Senin 1 Des 2026.
// REBUILD gaya 30 Nov dari video 29 Nov (butini0700). Dunia DAPUR ini SALINAN
// dari dec01_1600/butini.ts (seed tekstur berbeda, 20261202); yang berbeda
// hanya karakter (tini + fajar + wati + sari), kick twist, dan jam 06.30
// (di story.ts). Varian BuTiniShort gaya 30 Nov: dunia three.js (butini.ts)
// + komposisi (Dec01_1230.tsx); pola disalin dari nov30_1600/butini.ts.
// Dunia: dapur rumah — lantai ubin, dinding krem hangat, jendela (cahaya pagi
// masuk dari kiri), kulkas, meja dapur kayu dekat jendela, teko, kompor +
// panci + rice cooker beruap, wastafel, gentong air dingin, rak hangat,
// jam dinding analog 06.30, papan "DAPUR BU TINI" (terbaca di shot lebar).
// STYLE (dikunci dari referensi Bu Tini + analisis @kononkatanyaya):
//   - Karakter: flat 2D cutout, kepala bulat SANGAT besar (~setengah
//     tinggi total), badan kecil, mata titik, outline hitam TEBAL,
//     warna flat hangat, mulut TERTUTUP (tanpa lip-sync).
//   - Satu prop misteri: gelas kaca — state "berembun" (tetesan air di
//     luar gelas terlihat jelas) vs "bening" (kering, tanpa tetesan).
//     `filled` = gelas sudah diisi air (mulai adegan 4, VO menuang).
//   - Seeded PRNG mulberry32 (seed 20261202) — JANGAN pakai Math.random()
//     tanpa seed di mana pun (anti-kedip, terbukti 28 Nov 2026).
import * as THREE from "three";
import { STORY, FPS, SCENE_FRAMES, CAPTIONS, TOTAL, type PropKind, type PropState } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";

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
const rnd = mulberry32(20261202);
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

function weaveTexture(): THREE.CanvasTexture {
  return canvasTex(256, 128, (g, w, h) => {
    g.fillStyle = "#c8a468";
    g.fillRect(0, 0, w, h);
    const s = 16;
    for (let y = 0; y < h / s; y++) {
      for (let x = 0; x < w / s; x++) {
        g.fillStyle = (x + y) % 2 ? "#b8945a" : "#d8b878";
        g.fillRect(x * s + 1, y * s + 1, s - 2, s - 2);
      }
    }
  });
}

function checkerTexture(c1: string, c2: string): THREE.CanvasTexture {
  return canvasTex(128, 128, (g, w, h) => {
    const s = 32;
    for (let y = 0; y < h / s; y++) {
      for (let x = 0; x < w / s; x++) {
        g.fillStyle = (x + y) % 2 ? c1 : c2;
        g.fillRect(x * s, y * s, s, s);
      }
    }
  });
}

// Dinding dapur: plester krem hangat dengan bercak halus (seeded).
function plasterTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#f2e0c0";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 60; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 10 + rnd() * 36;
      g.fillStyle = `rgba(${200 + rnd() * 30},${170 + rnd() * 25},${120 + rnd() * 20},${0.08 + rnd() * 0.12})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.7, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
  });
}

// Papan nama dapur: papan hijau, teks putih tebal satu baris —
// harus TERBACA di shot wide.
function signDapurTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = "#1d5c2e";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 10;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.font = "900 96px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("DAPUR BU TINI", w / 2, h / 2 + 4);
  });
}

// ---------------------------------------------------------------- characters
// RIANSHORT CHARACTERS (restyle 28 Nov 2026). Karakter digambar dengan
// rian/toon.ts bodyFront — kode yang sama dengan Rian. Outfit Bu Tini:
// daster oranye hangat + kerudung (bonnet Rian, emas) + rok panjang.
const TINI_OUTFIT = { jacket: "#d98a4a", pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: "#d98a4a", skin: "#f5c9a0" };
const FAJAR_OUTFIT = { jacket: "#f4f1ea", pants: "#3b5b9a", boots: "#4a3426", hat: "hair", hair: "#1a1512" }; // Fajar: pegawai muda, kaos putih
const WATI_OUTFIT = { jacket: "#7a9a4a", pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: "#7a9a4a", skin: "#ecd0b6" }; // Bu Wati: pembeli, baju hijau
const SARI_OUTFIT = { jacket: "#c25a7a", pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: "#c25a7a", skin: "#ffe2c2" }; // Bu Sari: pembeli, baju merah muda
const SEED: Record<string, number> = { tini: 1, fajar: 2, wati: 3, sari: 4 }; // head-shape seeds (1..7 = distinct bean heads)
// Kick 7 frame di beat twist: "Ternyata, rahasianya sederhana" (~64 dtk)
// dan "Gelas yang dingin semalaman" (~67 dtk).
const KICKS: Kick[] = [[64, 0.6], [67, 0.9]];

// ---------------------------------------------------------------- jam dinding
// Analog wall clock (disalin dari butini0700). Hands rotate to the story time.
function buildWallClock(): { group: THREE.Group; setTime: (time: string | null) => void } {
  const group = new THREE.Group();
  const rim = mesh(new THREE.TorusGeometry(0.33, 0.035, 10, 32), std(0x222222, 0.6));
  group.add(rim);
  const face = mesh(new THREE.CircleGeometry(0.32, 32), basic(0xf8f6ee));
  face.position.z = 0.01;
  group.add(face);
  for (let i = 0; i < 12; i++) {
    const tick = mesh(new THREE.BoxGeometry(0.025, i % 3 === 0 ? 0.07 : 0.045, 0.01), basic(0x222222));
    const a = (i / 12) * Math.PI * 2;
    tick.position.set(Math.sin(a) * 0.27, Math.cos(a) * 0.27, 0.02);
    tick.rotation.z = -a;
    group.add(tick);
  }
  const hourHand = new THREE.Group();
  const hh = mesh(new THREE.BoxGeometry(0.035, 0.17, 0.01), basic(0x222222));
  hh.position.y = 0.075;
  hourHand.add(hh);
  // Hands must sit IN FRONT of the clock face (face z=0.01).
  hourHand.position.z = 0.022;
  const minHand = new THREE.Group();
  const mh = mesh(new THREE.BoxGeometry(0.025, 0.26, 0.01), basic(0x222222));
  mh.position.y = 0.12;
  minHand.add(mh);
  minHand.position.z = 0.022;
  const pin = mesh(new THREE.CircleGeometry(0.025, 12), basic(0x222222));
  pin.position.z = 0.03;
  group.add(hourHand, minHand, pin);
  const setTime = (time: string | null) => {
    if (!time) { group.visible = false; return; }
    group.visible = true;
    const [h, m] = time.split(":").map(Number);
    hourHand.rotation.z = -(((h % 12) + m / 60) * Math.PI) / 6;
    minHand.rotation.z = -((m * Math.PI) / 30);
  };
  return { group, setTime };
}

// ---------------------------------------------------------------- dapur
// Layout (units): lantai y=0; dinding belakang z=-2.7; karakter berdiri di
// tanah z ~ -0.15 (belakang) atau z ~ 2.2 (depan, bila dua karakter
// berdampingan — pola anti-tembus); prop gelas di meja (0.3, 0.85, 0.95);
// teko di (1.05, 0.85, 0.7); wastafel kiri (-2.2, 0.85, 0.9); kulkas
// kiri-belakang (-2.75, 0, -1.5); gentong (-1.3, 0, 0.2); kompor +
// panci + rice cooker kanan-belakang (2.0, 0, -1.6); rak hangat (2.75, 0, 0.4);
// jendela (-1.9, 1.9, -2.55); jam dinding (2.2, 2.55, -2.55);
// papan "DAPUR BU TINI" (0.3, 2.95, -2.55).
function buildDapur(): {
  root: THREE.Group;
  bulb: THREE.Mesh;
  bulbLight: THREE.PointLight;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  clock: ReturnType<typeof buildWallClock>;
  steam: THREE.Mesh[];
} {
  const root = new THREE.Group();
  const wood = woodTexture();
  const plaster = plasterTexture();

  // lantai ubin krem-terakota (checker, diulang)
  const tiles = checkerTexture("#e8dcc0", "#c8a882");
  tiles.wrapS = tiles.wrapT = THREE.RepeatWrapping;
  tiles.repeat.set(6, 5);
  const floor = mesh(new THREE.PlaneGeometry(14, 11), new THREE.MeshStandardMaterial({ map: tiles, roughness: 1 }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0, 0, 0.8);
  root.add(floor);

  // dinding belakang (plester krem hangat)
  const wall = mesh(new THREE.BoxGeometry(12, 5.2, 0.25), new THREE.MeshStandardMaterial({ map: plaster, roughness: 1 }));
  wall.position.set(0, 2.6, -2.7);
  root.add(wall);
  // lis dinding bawah (wainscot kayu)
  const wains = mesh(new THREE.BoxGeometry(12, 0.9, 0.06), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  wains.position.set(0, 0.45, -2.56);
  root.add(wains);

  // jendela (kiri): bingkai kayu + kaca pagi hangat + daun di luar + matahari
  const winFrame = mesh(new THREE.BoxGeometry(1.7, 1.8, 0.1), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  winFrame.position.set(-1.9, 1.9, -2.55);
  root.add(winFrame);
  const winGlass = mesh(new THREE.PlaneGeometry(1.5, 1.6), basic(0xffe9a8));
  winGlass.position.set(-1.9, 1.9, -2.49);
  root.add(winGlass);
  for (const [bx, by, bw, bh] of [[-1.9, 1.9, 0.06, 1.6], [-1.9, 1.9, 1.5, 0.06]] as const) {
    const bar = mesh(new THREE.BoxGeometry(bw, bh, 0.04), std(0x5a3a22, 0.9));
    bar.position.set(bx, by, -2.47);
    root.add(bar);
  }
  const sunDisc = mesh(new THREE.CircleGeometry(0.18, 20), basic(0xfff3b0));
  sunDisc.position.set(-2.3, 2.3, -2.47);
  root.add(sunDisc);
  const leafMat = std(0x4a8a35, 0.95);
  for (const [lx, ly, lr] of [[-1.35, 1.35, 0.22], [-2.45, 1.3, 0.18], [-1.5, 2.5, 0.15]] as const) {
    const leaf = mesh(new THREE.SphereGeometry(lr, 10, 8), leafMat);
    leaf.scale.y = 0.7;
    leaf.position.set(lx, ly, -2.47);
    root.add(leaf);
  }
  const sill = mesh(new THREE.BoxGeometry(1.9, 0.07, 0.22), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  sill.position.set(-1.9, 0.96, -2.5);
  root.add(sill);

  // papan nama "DAPUR BU TINI" di dinding belakang (tengah-atas)
  const boardFrame = mesh(new THREE.BoxGeometry(3.2, 0.78, 0.08), std(0x4a2e18));
  boardFrame.position.set(0.3, 2.95, -2.58);
  root.add(boardFrame);
  const board = mesh(new THREE.PlaneGeometry(3.1, 0.68), new THREE.MeshStandardMaterial({ map: signDapurTexture(), roughness: 0.85 }));
  board.position.set(0.3, 2.95, -2.53);
  root.add(board);

  // jam dinding analog (kanan atas)
  const clock = buildWallClock();
  clock.group.position.set(2.2, 2.55, -2.55);
  root.add(clock.group);

  // rak kecil + stoples di bawah papan nama
  const shelf = mesh(new THREE.BoxGeometry(1.2, 0.05, 0.3), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  shelf.position.set(0.9, 2.0, -2.5);
  root.add(shelf);
  const jarCols = [0xc86a3a, 0x7a9a4a, 0x4a7a9a];
  jarCols.forEach((c, i) => {
    const jar = mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.24, 12), std(c, 0.7));
    jar.position.set(0.5 + i * 0.4, 2.15, -2.5);
    root.add(jar);
    const lid = mesh(new THREE.CylinderGeometry(0.095, 0.095, 0.04, 12), std(0x8a6a3a, 0.8));
    lid.position.set(0.5 + i * 0.4, 2.29, -2.5);
    root.add(lid);
  });

  // kulkas (kiri-belakang): badan + garis pintu + gagang + magnet warna
  const fridge = mesh(new THREE.BoxGeometry(1.15, 2.1, 0.85), std(0xdcebe0, 0.6));
  fridge.position.set(-2.75, 1.05, -1.5);
  root.add(fridge);
  const doorLine = mesh(new THREE.BoxGeometry(1.1, 0.03, 0.02), std(0x8a9a8a, 0.7));
  doorLine.position.set(-2.75, 1.35, -1.06);
  root.add(doorLine);
  for (const hy of [1.7, 1.0]) {
    const handle = mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.4, 8), std(0x6a7a72, 0.5));
    handle.position.set(-2.35, hy, -1.04);
    root.add(handle);
  }
  const magCols = [0xd83020, 0x2a6ac8, 0xe8c33d];
  magCols.forEach((c, i) => {
    const mag = mesh(new THREE.BoxGeometry(0.09, 0.09, 0.02), std(c, 0.6));
    mag.position.set(-3.05 + i * 0.22, 1.75, -1.06);
    root.add(mag);
  });

  // meja dapur kayu dekat jendela (tengah): papan + 4 kaki + rak bawah
  const tableTop = mesh(new THREE.BoxGeometry(2.6, 0.07, 1.3), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  tableTop.position.set(0.3, 0.85, 0.9);
  root.add(tableTop);
  for (const [lx, lz] of [[-0.85, 0.35], [1.45, 0.35], [-0.85, 1.45], [1.45, 1.45]] as const) {
    const leg = mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.85, 8), std(0x4a2e1a, 0.9));
    leg.position.set(lx, 0.425, lz);
    root.add(leg);
  }
  const underShelf = mesh(new THREE.BoxGeometry(2.3, 0.04, 1.0), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  underShelf.position.set(0.3, 0.25, 0.9);
  root.add(underShelf);

  // teko air putih di atas meja (kanan gelas)
  const teko = new THREE.Group();
  teko.position.set(1.05, 0.885, 0.7);
  const tekoBody = mesh(new THREE.SphereGeometry(0.16, 16, 12), std(0x8a5a3a, 0.7));
  tekoBody.scale.y = 0.85;
  tekoBody.position.y = 0.14;
  teko.add(tekoBody);
  const spout = mesh(new THREE.CylinderGeometry(0.025, 0.045, 0.18, 8), std(0x8a5a3a, 0.7));
  spout.rotation.z = 0.9;
  spout.position.set(0.17, 0.17, 0);
  teko.add(spout);
  const tekoLid = mesh(new THREE.SphereGeometry(0.05, 10, 8), std(0x4a2e18, 0.7));
  tekoLid.position.set(0, 0.28, 0);
  teko.add(tekoLid);
  const tekoHandle = mesh(new THREE.TorusGeometry(0.09, 0.018, 8, 16, Math.PI), std(0x4a2e18, 0.7));
  tekoHandle.position.set(-0.16, 0.16, 0);
  tekoHandle.rotation.z = Math.PI / 2;
  teko.add(tekoHandle);
  root.add(teko);

  // wastafel (kiri): kabinet + bak + keran
  const sinkCab = mesh(new THREE.BoxGeometry(1.3, 0.85, 0.75), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  sinkCab.position.set(-2.2, 0.425, 0.9);
  root.add(sinkCab);
  const basin = mesh(new THREE.CylinderGeometry(0.32, 0.28, 0.08, 18), std(0x9aa2a8, 0.4));
  basin.position.set(-2.2, 0.87, 0.9);
  root.add(basin);
  const basinWater = mesh(new THREE.CircleGeometry(0.28, 18), basic(0x7ab8d8));
  basinWater.rotation.x = -Math.PI / 2;
  basinWater.position.set(-2.2, 0.9, 0.9);
  root.add(basinWater);
  const faucetV = mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.35, 8), std(0x8a9298, 0.4));
  faucetV.position.set(-2.2, 1.05, 0.62);
  root.add(faucetV);
  const faucetH = mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.3, 8), std(0x8a9298, 0.4));
  faucetH.rotation.x = Math.PI / 2;
  faucetH.position.set(-2.2, 1.2, 0.77);
  root.add(faucetH);

  // gentong air dingin (tengah-kiri, di lantai)
  const gentong = mesh(new THREE.CylinderGeometry(0.5, 0.42, 0.95, 18), std(0x8a5a3a, 0.9));
  gentong.position.set(-1.3, 0.475, 0.2);
  root.add(gentong);
  const gentongRim = mesh(new THREE.TorusGeometry(0.5, 0.03, 8, 24), std(0x6a4a2e, 0.9));
  gentongRim.rotation.x = Math.PI / 2;
  gentongRim.position.set(-1.3, 0.95, 0.2);
  root.add(gentongRim);
  const gentongWater = mesh(new THREE.CircleGeometry(0.44, 18), basic(0x3a7aa8));
  gentongWater.rotation.x = -Math.PI / 2;
  gentongWater.position.set(-1.3, 0.93, 0.2);
  root.add(gentongWater);

  // kompor + panci + rice cooker (kanan-belakang)
  const stoveCab = mesh(new THREE.BoxGeometry(1.7, 0.85, 0.75), std(0x7a6a58, 0.9));
  stoveCab.position.set(2.0, 0.425, -1.6);
  root.add(stoveCab);
  const stoveTop = mesh(new THREE.BoxGeometry(1.6, 0.04, 0.65), std(0x2a2a2a, 0.6));
  stoveTop.position.set(2.0, 0.87, -1.6);
  root.add(stoveTop);
  const pot = mesh(new THREE.CylinderGeometry(0.22, 0.2, 0.25, 16), std(0x9aa2a8, 0.4));
  pot.position.set(1.65, 1.0, -1.6);
  root.add(pot);
  const potLid = mesh(new THREE.SphereGeometry(0.22, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), std(0x7a8288, 0.4));
  potLid.position.set(1.65, 1.12, -1.6);
  root.add(potLid);
  const cooker = mesh(new THREE.CylinderGeometry(0.2, 0.18, 0.3, 16), std(0xf2e8d8, 0.6));
  cooker.position.set(2.45, 1.03, -1.6);
  root.add(cooker);
  const cookerLid = mesh(new THREE.SphereGeometry(0.2, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), std(0xd8c8a8, 0.6));
  cookerLid.position.set(2.45, 1.18, -1.6);
  root.add(cookerLid);

  // uap: bola putih transparan di atas panci + rice cooker
  // (naik-turun dari frame — deterministik, tanpa Math.random)
  const steam: THREE.Mesh[] = [];
  for (let i = 0; i < 2; i++) {
    const s = mesh(new THREE.SphereGeometry(0.05, 8, 6),
      new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.45, roughness: 1 }));
    s.position.set(1.65 + (i - 0.5) * 0.1, 1.35 + i * 0.14, -1.6);
    root.add(s);
    steam.push(s);
  }
  for (let i = 0; i < 2; i++) {
    const s = mesh(new THREE.SphereGeometry(0.045, 8, 6),
      new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.4, roughness: 1 }));
    s.position.set(2.45 + (i - 0.5) * 0.09, 1.4 + i * 0.13, -1.6);
    root.add(s);
    steam.push(s);
  }

  // rak hangat (kanan): dua papan + stoples + kain lipat
  const rackMat = new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 });
  for (const px of [2.45, 3.05]) {
    const post = mesh(new THREE.CylinderGeometry(0.04, 0.04, 2.0, 8), rackMat);
    post.position.set(px, 1.0, 0.4);
    root.add(post);
  }
  for (const by of [1.2, 1.7]) {
    const plank = mesh(new THREE.BoxGeometry(0.9, 0.05, 0.45), rackMat);
    plank.position.set(2.75, by, 0.4);
    root.add(plank);
  }
  const rackJarCols = [0xc86a3a, 0x7a9a4a];
  rackJarCols.forEach((c, i) => {
    const jar = mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.2, 12), std(c, 0.7));
    jar.position.set(2.6 + i * 0.3, 1.33, 0.4);
    root.add(jar);
  });
  const folded = mesh(new THREE.BoxGeometry(0.3, 0.08, 0.25),
    new THREE.MeshStandardMaterial({ map: checkerTexture("#3a9a4a", "#f2f2e8"), roughness: 1 }));
  folded.position.set(2.75, 1.77, 0.4);
  root.add(folded);

  // lampu gantung di tengah dapur (cahaya hangat) + point light-nya
  const cord = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.5, 6), basic(0x222222));
  cord.position.set(0, 3.05, 0.6);
  root.add(cord);
  const bulb = mesh(new THREE.SphereGeometry(0.11, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffe9b0 }));
  bulb.position.set(0, 2.75, 0.6);
  root.add(bulb);
  const bulbLight = new THREE.PointLight(0xffdf9a, 1.8, 7, 1.6);
  bulbLight.position.set(0, 2.6, 0.8);
  root.add(bulbLight);

  // cahaya pagi: matahari hangat dari arah jendela (kiri), langit hangat
  const hemi = new THREE.HemisphereLight(0xfff2d8, 0x6a5a48, 1.15);
  root.add(hemi);
  const sun = new THREE.DirectionalLight(0xffe8c0, 1.25);
  sun.position.set(-5, 4.5, -1);
  root.add(sun);
  root.add(new THREE.AmbientLight(0x8a7a68, 0.45));

  return { root, bulb, bulbLight, hemi, sun, clock, steam };
}

// ---------------------------------------------------------------- mystery prop
// Satu-satunya prop: gelas kaca di atas meja dapur. apply(state, _, filled)
// mengganti isi gelas — berembun = tetesan air di luar gelas terlihat jelas,
// bening = kaca kering tanpa tetesan; filled = air putih di dalam gelas.
export type PropHandle = {
  group: THREE.Group;
  apply: (state: PropState, digitalTime?: string | null, filled?: boolean) => void;
};

function buildGelas(): PropHandle {
  const group = new THREE.Group();
  const plate = mesh(new THREE.CylinderGeometry(0.3, 0.24, 0.04, 20), std(0xf4f2ea, 0.5));
  plate.position.y = 0.02;
  group.add(plate);
  const glass = mesh(
    new THREE.CylinderGeometry(0.16, 0.14, 0.36, 18),
    new THREE.MeshStandardMaterial({ color: 0xdff0f0, transparent: true, opacity: 0.4, roughness: 0.15 })
  );
  glass.position.y = 0.22;
  group.add(glass);
  // air putih di dalam gelas (hanya setelah VO menuang — adegan 4+)
  const water = mesh(
    new THREE.CylinderGeometry(0.145, 0.13, 0.28, 18),
    new THREE.MeshStandardMaterial({ color: 0xcfe8f0, transparent: true, opacity: 0.55, roughness: 0.1 })
  );
  water.position.y = 0.18;
  water.visible = false;
  group.add(water);
  // tetesan embun di luar gelas (hanya state berembun): 26 titik halus
  // + 4 tetes agak besar yang mulai menetes pelan
  const drops = new THREE.Group();
  for (let i = 0; i < 26; i++) {
    const a = rnd() * Math.PI * 2;
    const y = 0.08 + rnd() * 0.26;
    const d = mesh(new THREE.SphereGeometry(0.012 + rnd() * 0.01, 8, 6), basic(0xffffff));
    d.position.set(Math.cos(a) * 0.165, y, Math.sin(a) * 0.165);
    drops.add(d);
  }
  for (let i = 0; i < 4; i++) {
    const a = rnd() * Math.PI * 2;
    const d = mesh(new THREE.SphereGeometry(0.02, 8, 6), basic(0xffffff));
    d.scale.y = 1.6;
    d.position.set(Math.cos(a) * 0.165, 0.1 + rnd() * 0.2, Math.sin(a) * 0.165);
    drops.add(d);
  }
  group.add(drops);
  const apply = (state: PropState, _digitalTime?: string | null, filled?: boolean) => {
    drops.visible = state === "berembun";
    water.visible = filled === true;
  };
  return { group, apply };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xf2e8d0);
  private tini: RianChar;
  private fajar: RianChar;
  private wati: RianChar;
  private sari: RianChar;
  private props: Record<PropKind, PropHandle>;
  private dapur: ReturnType<typeof buildDapur>;
  private camTarget = new THREE.Vector3();
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.dapur = buildDapur();
    root.add(this.dapur.root);

    // karakter (dibangun sekali, dipose per adegan):
    // tini = Bu Tini (daster oranye hangat + kerudung),
    // fajar = pegawai muda (kaos putih),
    // wati + sari = pembeli (daster hijau / merah muda + kerudung).
    this.tini = new RianChar(TINI_OUTFIT, 1);
    this.fajar = new RianChar(FAJAR_OUTFIT, 2);
    this.wati = new RianChar(WATI_OUTFIT, 3);
    this.sari = new RianChar(SARI_OUTFIT, 4);
    for (const c of [this.tini, this.fajar, this.wati, this.sari]) {
      root.add(c.group);
    }

    // satu-satunya mystery prop: gelas kaca di atas meja dapur
    this.props = {
      gelas: buildGelas(),
    };
    for (const p of Object.values(this.props)) {
      p.group.position.set(0.3, 0.85, 0.95);
      p.group.visible = false;
      root.add(p.group);
    }
  }

  private charByKey(key: string): RianChar {
    switch (key) {
      case "tini": return this.tini;
      case "fajar": return this.fajar;
      case "wati": return this.wati;
      case "sari": return this.sari;
      default: return this.tini;
    }
  }

  private setLight(kind: string) {
    const W = this.dapur;
    if (kind === "siang") {
      W.hemi.intensity = 1.35; W.hemi.color.set(0xffffff);
      W.sun.intensity = 1.5; W.sun.color.set(0xfff8e8);
      W.bulbLight.intensity = 0.6;
    } else if (kind === "sore") {
      W.hemi.intensity = 1.05; W.hemi.color.set(0xffd9a0);
      W.sun.intensity = 1.3; W.sun.color.set(0xffc878);
      W.bulbLight.intensity = 1.8;
    } else if (kind === "malam") {
      W.hemi.intensity = 0.55; W.hemi.color.set(0x5a6a8a);
      W.sun.intensity = 0.45; W.sun.color.set(0x8a9ac0);
      W.bulbLight.intensity = 3.2;
    } else {
      // pagi (default)
      W.hemi.intensity = 1.15; W.hemi.color.set(0xfff2d8);
      W.sun.intensity = 1.25; W.sun.color.set(0xffe8c0);
      W.bulbLight.intensity = 1.2;
    }
  }



  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f % SCENE_FRAMES;
    const u = t / SCENE_FRAMES;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    this.setLight(scene.light);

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
    for (const c of [this.tini, this.fajar, this.wati, this.sari]) {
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

    // prop gelas (hanya satu yang aktif; state + isi per adegan)
    for (const [kind, p] of Object.entries(this.props)) {
      const active = kind === scene.prop;
      p.group.visible = active;
      if (active) p.apply(scene.propState, scene.digitalTime ?? null, scene.filled ?? false);
    }

    // jam dinding: 06.30 di adegan pagi, tersembunyi di adegan malam
    this.dapur.clock.setTime(scene.clockTime ?? null);

    // uap panci + rice cooker naik-turun pelan (deterministik per frame)
    this.dapur.steam.forEach((s, i) => {
      const baseY = i < 2 ? 1.35 + (i % 2) * 0.14 : 1.4 + (i % 2) * 0.13;
      s.position.y = baseY + Math.sin(f * 0.08 + i * 2) * 0.04;
    });

    driveCam(cam, plan, t, f, KICKS);
    void u;
    void this.lastScene;
    this.lastScene = sceneId;
  }
}
