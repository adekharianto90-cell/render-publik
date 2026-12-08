// Dec03_0700 — Halaman rumah desa malam hujan: rumah + teras + LAMPU
// GANTUNG (pusat cerita) di (1.6, 2.6, -4.5), pagar bambu, pohon,
// jalan tanah basah + genangan, baskom air, papan nama "RUMAH BIMO".
// Pusaran ~150 laron mengelilingi lampu (InstancedMesh, orbit
// deterministik dari frame) + sayap berguguran seperti salju
// (InstancedMesh serpihan putih) + lantai penuh sayap pagi hari +
// pasangan laron berjalan tanpa sayap (adegan 6).
// Gaya hibrida 2 Des: karakter flat RianChar; lingkungan bertekstur
// (tanah basah, bambu, genteng) + depth fg/mg/bg; cahaya malam biru
// gelap + bulan + lampu teras hangat (adegan 1-4, 7-8) -> pagi cerah
// (adegan 5-6, 9-10).
// Seeded PRNG mulberry32 (seed 20261203) — JANGAN pakai Math.random()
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
const rnd = mulberry32(20261203);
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

function grassTexture(base = "#2f3d1e"): THREE.CanvasTexture {
  // rumput malam basah: hijau gelap + bercak tanah lembap
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = base;
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 46; i++) {
      const x = rnd() * w, y = rnd() * h, r = 12 + rnd() * 42;
      g.fillStyle = `rgba(${40 + rnd() * 30},${55 + rnd() * 25},${25 + rnd() * 15},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 900; i++) {
      g.fillStyle = `rgba(${30 + rnd() * 40},${70 + rnd() * 50},${25 + rnd() * 25},${0.25 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 4);
    }
  });
}

function mudTexture(): THREE.CanvasTexture {
  // jalan tanah basah desa: tanah cokelat gelap + genangan kebiruan
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#4a3826";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 60; i++) {
      const x = rnd() * w, y = rnd() * h, r = 8 + rnd() * 30;
      g.fillStyle = `rgba(${30 + rnd() * 30},${22 + rnd() * 20},${14 + rnd() * 12},${0.3 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.55, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 9; i++) {
      const x = rnd() * w, y = rnd() * h, r = 18 + rnd() * 30;
      g.fillStyle = "rgba(140,170,200,0.45)";
      g.beginPath();
      g.ellipse(x, y, r, r * 0.45, (rnd() - 0.5) * 0.6, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = "rgba(200,220,240,0.35)";
      g.beginPath();
      g.ellipse(x - r * 0.2, y - r * 0.12, r * 0.45, r * 0.2, -0.3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 300; i++) {
      g.fillStyle = `rgba(${90 + rnd() * 60},${70 + rnd() * 40},${45 + rnd() * 25},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 2 + rnd() * 3);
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
  return canvasTex(128, 256, (g, w, h) => {
    g.fillStyle = "#c8b060";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 64) {
      g.fillStyle = "rgba(90,70,30,0.6)";
      g.fillRect(0, y, w, 6);
      g.fillStyle = "rgba(230,205,130,0.5)";
      g.fillRect(0, y + 6, w, 4);
    }
    for (let i = 0; i < 24; i++) {
      g.fillStyle = `rgba(120,95,40,${0.15 + rnd() * 0.2})`;
      g.fillRect(rnd() * w, rnd() * h, 3, 20 + rnd() * 30);
    }
  });
}

// Papan nama rumah (aturan TEKS JELAS): teks putih tebal, harus TERBACA
// di shot wide adegan 1 dan 7.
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
    g.fillText("RUMAH BIMO", w / 2, 118);
    g.font = "700 54px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffd21f";
    g.fillText("DESA SUKAMAJU", w / 2, 248);
    g.font = "700 40px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffffff";
    g.fillText("MALAM HUJAN — AWAS LARON", w / 2, 328);
  });
}

// ---------------------------------------------------------------- karakter
// BIMO: anak 9 thn, kaos kuning, skala 0,75. MBAH WULAN: nenek 68 thn,
// kebaya ungu + sanggul (bola kecil di belakang kepala, dipasang sebagai
// anak grup Wulan di constructor).
const BIMO_OUTFIT: Outfit = { jacket: "#f2c230", pants: "#3b5b9a", boots: "#4a3426", hat: "hair", hair: "#1a1512", skin: "#f0c49a" };
const WULAN_OUTFIT: Outfit = { jacket: "#7a5a8a", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#d8d0c8", dress: "#7a5a8a", skin: "#e8b98a" };
const SEED: Record<string, number> = { bimo: 3, wulan: 5 };
// Kick 7 frame di awal adegan 7 (twist, 63,08 dtk) dan adegan 8
// (spektakuler, 74,94 dtk) — FINAL dari timings VO asli.
const KICKS: Kick[] = [[63.08, 0.5], [74.94, 0.6]];

// Lampu teras + pusaran laron berpusat di sini.
const LAMP_POS: [number, number, number] = [1.6, 2.6, -4.5];
const SWARM_CENTER: [number, number, number] = [1.6, 2.3, -4.3];

// ---------------------------------------------------------------- props
function buildTree(seed: number): THREE.Group {
  const g = new THREE.Group();
  const trunk = outlined(new THREE.CylinderGeometry(0.16, 0.26, 2.6, 10), std(0x5d4128), 1.08);
  trunk.position.y = 1.3;
  g.add(trunk);
  const greens = [0x2f6b2f, 0x3a7a35, 0x27632b];
  const blobs: [number, number, number, number][] = [
    [0, 3.4, 0, 1.2], [-0.85, 2.9, 0.2, 0.8], [0.85, 3.0, -0.2, 0.85],
    [0.1, 4.1, 0, 0.75], [-0.4, 3.7, 0.5, 0.65],
  ];
  blobs.forEach(([x, y, z, r], i) => {
    const b = outlined(new THREE.SphereGeometry(r, 18, 14), std(greens[(i + seed) % greens.length], 0.9), 1.04);
    b.position.set(x, y, z);
    g.add(b);
  });
  return g;
}

function buildBush(r: number, color: number): THREE.Group {
  const b = outlined(new THREE.SphereGeometry(r, 16, 12), std(color, 0.9), 1.04);
  b.position.y = r * 0.55;
  const g = new THREE.Group();
  g.add(b);
  return g;
}

function buildHouse(): THREE.Group {
  const g = new THREE.Group();
  // dinding papan kayu + atap genteng (dua bidang miring)
  const walls = mesh(new THREE.BoxGeometry(3.4, 2.4, 2.6), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 1 }));
  walls.position.set(0, 1.2, 0);
  g.add(walls);
  const roofMat = std(0xa8442a, 0.9);
  for (const s of [-1, 1]) {
    const slab = mesh(new THREE.BoxGeometry(3.9, 0.1, 1.75), roofMat);
    slab.position.set(0, 2.95, s * 0.72);
    slab.rotation.x = s * 0.55;
    g.add(slab);
  }
  const ridge = mesh(new THREE.BoxGeometry(3.9, 0.12, 0.2), std(0x8a3420));
  ridge.position.set(0, 3.42, 0);
  g.add(ridge);
  // pintu + jendela (bingkai putih, kaca biru gelap menyala hangat)
  const doorFrame = mesh(new THREE.BoxGeometry(1.06, 1.86, 0.06), std(0xf2e8c8));
  doorFrame.position.set(-0.6, 0.85, 1.29);
  g.add(doorFrame);
  const door = mesh(new THREE.PlaneGeometry(0.9, 1.7), std(0x6b4a2f));
  door.position.set(-0.6, 0.85, 1.33);
  g.add(door);
  const winFrame = mesh(new THREE.BoxGeometry(0.86, 0.86, 0.05), std(0xf2e8c8));
  winFrame.position.set(0.9, 1.6, 1.29);
  g.add(winFrame);
  const win = mesh(new THREE.PlaneGeometry(0.6, 0.6), new THREE.MeshBasicMaterial({ color: 0xffc978 }));
  win.position.set(0.9, 1.6, 1.32);
  g.add(win);
  // teras: pelataran kayu + atap teras + 2 tiang
  const terrace = mesh(new THREE.BoxGeometry(3.4, 0.14, 1.5), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 1 }));
  terrace.position.set(0, 0.07, 2.05);
  g.add(terrace);
  const terraceRoof = mesh(new THREE.BoxGeometry(3.8, 0.1, 1.9), std(0x8a3420, 0.9));
  terraceRoof.position.set(0, 2.95, 2.05);
  terraceRoof.rotation.x = 0.12;
  g.add(terraceRoof);
  for (const x of [-1.55, 1.55]) {
    const post = mesh(new THREE.CylinderGeometry(0.07, 0.08, 2.9, 8), std(0x5d4128));
    post.position.set(x, 1.45, 2.8);
    g.add(post);
  }
  // pot tanaman di teras
  const pot = outlined(new THREE.CylinderGeometry(0.22, 0.16, 0.3, 12), std(0xa8442a, 0.9), 1.05);
  pot.position.set(1.45, 0.3, 2.3);
  g.add(pot);
  const plant = outlined(new THREE.SphereGeometry(0.28, 12, 10), std(0x3a7a35, 0.9), 1.05);
  plant.position.set(1.45, 0.62, 2.3);
  g.add(plant);
  return g;
}

function buildLamp(): THREE.Group {
  // lampu gantung teras: kabel + kap + bohlam + halo hangat
  const g = new THREE.Group();
  const cord = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.3, 6), std(0x2a2a2a));
  cord.position.set(0, 0.15, 0);
  g.add(cord);
  const shade = outlined(new THREE.ConeGeometry(0.28, 0.22, 16, 1, true), std(0x2f5f3a, 0.7), 1.04);
  shade.position.set(0, -0.02, 0);
  g.add(shade);
  const bulb = mesh(new THREE.SphereGeometry(0.13, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffe9a8 }));
  bulb.position.set(0, -0.14, 0);
  g.add(bulb);
  const halo = mesh(
    new THREE.SphereGeometry(0.55, 16, 12),
    new THREE.MeshBasicMaterial({ color: 0xffc060, transparent: true, opacity: 0.22, depthWrite: false })
  );
  halo.position.set(0, -0.14, 0);
  halo.name = "halo";
  g.add(halo);
  return g;
}

function buildFenceSegment(x0: number, x1: number): THREE.Group {
  const g = new THREE.Group();
  const tex = bambooTexture();
  for (let x = x0; x <= x1; x += 0.55) {
    const post = mesh(new THREE.CylinderGeometry(0.05, 0.055, 1.15, 8), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 }));
    post.position.set(x, 0.57, 0);
    g.add(post);
  }
  for (const y of [0.35, 0.9]) {
    const rail = mesh(new THREE.CylinderGeometry(0.04, 0.04, x1 - x0, 8), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 }));
    rail.rotation.z = Math.PI / 2;
    rail.position.set((x0 + x1) / 2, y, 0.06);
    g.add(rail);
  }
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

function buildBaskom(): THREE.Group {
  // baskom air biru + air + laron yang jatuh mengapung
  const g = new THREE.Group();
  const basin = outlined(new THREE.CylinderGeometry(0.35, 0.27, 0.22, 20), std(0x3f7a9a, 0.7), 1.04);
  basin.position.y = 0.11;
  g.add(basin);
  const water = mesh(new THREE.CircleGeometry(0.31, 20), new THREE.MeshStandardMaterial({ color: 0x6fb7d8, roughness: 0.25 }));
  water.rotation.x = -Math.PI / 2;
  water.position.y = 0.19;
  g.add(water);
  const floaters = new THREE.Group();
  for (let i = 0; i < 6; i++) {
    const f = mesh(new THREE.SphereGeometry(0.03, 8, 6), std(0xe8dcc0, 0.8));
    f.scale.set(1.6, 0.6, 1);
    const a = (i / 6) * Math.PI * 2;
    f.position.set(Math.cos(a) * 0.16, 0.2, Math.sin(a) * 0.16);
    floaters.add(f);
  }
  floaters.name = "floaters";
  g.add(floaters);
  return g;
}

function buildPeyekTable(): THREE.Group {
  // meja kecil teras + piring + 5 peyek laron
  const g = new THREE.Group();
  const top = mesh(new THREE.BoxGeometry(0.9, 0.06, 0.6), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 1 }));
  top.position.y = 0.72;
  g.add(top);
  for (const [x, z] of [[-0.4, -0.25], [0.4, -0.25], [-0.4, 0.25], [0.4, 0.25]] as const) {
    const leg = mesh(new THREE.BoxGeometry(0.06, 0.72, 0.06), std(0x5d4128));
    leg.position.set(x, 0.36, z);
    g.add(leg);
  }
  const plate = outlined(new THREE.CylinderGeometry(0.32, 0.24, 0.04, 20), std(0xf2f2ea, 0.6), 1.04);
  plate.position.y = 0.77;
  g.add(plate);
  for (let i = 0; i < 5; i++) {
    const p = outlined(new THREE.CylinderGeometry(0.11, 0.11, 0.015, 12), std(0xc08a3a, 0.85), 1.05);
    const a = (i / 5) * Math.PI * 2;
    p.position.set(Math.cos(a) * 0.13, 0.8, Math.sin(a) * 0.13);
    g.add(p);
  }
  // wajan kecil di samping piring (tempat menggoreng tadi pagi)
  const wok = outlined(new THREE.CylinderGeometry(0.16, 0.1, 0.09, 16), std(0x2a2a2a, 0.6), 1.05);
  wok.position.set(0.32, 0.78, -0.18);
  g.add(wok);
  return g;
}

// ---------------------------------------------------------------- laron
type SwarmParam = { r: number; h: number; w: number; phase: number; bobPhase: number; bobAmp: number; size: number };
type FlakeParam = { x0: number; z0: number; v: number; off: number; phase: number; rot: number };

function buildSwarm(n: number): { bodies: THREE.InstancedMesh; wings: THREE.InstancedMesh; params: SwarmParam[] } {
  const bodyGeo = new THREE.SphereGeometry(1, 8, 6);
  const bodyMat = new THREE.MeshBasicMaterial({ color: 0xd8b060 });
  const bodies = new THREE.InstancedMesh(bodyGeo, bodyMat, n);
  const wingGeo = new THREE.PlaneGeometry(0.09, 0.04);
  const wingMat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.55, side: THREE.DoubleSide });
  const wings = new THREE.InstancedMesh(wingGeo, wingMat, n);
  const params: SwarmParam[] = [];
  for (let i = 0; i < n; i++) {
    params.push({
      r: 0.5 + rnd() * 1.6,
      h: -0.9 + rnd() * 1.8,
      w: (0.015 + rnd() * 0.035) * (rnd() < 0.5 ? -1 : 1),
      phase: rnd() * Math.PI * 2,
      bobPhase: rnd() * Math.PI * 2,
      bobAmp: 0.05 + rnd() * 0.12,
      size: 0.8 + rnd() * 0.5,
    });
  }
  bodies.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  wings.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  return { bodies, wings, params };
}

function buildFlakes(n: number): { mesh: THREE.InstancedMesh; params: FlakeParam[] } {
  const geo = new THREE.PlaneGeometry(0.07, 0.035);
  const mat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.9, side: THREE.DoubleSide });
  const m = new THREE.InstancedMesh(geo, mat, n);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const params: FlakeParam[] = [];
  for (let i = 0; i < n; i++) {
    params.push({
      x0: -1.5 + rnd() * 6,
      z0: -5.5 + rnd() * 6,
      v: 0.006 + rnd() * 0.012,
      off: rnd() * 2.8,
      phase: rnd() * Math.PI * 2,
      rot: 0.5 + rnd() * 1.5,
    });
  }
  return { mesh: m, params };
}

function buildFloorWings(n: number): THREE.InstancedMesh {
  // sayap yang sudah rontok menutupi lantai (statis, pagi hari)
  const geo = new THREE.PlaneGeometry(0.1, 0.05);
  const mat = new THREE.MeshBasicMaterial({ color: 0xf5f0dc, side: THREE.DoubleSide });
  const m = new THREE.InstancedMesh(geo, mat, n);
  const dummy = new THREE.Object3D();
  for (let i = 0; i < n; i++) {
    dummy.position.set(-2 + rnd() * 6.5, 0.025, -5 + rnd() * 6.5);
    dummy.rotation.set(-Math.PI / 2, 0, rnd() * Math.PI * 2);
    const s = 0.8 + rnd() * 0.6;
    dummy.scale.setScalar(s);
    dummy.updateMatrix();
    m.setMatrixAt(i, dummy.matrix);
  }
  m.instanceMatrix.needsUpdate = true;
  return m;
}

function buildWalkingPair(): THREE.Group {
  // sepasang laron tanpa sayap berjalan beriringan (dua-dua)
  const g = new THREE.Group();
  const mat = std(0x3a2410, 0.8);
  for (const dx of [-0.07, 0.07]) {
    const body = mesh(new THREE.SphereGeometry(0.045, 8, 6), mat);
    body.scale.set(1.4, 0.8, 1);
    body.position.set(dx, 0.04, 0);
    g.add(body);
  }
  g.scale.setScalar(0.75);
  return g;
}

// ---------------------------------------------------------------- dunia
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
  moon: boolean; stars: boolean; lampLight: number; halo: boolean;
};
const LIGHTS: Record<string, LightParams> = {
  malam: { bg: 0x0e1a33, hemi: 0x8a9ac0, hemiGround: 0x1a2416, hemiInt: 1.1, sun: 0x9ab0e0, sunInt: 0.55, amb: 0x2a3a5a, ambInt: 0.75, moon: true, stars: true, lampLight: 40, halo: true },
  pagi: { bg: 0xa8d8e8, hemi: 0xf2f8ff, hemiGround: 0x4a5a3a, hemiInt: 1.3, sun: 0xfff2d0, sunInt: 1.5, amb: 0x9ab0c0, ambInt: 0.5, moon: false, stars: false, lampLight: 3, halo: false },
};

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  moonDisc: THREE.Mesh;
  sunDisc: THREE.Mesh;
  stars: THREE.Points;
  lampLight: THREE.PointLight;
  lampHalo: THREE.Mesh;
  sign: THREE.Group;
  baskom: THREE.Group;
  peyekTable: THREE.Group;
  swarm: ReturnType<typeof buildSwarm>;
  flakes: ReturnType<typeof buildFlakes>;
  floorWings: THREE.InstancedMesh;
  pairs: THREE.Group[];
  rain: THREE.Mesh[];
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0x8a9ac0, 0x1a2416, 0.9);
  const sun = new THREE.DirectionalLight(0x9ab0e0, 0.55);
  sun.position.set(-6, 8, 4);
  const amb = new THREE.AmbientLight(0x2a3a5a, 0.6);
  root.add(hemi, sun, amb);
  // bulan (malam) + matahari (pagi)
  const moonDisc = mesh(
    new THREE.CircleGeometry(0.9, 32),
    new THREE.MeshBasicMaterial({ color: 0xe8ecf2, transparent: true, opacity: 0.95, fog: false })
  );
  moonDisc.position.set(-3.2, 8.0, -13.5);
  root.add(moonDisc);
  const moonHalo = mesh(
    new THREE.CircleGeometry(1.35, 32),
    new THREE.MeshBasicMaterial({ color: 0xcfd8ea, transparent: true, opacity: 0.22, fog: false })
  );
  moonHalo.position.set(-3.2, 8.0, -13.6);
  moonHalo.name = "moonHalo";
  root.add(moonHalo);
  const sunDisc = mesh(
    new THREE.CircleGeometry(1.1, 32),
    new THREE.MeshBasicMaterial({ color: 0xffe9b0, transparent: true, opacity: 0.9, fog: false })
  );
  sunDisc.position.set(5.0, 6.8, -13.5);
  root.add(sunDisc);
  // bintang (malam): Points, posisi seeded
  const starPos = new Float32Array(60 * 3);
  for (let i = 0; i < 60; i++) {
    starPos[i * 3] = -11 + rnd() * 22;
    starPos[i * 3 + 1] = 3.5 + rnd() * 6;
    starPos[i * 3 + 2] = -12 - rnd() * 2;
  }
  const starGeo = new THREE.BufferGeometry();
  starGeo.setAttribute("position", new THREE.BufferAttribute(starPos, 3));
  const stars = new THREE.Points(starGeo, new THREE.PointsMaterial({ color: 0xffffff, size: 0.14, transparent: true, opacity: 0.9 }));
  root.add(stars);

  // tanah rumput basah + jalan tanah basah di depan (fg)
  const tex = grassTexture();
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  const ground = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  root.add(ground);
  const roadTex = mudTexture();
  roadTex.wrapS = roadTex.wrapT = THREE.RepeatWrapping;
  roadTex.repeat.set(4, 1);
  const road = mesh(new THREE.PlaneGeometry(20, 2.6), new THREE.MeshStandardMaterial({ map: roadTex, roughness: 1 }));
  road.rotation.x = -Math.PI / 2;
  road.position.set(0, 0.01, 3.9);
  root.add(road);
  // genangan air (puddle) di halaman — pantulan basah malam hujan
  for (const [x, z, r] of [[-1.5, 2.5, 0.8], [3.0, 1.5, 0.6], [0.5, -2.5, 0.7]] as const) {
    const puddle = mesh(new THREE.CircleGeometry(r, 24), new THREE.MeshStandardMaterial({ color: 0x7a9ab5, roughness: 0.25, transparent: true, opacity: 0.45 }));
    puddle.rotation.x = -Math.PI / 2;
    puddle.position.set(x, 0.02, z);
    root.add(puddle);
  }
  // tanah lembap (tempat koloni baru) — adegan 6 & 8
  const damp = mesh(new THREE.CircleGeometry(0.5, 24), std(0x4a3826, 1));
  damp.rotation.x = -Math.PI / 2;
  damp.position.set(0.35, 0.015, 0.85);
  root.add(damp);

  // rumah (bg) + teras + lampu gantung
  const house = buildHouse();
  house.position.set(2.6, 0, -6.8);
  root.add(house);
  const lamp = buildLamp();
  lamp.position.set(...LAMP_POS);
  root.add(lamp);
  const lampLight = new THREE.PointLight(0xffc060, 40, 16, 1.6);
  lampLight.position.set(LAMP_POS[0], LAMP_POS[1] - 0.14, LAMP_POS[2]);
  root.add(lampLight);
  const lampHalo = lamp.getObjectByName("halo") as THREE.Mesh;

  // pagar bambu (kiri + kanan rumah, z=-5.0)
  const fenceL = buildFenceSegment(-7, 0.8);
  fenceL.position.set(0, 0, -5.0);
  root.add(fenceL);
  const fenceR = buildFenceSegment(4.4, 7);
  fenceR.position.set(0, 0, -5.0);
  root.add(fenceR);
  // papan nama di kiri halaman, menghadap jalan (digeser ke kanan +
  // diputar sedikit supaya terbaca utuh di shot wide)
  const sign = buildSign();
  sign.position.set(-2.3, 0, -3.8);
  sign.rotation.y = 0.12;
  root.add(sign);

  // pepohonan latar (bg) + semak (mg) + rumput liar (fg)
  for (const [x, z, seed] of [[-5.8, -4.6, 1], [6.6, -5.0, 2], [-7.0, 1.5, 3], [7.2, 1.0, 4]] as const) {
    const tr = buildTree(seed);
    tr.position.set(x, 0, z);
    root.add(tr);
  }
  for (const [x, z, s, c] of [[-4.4, -3.2, 0.6, 0x3a7a35], [4.6, -3.4, 0.65, 0x2f6b2f], [-5.2, 1.8, 0.5, 0x4a8a44], [5.4, 1.6, 0.55, 0x558f42]] as const) {
    const bush = buildBush(s, c);
    bush.position.set(x, 0, z);
    root.add(bush);
  }
  for (let i = 0; i < 14; i++) {
    const gx = -6 + rnd() * 12;
    const gz = 1.8 + rnd() * 3.4;
    const tuft = mesh(new THREE.ConeGeometry(0.07, 0.25, 6), std(i % 2 ? 0x4a7a34 : 0x5a8a3c, 0.9));
    tuft.position.set(gx, 0.12, gz);
    root.add(tuft);
  }

  // baskom air (selalu di halaman) + meja peyek (hanya adegan 10)
  const baskom = buildBaskom();
  baskom.position.set(2.2, 0, 0.9);
  root.add(baskom);
  const peyekTable = buildPeyekTable();
  peyekTable.position.set(1.2, 0, -1.2);
  root.add(peyekTable);

  // pusaran laron + sayap jatuh + sayap di lantai + pasangan berjalan
  const swarm = buildSwarm(150);
  root.add(swarm.bodies, swarm.wings);
  const flakes = buildFlakes(90);
  root.add(flakes.mesh);
  const floorWings = buildFloorWings(140);
  root.add(floorWings);
  const pairs: THREE.Group[] = [];
  for (let i = 0; i < 3; i++) {
    const p = buildWalkingPair();
    root.add(p);
    pairs.push(p);
  }

  // hujan (malam): 36 garis tipis jatuh
  const rain: THREE.Mesh[] = [];
  for (let i = 0; i < 36; i++) {
    const drop = mesh(new THREE.BoxGeometry(0.02, 0.5, 0.02), new THREE.MeshBasicMaterial({ color: 0xbfd8e8, transparent: true, opacity: 0.55 }));
    drop.position.set(-5 + (i * 0.29) % 10, 2 + (i % 5), -3 + (i * 0.37) % 7);
    root.add(drop);
    rain.push(drop);
  }

  return { root, hemi, sun, amb, moonDisc, sunDisc, stars, lampLight, lampHalo, sign, baskom, peyekTable, swarm, flakes, floorWings, pairs, rain };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x0e1a33);
  private bimo: RianChar;
  private wulan: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;
  private dummy = new THREE.Object3D();

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);
    this.bimo = new RianChar(BIMO_OUTFIT, 3);
    this.wulan = new RianChar(WULAN_OUTFIT, 5);
    root.add(this.bimo.group, this.wulan.group);
    // sanggul Mbah Wulan: bola kecil di belakang kepala (anak grup, ikut
    // menghadap kamera bersama kartu karakter)
    const bun = mesh(new THREE.SphereGeometry(0.1, 12, 10), std(0x8a8078, 0.9));
    bun.position.set(0, 1.66, -0.2);
    this.wulan.group.add(bun);
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "bimo": return this.bimo;
      case "wulan": return this.wulan;
      default: return null;
    }
  }

  private setLight(kind: string) {
    const W = this.dunia;
    const A = LIGHTS[kind] ?? LIGHTS.malam;
    this.background.set(A.bg);
    W.hemi.color.set(A.hemi);
    W.hemi.groundColor.set(A.hemiGround);
    W.hemi.intensity = A.hemiInt;
    W.sun.color.set(A.sun);
    W.sun.intensity = A.sunInt;
    W.amb.color.set(A.amb);
    W.amb.intensity = A.ambInt;
    W.moonDisc.visible = A.moon;
    W.sunDisc.visible = !A.moon;
    W.stars.visible = A.stars;
    W.lampLight.intensity = A.lampLight;
    W.lampHalo.visible = A.halo;
    const halo = W.root.getObjectByName("moonHalo");
    if (halo) halo.visible = A.moon;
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

    for (const c of [this.bimo, this.wulan]) c.group.visible = false;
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

    // ---- PUSARAN LARON di sekitar lampu (orbit deterministik dari frame) ----
    const swarmCount: Record<number, number> = { 1: 150, 2: 120, 3: 150, 4: 90, 7: 150, 8: 150 };
    const nSwarm = swarmCount[sceneId] ?? 0;
    const { bodies, wings, params } = this.dunia.swarm;
    bodies.visible = nSwarm > 0;
    wings.visible = nSwarm > 0;
    bodies.count = nSwarm;
    wings.count = nSwarm;
    if (nSwarm > 0) {
      for (let i = 0; i < nSwarm; i++) {
        const p = params[i];
        const ang = p.phase + p.w * f;
        const x = SWARM_CENTER[0] + p.r * Math.cos(ang);
        const z = SWARM_CENTER[2] + p.r * 0.7 * Math.sin(ang);
        const y = SWARM_CENTER[1] + p.h + p.bobAmp * Math.sin(f * 0.06 + p.bobPhase);
        this.dummy.position.set(x, y, z);
        this.dummy.rotation.set(0, -ang, 0);
        this.dummy.scale.set(0.06 * p.size, 0.045 * p.size, 0.09 * p.size);
        this.dummy.updateMatrix();
        bodies.setMatrixAt(i, this.dummy.matrix);
        // sayap: bidang tipis di atas badan, menghadap arah gerak
        this.dummy.position.set(x, y + 0.03, z);
        this.dummy.rotation.set(-0.4, -ang, 0);
        this.dummy.scale.setScalar(p.size);
        this.dummy.updateMatrix();
        wings.setMatrixAt(i, this.dummy.matrix);
      }
      bodies.instanceMatrix.needsUpdate = true;
      wings.instanceMatrix.needsUpdate = true;
    }

    // ---- SAYAP BERGUGURAN seperti salju ----
    const flakeCount: Record<number, number> = { 1: 30, 2: 40, 3: 60, 4: 90, 8: 90 };
    const nFlake = flakeCount[sceneId] ?? 0;
    const fl = this.dunia.flakes;
    fl.mesh.visible = nFlake > 0;
    fl.mesh.count = nFlake;
    if (nFlake > 0) {
      for (let i = 0; i < nFlake; i++) {
        const p = fl.params[i];
        const y = 2.8 - ((f * p.v + p.off) % 2.8);
        this.dummy.position.set(p.x0 + 0.15 * Math.sin(f * 0.03 + p.phase), y, p.z0);
        this.dummy.rotation.set(f * 0.02 * p.rot, p.phase, f * 0.015 * p.rot);
        this.dummy.scale.setScalar(1);
        this.dummy.updateMatrix();
        fl.mesh.setMatrixAt(i, this.dummy.matrix);
      }
      fl.mesh.instanceMatrix.needsUpdate = true;
    }

    // ---- LANTAI PENUH SAYAP (pagi) ----
    this.dunia.floorWings.visible = sceneId === 5 || sceneId === 6 || sceneId === 9 || sceneId === 10;

    // ---- PASANGAN LARON berjalan tanpa sayap (adegan 6 & 8) ----
    const showPairs = sceneId === 6 || sceneId === 8;
    this.dunia.pairs.forEach((pair, i) => {
      pair.visible = showPairs;
      if (!showPairs) return;
      const k = smooth(u * 1.1 - i * 0.12);
      const baseX = sceneId === 6 ? -0.05 + i * 0.35 : 0.1 + i * 0.35;
      const baseZ = sceneId === 6 ? 0.7 + i * 0.15 : 0.8 + i * 0.15;
      pair.position.set(baseX + k * 0.7, 0, baseZ);
      pair.rotation.y = -0.3 + i * 0.2;
    });

    // ---- props per adegan ----
    this.dunia.sign.visible = scene.prop === "papan";
    this.dunia.peyekTable.visible = sceneId === 10;
    // hujan hanya adegan malam (turun deterministik dari frame)
    const raining = sceneId === 1 || sceneId === 2 || sceneId === 3 || sceneId === 4 || sceneId === 7 || sceneId === 8;
    this.dunia.rain.forEach((drop, i) => {
      drop.visible = raining;
      if (raining) {
        const y = 4.5 - (((f * 0.31 + i * 0.83) % 4.5));
        drop.position.y = y;
        drop.rotation.z = 0.12;
      }
    });

    void this.lastScene;
    this.lastScene = sceneId;
    void TOTAL;
  }
}
