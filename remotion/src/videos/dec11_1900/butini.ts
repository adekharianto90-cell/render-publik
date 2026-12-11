// Dec11_1900 — Halaman Mbah Warsi: pohon jambu besar + CABANG TIMUR
// memanjang & condong ke bawah mengejar matahari pagi, buah jambu merah
// muda menumpuk di sisi timur, tikar kosong di sisi barat, pohon mangga,
// bedeng bunga warna-warni, rumah kayu, pagar bambu, jalan tanah desa.
// Gaya hibrida 2 Des: karakter flat RianChar; lingkungan bertekstur
// (kayu, plester bata, tanah, rumput helai) + depth fg/mg/bg; cahaya
// pagi hangat -> siang terik -> sore keemasan -> malam biru + bulan,
// berubah per babak. Buah jambu divisualkan jatuh ke sisi timur
// (InstancedMesh, siklus jatuh deterministik, adegan 2/5/9); kilau
// cahaya pagi = pola titik emas berputar di dahan timur (hanya adegan
// 8-9 — momen SPEKTAKULER). TIMUR = +x.
// Seeded PRNG mulberry32 (seed 20261211) — JANGAN pakai Math.random()
// (anti-kedip). Gerakan karakter pose-to-pose tegas dan cepat
// (poseOpts: transisi selesai di 30% pertama shot, tahan 70% sisanya),
// TANPA sway/drift sinus lambat. Mulut tertutup, tanpa lip-sync.
// update() memanggil driveCam DULU baru loop karakter faceCamera
// (perbaikan bug faceCamera — jangan dibalik).
import * as THREE from "three";
import { STORY, FPS, TOTAL, SCENE_STARTS, SCENE_FRAMES } from "./story";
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
const rnd = mulberry32(20261212);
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
  // tanah kebun hijau terang jenuh + bercak bunga liar + kerikil
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#58a83a";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 120; i++) {
      const x = rnd() * w, y = rnd() * h, r = 10 + rnd() * 36;
      g.fillStyle = `rgba(${60 + rnd() * 40},${150 + rnd() * 40},${45 + rnd() * 20},${0.2 + rnd() * 0.25})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 400; i++) {
      g.fillStyle = `rgba(${50 + rnd() * 50},${120 + rnd() * 40},${35 + rnd() * 25},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 2 + rnd() * 4);
    }
    // bunga liar kecil tersebar
    for (const c of ["#e85a7a", "#ffd21f", "#ffffff", "#e87a3a"]) {
      for (let i = 0; i < 12; i++) {
        g.fillStyle = c;
        g.beginPath();
        g.arc(rnd() * w, rnd() * h, 3 + rnd() * 3, 0, Math.PI * 2);
        g.fill();
      }
    }
  });
}

function dirtTexture(): THREE.CanvasTexture {
  // jalan tanah desa: cokelat muda + kerikil + jejak roda
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#8a6a42";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 120; i++) {
      const x = rnd() * w, y = rnd() * h, r = 8 + rnd() * 30;
      g.fillStyle = `rgba(${120 + rnd() * 40},${90 + rnd() * 30},${55 + rnd() * 20},${0.15 + rnd() * 0.2})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 500; i++) {
      g.fillStyle = `rgba(${70 + rnd() * 60},${55 + rnd() * 45},${35 + rnd() * 25},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 2 + rnd() * 4);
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

function plasterTexture(): THREE.CanvasTexture {
  // dinding rumah desa: plester krem + corak BATU BATA
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#d8cbb0";
    g.fillRect(0, 0, w, h);
    const rb = mulberry32(20261212);
    for (let y = 0; y < h; y += 32) {
      const off = (y / 32) % 2 ? 32 : 0;
      for (let x = -64; x < w; x += 64) {
        g.fillStyle = `rgba(${170 + rb() * 30},${115 + rb() * 25},${75 + rb() * 20},${0.10 + rb() * 0.08})`;
        g.fillRect(x + off + 2, y + 2, 60, 28);
      }
      g.fillStyle = "rgba(120,80,50,0.4)";
      g.fillRect(0, y, w, 3);
      for (let x = -64; x < w; x += 64) {
        g.fillRect(x + off, y, 3, 32);
      }
    }
  });
}

function roofTexture(): THREE.CanvasTexture {
  // genteng merah terakota (palet RibutApaSih)
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#b84a28";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 32) {
      for (let x = 0; x < w; x += 32) {
        g.fillStyle = `rgba(${205 + rnd() * 35},${95 + rnd() * 25},${45 + rnd() * 15},0.6)`;
        g.beginPath();
        g.arc(x + 16, y + 16, 14, 0, Math.PI * 2);
        g.fill();
        g.fillStyle = "rgba(255,220,170,0.35)";
        g.beginPath();
        g.arc(x + 12, y + 11, 5, 0, Math.PI * 2);
        g.fill();
      }
      g.fillStyle = "rgba(70,25,12,0.55)";
      g.fillRect(0, y + 28, w, 4);
    }
  });
}

// ---------------------------------------------------------------- karakter
// MBAH WARSI: pemilik halaman, perempuan tua, kebaya batik + bonnet, stout.
// PAK BUDI: petani, 50-an thn, kemeja cokelat + caping bambu, stout.
// BU LASTRI: daster batik + bonnet.
// GURU BIOLOGI: kemeja khaki + topi rimba.
// ANAK: anak desa, kaos kuning + celana pendek biru, skala 0,7, topi merah.
const WARSI_OUTFIT: Outfit = { jacket: "#a85a6a", pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: "#c25a7a", hair: "#e8e0d0", build: "stout" };
const BUDI_OUTFIT: Outfit = { jacket: "#8a6a4a", pants: "#3b3f52", boots: "#3a2a1a", hat: "cap", cap: "#c8a83a", hair: "#e8e0d0", moustache: "#e8e0d0", build: "stout" };
const LASTRI_OUTFIT: Outfit = { jacket: "#5a7a9a", pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: "#7a4a8a", hair: "#3a2a1a" };
const GURU_OUTFIT: Outfit = { jacket: "#a89058", pants: "#4a4438", boots: "#3a2a1a", hat: "cap", cap: "#5a6a3a", hair: "#1a1512" };
const ANAK_OUTFIT: Outfit = { jacket: "#e8b83a", pants: "#33507a", boots: "#4a3426", hat: "cap", cap: "#e2453c", build: "kid" };
const SEED: Record<string, number> = { warsi: 5, budi: 8, lastri: 4, guru: 11, anak: 13 };
const KICKS: Kick[] = [];

// ---------------------------------------------------------------- pohon & sarang
// Pohon jambu besar: batang lurus tegak + tajuk bulat berlapis
// (kanopi bundar, BUKAN kerucut), buah jambu merah muda terselip.
function buildJambuTree(): THREE.Group {
  const g = new THREE.Group();
  const fronds: { mesh: THREE.Object3D; baseRx: number; phase: number }[] = [];
  g.userData.fronds = fronds;
  const trunk = mesh(new THREE.CylinderGeometry(0.22, 0.34, 3.4, 10), std(0x6a4a2e, 1));
  trunk.position.y = 1.7;
  g.add(trunk);
  const branch = mesh(new THREE.CylinderGeometry(0.08, 0.12, 1.6, 8), std(0x6a4a2e, 1));
  branch.position.set(0.7, 3.1, 0.3);
  branch.rotation.z = -0.7;
  g.add(branch);
  // CABANG TIMUR: memanjang & condong ke bawah (mengejar matahari pagi
  // selama bertahun-tahun) — dahan ke +x, ujung turun ke y ~2,5.
  const eastBranch = mesh(new THREE.CylinderGeometry(0.07, 0.11, 2.4, 8), std(0x6a4a2e, 1));
  eastBranch.position.set(0.9, 3.0, 0.2);
  eastBranch.rotation.z = -2.0;
  g.add(eastBranch);
  const greens = [0x3f8a2e, 0x4fae3a, 0x58b53e];
  const blobs: [number, number, number, number][] = [
    [0, 4.3, 0, 1.7], [-1.1, 3.9, 0.4, 1.2], [1.1, 4.0, -0.3, 1.25],
    [0.2, 3.8, 1.0, 1.1], [-0.3, 3.9, -1.0, 1.1], [0, 5.0, 0, 1.1],
  ];
  blobs.forEach(([x, y, z, s], i) => {
    const b = outlined(new THREE.SphereGeometry(s, 16, 12), std(greens[i % 3], 0.9), 1.03);
    b.position.set(x, y, z);
    g.add(b);
    fronds.push({ mesh: b, baseRx: 0, phase: i * 2.3 });
  });
  // buah jambu merah muda — di LUAR siluet tajuk (radius 1,55-1,95 m
  // dari batang) supaya terbaca sebagai titik merah muda, bukan
  // tersembunyi di dalam gumpalan daun; menumpuk di sisi TIMUR (+x),
  // lebih rendah & lebih berat; sisi barat hanya sedikit, lebih tinggi.
  // + gugusan 6 buah menggantung di dahan timur yang condong.
  const jr = mulberry32(20261213);
  for (let i = 0; i < 14; i++) {
    const fruit = mesh(new THREE.SphereGeometry(0.13, 10, 8), std(i % 2 ? 0xe8a8b8 : 0xd88a9a, 0.85));
    fruit.scale.set(1, 1.15, 1);
    const east = i < 10;
    const a = east ? (jr() - 0.5) * 1.6 : Math.PI + (jr() - 0.5) * 1.6;
    const r = 1.55 + jr() * 0.4;
    fruit.position.set(
      Math.cos(a) * r + (east ? 0.35 : 0),
      east ? 2.7 + jr() * 1.1 : 3.7 + jr() * 0.9,
      Math.sin(a) * r * 0.8,
    );
    g.add(fruit);
  }
  for (let i = 0; i < 6; i++) {
    const fruit = mesh(new THREE.SphereGeometry(0.13, 10, 8), std(i % 2 ? 0xe8a8b8 : 0xd88a9a, 0.85));
    fruit.scale.set(1, 1.15, 1);
    const t = 0.15 + (i / 6) * 0.8;
    fruit.position.set(0.3 + t * 1.7, 3.2 - t * 0.7 - 0.28, 0.2 + (jr() - 0.5) * 0.3);
    g.add(fruit);
  }
  return g;
}

// Pohon mangga: batang + tajuk bundar rapat + buah mangga kuning-oranye.
function buildMangoTree(seed: number): THREE.Group {
  const g = new THREE.Group();
  const fronds: { mesh: THREE.Object3D; baseRx: number; phase: number }[] = [];
  g.userData.fronds = fronds;
  const trunk = mesh(new THREE.CylinderGeometry(0.2, 0.3, 3.0, 10), std(0x5a3a22, 1));
  trunk.position.y = 1.5;
  g.add(trunk);
  const greens = [0x2f7a24, 0x3f9a2e, 0x4fae3a];
  const blobs: [number, number, number, number][] = [
    [0, 3.9, 0, 1.6], [-1.0, 3.5, 0.3, 1.1], [1.0, 3.6, -0.2, 1.15], [0, 4.6, 0, 1.0],
  ];
  blobs.forEach(([x, y, z, s], i) => {
    const b = outlined(new THREE.SphereGeometry(s, 16, 12), std(greens[i % 3], 0.9), 1.03);
    b.position.set(x, y, z);
    g.add(b);
    fronds.push({ mesh: b, baseRx: 0, phase: seed + i * 1.9 });
  });
  const mr = mulberry32(seed + 7);
  for (let i = 0; i < 8; i++) {
    const fruit = mesh(new THREE.SphereGeometry(0.12, 10, 8), std(i % 2 ? 0xe8b83a : 0xe87a2a, 0.85));
    fruit.scale.set(1, 1.25, 1);
    const a = mr() * Math.PI * 2;
    fruit.position.set(Math.cos(a) * (0.8 + mr() * 0.6), 3.1 + mr() * 1.0, Math.sin(a) * (0.8 + mr() * 0.6));
    g.add(fruit);
  }
  return g;
}

// Meteran + benang guru biologi: kotak meteran kuning + pita ukur +
// benang vertikal dari dahan timur ke tanah (prop adegan guru).
function buildMeteranProp(): THREE.Group {
  const g = new THREE.Group();
  const box = mesh(new THREE.BoxGeometry(0.34, 0.26, 0.12), std(0xe8b83a, 0.7));
  box.position.y = 0.85;
  g.add(box);
  const tape = mesh(new THREE.BoxGeometry(0.5, 0.02, 0.03), std(0xf2ead8, 0.6));
  tape.position.set(0.3, 0.95, 0);
  tape.rotation.z = 0.15;
  g.add(tape);
  // benang pengukur: dari dahan timur (y 2,9) lurus ke tanah
  const string = mesh(new THREE.CylinderGeometry(0.008, 0.008, 2.9, 6), std(0xf2ead8, 1));
  string.position.set(-0.9, 1.45, 0);
  g.add(string);
  const weight = mesh(new THREE.SphereGeometry(0.04, 8, 6), std(0x8a6a3a, 0.8));
  weight.position.set(-0.9, 0.05, 0);
  g.add(weight);
  return g;
}


function buildFence(x: number, z0: number, z1: number, rotY: number): THREE.Group {
  const g = new THREE.Group();
  const len = Math.abs(z1 - z0);
  const n = Math.max(2, Math.round(len / 1.2));
  for (let i = 0; i <= n; i++) {
    const post = mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.1, 8), std(0x9a7a42, 0.95));
    post.position.set(0, 0.55, -len / 2 + (i * len) / n);
    g.add(post);
    for (const ry of [0.3, 0.8]) {
      const ring = mesh(new THREE.TorusGeometry(0.058, 0.012, 6, 12), std(0x6a4a1e, 0.9));
      ring.rotation.x = Math.PI / 2;
      ring.position.set(0, ry, -len / 2 + (i * len) / n);
      g.add(ring);
    }
  }
  for (const y of [0.45, 0.9]) {
    const rail = mesh(new THREE.CylinderGeometry(0.035, 0.035, len, 8), std(0xb08a4a, 0.95));
    rail.rotation.x = Math.PI / 2;
    rail.position.set(0, y, 0);
    g.add(rail);
  }
  g.position.set(x, 0, (z0 + z1) / 2);
  g.rotation.y = rotY;
  return g;
}

const FLOWER_COLS = [0xe85a7a, 0xffd21f, 0xffffff, 0xe87a3a, 0xd23a2a, 0x9a5ac8];
type FlowerRef = { group: THREE.Group; baseRz: number; phase: number };
function buildFlowerBed(cx: number, cz: number, seed: number): { group: THREE.Group; refs: FlowerRef[] } {
  const g = new THREE.Group();
  const refs: FlowerRef[] = [];
  const r = mulberry32(seed);
  const soil = mesh(new THREE.BoxGeometry(1.7, 0.12, 0.8), std(0x4a3220, 1));
  soil.position.set(0, 0.06, 0);
  g.add(soil);
  for (let i = 0; i < 7; i++) {
    const fx = (r() - 0.5) * 1.4;
    const fz = (r() - 0.5) * 0.55;
    const h = 0.3 + r() * 0.14;
    const col = FLOWER_COLS[i % FLOWER_COLS.length];
    const f = new THREE.Group();
    f.position.set(fx, 0.1, fz);
    const stem = mesh(new THREE.CylinderGeometry(0.018, 0.024, h, 6), std(0x3f8a2e, 0.9));
    stem.position.y = h / 2;
    f.add(stem);
    const leaf = mesh(new THREE.SphereGeometry(0.07, 8, 6), std(0x4a9a34, 0.9));
    leaf.scale.set(1.6, 0.25, 0.8);
    leaf.position.set(0.07, h * 0.55, 0);
    leaf.rotation.z = -0.4;
    f.add(leaf);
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
    center.position.y = 0.015;
    bloom.add(center);
    f.add(bloom);
    g.add(f);
    refs.push({ group: f, baseRz: 0, phase: cx + cz + i * 1.3 });
  }
  g.position.set(cx, 0, cz);
  return { group: g, refs };
}

// RUMPUT HELAI: bilah individu ramping (BUKAN kerucut hijau) —
// geometri bidang meruncing ke ujung + sedikit melengkung, DoubleSide.
function bladeGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(0.09, 1, 1, 3);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i) + 0.5; // 0..1 dari pangkal ke ujung
    pos.setX(i, pos.getX(i) * (1 - y * 0.85));
    pos.setZ(i, pos.getZ(i) + y * y * 0.14);
  }
  geo.computeVertexNormals();
  return geo;
}
const BLADE_GEO = bladeGeometry();
const BLADE_MAT = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, side: THREE.DoubleSide });
type BladeSeed = { x: number; z: number; h: number; ry: number; tilt: number; phase: number; mat: number };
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
  wall.position.y = 1.5;
  g.add(wall);
  const door = mesh(new THREE.BoxGeometry(1.0, 2.1, 0.08), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 }));
  door.position.set(-1.2, 1.05, 2.02);
  g.add(door);
  const winFrame = mesh(new THREE.BoxGeometry(1.2, 1.2, 0.08), std(0x6a4a2a, 0.9));
  winFrame.position.set(1.2, 1.7, 2.0);
  g.add(winFrame);
  const glass = mesh(new THREE.PlaneGeometry(1.0, 1.0), new THREE.MeshStandardMaterial({ color: 0x9fb8c8, roughness: 0.12, metalness: 0.1 }));
  glass.position.set(1.2, 1.7, 2.05);
  g.add(glass);
  const roofMat = new THREE.MeshStandardMaterial({ map: roofTexture(), roughness: 0.95 });
  for (const s of [-1, 1]) {
    const slab = mesh(new THREE.BoxGeometry(5.8, 0.12, 2.6), roofMat);
    slab.position.set(0, 3.5, s * 1.05);
    slab.rotation.x = s * 0.42;
    g.add(slab);
  }
  const ridge = mesh(new THREE.BoxGeometry(5.8, 0.14, 0.24), std(0x8a3a20));
  ridge.position.set(0, 3.9, 0);
  g.add(ridge);
  g.position.set(x, 0, z);
  g.rotation.y = rotY;
  return g;
}

// ---------------------------------------------------------------- dunia
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
};
const LIGHTS: Record<string, LightParams> = {
  // pagi hangat: langit kuning lembut, matahari rendah timur
  pagi: { bg: 0xf2d8a0, hemi: 0xffe8c0, hemiGround: 0x5a6a3a, hemiInt: 1.15, sun: 0xffd890, sunInt: 1.5, amb: 0xe8d0a8, ambInt: 0.55 },
  // siang terik: langit biru cerah, matahari tegak
  siang: { bg: 0x7ec8e8, hemi: 0xdff4ff, hemiGround: 0x4a6a38, hemiInt: 1.2, sun: 0xffffff, sunInt: 1.6, amb: 0xcfe8f0, ambInt: 0.6 },
  // sore keemasan: langit jingga hangat, matahari rendah barat
  sore: { bg: 0xe9b96f, hemi: 0xffe0b0, hemiGround: 0x5a6a3a, hemiInt: 1.1, sun: 0xffb85a, sunInt: 1.4, amb: 0xd8b890, ambInt: 0.5 },
  // malam biru: langit biru gelap + bulan purnama, lampu rumah hangat
  malam: { bg: 0x1a2a4a, hemi: 0x8a9ac8, hemiGround: 0x1a2438, hemiInt: 0.95, sun: 0xc8d8f0, sunInt: 0.55, amb: 0x3a4a68, ambInt: 0.7 },
};

type SwayRef = { mesh: THREE.Object3D; baseRx: number; phase: number };
type CloudRef = { mesh: THREE.Mesh; baseX: number; phase: number };
type FruitSeed = { sx: number; sy: number; sz: number; phase: number; speed: number };

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  meteranProp: THREE.Group;
  fruits: THREE.InstancedMesh;
  fruitSeeds: FruitSeed[];
  glowDots: THREE.Mesh[];
  glowGroup: THREE.Group;
  clouds: THREE.Group;
  fronds: SwayRef[];
  cloudRefs: CloudRef[];
  flowers: FlowerRef[];
  grassBlades: THREE.InstancedMesh;
  grassSeeds: BladeSeed[];
  sunDisc: THREE.Mesh;
  moonDisc: THREE.Mesh;
  windowLight: THREE.PointLight;
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xffe8c0, 0x5a6a3a, 1.15);
  const sun = new THREE.DirectionalLight(0xffd890, 1.5);
  sun.position.set(8, 6, 4);
  const amb = new THREE.AmbientLight(0xe8d0a8, 0.55);
  root.add(hemi, sun, amb);

  // ---- langit: matahari + bulan + awan (bg) ----
  const sunDisc = mesh(new THREE.SphereGeometry(0.9, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffe9a8, fog: false }));
  sunDisc.position.set(9, 5.5, -14);
  root.add(sunDisc);
  const moonDisc = mesh(new THREE.SphereGeometry(0.7, 20, 14), new THREE.MeshBasicMaterial({ color: 0xf2ead8, fog: false }));
  // bulan di barat-daya tinggi (z -4, di DEPAN medan awan z -8..-12)
  // supaya tidak pernah tertutup awan/tajuk dari halaman.
  moonDisc.position.set(-10, 10, -4);
  root.add(moonDisc);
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
  // bukit hijau di kejauhan (bg, di bawah awan)
  for (const [x, z, s, c] of [[-8, -13, 4.5, 0x5a7a48], [2, -14, 5.5, 0x4a6a42], [10, -13, 4.0, 0x5a7a48]] as const) {
    const hill = mesh(new THREE.SphereGeometry(1, 20, 12), std(c, 1));
    hill.scale.set(s, s * 0.35, s * 0.5);
    hill.position.set(x, 0, z);
    root.add(hill);
  }

  // ---- tanah kebun + jalan tanah desa ----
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
  road.position.set(0, 0.02, 4.2);
  root.add(road);

  // ---- POHON JAMBU (pusat cerita, posisi TETAP) ----
  // Cabang timur (+x) memanjang & condong ke bawah; buah menumpuk timur.
  const jambu = buildJambuTree();
  jambu.position.set(-2.5, 0, -3.5);
  root.add(jambu);
  // pohon mangga (mg kanan) + jambu kecil (mg kiri jauh)
  const mango = buildMangoTree(21);
  mango.position.set(6.5, 0, -4.5);
  root.add(mango);
  const jambu2 = buildJambuTree();
  jambu2.position.set(-8.5, 0, -5.0);
  jambu2.scale.setScalar(0.8);
  root.add(jambu2);

  // ---- rumah kayu Mbah Warsi (mg kiri) + lampu jendela (malam) ----
  const house = buildHouse(-9.0, -6.0, 0.3);
  root.add(house);
  const windowLight = new THREE.PointLight(0xffc878, 0, 8, 1.5);
  windowLight.position.set(-7.8, 1.7, -3.9);
  root.add(windowLight);

  // ---- bedeng bunga warna-warni (fg/mg) ----
  const flowers: FlowerRef[] = [];
  for (const [bx, bz, bs] of [
    [-4.5, 1.2, 20261218], [3.8, 1.0, 20261219], [-0.5, -1.2, 20261220],
    [1.5, -4.6, 20261221], [-5.5, -1.8, 20261222], [5.2, -1.4, 20261223],
  ] as const) {
    const bed = buildFlowerBed(bx, bz, bs);
    root.add(bed.group);
    for (const r of bed.refs) flowers.push(r);
  }

  // ---- RUMPUT HELAI di tepi jalan + sekeliling bedeng (BUKAN di jalan) ----
  const grassSeeds: BladeSeed[] = [];
  const gr = mulberry32(20261224);
  for (let i = 0; i < 220; i++) {
    let x: number, z: number;
    if (i % 2 === 0) {
      x = -8 + gr() * 16; z = 6.6 + gr() * 1.2; // tepi jauh jalan
    } else {
      x = -8 + gr() * 16; z = -6.5 + gr() * 6.0; // kebun belakang
      if (Math.abs(x + 2.5) < 1.2 && Math.abs(z + 3.5) < 1.2) continue; // bukan di bawah jambu
    }
    grassSeeds.push({
      x, z, h: 0.25 + gr() * 0.22, ry: gr() * Math.PI * 2,
      tilt: (gr() - 0.5) * 0.3, phase: i * 1.7, mat: 0,
    });
  }
  const grassBlades = buildBlades(grassSeeds);
  root.add(grassBlades);
  // semak hijau terang jenuh di tepi kebun
  for (const [x, z, s, c] of [[-6.2, -5.2, 0.72, 0x4fae3a], [7.6, -5.6, 0.78, 0x3f9a2e], [-6.4, 6.8, 0.6, 0x58b53e], [7.8, 6.9, 0.66, 0x4aa832]] as const) {
    const bush = outlined(new THREE.SphereGeometry(s, 16, 12), std(c, 0.9), 1.04);
    bush.position.set(x, s * 0.55, z);
    root.add(bush);
    const top = outlined(new THREE.SphereGeometry(s * 0.6, 14, 10), std(c, 0.9), 1.04);
    top.position.set(x + s * 0.25, s * 0.95, z);
    root.add(top);
  }

  // ---- pagar bambu di tepi jauh jalan ----
  const fence = buildFence(0, -8, 8, Math.PI / 2);
  fence.position.set(0, 0, 7.6);
  root.add(fence);

  // ---- METERAN + BENANG guru (prop, hanya adegan guru) ----
  const meteranProp = buildMeteranProp();
  meteranProp.position.set(0.4, 0, -3.1);
  root.add(meteranProp);

  // ---- TIKAR anyaman Bu Lastri di sisi BARAT (selalu ada, kosong) ----
  const tikar = new THREE.Group();
  const tikarTex = canvasTex(128, 96, (g, w, h) => {
    for (let y = 0; y < h; y += 12) {
      g.fillStyle = (y / 12) % 2 ? "#c8a86a" : "#a8844a";
      g.fillRect(0, y, w, 12);
    }
    for (let x = 0; x < w; x += 16) {
      g.fillStyle = "rgba(90,60,30,0.35)";
      g.fillRect(x, 0, 2, h);
    }
  });
  const tikarMat = mesh(new THREE.BoxGeometry(1.7, 0.04, 1.15),
    new THREE.MeshStandardMaterial({ map: tikarTex, roughness: 0.95 }));
  tikarMat.position.y = 0.03;
  tikar.add(tikarMat);
  tikar.position.set(-4.6, 0, -1.0);
  tikar.rotation.y = 0.15;
  root.add(tikar);

  // ---- BUAH JAMBU JATUH: 18 buah jatuh berulang dari dahan timur ke
  // tanah timur (adegan 2, 5, 9) + 14 buah sudah berserakan di tanah
  // timur (selalu terlihat — bukti buah hanya jatuh ke timur).
  const fruitSeeds: FruitSeed[] = [];
  const fr = mulberry32(20261226);
  for (let i = 0; i < 18; i++) {
    fruitSeeds.push({
      sx: -1.6 + fr() * 2.2, sy: 2.4 + fr() * 0.9, sz: -3.7 + fr() * 1.0,
      phase: i * 5, speed: 0.85 + fr() * 0.3,
    });
  }
  const fruitGeo = new THREE.SphereGeometry(0.13, 10, 8);
  fruitGeo.scale(1, 1.15, 1);
  const fruitMat = new THREE.MeshStandardMaterial({ color: 0xe8a8b8, roughness: 0.85 });
  const fruits = new THREE.InstancedMesh(fruitGeo, fruitMat, fruitSeeds.length);
  fruits.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  root.add(fruits);
  const fallenR = mulberry32(20261227);
  for (let i = 0; i < 14; i++) {
    const fallen = mesh(new THREE.SphereGeometry(0.13, 10, 8), std(i % 2 ? 0xe8a8b8 : 0xd88a9a, 0.85));
    fallen.scale.set(1, 1.15, 1);
    fallen.position.set(-1.8 + fallenR() * 2.6, 0.12, -4.6 + fallenR() * 2.4);
    fallen.rotation.y = fallenR() * Math.PI;
    root.add(fallen);
  }

  // ---- KILAU CAHAYA PAGI: 20 titik emas berputar di dahan timur
  // (adegan 8-9 — momen SPEKTAKULER).
  const glowGroup = new THREE.Group();
  const glowDots: THREE.Mesh[] = [];
  for (let i = 0; i < 20; i++) {
    const dot = mesh(new THREE.SphereGeometry(0.06, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffd21f, fog: false }));
    glowGroup.add(dot);
    glowDots.push(dot);
  }
  glowGroup.position.set(-0.8, 2.8, -3.2);
  root.add(glowGroup);

  // ---- pelepah/daun bergoyang: kumpulkan ref dari pohon ----
  const fronds: SwayRef[] = [];
  const collectFronds = (t: THREE.Group) => {
    for (const r of ((t.userData.fronds ?? []) as SwayRef[])) fronds.push(r);
  };
  collectFronds(jambu);
  collectFronds(mango);
  collectFronds(jambu2);

  return { root, hemi, sun, amb, meteranProp, fruits, fruitSeeds, glowDots, glowGroup, clouds, fronds, cloudRefs, flowers, grassBlades, grassSeeds, sunDisc, moonDisc, windowLight };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xf2d8a0);
  private warsi: RianChar;
  private budi: RianChar;
  private lastri: RianChar;
  private guru: RianChar;
  private anak: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;
  private dummy = new THREE.Object3D();

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);
    this.warsi = new RianChar(WARSI_OUTFIT, 5);
    this.budi = new RianChar(BUDI_OUTFIT, 8);
    this.lastri = new RianChar(LASTRI_OUTFIT, 4);
    this.guru = new RianChar(GURU_OUTFIT, 11);
    this.anak = new RianChar(ANAK_OUTFIT, 13);
    root.add(this.warsi.group, this.budi.group, this.lastri.group, this.guru.group, this.anak.group);
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "warsi": return this.warsi;
      case "budi": return this.budi;
      case "lastri": return this.lastri;
      case "guru": return this.guru;
      case "anak": return this.anak;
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
    // matahari: pagi/sore rendah keemasan, siang tinggi putih;
    // malam: matahari tenggelam, bulan naik
    (W.sunDisc.material as THREE.MeshBasicMaterial).color.set(
      kind === "siang" ? 0xfffbe8 : kind === "sore" ? 0xffb85a : kind === "malam" ? 0x8a86a8 : 0xffe9a8);
    W.sunDisc.visible = kind !== "malam";
    W.sunDisc.position.set(kind === "siang" ? 2 : kind === "sore" ? -10 : 10, kind === "siang" ? 10 : kind === "sore" ? 3.2 : 5.5, -14);
    W.moonDisc.visible = kind === "malam";
    // lampu jendela rumah hanya menyala di malam
    W.windowLight.intensity = kind === "malam" ? 2.6 : 0;
    void kind;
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

    // driveCam DULU, baru karakter: faceCamera memakai cam.position.
    driveCam(cam, plan, t, f, KICKS);

    for (const c of [this.warsi, this.budi, this.lastri, this.guru, this.anak]) c.group.visible = false;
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

    // ---- BUAH JAMBU JATUH ke sisi timur: siklus jatuh deterministik
    // (90 frame per buah, fase tersebar) — hanya adegan 2, 5, 9.
    // Di adegan lain buah diam di dahan (InstancedMesh disembunyikan).
    const falling = sceneId === 2 || sceneId === 5 || sceneId === 9;
    W.fruits.visible = falling;
    if (falling) {
      for (let i = 0; i < W.fruitSeeds.length; i++) {
        const sd = W.fruitSeeds[i];
        const cyc = ((f + sd.phase) % 90) / 90; // 0..1 per 3 dtk
        const fallU = Math.min(1, cyc / 0.45); // jatuh di 45% pertama siklus
        const drop = (sd.sy - 0.12) * fallU * fallU; // percepatan gravitasi
        this.dummy.position.set(sd.sx + fallU * 0.35, sd.sy - drop, sd.sz);
        this.dummy.rotation.set(fallU * 3.0, sd.phase, 0);
        this.dummy.scale.set(1, 1, 1);
        this.dummy.updateMatrix();
        W.fruits.setMatrixAt(i, this.dummy.matrix);
      }
      W.fruits.instanceMatrix.needsUpdate = true;
    }

    // ---- KILAU CAHAYA PAGI (adegan 8-9): spiral titik emas berputar
    // di dahan timur — pola cahaya keemasan, momen SPEKTAKULER.
    const glowing = sceneId === 8 || sceneId === 9;
    W.glowGroup.visible = glowing;
    if (glowing) {
      for (let i = 0; i < W.glowDots.length; i++) {
        const k = i / W.glowDots.length;
        const ang = k * Math.PI * 4 + f * 0.03;
        const r = 0.25 + k * 0.9;
        W.glowDots[i].position.set(
          Math.cos(ang) * r,
          Math.sin(ang * 0.5) * 0.5 + k * 0.9,
          Math.sin(ang) * r * 0.6
        );
        const pulse = 0.7 + 0.3 * Math.sin(f * 0.2 + i);
        W.glowDots[i].scale.setScalar(pulse);
      }
    }

    // ---- ANGIN: bunga, daun dan awan bergerak — hembusan beramplop,
    // goyang kecil dan tegas (bukan sway lambat karakter).
    const gust = (sceneId === 5 ? 1.7 : 1.0) * (0.6 + 0.4 * Math.sin(f * 0.006));
    for (const fl of W.flowers) fl.group.rotation.z = fl.baseRz + 0.05 * gust * Math.sin(f * 0.11 + fl.phase);
    for (const fr of W.fronds) {
      if (fr.baseRx === 0) fr.mesh.rotation.y = 0.03 * gust * Math.sin(f * 0.09 + fr.phase);
      else fr.mesh.rotation.x = fr.baseRx + 0.05 * gust * Math.sin(f * 0.09 + fr.phase);
    }
    for (const c of W.cloudRefs) c.mesh.position.x = c.baseX + 0.9 * Math.sin(f * 0.002 + c.phase);
    // rumput pinggir jalan (InstancedMesh): goyang per helai
    for (let i = 0; i < W.grassSeeds.length; i++) {
      const s = W.grassSeeds[i];
      this.dummy.position.set(s.x, s.h / 2, s.z);
      this.dummy.rotation.set(s.tilt + 0.09 * gust * Math.sin(f * 0.11 + s.phase), s.ry, 0);
      this.dummy.scale.set(1, s.h, 1);
      this.dummy.updateMatrix();
      W.grassBlades.setMatrixAt(i, this.dummy.matrix);
    }
    W.grassBlades.instanceMatrix.needsUpdate = true;

    // ---- props per adegan ----
    this.dunia.meteranProp.visible = scene.prop === "meteran";

    void this.lastScene;
    this.lastScene = sceneId;
    void TOTAL;
    void smooth;
  }
}
