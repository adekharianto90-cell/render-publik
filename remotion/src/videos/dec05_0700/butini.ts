// Dec05_0700 — Kebun cabai di tepi sawah, pagi setelah malam cerah: bedengan
// cabai + DAUN CABAI HERO (pusat cerita) di (0.3, 1.0, -1.8), rumput
// berembun, tanah kering di bawahnya, saung, papan nama "KEBUN CABAI
// PAK TARNO", sawah + pohon kelapa + pisang, langit malam berbintang +
// bulan (adegan 5, paruh pertama), diagram kondensasi (adegan 7),
// mobil + jendela berembun + bibit tanaman (adegan 8), matahari terbit
// (adegan 9, spektakuler).
// Gaya hibrida 2 Des: karakter flat RianChar; lingkungan bertekstur
// (tanah kering, jerami, bambu) + depth fg/mg/bg; cahaya pagi terang
// hangat berubah per babak: embun dingin (1-2) -> cerah (3-4) ->
// malam berbintang lalu cerah (5) -> cerah (6) -> emas (7-8) ->
// terik berkilau (9) -> hangat (10).
// Seeded PRNG mulberry32 (seed 20261205) — JANGAN pakai Math.random()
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

function soilTexture(): THREE.CanvasTexture {
  // tanah kebun KERING setelah malam cerah tanpa hujan: cokelat terang
  // + bercak rumput kering (kontras adegan 4: tanah tetap kering)
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#6a4a2e";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 50; i++) {
      const x = rnd() * w, y = rnd() * h, r = 14 + rnd() * 46;
      g.fillStyle = `rgba(${120 + rnd() * 40},${90 + rnd() * 30},${50 + rnd() * 20},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 26; i++) {
      const x = rnd() * w, y = rnd() * h, r = 10 + rnd() * 30;
      g.fillStyle = `rgba(${60 + rnd() * 30},${80 + rnd() * 30},${30 + rnd() * 15},${0.2 + rnd() * 0.25})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 700; i++) {
      g.fillStyle = `rgba(${140 + rnd() * 60},${105 + rnd() * 40},${60 + rnd() * 25},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 4);
    }
  });
}

function grassTexture(base = "#3d5a28"): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = base;
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 46; i++) {
      const x = rnd() * w, y = rnd() * h, r = 12 + rnd() * 42;
      g.fillStyle = `rgba(${50 + rnd() * 30},${80 + rnd() * 30},${30 + rnd() * 15},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 900; i++) {
      g.fillStyle = `rgba(${40 + rnd() * 40},${90 + rnd() * 50},${30 + rnd() * 25},${0.25 + rnd() * 0.4})`;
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
    g.fillText("KEBUN CABAI", w / 2, 118);
    g.font = "700 54px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffd21f";
    g.fillText("PAK TARNO", w / 2, 248);
    g.font = "700 40px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffffff";
    g.fillText("DESA SUKAMAJU", w / 2, 328);
  });
}

// Papan diagram TWIST (adegan 7): harus TERBACA UTUH di shot lebar.
// "KONDENSASI — UAP AIR → TETESAN AIR — TITIK EMBUN".
function diagramTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#fdf6d8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#3d5a2e";
    g.lineWidth = 10;
    g.strokeRect(12, 12, w - 24, h - 24);
    g.fillStyle = "#2e5a2e";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 92px 'DejaVu Sans', sans-serif";
    g.fillText("KONDENSASI", w / 2, 100);
    g.font = "900 64px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#1a5a8a";
    g.fillText("UAP AIR  →  TETESAN AIR", w / 2, 250);
    g.font = "700 48px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#5a6a4a";
    g.fillText("di permukaan daun yang dingin", w / 2, 360);
    // kotak kuning penekanan: TITIK EMBUN
    g.fillStyle = "#ffd21f";
    g.fillRect(140, 430, w - 280, 130);
    g.strokeStyle = "#2e5a2e";
    g.lineWidth = 6;
    g.strokeRect(140, 430, w - 280, 130);
    g.fillStyle = "#2e5a2e";
    g.font = "900 76px 'DejaVu Sans', sans-serif";
    g.fillText("TITIK EMBUN", w / 2, 497);
  });
}

// ---------------------------------------------------------------- karakter
// SINTA: anak 9 thn, kaos pink + pita kuning, skala 0,75.
// PAK TARNO: petani cabai 58 thn, kemeja hijau, kumis + rambut abu-abu,
// stout, caping kerucut 3D (pola Dec04_0700 Pak Jono).
const SINTA_OUTFIT: Outfit = { jacket: "#e85a7a", pants: "#3b5b9a", boots: "#4a3426", hat: "hair", hair: "#1a1512", build: "kid" };
const TARNO_OUTFIT: Outfit = { jacket: "#5a7a4a", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#cfc8c0", moustache: "#cfc8c0", build: "stout" };
const SEED: Record<string, number> = { sinta: 7, tarno: 11 };
// Kick 7 frame di awal adegan 7 (twist, 61,62 dtk) dan adegan 9
// (spektakuler, 83,93 dtk) — FINAL dari timings VO asli.
const KICKS: Kick[] = [[61.62, 0.5], [83.93, 0.6]];

// Daun cabai hero (pusat cerita).
const HERO_LEAF: [number, number, number] = [0.3, 1.0, -1.8];

// ---------------------------------------------------------------- props
function buildChiliLeaf(scale = 1, color = 0x3f7a34): THREE.Group {
  // daun cabai: oval runcing + urat tengah + tangkai
  const g = new THREE.Group();
  const leaf = outlined(new THREE.SphereGeometry(1, 20, 14), std(color, 0.85), 1.03);
  leaf.scale.set(1.15, 0.07, 1.0);
  g.add(leaf);
  // ujung runcing daun
  const tip = mesh(new THREE.ConeGeometry(0.16, 0.4, 8), std(color, 0.85));
  tip.rotation.x = Math.PI / 2;
  tip.position.set(0, 0, -1.1);
  g.add(tip);
  const vein = mesh(new THREE.BoxGeometry(0.05, 0.02, 1.8), std(0x2a5a26, 0.9));
  vein.position.y = 0.06;
  g.add(vein);
  const vein2 = mesh(new THREE.BoxGeometry(0.04, 0.02, 1.2), std(0x2a5a26, 0.9));
  vein2.position.set(0.45, 0.06, -0.2);
  vein2.rotation.y = 0.5;
  g.add(vein2);
  const vein3 = mesh(new THREE.BoxGeometry(0.04, 0.02, 1.2), std(0x2a5a26, 0.9));
  vein3.position.set(-0.45, 0.06, -0.2);
  vein3.rotation.y = -0.5;
  g.add(vein3);
  const stem = mesh(new THREE.CylinderGeometry(0.05, 0.07, 0.6, 8), std(0x4a7a3a, 0.9));
  stem.position.set(0, -0.35, 0.5);
  stem.rotation.x = 1.1;
  g.add(stem);
  g.scale.setScalar(scale);
  return g;
}

function buildChiliPlant(seed: number): THREE.Group {
  // satu rumpun cabai: batang + 5 daun + 4 buah cabai merah menggantung
  const g = new THREE.Group();
  const stalk = mesh(new THREE.CylinderGeometry(0.05, 0.07, 0.75, 8), std(0x4a6a35, 0.9));
  stalk.position.y = 0.38;
  g.add(stalk);
  const greens = [0x3f7a34, 0x4a8a3c, 0x35702e];
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2 + seed * 0.7;
    const leaf = outlined(new THREE.SphereGeometry(1, 12, 8), std(greens[(i + seed) % greens.length], 0.85), 1.03);
    leaf.scale.set(0.32, 0.04, 0.22);
    leaf.position.set(Math.cos(a) * 0.3, 0.72 + (i % 2) * 0.08, Math.sin(a) * 0.3);
    leaf.rotation.y = -a;
    leaf.rotation.x = 0.3;
    g.add(leaf);
  }
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2 + seed;
    const chili = outlined(new THREE.ConeGeometry(0.05, 0.3, 8), std(i % 2 ? 0xd8352a : 0xc02a22, 0.7), 1.05);
    chili.position.set(Math.cos(a) * 0.28, 0.55, Math.sin(a) * 0.28);
    chili.rotation.x = Math.PI + 0.35;
    chili.rotation.z = 0.3;
    g.add(chili);
  }
  // satu cabai hijau muda (belum masak)
  const young = outlined(new THREE.ConeGeometry(0.045, 0.24, 8), std(0x5a9a3c, 0.7), 1.05);
  young.position.set(0.15, 0.6, -0.2);
  young.rotation.x = Math.PI + 0.3;
  g.add(young);
  return g;
}

function buildSeedling(x: number, z: number): THREE.Group {
  // bibit tanaman kecil berembun (adegan 8: embun memberi minum)
  const g = new THREE.Group();
  const stalk = mesh(new THREE.CylinderGeometry(0.03, 0.04, 0.3, 8), std(0x4a7a3a, 0.9));
  stalk.position.y = 0.15;
  g.add(stalk);
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2;
    const leaf = outlined(new THREE.SphereGeometry(1, 10, 8), std(0x4a8a3c, 0.85), 1.03);
    leaf.scale.set(0.16, 0.03, 0.11);
    leaf.position.set(Math.cos(a) * 0.12, 0.32, Math.sin(a) * 0.12);
    leaf.rotation.y = -a;
    leaf.rotation.x = 0.35;
    g.add(leaf);
  }
  for (let i = 0; i < 3; i++) {
    const d = mesh(new THREE.SphereGeometry(0.035, 8, 6), new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.08 }));
    d.position.set(-0.1 + i * 0.1, 0.36, 0.05 - i * 0.03);
    g.add(d);
  }
  g.position.set(x, 0, z);
  return g;
}

function buildSaung(): THREE.Group {
  // gubuk petani: tiang kayu + lantai + atap jerami
  const g = new THREE.Group();
  const floor = mesh(new THREE.BoxGeometry(2.4, 0.12, 2.0), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 1 }));
  floor.position.y = 0.35;
  g.add(floor);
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
  // bangku bambu di saung
  const bench = mesh(new THREE.BoxGeometry(1.2, 0.08, 0.4), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 1 }));
  bench.position.set(0, 0.55, 0.4);
  g.add(bench);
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

function buildDiagram(): THREE.Group {
  // papan diagram kondensasi (adegan 7): 3,4 x 2,0 m, menghadap kamera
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
    new THREE.MeshStandardMaterial({ map: diagramTexture(), roughness: 0.85 })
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
  for (let i = 0; i < 7; i++) {
    const a = (i / 7) * Math.PI * 2 + seed;
    const frond = outlined(new THREE.SphereGeometry(1, 12, 8), std(i % 2 ? 0x3a7a35 : 0x2f6b2f, 0.9), 1.03);
    frond.scale.set(0.28, 0.06, 1.15);
    frond.position.set(Math.cos(a) * 0.85, 4.25 - (i % 2) * 0.12, Math.sin(a) * 0.85);
    frond.rotation.y = -a;
    frond.rotation.x = 0.35;
    g.add(frond);
  }
  for (let i = 0; i < 3; i++) {
    const nut = mesh(new THREE.SphereGeometry(0.14, 10, 8), std(0x7a5a30, 0.9));
    nut.position.set(0.2 - i * 0.2, 4.0, 0.15);
    g.add(nut);
  }
  return g;
}

function buildBanana(): THREE.Group {
  const g = new THREE.Group();
  const trunk = mesh(new THREE.CylinderGeometry(0.16, 0.2, 2.2, 10), std(0x7a9a4a, 0.9));
  trunk.position.y = 1.1;
  g.add(trunk);
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2;
    const leaf = outlined(new THREE.SphereGeometry(1, 14, 10), std(0x4a8a3c, 0.85), 1.03);
    leaf.scale.set(0.35, 0.05, 1.3);
    leaf.position.set(Math.cos(a) * 0.9, 2.4, Math.sin(a) * 0.9);
    leaf.rotation.y = -a;
    leaf.rotation.x = 0.45;
    g.add(leaf);
  }
  return g;
}

function buildEmber(): THREE.Group {
  const g = new THREE.Group();
  const bucket = outlined(new THREE.CylinderGeometry(0.3, 0.24, 0.42, 18), std(0x3f7a9a, 0.7), 1.04);
  bucket.position.y = 0.21;
  g.add(bucket);
  const water = mesh(new THREE.CircleGeometry(0.27, 18), new THREE.MeshStandardMaterial({ color: 0x6fb7d8, roughness: 0.2 }));
  water.rotation.x = -Math.PI / 2;
  water.position.y = 0.38;
  g.add(water);
  return g;
}

function buildCangkul(): THREE.Group {
  // cangkul bersandar: gagang kayu + mata besi
  const g = new THREE.Group();
  const handle = mesh(new THREE.CylinderGeometry(0.035, 0.04, 1.5, 8), std(0x8a6a42, 0.9));
  handle.position.y = 0.75;
  g.add(handle);
  const blade = outlined(new THREE.BoxGeometry(0.3, 0.35, 0.04), std(0x3a3a3a, 0.6), 1.05);
  blade.position.set(0, 0.1, 0.08);
  blade.rotation.x = 0.3;
  g.add(blade);
  g.rotation.z = 0.28;
  return g;
}

function buildCar(): THREE.Group {
  // mobil mini sederhana: bodi + kabin + 4 roda, berembun (adegan 8)
  const g = new THREE.Group();
  const body = outlined(new THREE.BoxGeometry(1.7, 0.45, 0.85), std(0xc0353a, 0.6), 1.03);
  body.position.y = 0.42;
  g.add(body);
  const cabin = outlined(new THREE.BoxGeometry(0.95, 0.4, 0.75), std(0xd8504a, 0.6), 1.03);
  cabin.position.set(-0.1, 0.82, 0);
  g.add(cabin);
  const glass = mesh(new THREE.BoxGeometry(0.9, 0.3, 0.78), new THREE.MeshStandardMaterial({ color: 0xbfd8e8, roughness: 0.15 }));
  glass.position.set(-0.1, 0.82, 0);
  g.add(glass);
  for (const [x, z] of [[-0.6, -0.42], [0.6, -0.42], [-0.6, 0.42], [0.6, 0.42]] as const) {
    const wheel = mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.1, 14), std(0x1a1a1a, 0.7));
    wheel.rotation.x = Math.PI / 2;
    wheel.position.set(x, 0.19, z);
    g.add(wheel);
  }
  // tetesan embun menempel di bodi + kaca mobil (tidak ada yang menyiram)
  for (let i = 0; i < 10; i++) {
    const d = mesh(new THREE.SphereGeometry(0.045, 8, 6), new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.08 }));
    d.position.set(-0.7 + rnd() * 1.4, 0.66, 0.44);
    g.add(d);
  }
  for (let i = 0; i < 6; i++) {
    const d = mesh(new THREE.SphereGeometry(0.04, 8, 6), new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.08 }));
    d.position.set(-0.45 + i * 0.16, 0.86, 0.4);
    g.add(d);
  }
  return g;
}

function buildWall(): THREE.Group {
  // segmen dinding rumah + jendela berembun (adegan 8)
  const g = new THREE.Group();
  const wall = mesh(new THREE.BoxGeometry(1.9, 1.7, 0.14), std(0xf2e8c8, 0.95));
  wall.position.y = 0.85;
  g.add(wall);
  const trim = mesh(new THREE.BoxGeometry(1.95, 0.08, 0.16), std(0x8a6a42, 0.9));
  trim.position.y = 1.72;
  g.add(trim);
  // jendela: kusen + kaca berembun
  const frameW = mesh(new THREE.BoxGeometry(0.8, 0.8, 0.06), std(0x8a6a42, 0.9));
  frameW.position.set(-0.35, 1.0, 0.09);
  g.add(frameW);
  const glass = mesh(new THREE.PlaneGeometry(0.64, 0.64), new THREE.MeshStandardMaterial({ color: 0xbfd8e8, roughness: 0.15 }));
  glass.position.set(-0.35, 1.0, 0.13);
  g.add(glass);
  for (let i = 0; i < 9; i++) {
    const d = mesh(new THREE.SphereGeometry(0.035, 8, 6), new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.08 }));
    d.position.set(-0.6 + rnd() * 0.5, 0.75 + rnd() * 0.5, 0.15);
    g.add(d);
  }
  // tetesan embun di dinding
  for (let i = 0; i < 6; i++) {
    const d = mesh(new THREE.SphereGeometry(0.04, 8, 6), new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.08 }));
    d.position.set(0.3 + rnd() * 0.5, 0.4 + rnd() * 1.0, 0.09);
    g.add(d);
  }
  return g;
}

// ---------------------------------------------------------------- tetesan embun
// Tetesan embun berkilau di atas daun: InstancedMesh bola mengkilap
// (roughness 0,08). Posisi lokal daun: (x, y-permukaan, z); menggelinding
// pelan ke arah +z lokal di adegan 6 (Sinta menyentuh daun) dan cepat
// serempak di adegan 9 (spektakuler). Adegan lain: menempel diam.
// Adegan 5 paruh kedua (matahari naik): tetesan menyusut (menguap).
type DropParam = { x: number; z: number; r: number; speed: number; phase: number };
type DropSystem = { mesh: THREE.InstancedMesh; params: DropParam[]; leaf: THREE.Group };

function leafSurfaceY(x: number, z: number): number {
  const q = 1 - (x / 1.15) ** 2 - (z / 1.0) ** 2;
  return 0.07 * Math.sqrt(Math.max(0, q)) + 0.02;
}

function buildDrops(n: number, leaf: THREE.Group, seed: number): DropSystem {
  const geo = new THREE.SphereGeometry(1, 12, 10);
  const mat = new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.08, metalness: 0.1 });
  const m = new THREE.InstancedMesh(geo, mat, n);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const r = mulberry32(seed);
  const params: DropParam[] = [];
  for (let i = 0; i < n; i++) {
    // sebar merata di permukaan daun (tolak pusat agar tidak menumpuk)
    const a = r() * Math.PI * 2;
    const rad = 0.25 + r() * 0.6;
    params.push({
      x: Math.cos(a) * rad * 1.05,
      z: Math.sin(a) * rad * 0.9 - 0.15,
      r: 0.04 + r() * 0.045,
      speed: 0.0035 + r() * 0.0025,
      phase: r() * 0.3,
    });
  }
  leaf.add(m);
  return { mesh: m, params, leaf };
}

function buildGlints(n: number, parent: THREE.Group, seed: number, spread: { x: [number, number]; y: [number, number]; z: [number, number] }): { mesh: THREE.InstancedMesh; params: DropParam[] } {
  // kilau bintang kecil di atas tetesan (spektakuler): lingkaran putih
  // yang berdenyut deterministik dari frame.
  const geo = new THREE.CircleGeometry(0.09, 12);
  const mat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.9, side: THREE.DoubleSide, depthWrite: false });
  const m = new THREE.InstancedMesh(geo, mat, n);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const r = mulberry32(seed);
  const params: DropParam[] = [];
  for (let i = 0; i < n; i++) {
    params.push({
      x: spread.x[0] + r() * (spread.x[1] - spread.x[0]),
      z: spread.z[0] + r() * (spread.z[1] - spread.z[0]),
      r: 0.5 + r() * 0.5,
      speed: 0,
      phase: r() * Math.PI * 2,
    });
  }
  parent.add(m);
  return { mesh: m, params };
}

// ---------------------------------------------------------------- dunia
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
  sunDisc: number; sunDiscOp: number;
};
const LIGHTS: Record<string, LightParams> = {
  embun: { bg: 0xbfd8d8, hemi: 0xdfeaf0, hemiGround: 0x5a6a4a, hemiInt: 1.15, sun: 0xfff0d0, sunInt: 0.9, amb: 0x9ab0b0, ambInt: 0.6, sunDisc: 0xfff4d0, sunDiscOp: 0.55 },
  cerah: { bg: 0x9fd4e8, hemi: 0xf2f8ff, hemiGround: 0x4a5a3a, hemiInt: 1.25, sun: 0xfff2d0, sunInt: 1.4, amb: 0x9ab0c0, ambInt: 0.5, sunDisc: 0xffe9b0, sunDiscOp: 0.9 },
  emas: { bg: 0xe8c890, hemi: 0xfff0d0, hemiGround: 0x5a4a30, hemiInt: 1.3, sun: 0xffdf90, sunInt: 1.7, amb: 0xc0a880, ambInt: 0.55, sunDisc: 0xffd970, sunDiscOp: 0.95 },
  terik: { bg: 0x9fd8f0, hemi: 0xffffff, hemiGround: 0x4a5a3a, hemiInt: 1.4, sun: 0xffffff, sunInt: 1.9, amb: 0xaac0d0, ambInt: 0.5, sunDisc: 0xfff8d0, sunDiscOp: 1.0 },
  hangat: { bg: 0xc8e0d8, hemi: 0xfff4e0, hemiGround: 0x5a5a3a, hemiInt: 1.25, sun: 0xffe8b0, sunInt: 1.5, amb: 0xa8b0a0, ambInt: 0.5, sunDisc: 0xffe9b0, sunDiscOp: 0.9 },
  malam: { bg: 0x16233f, hemi: 0x33456a, hemiGround: 0x1a2418, hemiInt: 0.75, sun: 0xbdd0f0, sunInt: 0.5, amb: 0x2a3a55, ambInt: 0.55, sunDisc: 0xf2f0dc, sunDiscOp: 0.95 },
};

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  sunDisc: THREE.Mesh;
  stars: THREE.Group;
  sign: THREE.Group;
  diagram: THREE.Group;
  heroLeaf: THREE.Group;
  leaf2: THREE.Group;
  leaf3: THREE.Group;
  drops: DropSystem[];
  grassDew: { mesh: THREE.InstancedMesh; params: { x: number; y: number; z: number; r: number }[] };
  glints: ReturnType<typeof buildGlints>;
  gardenGlints: ReturnType<typeof buildGlints>;
  heatWaves: THREE.Mesh[];
  fallDrop: THREE.Mesh;
  puffs: THREE.Mesh[];
  car: THREE.Group;
  wall: THREE.Group;
  seedlings: THREE.Group[];
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xdfeaf0, 0x5a6a4a, 0.9);
  const sun = new THREE.DirectionalLight(0xfff0d0, 0.9);
  sun.position.set(6, 9, 4);
  const amb = new THREE.AmbientLight(0x9ab0b0, 0.6);
  root.add(hemi, sun, amb);
  // matahari pagi di langit timur
  const sunDisc = mesh(
    new THREE.CircleGeometry(1.1, 32),
    new THREE.MeshBasicMaterial({ color: 0xfff4d0, transparent: true, opacity: 0.55, fog: false })
  );
  sunDisc.position.set(5.5, 5.5, -13.5);
  root.add(sunDisc);
  // bintang malam (adegan 5 paruh pertama): 70 titik putih di langit
  const stars = new THREE.Group();
  const sr = mulberry32(99);
  for (let i = 0; i < 70; i++) {
    const s = mesh(
      new THREE.SphereGeometry(0.05 + sr() * 0.07, 6, 5),
      new THREE.MeshBasicMaterial({ color: 0xffffff, fog: false })
    );
    s.position.set(-10 + sr() * 20, 4 + sr() * 5.5, -13.5 + sr() * 1.5);
    stars.add(s);
  }
  // bulan sabit sederhana: lingkaran pucat + lingkaran gelap menutup sebagian
  const moonGlow = mesh(
    new THREE.CircleGeometry(0.8, 28),
    new THREE.MeshBasicMaterial({ color: 0xf2f0dc, transparent: true, opacity: 0.95, fog: false })
  );
  moonGlow.position.set(-3.5, 6.8, -13.5);
  stars.add(moonGlow);
  root.add(stars);
  // awan pagi (4 gumpalan putih pipih)
  for (const [x, y, z, s] of [[-6, 7.5, -12, 1.6], [-1, 8.5, -13, 2.0], [4, 7.0, -12.5, 1.4], [8, 8.0, -12, 1.8]] as const) {
    const cloud = mesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.85, fog: false }));
    cloud.scale.set(s, s * 0.35, s * 0.6);
    cloud.position.set(x, y, z);
    root.add(cloud);
  }
  // bukit hijau di kejauhan (bg)
  for (const [x, z, s, c] of [[-8, -13, 4.5, 0x6a8a5a], [2, -14, 5.5, 0x5a7a4e], [10, -13, 4.0, 0x6a8a5a]] as const) {
    const hill = mesh(new THREE.SphereGeometry(1, 20, 12), std(c, 1));
    hill.scale.set(s, s * 0.35, s * 0.5);
    hill.position.set(x, 0, z);
    root.add(hill);
  }

  // tanah kebun kering (fg) + sawah berair di belakang (bg)
  const tex = soilTexture();
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  const ground = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  root.add(ground);
  // petak tanah kering terang di bawah daun hero (adegan 4: tanah tetap kering)
  const dryPatch = mesh(new THREE.CircleGeometry(1.3, 24), new THREE.MeshStandardMaterial({ color: 0x9a7a52, roughness: 1 }));
  dryPatch.rotation.x = -Math.PI / 2;
  dryPatch.position.set(0.3, 0.015, -1.0);
  dryPatch.scale.set(1, 0.7, 1);
  root.add(dryPatch);
  const sawah = mesh(new THREE.PlaneGeometry(26, 5), new THREE.MeshStandardMaterial({ color: 0x7ab5a0, roughness: 0.15 }));
  sawah.rotation.x = -Math.PI / 2;
  sawah.position.set(0, 0.02, -9.5);
  root.add(sawah);
  // bibit padi di sawah: barisan rumpun hijau kecil
  for (let i = 0; i < 36; i++) {
    const tuft = mesh(new THREE.ConeGeometry(0.09, 0.35, 6), std(i % 2 ? 0x4a8a3c : 0x5a9a44, 0.9));
    tuft.position.set(-8 + (i % 12) * 1.5, 0.18, -8.2 - Math.floor(i / 12) * 1.4);
    root.add(tuft);
  }
  // jalan setapak tanah kering di depan (fg)
  const path = mesh(new THREE.PlaneGeometry(2.2, 9), new THREE.MeshStandardMaterial({ color: 0x8a6a42, roughness: 1 }));
  path.rotation.x = -Math.PI / 2;
  path.position.set(-3.4, 0.015, 2.5);
  root.add(path);

  // ---- bedengan cabai (mg): 3 baris rumpun cabai ----
  for (let row = 0; row < 3; row++) {
    for (let i = 0; i < 5; i++) {
      const plant = buildChiliPlant(row * 5 + i);
      plant.position.set(-4.5 + i * 1.9 + (row % 2 ? 0.8 : 0), 0, -4.6 + row * 1.1);
      root.add(plant);
    }
  }
  // ---- DAUN CABAI HERO + 2 daun tetangga (spektakuler) ----
  const heroLeaf = buildChiliLeaf(1.0, 0x3f7a34);
  heroLeaf.position.set(...HERO_LEAF);
  heroLeaf.rotation.x = 0.32;
  heroLeaf.rotation.z = 0.1;
  root.add(heroLeaf);
  const leaf2 = buildChiliLeaf(0.9, 0x4a8a3c);
  leaf2.position.set(-1.7, 0.85, -2.6);
  leaf2.rotation.x = 0.3;
  leaf2.rotation.z = -0.12;
  leaf2.rotation.y = 0.5;
  root.add(leaf2);
  const leaf3 = buildChiliLeaf(0.9, 0x35702e);
  leaf3.position.set(2.1, 0.9, -2.8);
  leaf3.rotation.x = 0.28;
  leaf3.rotation.z = 0.08;
  leaf3.rotation.y = -0.4;
  root.add(leaf3);

  // ---- tetesan embun di 3 daun (hero 30 + tetangga 25 + 25 = 80) ----
  const drops = [
    buildDrops(30, heroLeaf, 41),
    buildDrops(25, leaf2, 42),
    buildDrops(25, leaf3, 43),
  ];
  // kilau di daun hero (spektakuler adegan 9)
  const glints = buildGlints(20, heroLeaf, 44, { x: [-0.9, 0.9], y: [0, 0], z: [-0.9, 0.9] });
  // kilau di SELURUH kebun (spektakuler adegan 9): 60 titik di bedengan
  const gardenGlints = buildGlints(60, root, 45, { x: [-4.5, 3.5], y: [0, 0], z: [-5.0, -1.5] });
  // ---- embun di rumput (adegan 4: "daun dan rumput") ----
  const dewGeo = new THREE.SphereGeometry(1, 10, 8);
  const dewMat = new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.08, metalness: 0.1 });
  const grassDewMesh = new THREE.InstancedMesh(dewGeo, dewMat, 24);
  grassDewMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const gr = mulberry32(46);
  const grassParams: { x: number; y: number; z: number; r: number }[] = [];
  for (let i = 0; i < 24; i++) {
    grassParams.push({
      x: -2.2 + gr() * 4.8,
      y: 0.14 + gr() * 0.16,
      z: -0.6 + gr() * 3.0,
      r: 0.03 + gr() * 0.03,
    });
  }
  root.add(grassDewMesh);

  // ---- gelombang panas naik dari daun (adegan 6: daun melepas panas) ----
  const heatWaves: THREE.Mesh[] = [];
  for (let i = 0; i < 5; i++) {
    const w = mesh(
      new THREE.PlaneGeometry(0.05, 0.7),
      new THREE.MeshBasicMaterial({ color: 0xfff2c0, transparent: true, opacity: 0.25, side: THREE.DoubleSide, depthWrite: false })
    );
    w.position.set(-0.5 + i * 0.35, 1.2, -2.2 + (i % 2) * 0.4);
    root.add(w);
    heatWaves.push(w);
  }
  // ---- tetesan jatuh saat Sinta menyentuh daun (adegan 6) ----
  const fallDrop = mesh(
    new THREE.SphereGeometry(0.12, 12, 10),
    new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.08, metalness: 0.1 })
  );
  fallDrop.position.set(0.55, 1.0, -1.0);
  fallDrop.visible = false;
  root.add(fallDrop);
  // ---- kepul uap mengembun di daun (adegan 6, paruh kedua) ----
  const puffs: THREE.Mesh[] = [];
  for (let i = 0; i < 8; i++) {
    const p = mesh(
      new THREE.SphereGeometry(0.09, 8, 6),
      new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.4, transparent: true, opacity: 0.85 })
    );
    const a = (i / 8) * Math.PI * 2;
    p.position.set(Math.cos(a) * 0.5, 1.12, -1.8 + Math.sin(a) * 0.4);
    p.visible = false;
    root.add(p);
    puffs.push(p);
  }

  // ---- saung (bg kanan) + papan nama (kiri) + diagram (adegan 7) ----
  const saung = buildSaung();
  saung.position.set(3.0, 0, -6.0);
  saung.rotation.y = -0.25;
  root.add(saung);
  const sign = buildSign();
  sign.position.set(-0.8, 0, -3.4);
  sign.rotation.y = 0.15;
  root.add(sign);
  const diagram = buildDiagram();
  diagram.position.set(0, 0, -3.0);
  root.add(diagram);

  // ---- pohon kelapa + pisang (bg) ----
  const coco1 = buildCoconutTree(1);
  coco1.position.set(-6.5, 0, -4.0);
  root.add(coco1);
  const coco2 = buildCoconutTree(3);
  coco2.position.set(6.8, 0, -3.0);
  root.add(coco2);
  const banana = buildBanana();
  banana.position.set(-5.6, 0, 1.0);
  root.add(banana);
  const banana2 = buildBanana();
  banana2.position.set(5.8, 0, 1.5);
  banana2.scale.setScalar(0.85);
  root.add(banana2);
  // semak + rumput liar (fg/mg)
  for (const [x, z, s, c] of [[-4.8, -2.0, 0.6, 0x3a7a35], [4.9, -2.2, 0.65, 0x2f6b2f], [-5.4, 3.0, 0.5, 0x4a8a44], [5.2, 3.2, 0.55, 0x558f42]] as const) {
    const bush = outlined(new THREE.SphereGeometry(s, 16, 12), std(c, 0.9), 1.04);
    bush.position.set(x, s * 0.55, z);
    root.add(bush);
  }
  for (let i = 0; i < 14; i++) {
    const gx = -6 + rnd() * 12;
    const gz = 2.0 + rnd() * 3.2;
    const tuft = mesh(new THREE.ConeGeometry(0.07, 0.25, 6), std(i % 2 ? 0x4a7a34 : 0x5a8a3c, 0.9));
    tuft.position.set(gx, 0.12, gz);
    root.add(tuft);
  }

  // ---- ember + cangkul dekat Pak Tarno (r1: ember terlalu dominan di
  // foreground tengah S9/S10; cangkul tampak seperti kotak hitam melayang
  // di balik daun hero -> keduanya dipindah ke sisi kanan, jauh dari daun)
  const ember = buildEmber();
  ember.position.set(2.4, 0, -0.6);
  root.add(ember);
  const cangkul = buildCangkul();
  cangkul.position.set(2.4, 0, -4.8);
  root.add(cangkul);

  // ---- mobil + dinding berembun + bibit (adegan 8) ----
  const car = buildCar();
  car.position.set(3.0, 0, 2.0);
  car.rotation.y = -0.5;
  root.add(car);
  const wall = buildWall();
  // r1: dinding di (0,6,-5,8) tertutup daun hero dari kamera S8 ->
  // dipindah ke kiri (-1,8,-4,0) supaya jendela berembun terlihat.
  // r2: kaca jendela masih tertutup daun hero di shot 2 -> dinding
  // digeser lagi ke kiri-depan (-2,6,-3,2), keluar dari bayang daun
  wall.position.set(-2.6, 0, -3.2);
  wall.rotation.y = 0.15;
  root.add(wall);
  const seedlings = [
    buildSeedling(-2.4, 1.4),
    buildSeedling(2.8, 0.8),
    buildSeedling(-3.2, -1.0),
  ];
  for (const s of seedlings) root.add(s);

  return { root, hemi, sun, amb, sunDisc, stars, sign, diagram, heroLeaf, leaf2, leaf3, drops, grassDew: { mesh: grassDewMesh, params: grassParams }, glints, gardenGlints, heatWaves, fallDrop, puffs, car, wall, seedlings };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xbfd8d8);
  private sinta: RianChar;
  private tarno: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;
  private dummy = new THREE.Object3D();

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);
    this.sinta = new RianChar(SINTA_OUTFIT, 7);
    this.tarno = new RianChar(TARNO_OUTFIT, 11);
    root.add(this.sinta.group, this.tarno.group);
    // caping Pak Tarno: kerucut jerami + tepian — anak dari grup karakter
    // (pola Dec04_0700 Pak Jono), ikut menghadap kamera (simetris).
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
    this.tarno.group.add(caping);
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "sinta": return this.sinta;
      case "tarno": return this.tarno;
      default: return null;
    }
  }

  private setLight(kind: string) {
    const W = this.dunia;
    const A = LIGHTS[kind] ?? LIGHTS.cerah;
    this.background.set(A.bg);
    W.hemi.color.set(A.hemi);
    W.hemi.groundColor.set(A.hemiGround);
    W.hemi.intensity = A.hemiInt;
    W.sun.color.set(A.sun);
    W.sun.intensity = A.sunInt;
    W.amb.color.set(A.amb);
    W.amb.intensity = A.ambInt;
    (W.sunDisc.material as THREE.MeshBasicMaterial).color.set(A.sunDisc);
    (W.sunDisc.material as THREE.MeshBasicMaterial).opacity = A.sunDiscOp;
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    // Adegan 5: malam berbintang (u < 0,44, "Kedua") lalu pagi cerah
    // (u >= 0,44, "Ketiga" — kalimat 9 mulai di u 0,44).
    const lightKind = sceneId === 5 ? (u < 0.44 ? "malam" : "cerah") : scene.light;
    this.setLight(lightKind);
    // matahari/bulan: malam = bulan di kiri atas; spektakuler = matahari
    // terbit besar rendah di timur; sisanya matahari pagi biasa.
    const W = this.dunia;
    if (lightKind === "malam") {
      W.sunDisc.position.set(-3.5, 6.8, -13.5);
      W.sunDisc.scale.setScalar(0.8);
    } else if (sceneId === 9) {
      W.sunDisc.position.set(6.0, 3.8, -13.5);
      W.sunDisc.scale.setScalar(1.8);
    } else {
      W.sunDisc.position.set(5.5, 5.5, -13.5);
      W.sunDisc.scale.setScalar(1);
    }
    W.stars.visible = lightKind === "malam";

    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // driveCam DULU, baru karakter: faceCamera memakai cam.position.
    driveCam(cam, plan, t, f, KICKS);

    for (const c of [this.sinta, this.tarno]) c.group.visible = false;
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

    // ---- TETESAN EMBUN di 3 daun ----
    // kecepatan menggelinding per adegan (satuan lokal/frame):
    // 6: 0,8x pelan (Sinta menyentuh daun), 9: 3x serempak (spektakuler).
    // Adegan lain: diam (tetesan menempel).
    // Adegan 5 paruh kedua: tetesan menyusut (menguap saat matahari naik).
    const rollGain: Record<number, number> = { 6: 0.8, 9: 3 };
    const gain = rollGain[sceneId] ?? 0;
    const evap = sceneId === 5 ? (u < 0.44 ? 1 : Math.max(0.15, 1 - ((u - 0.44) / 0.56) * 0.85)) : 1;
    this.dunia.drops.forEach((sys, li) => {
      const n = li === 0 ? 30 : 25;
      sys.mesh.visible = n > 0;
      sys.mesh.count = n;
      for (let i = 0; i < n; i++) {
        const p = sys.params[i];
        // menggelinding ke +z lokal (sisi miring daun), BERPUTAR: tetes
        // yang lepas dari tepi muncul lagi di pangkal daun, jadi aliran
        // serempak tidak pernah habis di tengah adegan (pelajaran Dec04)
        let z = p.z;
        if (gain > 0) {
          const off = (t * p.speed * gain + p.phase) % 1.9;
          z = p.z + off;
          if (z > 0.95) z -= 1.9;
        }
        const y = leafSurfaceY(p.x, Math.min(z, 0.95)) + p.r * 0.4;
        this.dummy.position.set(p.x, y, z);
        this.dummy.rotation.set(0, 0, 0);
        // spektakuler (adegan 9): tetesan embun membesar 1,4x supaya
        // ratusan tetesan terbaca berkilau dari jauh
        const boost = sceneId === 9 ? 1.4 : 1;
        this.dummy.scale.setScalar(Math.max(0.001, p.r * evap * boost));
        this.dummy.updateMatrix();
        sys.mesh.setMatrixAt(i, this.dummy.matrix);
      }
      sys.mesh.instanceMatrix.needsUpdate = true;
    });

    // ---- EMBUN DI RUMPUT (24 tetesan di tanah dekat daun hero) ----
    const gd = this.dunia.grassDew;
    gd.mesh.visible = sceneId !== 7;
    if (gd.mesh.visible) {
      for (let i = 0; i < gd.params.length; i++) {
        const p = gd.params[i];
        this.dummy.position.set(p.x, p.y, p.z);
        this.dummy.rotation.set(0, 0, 0);
        const boost = sceneId === 9 ? 1.4 : 1;
        this.dummy.scale.setScalar(Math.max(0.001, p.r * evap * boost));
        this.dummy.updateMatrix();
        gd.mesh.setMatrixAt(i, this.dummy.matrix);
      }
      gd.mesh.instanceMatrix.needsUpdate = true;
    }

    // ---- KILAU spektakuler (adegan 9): denyut deterministik dari frame ----
    const showGlints = sceneId === 9;
    const gl = this.dunia.glints;
    gl.mesh.visible = showGlints;
    if (showGlints) {
      for (let i = 0; i < gl.params.length; i++) {
        const p = gl.params[i];
        const pulse = Math.max(0, Math.sin(f * 0.18 + p.phase));
        const z = p.z;
        this.dummy.position.set(p.x, leafSurfaceY(p.x, Math.min(z, 0.95)) + 0.12, z);
        this.dummy.rotation.set(0, 0, 0);
        this.dummy.scale.setScalar(0.4 + pulse * p.r);
        this.dummy.updateMatrix();
        gl.mesh.setMatrixAt(i, this.dummy.matrix);
      }
      gl.mesh.instanceMatrix.needsUpdate = true;
    }
    // kilau di seluruh kebun (adegan 9): posisi dunia, y di atas tanaman
    const gg = this.dunia.gardenGlints;
    gg.mesh.visible = showGlints;
    if (showGlints) {
      for (let i = 0; i < gg.params.length; i++) {
        const p = gg.params[i];
        const pulse = Math.max(0, Math.sin(f * 0.15 + p.phase));
        this.dummy.position.set(p.x, 0.95 + (p.r - 0.5) * 0.3, p.z);
        this.dummy.rotation.set(0, 0, 0);
        this.dummy.scale.setScalar(0.5 + pulse * p.r);
        this.dummy.updateMatrix();
        gg.mesh.setMatrixAt(i, this.dummy.matrix);
      }
      gg.mesh.instanceMatrix.needsUpdate = true;
    }

    // ---- GELOMBANG PANAS + TETESAN JATUH + KEPUL UAP (adegan 6) ----
    const s6 = sceneId === 6;
    this.dunia.heatWaves.forEach((w, i) => {
      w.visible = s6;
      if (s6) {
        const ph = (u * 1.6 + i * 0.23) % 1;
        w.position.y = 1.15 + ph * 0.8;
        (w.material as THREE.MeshBasicMaterial).opacity = 0.28 * (1 - ph);
      }
    });
    const fd = this.dunia.fallDrop;
    fd.visible = s6 && u >= 0.05 && u <= 0.55;
    if (fd.visible) {
      fd.position.y = lerp(1.0, 0.05, smooth((u - 0.05) / 0.5));
    }
    this.dunia.puffs.forEach((p) => {
      p.visible = s6 && u > 0.45;
      if (p.visible) {
        const k = smooth((u - 0.45) / 0.55);
        p.scale.setScalar(Math.max(0.001, k));
      }
    });

    // ---- props per adegan ----
    this.dunia.sign.visible = scene.prop === "papan";
    this.dunia.diagram.visible = scene.prop === "diagram";
    // r1: daun hero + daun tetangga menutupi papan diagram di adegan 7
    // ("TITIK EMBUN" tidak terbaca) -> sembunyikan ketiganya di adegan 7
    const showLeaves = sceneId !== 7;
    this.dunia.heroLeaf.visible = showLeaves;
    this.dunia.leaf2.visible = showLeaves;
    this.dunia.leaf3.visible = showLeaves;
    this.dunia.car.visible = sceneId === 8;
    this.dunia.wall.visible = sceneId === 8;
    for (const s of this.dunia.seedlings) s.visible = sceneId === 8;

    void this.lastScene;
    this.lastScene = sceneId;
    void TOTAL;
  }
}
