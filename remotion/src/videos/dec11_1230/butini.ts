// Dec11_1230 — Halaman kampung Pak Slamet: SUMUR BATU BATA pusat cerita
// (posisi TETAP (-0,5, 0, -2,0), air di dalamnya naik-turun per adegan +
// meluap saat pasang), timba + tali, ember, rumah kayu, pohon mangga +
// jambu, bedeng bunga, pagar bambu, jalan batu, laut di horizon, diorama
// POTONGAN TANAH akuifer (lapisan pasir + gelombang tekanan biru,
// adegan 9-10), papan peta mahasiswa, sesajen di bibir sumur (adegan 7).
// Gaya hibrida 2 Des: karakter flat RianChar; lingkungan bertekstur
// (kayu, plester bata, tanah, rumput helai) + depth fg/mg/bg; cahaya
// pagi hangat -> siang terik -> sore keemasan -> malam biru + bulan,
// berubah per babak. Air sumur divisualkan sebagai cakram air yang
// naik-turun + genangan tumpah + cincin kilau saat meluap.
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
const rnd = mulberry32(20261211);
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
  // tanah halaman hijau terang jenuh + bercak bunga liar + kerikil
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

function stoneTexture(): THREE.CanvasTexture {
  // jalan batu bulat desa: batu abu-abu bulat + sela tanah
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#8a7a62";
    g.fillRect(0, 0, w, h);
    const sr = mulberry32(20261213);
    for (let y = 0; y < h; y += 64) {
      for (let x = 0; x < w; x += 64) {
        const ox = (y / 64) % 2 ? 32 : 0;
        const cx = x + ox + 32, cy = y + 32;
        const shade = 120 + sr() * 70;
        g.fillStyle = `rgb(${shade},${shade - 8 + sr() * 10},${shade - 20 + sr() * 10})`;
        g.beginPath();
        g.ellipse(cx, cy, 28 + sr() * 6, 24 + sr() * 6, sr() * 0.6, 0, Math.PI * 2);
        g.fill();
        g.fillStyle = "rgba(255,255,240,0.25)";
        g.beginPath();
        g.ellipse(cx - 8, cy - 8, 10, 7, -0.5, 0, Math.PI * 2);
        g.fill();
      }
    }
  });
}

function brickTexture(): THREE.CanvasTexture {
  // batu bata merah sumur: bata merah-oranye + mortar terang
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#d8c8b8";
    g.fillRect(0, 0, w, h);
    const rb = mulberry32(20261214);
    for (let y = 0; y < h; y += 42) {
      const off = (y / 42) % 2 ? 42 : 0;
      for (let x = -84; x < w; x += 84) {
        g.fillStyle = `rgba(${165 + rb() * 35},${75 + rb() * 20},${45 + rb() * 15},1)`;
        g.fillRect(x + off + 3, y + 3, 78, 36);
        g.fillStyle = "rgba(255,220,180,0.28)";
        g.fillRect(x + off + 3, y + 3, 78, 6);
      }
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
    const rb = mulberry32(20261215);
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

function mapTexture(): THREE.CanvasTexture {
  // peta tanah mahasiswa: daratan hijau + laut biru di kanan + panah tekanan
  return canvasTex(256, 192, (g, w, h) => {
    g.fillStyle = "#e8dcc0";
    g.fillRect(0, 0, w, h);
    // daratan hijau (kiri)
    g.fillStyle = "#7ab84a";
    g.beginPath();
    g.moveTo(0, 0);
    g.lineTo(150, 0);
    g.bezierCurveTo(130, 60, 165, 110, 140, 192);
    g.lineTo(0, 192);
    g.closePath();
    g.fill();
    // laut biru (kanan)
    g.fillStyle = "#4a8ac8";
    g.beginPath();
    g.moveTo(150, 0);
    g.lineTo(256, 0);
    g.lineTo(256, 192);
    g.lineTo(140, 192);
    g.bezierCurveTo(165, 110, 130, 60, 150, 0);
    g.fill();
    // garis pantai
    g.strokeStyle = "#d8c890";
    g.lineWidth = 4;
    g.beginPath();
    g.moveTo(150, 0);
    g.bezierCurveTo(130, 60, 165, 110, 140, 192);
    g.stroke();
    // kampung (titik merah + rumah kecil)
    g.fillStyle = "#c0353a";
    g.beginPath();
    g.arc(70, 110, 7, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = "#3a2a1a";
    g.font = "bold 13px sans-serif";
    g.fillText("KAMPUNG", 30, 140);
    g.fillStyle = "#ffffff";
    g.font = "bold 13px sans-serif";
    g.fillText("LAUT", 195, 60);
    // panah tekanan: dari laut ke kampung (biru, tebal)
    g.strokeStyle = "#2a5ad8";
    g.lineWidth = 5;
    g.beginPath();
    g.moveTo(200, 120);
    g.lineTo(95, 110);
    g.stroke();
    g.fillStyle = "#2a5ad8";
    g.beginPath();
    g.moveTo(95, 110);
    g.lineTo(115, 100);
    g.lineTo(115, 120);
    g.closePath();
    g.fill();
    // garis kontur pasir (putus-putus)
    g.strokeStyle = "rgba(90,60,20,0.6)";
    g.lineWidth = 2;
    g.setLineDash([6, 5]);
    g.beginPath();
    g.moveTo(20, 40);
    g.bezierCurveTo(70, 60, 110, 30, 150, 55);
    g.stroke();
    g.setLineDash([]);
  });
}

// ---------------------------------------------------------------- karakter
// PAK SLAMET: pemilik sumur, 50-an thn, kemeja cokelat + caping bambu, stout.
// BU RATNA: kebaya pink, rambut hitam panjang.
// MAHASISWA: mahasiswa geologi, kemeja putih + rambut hitam pendek.
// ANAK 1: anak desa, kaos kuning + celana pendek biru, skala 0,7, topi merah.
// ANAK 2: anak desa, kaos hijau + celana pendek cokelat, skala 0,7.
const SLAMET_OUTFIT: Outfit = { jacket: "#8a6a4a", pants: "#3b3f52", boots: "#3a2a1a", hat: "cap", cap: "#c8a83a", hair: "#e8e0d0", moustache: "#e8e0d0", build: "stout" };
const RATNA_OUTFIT: Outfit = { jacket: "#c25a7a", pants: "#5a3a4a", boots: "#4a3426", hat: "hair", hair: "#1a1512" };
const MAHASISWA_OUTFIT: Outfit = { jacket: "#f4f1ea", pants: "#3b5b9a", boots: "#4a3426", hat: "hair", hair: "#1a1512" };
const ANAK1_OUTFIT: Outfit = { jacket: "#e8b83a", pants: "#33507a", boots: "#4a3426", hat: "cap", cap: "#e2453c", build: "kid" };
const ANAK2_OUTFIT: Outfit = { jacket: "#4a9a3a", pants: "#5a4028", boots: "#4a3426", hat: "cap", cap: "#2a6ab0", build: "kid" };
const SEED: Record<string, number> = { slamet: 5, ratna: 9, mahasiswa: 7, anak1: 4, anak2: 13 };
const KICKS: Kick[] = [];

// ---------------------------------------------------------------- pohon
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
  // buah jambu merah muda
  const jr = mulberry32(20261216);
  for (let i = 0; i < 10; i++) {
    const fruit = mesh(new THREE.SphereGeometry(0.11, 10, 8), std(i % 2 ? 0xe8a8b8 : 0xd88a9a, 0.85));
    fruit.scale.set(1, 1.15, 1);
    const a = jr() * Math.PI * 2;
    fruit.position.set(Math.cos(a) * (0.8 + jr() * 0.7), 3.5 + jr() * 1.1, Math.sin(a) * (0.8 + jr() * 0.7));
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

// ---------------------------------------------------------------- sumur
// SUMUR BATU BATA — pusat cerita, posisi TETAP (-0,5, 0, -2,0).
// Dinding bata merah, bibir y 1,1, atap genteng kecil di atas dua tiang,
// balok + tali + timba, cakram air yang naik-turun per adegan.
const WELL_POS: [number, number, number] = [-0.5, 0, -2.0];
const WELL_RIM_Y = 1.1;
const BEAM_Y = 2.05;

function buildWell(): {
  group: THREE.Group;
  water: THREE.Mesh;
  waterInner: THREE.Mesh;
  spill: THREE.Mesh;
  glowRing: THREE.Mesh;
  bucket: THREE.Group;
  rope: THREE.Mesh;
  droplets: THREE.Mesh[];
} {
  const g = new THREE.Group();
  const brickMat = new THREE.MeshStandardMaterial({ map: brickTexture(), roughness: 0.95, side: THREE.DoubleSide });
  // openEnded: TANPA cap atas — lubang sumur terbuka supaya cakram air
  // di dalamnya terlihat (cap default menutup lubang seperti tutup bata).
  const wall = mesh(new THREE.CylinderGeometry(0.85, 0.92, WELL_RIM_Y, 20, 1, true), brickMat);
  wall.position.y = WELL_RIM_Y / 2;
  g.add(wall);
  // bibir sumur (torus batu)
  const rim = mesh(new THREE.TorusGeometry(0.87, 0.07, 10, 24), std(0x9a8a7a, 0.95));
  rim.rotation.x = Math.PI / 2;
  rim.position.y = WELL_RIM_Y;
  g.add(rim);
  // dua tiang kayu + atap genteng kecil
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  for (const sx of [-1, 1]) {
    const post = mesh(new THREE.CylinderGeometry(0.07, 0.09, 2.2, 8), wood);
    post.position.set(sx * 0.95, 1.1, 0);
    g.add(post);
  }
  const beam = mesh(new THREE.BoxGeometry(2.1, 0.09, 0.09), wood);
  beam.position.y = BEAM_Y;
  g.add(beam);
  const roofMat = new THREE.MeshStandardMaterial({ map: roofTexture(), roughness: 0.95 });
  for (const s of [-1, 1]) {
    const slab = mesh(new THREE.BoxGeometry(2.4, 0.08, 0.9), roofMat);
    slab.position.set(0, 2.45, s * 0.42);
    slab.rotation.x = s * 0.45;
    g.add(slab);
  }
  const ridge = mesh(new THREE.BoxGeometry(2.4, 0.1, 0.16), std(0x8a3a20));
  ridge.position.set(0, 2.62, 0);
  g.add(ridge);
  // cakram air (y diatur per frame dari waterLevel) + kilau dalam
  const waterMat = new THREE.MeshStandardMaterial({ color: 0x3a7ab8, roughness: 0.15, metalness: 0.1, transparent: true, opacity: 0.94 });
  const water = mesh(new THREE.CircleGeometry(0.78, 24), waterMat);
  water.rotation.x = -Math.PI / 2;
  water.position.y = 0.35;
  g.add(water);
  const waterInner = mesh(new THREE.CircleGeometry(0.45, 20), new THREE.MeshBasicMaterial({ color: 0x8ac8e8, transparent: true, opacity: 0.55 }));
  waterInner.rotation.x = -Math.PI / 2;
  waterInner.position.y = 0.36;
  g.add(waterInner);
  // genangan tumpah di kaki sumur (skala 0 saat tidak meluap)
  const spill = mesh(new THREE.CircleGeometry(1.35, 24), new THREE.MeshStandardMaterial({ color: 0x3a7ab8, roughness: 0.15, transparent: true, opacity: 0.8 }));
  spill.rotation.x = -Math.PI / 2;
  spill.position.set(0.35, 0.03, 0.95);
  spill.scale.setScalar(0.001);
  g.add(spill);
  // cincin kilau emas di bibir sumur (saat meluap / tekanan)
  const glowRing = mesh(new THREE.TorusGeometry(1.0, 0.045, 8, 32), new THREE.MeshBasicMaterial({ color: 0xffd21f, transparent: true, opacity: 0.0 }));
  glowRing.rotation.x = Math.PI / 2;
  glowRing.position.y = WELL_RIM_Y + 0.05;
  g.add(glowRing);
  // tali + timba (ember kayu kecil)
  const rope = mesh(new THREE.CylinderGeometry(0.018, 0.018, 1, 6), std(0x6a4a2a, 1));
  rope.position.y = 1.6;
  g.add(rope);
  const bucket = new THREE.Group();
  const cup = mesh(new THREE.CylinderGeometry(0.16, 0.12, 0.22, 12), wood);
  cup.position.y = 0;
  bucket.add(cup);
  const cupRim = mesh(new THREE.TorusGeometry(0.16, 0.02, 8, 16), std(0x4a3220, 1));
  cupRim.rotation.x = Math.PI / 2;
  cupRim.position.y = 0.11;
  bucket.add(cupRim);
  const handle = mesh(new THREE.TorusGeometry(0.14, 0.012, 6, 12, Math.PI), std(0x4a3220, 1));
  handle.position.y = 0.11;
  bucket.add(handle);
  bucket.position.y = 1.45;
  g.add(bucket);
  // tetesan air saat meluap (8 butir di sekeliling bibir)
  const droplets: THREE.Mesh[] = [];
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    const d = mesh(new THREE.SphereGeometry(0.05, 8, 6), new THREE.MeshBasicMaterial({ color: 0x7ac8e8 }));
    d.position.set(Math.cos(a) * 0.95, WELL_RIM_Y + 0.15, Math.sin(a) * 0.95);
    d.visible = false;
    g.add(d);
    droplets.push(d);
  }
  g.position.set(WELL_POS[0], WELL_POS[1], WELL_POS[2]);
  return { group: g, water, waterInner, spill, glowRing, bucket, rope, droplets };
}

// Level air sumur per adegan (u = progres adegan 0..1). Bibir sumur 1,1:
// S3-S4 naik 0,35->0,95 (hampir menyentuh bibir), S5 meluap 0,45->1,16,
// S6-S7 tinggi 1,02 (tali mengendur), S9 naik 0,7->1,05 (tekanan laut).
function waterLevel(sceneId: number, u: number): number {
  switch (sceneId) {
    case 1: return 0.35;
    case 2: return 0.35;
    case 3: return lerp(0.35, 0.6, u);
    case 4: return lerp(0.6, 0.95, u);
    case 5: return lerp(0.45, 1.16, u);
    case 6: return 1.02;
    case 7: return 1.02;
    case 8: return 0.7;
    case 9: return lerp(0.7, 1.05, u);
    case 10: return 1.0;
    case 11: return 1.0;
    default: return 0.7;
  }
}

// ---------------------------------------------------------------- akuifer
// DIORAMA POTONGAN TANAH — lapisan tanah yang menyimpan air + laut di
// ujung kanan + sumur mini di ujung kiri; titik-titik tekanan biru
// bergerak dari laut ke sumur (hanya adegan 9-10). Posisi (3,2, 0, -2,5).
function buildAquifer(): { group: THREE.Group; dots: THREE.Mesh[] } {
  const g = new THREE.Group();
  // bingkai kayu gelap di belakang
  const frame = mesh(new THREE.BoxGeometry(4.5, 1.8, 0.12), std(0x3a2a1a, 1));
  frame.position.set(0, 0.95, -0.06);
  g.add(frame);
  // lapisan: tanah atas cokelat, pasir kuning + garis air biru, lempung abu
  const topsoil = mesh(new THREE.BoxGeometry(4.4, 0.35, 0.6), std(0x6a4a2e, 1));
  topsoil.position.set(0, 1.55, 0.25);
  g.add(topsoil);
  const sand = mesh(new THREE.BoxGeometry(4.4, 0.6, 0.6), std(0xd8b25a, 1));
  sand.position.set(0, 1.1, 0.25);
  g.add(sand);
  const waterLine = mesh(new THREE.BoxGeometry(4.4, 0.12, 0.62), new THREE.MeshStandardMaterial({ color: 0x3a7ac8, roughness: 0.2 }));
  waterLine.position.set(0, 1.0, 0.25);
  g.add(waterLine);
  const clay = mesh(new THREE.BoxGeometry(4.4, 0.45, 0.6), std(0x7a7a7a, 1));
  clay.position.set(0, 0.55, 0.25);
  g.add(clay);
  // laut di ujung kanan (balok biru lebih tinggi dari pasir)
  const sea = mesh(new THREE.BoxGeometry(0.7, 1.0, 0.6), new THREE.MeshStandardMaterial({ color: 0x2a6ab8, roughness: 0.2 }));
  sea.position.set(2.05, 1.25, 0.25);
  g.add(sea);
  // sumur mini di ujung kiri (di atas lapisan)
  const miniWell = mesh(new THREE.CylinderGeometry(0.22, 0.24, 0.45, 12), new THREE.MeshStandardMaterial({ map: brickTexture(), roughness: 0.95 }));
  miniWell.position.set(-2.0, 1.9, 0.25);
  g.add(miniWell);
  const miniWater = mesh(new THREE.CircleGeometry(0.18, 12), new THREE.MeshBasicMaterial({ color: 0x3a7ab8 }));
  miniWater.rotation.x = -Math.PI / 2;
  miniWater.position.set(-2.0, 2.13, 0.25);
  g.add(miniWater);
  // rumput kecil di atas tanah
  const gr = mulberry32(20261217);
  for (let i = 0; i < 10; i++) {
    const tuft = mesh(new THREE.SphereGeometry(0.07, 8, 6), std(0x4fae3a, 0.9));
    tuft.scale.set(1.6, 0.7, 1);
    tuft.position.set(-2.0 + gr() * 4.0, 1.74, 0.25);
    g.add(tuft);
  }
  // titik-titik tekanan biru di lapisan pasir (bergerak laut -> sumur)
  const dots: THREE.Mesh[] = [];
  for (let i = 0; i < 12; i++) {
    const dot = mesh(new THREE.SphereGeometry(0.055, 10, 8), new THREE.MeshBasicMaterial({ color: 0x2a6ad8, fog: false }));
    dot.position.set(0, 1.0, 0.58);
    g.add(dot);
    dots.push(dot);
  }
  // skala 0,55 (2,4 m lebar) + posisi (4,2, -3,2): diorama lama (4,4 m
  // di (3,2, -2,5)) nyangkut sebagai kotak aneh di tepi kanan wide S1/S4.
  g.scale.setScalar(0.55);
  g.position.set(4.2, 0, -3.2);
  g.rotation.y = 0.35;
  return { group: g, dots };
}

// ---------------------------------------------------------------- props
// Papan peta mahasiswa (easel + peta tanah) di (3,6, 0, -0,9).
function buildMapProp(): THREE.Group {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  for (const sx of [-1, 1]) {
    const leg = mesh(new THREE.CylinderGeometry(0.04, 0.05, 1.3, 8), wood);
    leg.position.set(sx * 0.4, 0.65, 0);
    leg.rotation.z = sx * 0.12;
    g.add(leg);
  }
  const board = mesh(new THREE.BoxGeometry(1.15, 0.85, 0.05), wood);
  board.position.y = 1.25;
  g.add(board);
  const map = mesh(new THREE.PlaneGeometry(1.05, 0.78), new THREE.MeshStandardMaterial({ map: mapTexture(), roughness: 0.9 }));
  map.position.set(0, 1.25, 0.03);
  g.add(map);
  g.position.set(3.6, 0, -0.9);
  g.rotation.y = -0.25;
  return g;
}

// Sesajen di bibir sumur (adegan 7): daun pisang + bunga + dupa.
function buildSesajen(): THREE.Group {
  const g = new THREE.Group();
  const leaf = mesh(new THREE.BoxGeometry(0.38, 0.02, 0.26), std(0x3f8a2e, 0.9));
  leaf.position.y = 0.01;
  g.add(leaf);
  const cols = [0xe85a7a, 0xffd21f, 0xffffff];
  for (let i = 0; i < 3; i++) {
    const f = mesh(new THREE.SphereGeometry(0.045, 8, 6), std(cols[i], 0.8));
    f.position.set(-0.1 + i * 0.1, 0.05, 0.03);
    g.add(f);
  }
  for (let i = 0; i < 3; i++) {
    const stick = mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.28, 6), std(0x8a5a28, 1));
    stick.position.set(0.08 + i * 0.04, 0.15, -0.06);
    stick.rotation.z = -0.15 - i * 0.08;
    g.add(stick);
    const tip = mesh(new THREE.SphereGeometry(0.012, 6, 4), new THREE.MeshBasicMaterial({ color: 0xff6a3a }));
    tip.position.set(0.08 + i * 0.04 + 0.02, 0.29, -0.06);
    g.add(tip);
  }
  // di bibir sumur menghadap kamera (sisi depan-kanan)
  // r2: sesajen di DEPAN bibir sumur (sisi kamera) — dulu di kanan
  // (0,72, 0,42) terpotong tepi frame di close-up S7 shot2 (r1 f1279).
  g.position.set(WELL_POS[0], WELL_RIM_Y + 0.06, WELL_POS[2] + 0.87);
  return g;
}

// Ember di tanah dekat sumur (air jernih di dalamnya).
function buildEmber(x: number, z: number): THREE.Group {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  const cup = mesh(new THREE.CylinderGeometry(0.19, 0.15, 0.3, 14), wood);
  cup.position.y = 0.15;
  g.add(cup);
  const water = mesh(new THREE.CircleGeometry(0.17, 14), new THREE.MeshStandardMaterial({ color: 0x4a9ac8, roughness: 0.15 }));
  water.rotation.x = -Math.PI / 2;
  water.position.y = 0.28;
  g.add(water);
  g.position.set(x, 0, z);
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

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  well: ReturnType<typeof buildWell>;
  aquifer: ReturnType<typeof buildAquifer>;
  mapProp: THREE.Group;
  sesajen: THREE.Group;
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
  // r2: bulan PINDAH ke kanan (7, 8, -13), radius 1,1 — dulu di kiri
  // (-7, 8, -13) tertutup tajuk jambu di S6 shot4 (r1 f1045 GAGAL).
  const moonDisc = mesh(new THREE.SphereGeometry(1.1, 20, 14), new THREE.MeshBasicMaterial({ color: 0xf2ead8, fog: false }));
  moonDisc.position.set(7, 8.0, -13);
  root.add(moonDisc);
  const clouds = new THREE.Group();
  const cloudRefs: CloudRef[] = [];
  for (const [x, y, z, s, c] of [
    [-6, 8.0, -12, 2.2, 0xfff2dd], [-1, 9.0, -13, 2.8, 0xffe8c8], [4, 7.5, -12.5, 2.0, 0xfff2dd],
    [-2, 9.2, -13, 2.4, 0xffe8c8], [-10, 7.0, -11, 1.8, 0xfff2dd], [10, 7.0, -11, 1.6, 0xffe8c8],
    // r2: awan pertama (8, 8,5, -12) menutupi bulan baru di (7, 8, -13) —
    // pindah ke (-2, 9,2, -13) supaya bulan bersih di S6 shot4.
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
  // laut di horizon jauh (bidang biru di balik bukit, z -17)
  const sea = mesh(new THREE.PlaneGeometry(36, 9), new THREE.MeshStandardMaterial({ color: 0x3a7ac8, roughness: 0.35 }));
  sea.rotation.x = -Math.PI / 2;
  sea.position.set(0, 0.05, -17);
  root.add(sea);

  // ---- tanah halaman + jalan batu desa ----
  const baseTex = grassTexture();
  baseTex.wrapS = baseTex.wrapT = THREE.RepeatWrapping;
  baseTex.repeat.set(2, 2);
  const base = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: baseTex, roughness: 0.95 }));
  base.rotation.x = -Math.PI / 2;
  root.add(base);
  const roadTex = stoneTexture();
  roadTex.wrapS = roadTex.wrapT = THREE.RepeatWrapping;
  roadTex.repeat.set(3, 1);
  const road = mesh(new THREE.PlaneGeometry(28, 4.5), new THREE.MeshStandardMaterial({ map: roadTex, roughness: 0.95 }));
  road.rotation.x = -Math.PI / 2;
  road.position.set(0, 0.02, 4.2);
  root.add(road);

  // ---- SUMUR BATU BATA (pusat cerita, posisi TETAP) ----
  const well = buildWell();
  root.add(well.group);
  // ember di tanah dekat sumur
  root.add(buildEmber(0.9, -0.7));
  root.add(buildEmber(-1.9, -0.6));

  // ---- DIORAMA POTONGAN TANAH (akuifer) ----
  const aquifer = buildAquifer();
  root.add(aquifer.group);

  // ---- props adegan ----
  const mapProp = buildMapProp();
  root.add(mapProp);
  const sesajen = buildSesajen();
  root.add(sesajen);

  // ---- pohon mangga (mg kanan) + jambu (mg kiri jauh) ----
  const mango = buildMangoTree(21);
  mango.position.set(6.5, 0, -4.5);
  root.add(mango);
  const jambu = buildJambuTree();
  jambu.position.set(-6.5, 0, -5.0);
  jambu.scale.setScalar(0.9);
  root.add(jambu);
  const jambu2 = buildJambuTree();
  jambu2.position.set(-8.5, 0, -5.0);
  jambu2.scale.setScalar(0.8);
  root.add(jambu2);

  // ---- rumah kayu Pak Slamet (mg kiri) + lampu jendela (malam) ----
  const house = buildHouse(-9.0, -6.0, 0.3);
  root.add(house);
  const windowLight = new THREE.PointLight(0xffc878, 0, 8, 1.5);
  windowLight.position.set(-7.8, 1.7, -3.9);
  root.add(windowLight);

  // ---- bedeng bunga warna-warni di halaman (id 16: bunga di halaman) ----
  const flowers: FlowerRef[] = [];
  for (const [bx, bz, bs] of [
    [-4.5, 1.2, 20261218], [3.8, 1.0, 20261219], [-5.5, -1.8, 20261222],
    [5.2, -1.4, 20261223], [-6.5, -2.2, 20261226],
  ] as const) {
    const bed = buildFlowerBed(bx, bz, bs);
    root.add(bed.group);
    for (const r of bed.refs) flowers.push(r);
  }

  // ---- RUMPUT HELAI di tepi jalan + halaman (BUKAN di jalan / sumur / diorama) ----
  const grassSeeds: BladeSeed[] = [];
  const gr = mulberry32(20261224);
  for (let i = 0; i < 220; i++) {
    let x: number, z: number;
    if (i % 2 === 0) {
      x = -8 + gr() * 16; z = 6.6 + gr() * 1.2; // tepi jauh jalan
    } else {
      x = -8 + gr() * 16; z = -6.5 + gr() * 6.0; // halaman belakang
      if (Math.abs(x + 0.5) < 1.6 && Math.abs(z + 2.0) < 1.6) continue; // bukan di sumur
      if (Math.abs(x - 3.2) < 2.6 && Math.abs(z + 2.5) < 1.2) continue; // bukan di diorama
    }
    grassSeeds.push({
      x, z, h: 0.25 + gr() * 0.22, ry: gr() * Math.PI * 2,
      tilt: (gr() - 0.5) * 0.3, phase: i * 1.7, mat: 0,
    });
  }
  const grassBlades = buildBlades(grassSeeds);
  root.add(grassBlades);
  // semak hijau terang jenuh di tepi halaman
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

  // ---- pelepah/daun bergoyang: kumpulkan ref dari pohon ----
  const fronds: SwayRef[] = [];
  const collectFronds = (t: THREE.Group) => {
    for (const r of ((t.userData.fronds ?? []) as SwayRef[])) fronds.push(r);
  };
  collectFronds(mango);
  collectFronds(jambu);
  collectFronds(jambu2);

  return { root, hemi, sun, amb, well, aquifer, mapProp, sesajen, clouds, fronds, cloudRefs, flowers, grassBlades, grassSeeds, sunDisc, moonDisc, windowLight };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xf2d8a0);
  private slamet: RianChar;
  private ratna: RianChar;
  private mahasiswa: RianChar;
  private anak1: RianChar;
  private anak2: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;
  private dummy = new THREE.Object3D();

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);
    this.slamet = new RianChar(SLAMET_OUTFIT, 5);
    this.ratna = new RianChar(RATNA_OUTFIT, 9);
    this.mahasiswa = new RianChar(MAHASISWA_OUTFIT, 7);
    this.anak1 = new RianChar(ANAK1_OUTFIT, 4);
    this.anak2 = new RianChar(ANAK2_OUTFIT, 13);
    root.add(this.slamet.group, this.ratna.group, this.mahasiswa.group, this.anak1.group, this.anak2.group);
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "slamet": return this.slamet;
      case "ratna": return this.ratna;
      case "mahasiswa": return this.mahasiswa;
      case "anak1": return this.anak1;
      case "anak2": return this.anak2;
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
    W.sunDisc.position.set(kind === "siang" ? 2 : kind === "sore" ? 10 : 9, kind === "siang" ? 10 : kind === "sore" ? 3.2 : 5.5, -14);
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

    for (const c of [this.slamet, this.ratna, this.mahasiswa, this.anak1, this.anak2]) c.group.visible = false;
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

    // ---- AIR SUMUR: cakram air naik-turun mengikuti adegan; timba
    // mengikuti permukaan air saat tali mengendur (adegan 6); genangan
    // + tetesan + cincin kilau saat meluap (adegan 5, 9).
    const level = waterLevel(sceneId, u);
    W.well.water.position.y = level;
    W.well.waterInner.position.y = level + 0.01;
    // kilau dalam berdenyut pelan
    const shimmer = 0.45 + 0.15 * Math.sin(f * 0.08);
    (W.well.waterInner.material as THREE.MeshBasicMaterial).opacity = shimmer;
    const overflowing = level > WELL_RIM_Y - 0.02;
    const spillK = clamp01((level - (WELL_RIM_Y - 0.02)) / 0.08);
    W.well.spill.scale.setScalar(Math.max(0.001, spillK));
    W.well.glowRing.visible = overflowing || sceneId === 9;
    if (W.well.glowRing.visible) {
      const pulse = 0.45 + 0.3 * Math.sin(f * 0.15);
      (W.well.glowRing.material as THREE.MeshBasicMaterial).opacity = pulse;
      W.well.glowRing.scale.setScalar(1 + 0.05 * Math.sin(f * 0.1));
    }
    for (let i = 0; i < W.well.droplets.length; i++) {
      const d = W.well.droplets[i];
      d.visible = overflowing;
      if (overflowing) d.position.y = WELL_RIM_Y + 0.15 + 0.08 * Math.sin(f * 0.2 + i * 1.3);
    }
    // timba: adegan 6 mengapung di air (tali mengendur); selain itu
    // tergantung di tengah antara balok dan air.
    const slack = sceneId === 6;
    const bucketY = slack ? level + 0.12 : 1.45;
    W.well.bucket.position.y = bucketY;
    const ropeLen = Math.max(0.1, BEAM_Y - bucketY);
    W.well.rope.scale.y = ropeLen;
    W.well.rope.position.y = BEAM_Y - ropeLen / 2;
    W.well.rope.rotation.z = slack ? 0.18 : 0;

    // ---- GELOMBANG TEKANAN (adegan 9-10): titik biru bergerak dari
    // laut (kanan diorama) ke sumur (kiri) di lapisan pasir — momen
    // SPEKTAKULER: tekanan laut merambat 30 km.
    const pressuring = sceneId === 9 || sceneId === 10;
    for (let i = 0; i < W.aquifer.dots.length; i++) {
      const dot = W.aquifer.dots[i];
      dot.visible = pressuring;
      if (pressuring) {
        const k = ((f * 0.012 + i * 0.35) % 1 + 1) % 1;
        dot.position.set(2.0 - k * 4.0, 1.0 + 0.05 * Math.sin(f * 0.1 + i), 0.58);
        const pulse = 0.7 + 0.3 * Math.sin(f * 0.2 + i);
        dot.scale.setScalar(pulse);
      }
    }

    // ---- ANGIN: bunga, daun dan awan bergerak — hembusan beramplop,
    // goyang kecil dan tegas (bukan sway lambat karakter).
    const gust = 0.6 + 0.4 * Math.sin(f * 0.006);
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
    this.dunia.mapProp.visible = scene.prop === "peta";
    this.dunia.sesajen.visible = scene.prop === "sesajen";

    void this.lastScene;
    this.lastScene = sceneId;
    void TOTAL;
    void smooth;
  }
}
