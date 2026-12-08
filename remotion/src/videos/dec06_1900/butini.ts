// Dec06_1900 — Tepi sawah basah setelah hujan, sore keemasan: pematang,
// sawah berair berkilau, langit berawan tipis, matahari rendah di barat
// (di belakang Laras) — PELANGI TUJUH WARNA melengkung besar di langit
// timur, berpusat di titik antisolar (bayangan kepala Laras), ujung-
// ujungnya menyentuh tanah; butiran air melayang di udara; diagram sudut
// 42 derajat (adegan 7); cincin pelangi penuh dari pesawat (adegan 9);
// momen spektakuler adegan 10: pelangi penuh + sawah basah berkilau.
// Gaya hibrida 2 Des: karakter flat RianChar; lingkungan bertekstur
// (tanah basah, padi, bambu) + depth fg/mg/bg; cahaya sore keemasan
// berubah per babak: emas (1) -> cerah pagi (2, kilas balik TANPA
// pelangi) -> emas (3-8) -> cerah (9, dari pesawat) -> senja (10,
// spektakuler) -> hangat (11).
// Seeded PRNG mulberry32 (seed 20261206) — JANGAN pakai Math.random()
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
const rnd = mulberry32(20261206);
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

function sawahTexture(): THREE.CanvasTexture {
  // sawah basah setelah hujan: hijau padi + bercak tanah basah gelap +
  // kilau air keperakan (kontras adegan 2: pagi cerah, sawah kering cerah)
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#4f9a38";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 46; i++) {
      const x = rnd() * w, y = rnd() * h, r = 14 + rnd() * 46;
      g.fillStyle = `rgba(${60 + rnd() * 30},${150 + rnd() * 50},${45 + rnd() * 25},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 22; i++) {
      const x = rnd() * w, y = rnd() * h, r = 12 + rnd() * 34;
      g.fillStyle = `rgba(${90 + rnd() * 30},${70 + rnd() * 25},${40 + rnd() * 20},${0.2 + rnd() * 0.25})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    // kilau air: garis-garis keperakan tipis
    for (let i = 0; i < 60; i++) {
      g.fillStyle = `rgba(${180 + rnd() * 50},${210 + rnd() * 30},${220 + rnd() * 20},${0.15 + rnd() * 0.2})`;
      g.fillRect(rnd() * w, rnd() * h, 20 + rnd() * 60, 2 + rnd() * 3);
    }
    for (let i = 0; i < 700; i++) {
      g.fillStyle = `rgba(${40 + rnd() * 40},${90 + rnd() * 50},${30 + rnd() * 25},${0.25 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 4);
    }
  });
}

function strawTexture(): THREE.CanvasTexture {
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

// Papan nama tepi sawah (aturan TEKS JELAS): teks putih tebal, harus
// TERBACA di shot wide adegan 1.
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
    g.fillText("TEPI SAWAH", w / 2, 118);
    g.font = "700 54px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffd21f";
    g.fillText("DESA SUKAMAJU", w / 2, 248);
    g.font = "700 40px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffffff";
    g.fillText("LARAS  •  KAKEK JOYO", w / 2, 328);
  });
}

// Papan diagram TWIST (adegan 7): harus TERBACA UTUH di shot lebar.
// "SUDUT 42 DERAJAT — MERAH PALING SEDIKIT, UNGU PALING BANYAK —
// BAYANGAN KEPALA".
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
    g.font = "900 88px 'DejaVu Sans', sans-serif";
    g.fillText("SUDUT 42 DERAJAT", w / 2, 92);
    // busur pelangi mini di atas garis tanah — teks di ATAS busur supaya
    // tidak ditimpa garis warna (pelajaran r1: teks tertutup busur)
    const cx = w / 2, cy = 505, cols = ["#e53935", "#fb8c00", "#ffd21f", "#43a047", "#1e88e5", "#3949ab", "#8e24aa"];
    for (let i = 0; i < 7; i++) {
      g.strokeStyle = cols[i];
      g.lineWidth = 15;
      g.beginPath();
      g.arc(cx, cy, 235 - i * 15, Math.PI, 0);
      g.stroke();
    }
    // garis tanah
    g.strokeStyle = "#3d5a2e";
    g.lineWidth = 8;
    g.beginPath();
    g.moveTo(80, cy);
    g.lineTo(w - 80, cy);
    g.stroke();
    // titik antisolar: bayangan kepala di tengah busur
    g.fillStyle = "#2e2e2e";
    g.beginPath();
    g.arc(cx, cy, 16, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = "#2e5a2e";
    g.font = "700 34px 'DejaVu Sans', sans-serif";
    g.fillText("BAYANGAN KEPALA", cx, cy + 40);
    // panah merah pendek vs ungu panjang (di atas busur, tidak tertimpa)
    g.font = "900 52px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#c62828";
    g.fillText("MERAH PALING SEDIKIT", w / 2, 165);
    g.fillStyle = "#5e35b1";
    g.fillText("UNGU PALING BANYAK", w / 2, 230);
    // kotak kuning penekanan: 42°
    g.fillStyle = "#ffd21f";
    g.fillRect(330, 565, w - 660, 60);
    g.strokeStyle = "#2e5a2e";
    g.lineWidth = 6;
    g.strokeRect(330, 565, w - 660, 60);
    g.fillStyle = "#2e5a2e";
    g.font = "900 48px 'DejaVu Sans', sans-serif";
    g.fillText("42° DARI BAYANGAN KEPALA", w / 2, 597);
  });
}

// ---------------------------------------------------------------- karakter
// LARAS: anak 9 thn, gaun kuning + rambut dikepang dua (kepang 3D di grup),
// skala 0,75.
// ATURAN 1 Des id 12: pita pinggang merah muda (motif gaun).
// KAKEK JOYO: 70 thn, kemeja putih, sarung gelap, kumis + rambut abu-abu,
// stout, topi petani kerucut 3D (pola Dec04_0700 Pak Jono).
// ATURAN 1 Des id 12: motif kancing biru di kemeja putih.
const LARAS_OUTFIT: Outfit = { jacket: "#f2c230", pants: "#f2c230", boots: "#8a5a2a", hat: "hair", hair: "#1a1512", dress: "#f2c230", build: "kid" };
const JOYO_OUTFIT: Outfit = { jacket: "#f4f1ea", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#e8e0d0", moustache: "#e8e0d0", build: "stout", buttons: "#3b5b9a" };
const SEED: Record<string, number> = { laras: 7, joyo: 13 };
// Kick 7 frame di awal adegan 7 (twist, 62,48 dtk) dan adegan 10
// (spektakuler, 85,46 dtk) — FINAL dari timings VO asli.
const KICKS: Kick[] = [[62.48, 0.5], [85.46, 0.6]];

// Pelangi berpusat di titik antisolar (bayangan kepala Laras, x -1,3),
// di cakrawala timur (z -14).
const RAINBOW_CX = -1.3;
const RAINBOW_CZ = -14;
const RAINBOW_COLORS = [0xe53935, 0xfb8c00, 0xffd21f, 0x43a047, 0x1e88e5, 0x3949ab, 0x8e24aa];

// ---------------------------------------------------------------- props
function buildRainbowArc(): THREE.Group {
  // busur UTUH tujuh warna: 7 setengah-torus konsentris, ujung-ujungnya
  // menyentuh tanah (y = 0) di x = cx ± R. Merah di luar, ungu di dalam.
  const g = new THREE.Group();
  for (let i = 0; i < 7; i++) {
    const r = 9.5 - i * 0.76;
    const arc = mesh(
      new THREE.TorusGeometry(r, 0.38, 10, 72, Math.PI),
      new THREE.MeshBasicMaterial({ color: RAINBOW_COLORS[i], transparent: true, opacity: 0.92, fog: false })
    );
    g.add(arc);
  }
  g.position.set(RAINBOW_CX, 0, RAINBOW_CZ);
  return g;
}

function buildRainbowRing(): THREE.Group {
  // cincin pelangi PENUH (lingkaran utuh tujuh warna) — dari pesawat.
  // Pusat cukup tinggi (y 4,5) supaya SELURUH cincin di atas tanah.
  const g = new THREE.Group();
  for (let i = 0; i < 7; i++) {
    const r = 3.6 - i * 0.5;
    const ring = mesh(
      new THREE.TorusGeometry(r, 0.26, 10, 72, Math.PI * 2),
      new THREE.MeshBasicMaterial({ color: RAINBOW_COLORS[i], transparent: true, opacity: 0.95, fog: false })
    );
    g.add(ring);
  }
  g.position.set(RAINBOW_CX, 4.5, -12);
  return g;
}

function buildHiddenCircle(): THREE.Group {
  // lingkaran penuh yang tersembunyi di balik tanah (adegan 8): cincin
  // tipis samar — paruh bawahnya tertutup tanah (di bawah y = 0).
  const g = new THREE.Group();
  const ring = mesh(
    new THREE.TorusGeometry(9.5, 0.1, 8, 72, Math.PI * 2),
    new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.5, fog: false })
  );
  g.add(ring);
  g.position.set(RAINBOW_CX, 0, RAINBOW_CZ);
  return g;
}

function buildPrisma(): THREE.Group {
  // butiran air hero (kaca kecil) + seberkas cahaya putih masuk + kipas
  // spektrum tujuh warna keluar (adegan 6).
  const g = new THREE.Group();
  const drop = mesh(
    new THREE.SphereGeometry(0.5, 24, 18),
    new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.85 })
  );
  drop.position.set(0.3, 1.1, -1.8);
  g.add(drop);
  // kilau di dalam butiran
  const glint = mesh(new THREE.SphereGeometry(0.07, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffffff }));
  glint.position.set(0.18, 1.28, -1.45);
  g.add(glint);
  // seberkas cahaya putih dari matahari (barat, kanan-atas) ke butiran —
  // ujungnya MENYENTUH butiran (r1: berkas melayang di atas butiran).
  const beam = mesh(
    new THREE.BoxGeometry(0.09, 0.09, 2.4),
    new THREE.MeshBasicMaterial({ color: 0xfff8d0, transparent: true, opacity: 0.9 })
  );
  beam.position.set(1.1, 1.55, -1.2);
  beam.rotation.y = 0.93;
  beam.rotation.x = -0.42;
  g.add(beam);
  // kipas spektrum: 7 sinar tipis dari butiran ke bawah-kiri; merah
  // paling sedikit dibelokkan (paling mendatar), ungu paling banyak
  // (paling curam ke bawah).
  for (let i = 0; i < 7; i++) {
    const a = ((200 + i * 10) * Math.PI) / 180; // 200°..260° dari sumbu +x
    const ray = mesh(
      new THREE.BoxGeometry(0.07, 1.5, 0.03),
      new THREE.MeshBasicMaterial({ color: RAINBOW_COLORS[i], transparent: true, opacity: 0.95 })
    );
    const dirX = Math.cos(a), dirY = Math.sin(a);
    ray.position.set(0.3 + dirX * 0.85, 1.1 + dirY * 0.85, -1.8);
    ray.rotation.z = a - Math.PI / 2;
    g.add(ray);
  }
  return g;
}

function buildRicePlant(seed: number): THREE.Group {
  // satu rumpun padi muda: 9 helai daun hijau terang jenuh melengkung
  // (RUMPUT+DAUN 1 Des: 5 -> 9 helai, lebih tinggi, hijau RibutApaSih)
  // ATURAN 1 Des id 5: helai padi ikut bergoyang kena angin.
  const g = new THREE.Group();
  const leaves: { mesh: THREE.Object3D; baseRx: number; baseRz: number; phase: number }[] = [];
  g.userData.leaves = leaves;
  const greens = [0x3fae3a, 0x54c22e, 0x2f9e2e];
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2 + seed * 0.7;
    const leaf = outlined(new THREE.ConeGeometry(0.08, 0.68, 6), std(greens[(i + seed) % greens.length], 0.9), 1.03);
    leaf.position.set(Math.cos(a) * 0.1, 0.32, Math.sin(a) * 0.1);
    leaf.rotation.z = Math.cos(a) * 0.4;
    leaf.rotation.x = -Math.sin(a) * 0.4;
    g.add(leaf);
    leaves.push({ mesh: leaf, baseRx: -Math.sin(a) * 0.4, baseRz: Math.cos(a) * 0.4, phase: seed * 1.3 + i * 1.9 });
  }
  return g;
}

function buildSaung(): THREE.Group {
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
  // papan diagram sudut 42 derajat (adegan 7): 3,4 x 2,0 m, menghadap kamera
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

// ATURAN 1 Des id 4: tembok rumah desa diberi corak BATU BATA +
// gradasi (plester krem di atas susunan bata) — PRNG sendiri supaya
// urutan rnd() elemen lain tidak bergeser.
function brickTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    const rb = mulberry32(20261211);
    g.fillStyle = "#e8dcc0";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 32) {
      const off = (y / 32) % 2 ? 32 : 0;
      for (let x = -64; x < w; x += 64) {
        g.fillStyle = `rgba(${175 + rb() * 30},${120 + rb() * 25},${80 + rb() * 20},${0.14 + rb() * 0.1})`;
        g.fillRect(x + off + 2, y + 2, 60, 28);
      }
      g.fillStyle = "rgba(120,80,50,0.45)";
      g.fillRect(0, y, w, 3);
      for (let x = -64; x < w; x += 64) {
        g.fillRect(x + off, y, 3, 32);
      }
    }
    for (let i = 0; i < 30; i++) {
      const x = rb() * w, y = rb() * h, r = 14 + rb() * 40;
      g.fillStyle = `rgba(${150 + rb() * 30},${130 + rb() * 25},${95 + rb() * 20},${0.08 + rb() * 0.1})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.7, rb() * 3, 0, Math.PI * 2);
      g.fill();
    }
    const grad = g.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "rgba(255,244,220,0.10)");
    grad.addColorStop(1, "rgba(60,40,20,0.20)");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
  });
}

// ATURAN 1 Des id 4 + id 8: atap genteng diberi tekstur beralur
// (baris genteng + bayangan tiap baris + gradasi) — tidak lagi satu
// warna rata; warna terakota lebih jenuh (palet RibutApaSih).
function tileRoofTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    const rt = mulberry32(20261212);
    g.fillStyle = "#b84a28";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 32) {
      for (let x = 0; x < w; x += 32) {
        g.fillStyle = `rgba(${205 + rt() * 35},${95 + rt() * 25},${45 + rt() * 15},0.6)`;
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
    const grad = g.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "rgba(255,230,190,0.12)");
    grad.addColorStop(1, "rgba(60,20,10,0.18)");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
  });
}

function buildHouse(scale = 1): THREE.Group {
  // rumah desa: dinding krem + corak bata, atap genteng merah terakota
  // beralur (ATURAN 1 Des id 4), pintu + jendela
  const g = new THREE.Group();
  const walls = mesh(new THREE.BoxGeometry(3.2, 2.0, 2.6), new THREE.MeshStandardMaterial({ map: brickTexture(), roughness: 0.95 }));
  walls.position.y = 1.0;
  g.add(walls);
  const roofMat = new THREE.MeshStandardMaterial({ map: tileRoofTexture(), roughness: 0.9 });
  for (const s of [-1, 1]) {
    const slab = mesh(new THREE.BoxGeometry(3.8, 0.1, 1.7), roofMat);
    slab.position.set(0, 2.6, s * 0.65);
    slab.rotation.x = s * 0.55;
    g.add(slab);
  }
  const ridge = mesh(new THREE.BoxGeometry(3.8, 0.12, 0.2), std(0x8a3a1e, 0.9));
  ridge.position.set(0, 3.0, 0);
  g.add(ridge);
  const door = mesh(new THREE.BoxGeometry(0.7, 1.3, 0.06), std(0x5d4128, 0.9));
  door.position.set(-0.6, 0.65, 1.32);
  g.add(door);
  const win = mesh(new THREE.BoxGeometry(0.7, 0.7, 0.06), new THREE.MeshStandardMaterial({ color: 0xbfd8e8, roughness: 0.15 }));
  win.position.set(0.7, 1.2, 1.32);
  g.add(win);
  const winFrame = mesh(new THREE.BoxGeometry(0.8, 0.8, 0.04), std(0x8a6a42, 0.9));
  winFrame.position.set(0.7, 1.2, 1.31);
  g.add(winFrame);
  g.scale.setScalar(scale);
  return g;
}

function buildCoconutTree(seed: number): THREE.Group {
  const g = new THREE.Group();
  // ATURAN 1 Des id 5: pelepah ikut bergoyang kena angin.
  const fronds: { mesh: THREE.Object3D; baseRx: number; phase: number }[] = [];
  g.userData.fronds = fronds;
  const trunk = mesh(new THREE.CylinderGeometry(0.14, 0.22, 4.2, 10), std(0x6a4a2e, 1));
  trunk.position.y = 2.1;
  trunk.rotation.z = 0.06;
  g.add(trunk);
  for (let i = 0; i < 11; i++) {
    const a = (i / 11) * Math.PI * 2 + seed;
    const frond = outlined(new THREE.SphereGeometry(1, 12, 8), std(i % 2 ? 0x3fae3a : 0x2f9e2e, 0.9), 1.03);
    frond.scale.set(0.3, 0.06, 1.4);
    frond.position.set(Math.cos(a) * 0.95, 4.25 - (i % 2) * 0.12, Math.sin(a) * 0.95);
    frond.rotation.y = -a;
    frond.rotation.x = 0.45;
    g.add(frond);
    // ATURAN 1 Des id 9: tulang tengah pelepah (bentuk daun asli).
    const rib = mesh(new THREE.BoxGeometry(0.05, 0.02, 2.6), std(0x2f5a24, 0.9));
    rib.position.set(Math.cos(a) * 0.95, 4.27 - (i % 2) * 0.12, Math.sin(a) * 0.95);
    rib.rotation.y = -a;
    rib.rotation.x = 0.45;
    g.add(rib);
    fronds.push({ mesh: frond, baseRx: 0.45, phase: seed + i * 1.7 });
    fronds.push({ mesh: rib, baseRx: 0.45, phase: seed + i * 1.7 });
  }
  // ATURAN 1 Des id 14: kelapa LONJONG seperti buah asli (bukan bola
  // sempurna) — skala Y 1,3 + sedikit miring per butir.
  for (let i = 0; i < 3; i++) {
    const nut = mesh(new THREE.SphereGeometry(0.14, 10, 8), std(0x7a5a30, 0.9));
    nut.scale.set(1, 1.3, 1);
    nut.rotation.z = (i - 1) * 0.12;
    nut.position.set(0.2 - i * 0.2, 4.0, 0.15);
    g.add(nut);
  }
  return g;
}

function buildBanana(): THREE.Group {
  const g = new THREE.Group();
  const fronds: { mesh: THREE.Object3D; baseRx: number; phase: number }[] = [];
  g.userData.fronds = fronds;
  const trunk = mesh(new THREE.CylinderGeometry(0.16, 0.2, 2.2, 10), std(0x7a9a4a, 0.9));
  trunk.position.y = 1.1;
  g.add(trunk);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    const leaf = outlined(new THREE.SphereGeometry(1, 14, 10), std(i % 2 ? 0x54c22e : 0x3fae3a, 0.85), 1.03);
    leaf.scale.set(0.38, 0.05, 1.55);
    leaf.position.set(Math.cos(a) * 1.0, 2.45, Math.sin(a) * 1.0);
    leaf.rotation.y = -a;
    leaf.rotation.x = 0.55;
    g.add(leaf);
    // ATURAN 1 Des id 9: tulang tengah daun pisang (bentuk daun asli).
    const rib = mesh(new THREE.BoxGeometry(0.05, 0.02, 2.9), std(0x2f5a24, 0.9));
    rib.position.set(Math.cos(a) * 1.0, 2.47, Math.sin(a) * 1.0);
    rib.rotation.y = -a;
    rib.rotation.x = 0.55;
    g.add(rib);
    fronds.push({ mesh: leaf, baseRx: 0.55, phase: i * 2.1 });
    fronds.push({ mesh: rib, baseRx: 0.55, phase: i * 2.1 });
  }
  // ATURAN 1 Des id 14: tandan pisang — buah melengkung ke atas dari
  // tangkai, kuning kehijauan, seperti pisang asli (bukan bola/kotak).
  const stalk = mesh(new THREE.CylinderGeometry(0.03, 0.045, 0.32, 6), std(0x6a8a3a, 0.9));
  stalk.position.set(0, 2.08, 0);
  g.add(stalk);
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2 + 0.3;
    const fruit = mesh(new THREE.TorusGeometry(0.17, 0.05, 8, 12, 2.1), std(i % 2 ? 0xe8d840 : 0xd8c832, 0.9));
    fruit.position.set(Math.cos(a) * 0.2, 2.0, Math.sin(a) * 0.2);
    fruit.rotation.y = -a;
    fruit.rotation.z = -Math.PI / 2 - 0.35;
    g.add(fruit);
  }
  return g;
}

// ---------------------------------------------------------------- butiran air melayang
// Butiran air di udara setelah hujan: bola-bola KECIL (r 0,02-0,05) yang
// tersebar di volume udara — bukan gumpalan besar seperti gelembung sabun.
type DropParam = { x: number; y: number; z: number; r: number; phase: number };
function buildAirDrops(n: number, parent: THREE.Group, seed: number): { mesh: THREE.InstancedMesh; params: DropParam[] } {
  const geo = new THREE.SphereGeometry(1, 10, 8);
  const mat = new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.08, metalness: 0.1 });
  const m = new THREE.InstancedMesh(geo, mat, n);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const r = mulberry32(seed);
  const params: DropParam[] = [];
  for (let i = 0; i < n; i++) {
    params.push({
      x: -4 + r() * 7,
      y: 0.4 + r() * 3.8,
      z: -4.5 + r() * 3.5,
      r: 0.015 + r() * 0.015,
      phase: r() * Math.PI * 2,
    });
  }
  parent.add(m);
  return { mesh: m, params };
}

function buildGlints(n: number, parent: THREE.Group, seed: number, spread: { x: [number, number]; z: [number, number] }): { mesh: THREE.InstancedMesh; params: DropParam[] } {
  // kilau bintang kecil di atas sawah basah (spektakuler): lingkaran putih
  // yang berdenyut deterministik dari frame.
  const geo = new THREE.CircleGeometry(0.09, 12);
  const mat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.7, side: THREE.DoubleSide, depthWrite: false });
  const m = new THREE.InstancedMesh(geo, mat, n);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const r = mulberry32(seed);
  const params: DropParam[] = [];
  for (let i = 0; i < n; i++) {
    params.push({
      x: spread.x[0] + r() * (spread.x[1] - spread.x[0]),
      y: 0.06,
      z: spread.z[0] + r() * (spread.z[1] - spread.z[0]),
      r: 0.5 + r() * 0.5,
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
  emas: { bg: 0xf2c98f, hemi: 0xfff0d0, hemiGround: 0x5a4a30, hemiInt: 1.3, sun: 0xffdf90, sunInt: 1.7, amb: 0xc0a880, ambInt: 0.55, sunDisc: 0xfff3c0, sunDiscOp: 0.95 },
  cerah: { bg: 0x9fd4e8, hemi: 0xf2f8ff, hemiGround: 0x4a5a3a, hemiInt: 1.25, sun: 0xfff2d0, sunInt: 1.4, amb: 0x9ab0c0, ambInt: 0.5, sunDisc: 0xfffbe0, sunDiscOp: 0.95 },
  senja: { bg: 0xe8a860, hemi: 0xffe0b0, hemiGround: 0x5a4030, hemiInt: 1.35, sun: 0xffb060, sunInt: 1.9, amb: 0xb09070, ambInt: 0.55, sunDisc: 0xffe9a0, sunDiscOp: 1.0 },
  hangat: { bg: 0xf2d8a8, hemi: 0xfff4e0, hemiGround: 0x5a5a3a, hemiInt: 1.25, sun: 0xffe8b0, sunInt: 1.5, amb: 0xa8b0a0, ambInt: 0.5, sunDisc: 0xfff3c0, sunDiscOp: 0.9 },
};

// ATURAN 1 Des id 5 + id 7 + id 10: referensi elemen yang bergerak
// (rumput/padi/daun/awan bergoyang, riak air sawah, daun melayang).
type SwayRef = { mesh: THREE.Object3D; baseRx: number; phase: number };
type TuftRef = { mesh: THREE.Mesh; baseRz: number; phase: number };
type CloudRef = { mesh: THREE.Mesh; baseX: number; phase: number };
type RippleRef = { mesh: THREE.Mesh; phase: number; baseSx: number; baseSz: number };
type RiceLeafRef = { mesh: THREE.Object3D; baseRx: number; baseRz: number; phase: number };
type WindLeaf = { mesh: THREE.Mesh; x0: number; y0: number; z0: number; speed: number; phase: number };

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  sunDisc: THREE.Mesh;
  sunHalo: THREE.Mesh;
  rainbow: THREE.Group;
  ring: THREE.Group;
  hiddenCircle: THREE.Group;
  sign: THREE.Group;
  diagram: THREE.Group;
  prisma: THREE.Group;
  airDrops: ReturnType<typeof buildAirDrops>;
  glints: ReturnType<typeof buildGlints>;
  shadow: THREE.Group;
  cloudsLow: THREE.Group;
  tufts: TuftRef[];
  fronds: SwayRef[];
  cloudRefs: CloudRef[];
  riceLeaves: RiceLeafRef[];
  ripples: RippleRef[];
  windLeaves: WindLeaf[];
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xfff0d0, 0x5a4a30, 1.3);
  const sun = new THREE.DirectionalLight(0xffdf90, 1.7);
  sun.position.set(6, 4, 8); // matahari rendah di barat (+x, +z)
  const amb = new THREE.AmbientLight(0xc0a880, 0.55);
  root.add(hemi, sun, amb);
  // matahari sore rendah di barat — cakram putih-kuning TERANG + halo
  // (r1: cakram 0xffd970 nyaris sama dengan langit emas, tidak terbaca).
  // DoubleSide: adegan 4 shot 1 memandang dari timur (kamera di -z),
  // cakram FrontSide jadi TIDAK TERLIHAT dari belakang (r2: matahari
  // hilang total di f950).
  const sunDisc = mesh(
    new THREE.CircleGeometry(1.1, 32),
    new THREE.MeshBasicMaterial({ color: 0xfffbe0, transparent: true, opacity: 0.98, fog: false, side: THREE.DoubleSide })
  );
  sunDisc.position.set(6, 2.5, 11);
  root.add(sunDisc);
  const sunHalo = mesh(
    new THREE.CircleGeometry(2.4, 32),
    new THREE.MeshBasicMaterial({ color: 0xffe9a0, transparent: true, opacity: 0.35, fog: false, side: THREE.DoubleSide })
  );
  sunHalo.position.set(6, 2.5, 11.05);
  root.add(sunHalo);
  // awan tipis sore (timur, di sekitar pelangi) + 2 di barat
  // ATURAN 1 Des id 5: awan ikut hanyut pelan.
  const cloudRefs: CloudRef[] = [];
  for (const [x, y, z, s] of [[-7, 7.5, -12, 1.6], [-1, 8.5, -13, 2.0], [4, 7.0, -12.5, 1.4], [8, 8.0, -12, 1.8], [-4, 8.5, 8, 1.5], [5, 9.0, 9, 1.7]] as const) {
    const cloud = mesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.8, fog: false }));
    cloud.scale.set(s, s * 0.3, s * 0.6);
    cloud.position.set(x, y, z);
    root.add(cloud);
    cloudRefs.push({ mesh: cloud, baseX: x, phase: x * 0.7 });
  }
  // bukit hijau di kejauhan (bg timur)
  for (const [x, z, s, c] of [[-8, -13, 4.5, 0x6a8a5a], [2, -14, 5.5, 0x5a7a4e], [10, -13, 4.0, 0x6a8a5a]] as const) {
    const hill = mesh(new THREE.SphereGeometry(1, 20, 12), std(c, 1));
    hill.scale.set(s, s * 0.35, s * 0.5);
    hill.position.set(x, 0, z);
    root.add(hill);
  }

  // tanah sawah basah (fg) + genangan air berkilau
  const tex = sawahTexture();
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  const ground = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 }));
  ground.rotation.x = -Math.PI / 2;
  root.add(ground);
  // genangan air di sawah (bidang biru muda mengkilap) — ATURAN 1 Des
  // id 10: air BENING (opacity 0,75 -> 0,55) supaya rumpun padi yang
  // berdiri di dalam genangan terlihat; id 7: riak berlingkar.
  const ripples: RippleRef[] = [];
  for (const [x, z, w, d] of [[-2.5, -4.5, 2.4, 1.4], [1.8, -3.0, 2.0, 1.2], [-4.0, 1.5, 1.8, 1.0], [3.2, -1.5, 2.2, 1.3], [0.5, -7.0, 3.0, 1.6], [-1.0, 2.5, 1.6, 0.9]] as const) {
    const puddle = mesh(
      new THREE.PlaneGeometry(w, d),
      new THREE.MeshStandardMaterial({ color: 0x9fd4e8, roughness: 0.1, transparent: true, opacity: 0.55, depthWrite: false })
    );
    puddle.rotation.x = -Math.PI / 2;
    puddle.position.set(x, 0.02, z);
    root.add(puddle);
  }
  // riak di 2 genangan terbesar (yang dilewati rumpun padi)
  for (const [x, z, w, d] of [[0.5, -7.0, 3.0, 1.6], [-2.5, -4.5, 2.4, 1.4]] as const) {
    for (let k = 0; k < 2; k++) {
      const ring = mesh(new THREE.RingGeometry(0.85, 1.0, 24), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.4, depthWrite: false, side: THREE.DoubleSide }));
      ring.rotation.x = -Math.PI / 2;
      ring.position.set(x, 0.035, z);
      ring.scale.set(w / 2, d / 2, 1);
      root.add(ring);
      ripples.push({ mesh: ring, phase: k * 0.5 + x * 0.3, baseSx: w / 2, baseSz: d / 2 });
    }
  }
  // jalan setapak tanah di depan (fg)
  const path = mesh(new THREE.PlaneGeometry(2.2, 9), new THREE.MeshStandardMaterial({ color: 0x8a6a42, roughness: 1 }));
  path.rotation.x = -Math.PI / 2;
  path.position.set(-3.4, 0.015, 2.5);
  root.add(path);
  // pematang: 2 gundukan tanah panjang membatasi petak sawah
  // ATURAN 1 Des id 5: rumput pematang ikut bergoyang kena angin.
  const tufts: TuftRef[] = [];
  for (const x of [-3.8, 3.4]) {
    const ridge = mesh(new THREE.BoxGeometry(0.7, 0.25, 12), std(0x6a4a2e, 1));
    ridge.position.set(x, 0.12, 0);
    root.add(ridge);
    for (let i = 0; i < 16; i++) {
      const tuft = mesh(new THREE.ConeGeometry(0.08, 0.32, 6), std(i % 2 ? 0x3fae3a : 0x54c22e, 0.9));
      tuft.position.set(x + (rnd() - 0.5) * 0.4, 0.38, -5.5 + i * 0.72);
      root.add(tuft);
      tufts.push({ mesh: tuft, baseRz: 0, phase: x * 2 + i * 1.3 });
    }
  }
  // ---- rumpun padi di sawah (mg/bg): barisan di belakang pematang ----
  const riceLeaves: RiceLeafRef[] = [];
  for (let row = 0; row < 4; row++) {
    for (let i = 0; i < 9; i++) {
      const plant = buildRicePlant(row * 9 + i);
      plant.position.set(-6.5 + i * 1.6 + (row % 2 ? 0.8 : 0), 0, -5.5 - row * 1.3);
      root.add(plant);
      for (const l of ((plant.userData.leaves ?? []) as RiceLeafRef[])) riceLeaves.push(l);
    }
  }

  // ---- PELANGI: busur + cincin + lingkaran tersembunyi ----
  const rainbow = buildRainbowArc();
  root.add(rainbow);
  const ring = buildRainbowRing();
  root.add(ring);
  const hiddenCircle = buildHiddenCircle();
  root.add(hiddenCircle);

  // ---- bayangan kepala Laras (titik antisolar): bayangan jatuh ke timur
  // (ke arah pelangi), tepat di tengah busur — elips gelap memanjang +
  // lingkaran kepala di ujungnya. Posisi grup mengikuti Laras per adegan
  // (r1: bayangan diam di x -1,3 padahal Laras pindah ke x 0,2 di S11).
  const shadow = new THREE.Group();
  const shadowMat = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.22, depthWrite: false });
  const bodyShadow = mesh(new THREE.CircleGeometry(1, 24), shadowMat);
  bodyShadow.rotation.x = -Math.PI / 2;
  bodyShadow.scale.set(0.4, 1.2, 1);
  bodyShadow.position.set(0, 0.025, -2.2);
  shadow.add(bodyShadow);
  const headShadow = mesh(new THREE.CircleGeometry(0.32, 24), shadowMat);
  headShadow.rotation.x = -Math.PI / 2;
  headShadow.position.set(0, 0.03, -3.2);
  shadow.add(headShadow);
  root.add(shadow);

  // ---- awan rendah di bawah cincin pelangi (adegan 9, dari pesawat) ----
  const cloudsLow = new THREE.Group();
  for (const [x, y, z, s] of [[-5, 1.0, -11, 2.0], [-1, 1.4, -12, 2.4], [3, 0.9, -11, 1.8], [-3, 1.2, -9, 1.6], [5, 1.3, -12.5, 2.0]] as const) {
    const cloud = mesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.9, fog: false }));
    cloud.scale.set(s, s * 0.35, s * 0.6);
    cloud.position.set(x, y, z);
    cloudsLow.add(cloud);
    cloudRefs.push({ mesh: cloud, baseX: x, phase: x * 0.8 + 3 });
  }
  root.add(cloudsLow);

  // ---- butiran air melayang di udara (90 bola kecil tersebar) ----
  const airDrops = buildAirDrops(90, root, 51);
  // ---- kilau sawah basah (spektakuler adegan 10): 90 titik ----
  const glints = buildGlints(90, root, 52, { x: [-6, 4], z: [-6, 1] });

  // ---- prisma butiran hero (adegan 6) ----
  const prisma = buildPrisma();
  root.add(prisma);

  // ---- saung (bg kanan) + papan nama (kiri) + diagram (adegan 7) ----
  const saung = buildSaung();
  // r1: atap saung terpotong di tepi kanan shot wide -> geser kiri + mundur
  saung.position.set(2.6, 0, -6.5);
  saung.rotation.y = -0.25;
  root.add(saung);
  const sign = buildSign();
  // r1: papan terpotong di tepi kiri shot wide ("TEPI SAWAH" -> "PI
  // SAWAH") -> geser kanan + mundur supaya seluruh papan masuk frame
  sign.position.set(-2.0, 0, -4.2);
  sign.rotation.y = 0.15;
  root.add(sign);
  const diagram = buildDiagram();
  diagram.position.set(0, 0, -3.0);
  root.add(diagram);

  // ---- rumah desa (bg): 2 di timur + 1 di barat (latar adegan 4) ----
  const house1 = buildHouse(1);
  house1.position.set(-7.5, 0, -8);
  house1.rotation.y = 0.3;
  root.add(house1);
  const house2 = buildHouse(0.9);
  house2.position.set(7.5, 0, -6);
  house2.rotation.y = -0.3;
  root.add(house2);
  const house3 = buildHouse(0.85);
  house3.position.set(6.5, 0, 7);
  house3.rotation.y = -0.9;
  root.add(house3);

  // ---- pohon kelapa + pisang (bg) — pelepah/daun ikut bergoyang (id 5)
  const fronds: SwayRef[] = [];
  const collectFronds = (t: THREE.Group) => {
    for (const r of ((t.userData.fronds ?? []) as SwayRef[])) fronds.push(r);
  };
  const coco1 = buildCoconutTree(1);
  coco1.position.set(-6.5, 0, -4.0);
  root.add(coco1);
  collectFronds(coco1);
  const coco2 = buildCoconutTree(3);
  coco2.position.set(6.8, 0, -3.0);
  root.add(coco2);
  collectFronds(coco2);
  const banana = buildBanana();
  banana.position.set(-5.6, 0, 1.0);
  root.add(banana);
  collectFronds(banana);
  const banana2 = buildBanana();
  banana2.position.set(5.8, 0, 1.5);
  banana2.scale.setScalar(0.85);
  root.add(banana2);
  collectFronds(banana2);
  // semak + rumput liar (fg/mg) — RUMPUT+DAUN 1 Des: semak dirimbunkan
  // (bola utama lebih besar + 2 bola satelit), rumput fg 14 -> 30 helai,
  // hijau terang jenuh (palet RibutApaSih)
  for (const [x, z, s, c] of [[-4.8, -2.0, 0.6, 0x3fae3a], [4.9, -2.2, 0.65, 0x2f9e2e], [-5.4, 3.0, 0.5, 0x54c22e], [5.2, 3.2, 0.55, 0x3fae3a]] as const) {
    const bush = outlined(new THREE.SphereGeometry(s * 1.3, 16, 12), std(c, 0.9), 1.04);
    bush.position.set(x, s * 1.3 * 0.55, z);
    root.add(bush);
    for (const [dx, dz, rs] of [[0.55, 0.2, 0.55], [-0.5, -0.25, 0.5]] as const) {
      const sat = outlined(new THREE.SphereGeometry(s * rs, 14, 10), std(c, 0.9), 1.04);
      sat.position.set(x + dx * s, s * 0.5, z + dz * s);
      root.add(sat);
    }
  }
  for (let i = 0; i < 30; i++) {
    const gx = -6 + rnd() * 12;
    const gz = 2.0 + rnd() * 3.2;
    const tuft = mesh(new THREE.ConeGeometry(0.08, 0.34, 6), std(i % 2 ? 0x3fae3a : 0x54c22e, 0.9));
    tuft.position.set(gx, 0.17, gz);
    root.add(tuft);
    tufts.push({ mesh: tuft, baseRz: 0, phase: gx * 1.3 + gz });
  }
  // ATURAN 1 Des id 7: efek pergerakan angin — daun kering melayang
  // menyilang sawah (PRNG terpisah supaya urutan rnd() tak bergeser).
  const windLeaves: WindLeaf[] = [];
  const rndWind = mulberry32(20261213);
  const leafCols = [0xc8b25a, 0x8a9a3a, 0xd8a03a];
  for (let i = 0; i < 8; i++) {
    const leaf = mesh(new THREE.SphereGeometry(0.09, 8, 6), std(leafCols[i % leafCols.length], 0.9));
    leaf.scale.set(1.4, 0.25, 0.9);
    const x0 = -10 + rndWind() * 20;
    const y0 = 0.8 + rndWind() * 1.6;
    const z0 = -2 + rndWind() * 6;
    leaf.position.set(x0, y0, z0);
    root.add(leaf);
    windLeaves.push({ mesh: leaf, x0, y0, z0, speed: 0.7 + rndWind() * 0.6, phase: rndWind() * 6 });
  }

  return { root, hemi, sun, amb, sunDisc, sunHalo, rainbow, ring, hiddenCircle, sign, diagram, prisma, airDrops, glints, shadow, cloudsLow, tufts, fronds, cloudRefs, riceLeaves, ripples, windLeaves };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xf2c98f);
  private laras: RianChar;
  private joyo: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;
  private dummy = new THREE.Object3D();

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);
    this.laras = new RianChar(LARAS_OUTFIT, 7);
    this.joyo = new RianChar(JOYO_OUTFIT, 13);
    root.add(this.laras.group, this.joyo.group);
    // kepang dua Laras: dua jalinan rambut gelap di sisi kepala (anak dari
    // grup karakter, ikut menghadap kamera; simetris kiri-kanan).
    // r1: kepang terlalu tebal/panjang, terbaca seperti panel hitam +
    // anting kuning -> lebih tipis, lebih pendek, miring ke luar.
    for (const s of [-1, 1]) {
      const braid = new THREE.Group();
      const strand = mesh(new THREE.CylinderGeometry(0.028, 0.022, 0.3, 8), std(0x1a1512, 0.9));
      strand.position.y = -0.15;
      braid.add(strand);
      const tip = mesh(new THREE.SphereGeometry(0.04, 8, 6), std(0xf2c230, 0.9));
      tip.position.y = -0.32;
      braid.add(tip);
      braid.position.set(s * 0.27, 1.32, 0);
      braid.rotation.z = s * 0.15;
      this.laras.group.add(braid);
    }
    // pita pinggang Laras (ATURAN 1 Des id 12: motif pada pakaian):
    // gaun (dress) tidak punya kanal sash/kancing di toon.ts (hanya
    // untuk non-dress), jadi pitanya dibuat sebagai pita 3D di grup
    // karakter — ikut menghadap kamera bersama kartu karakter.
    const ribbon = new THREE.Group();
    const band = mesh(new THREE.BoxGeometry(0.6, 0.07, 0.04), std(0xe85a7a, 0.8));
    ribbon.add(band);
    for (const s of [-1, 1]) {
      const bow = mesh(new THREE.SphereGeometry(0.06, 10, 8), std(0xe85a7a, 0.8));
      bow.scale.set(1.4, 0.7, 0.5);
      bow.position.set(s * 0.07, 0, 0.02);
      ribbon.add(bow);
    }
    const knot = mesh(new THREE.SphereGeometry(0.035, 8, 6), std(0xc2185b, 0.8));
    knot.position.set(0, 0, 0.03);
    ribbon.add(knot);
    ribbon.position.set(0, 0.62, 0.03);
    this.laras.group.add(ribbon);
    // topi petani Kakek Joyo: kerucut jerami lebar + tepian — anak dari
    // grup karakter (pola Dec04_0700 Pak Jono), ikut menghadap kamera
    // (simetris).
    const topi = new THREE.Group();
    const cone = mesh(new THREE.ConeGeometry(0.42, 0.2, 20), std(0xd8b25a, 0.9));
    cone.position.y = 0.1;
    topi.add(cone);
    const rim = mesh(new THREE.CylinderGeometry(0.43, 0.43, 0.03, 20), std(0xb8923f, 0.9));
    rim.position.y = 0.0;
    topi.add(rim);
    const knob = mesh(new THREE.SphereGeometry(0.045, 10, 8), std(0x8a6a2a, 0.9));
    knob.position.y = 0.21;
    topi.add(knob);
    topi.position.y = 1.68; // puncak kepala (RIAN_HEAD_Y 1,44 + radius ~0,26)
    this.joyo.group.add(topi);
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "laras": return this.laras;
      case "joyo": return this.joyo;
      default: return null;
    }
  }

  private setLight(kind: string) {
    const W = this.dunia;
    const A = LIGHTS[kind] ?? LIGHTS.emas;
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
    this.setLight(scene.light);
    const W = this.dunia;
    // posisi matahari per adegan: sore rendah di barat (default); pagi
    // cerah tinggi di timur (adegan 2); tepat di belakang Laras (adegan
    // 4); tengah hari TINGGI di shot 4-5 adegan 5 ("matahari sedang
    // tinggi-tingginya"); senja rendah + besar (adegan 10).
    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const setSun = (x: number, y: number, z: number, s: number) => {
      W.sunDisc.position.set(x, y, z);
      W.sunDisc.scale.setScalar(s);
      W.sunHalo.position.set(x, y, z + 0.05);
      W.sunHalo.scale.setScalar(s);
    };
    if (sceneId === 2) {
      // r2: matahari pagi setengah terpotong di tepi kanan shot langit
      // kosong (f730) -> geser ke x 3,5 supaya cakram utuh di frame.
      setSun(3.5, 7, -12, 1);
    } else if (sceneId === 4) {
      setSun(0.5, 2.0, 12, 1.5);
    } else if (sceneId === 5 && shotIdx >= 3) {
      setSun(0, 9, -8, 1);
    } else if (sceneId === 9) {
      setSun(7, 9, -12, 1);
    } else if (sceneId === 10) {
      setSun(7, 1.8, 11, 1.6);
    } else {
      setSun(6, 2.5, 11, 1);
    }
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // driveCam DULU, baru karakter: faceCamera memakai cam.position.
    driveCam(cam, plan, t, f, KICKS);

    for (const c of [this.laras, this.joyo]) c.group.visible = false;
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

    // ---- PELANGI ----
    // busur: semua adegan sore KECUALI kilas balik pagi (2, tanpa pelangi),
    // close-up prisma (6), adegan pesawat (9, cincin saja), dan shot
    // tengah hari adegan 5 (shotIdx >= 3 — "pelangi tidak pernah muncul
    // di tengah hari"; r1: pelangi masih terlihat di shot matahari tinggi).
    const showArc = [1, 3, 4, 7, 8, 10, 11].includes(sceneId) || (sceneId === 5 && shotIdx < 3);
    W.rainbow.visible = showArc;
    W.ring.visible = sceneId === 9;
    W.hiddenCircle.visible = sceneId === 8;
    W.cloudsLow.visible = sceneId === 9;
    // bayangan kepala (titik antisolar): hanya saat matahari rendah di
    // barat — tidak di pagi cerah (2) dan tidak dari pesawat (9).
    // Posisi mengikuti Laras (x, z) di adegan itu.
    W.shadow.visible = [1, 3, 4, 5, 6, 7, 8, 10, 11].includes(sceneId);
    const larasSpec = scene.chars.find((c) => c.key === "laras");
    if (larasSpec) W.shadow.position.set(larasSpec.x, 0, larasSpec.z ?? -0.15);

    // ---- BUTIRAN AIR MELAYANG (adegan 1, 4, 5, 10) ----
    // kecil, tersebar, melayang pelan (drift deterministik dari frame).
    const ad = W.airDrops;
    const showDrops = [1, 4, 5, 10].includes(sceneId);
    ad.mesh.visible = showDrops;
    if (showDrops) {
      for (let i = 0; i < ad.params.length; i++) {
        const p = ad.params[i];
        this.dummy.position.set(
          p.x + Math.sin(f * 0.013 + p.phase * 2) * 0.08,
          p.y + Math.sin(f * 0.02 + p.phase) * 0.06,
          p.z
        );
        this.dummy.rotation.set(0, 0, 0);
        this.dummy.scale.setScalar(p.r);
        this.dummy.updateMatrix();
        ad.mesh.setMatrixAt(i, this.dummy.matrix);
      }
      ad.mesh.instanceMatrix.needsUpdate = true;
    }

    // ---- KILAU SAWAH BASAH (spektakuler adegan 10): denyut dari frame ----
    // lingkaran MENGHADAP kamera (r1: lingkaran datar di tanah nyaris tak
    // terlihat dari kamera rendah — dilihat dari samping jadi garis).
    const gl = W.glints;
    const showGlints = sceneId === 10;
    gl.mesh.visible = showGlints;
    if (showGlints) {
      for (let i = 0; i < gl.params.length; i++) {
        const p = gl.params[i];
        const pulse = Math.max(0, Math.sin(f * 0.18 + p.phase));
        this.dummy.position.set(p.x, 0.08, p.z);
        this.dummy.rotation.set(0, 0, 0);
        // r2: kilau terlalu besar di close-up (f2800: cakram putih seperti
        // batu) -> skala dikecilkan (maks 0,42) supaya terbaca sebagai
        // kilau/percik cahaya, bukan batu putih.
        this.dummy.scale.setScalar(0.12 + pulse * p.r * 0.3);
        this.dummy.updateMatrix();
        gl.mesh.setMatrixAt(i, this.dummy.matrix);
      }
      gl.mesh.instanceMatrix.needsUpdate = true;
    }

    // ---- ANGIN (ATURAN 1 Des id 5 + id 7): rumput, padi, daun dan
    // awan bergerak — hembusan beramplop, goyang kecil dan tegas.
    // Riak genangan sawah membesar + memudar berulang (id 7 + id 10).
    const gust = 0.6 + 0.4 * Math.sin(f * 0.006);
    for (const t of W.tufts) t.mesh.rotation.z = t.baseRz + 0.09 * gust * Math.sin(f * 0.11 + t.phase);
    for (const fr of W.fronds) fr.mesh.rotation.x = fr.baseRx + 0.05 * gust * Math.sin(f * 0.09 + fr.phase);
    for (const rl of W.riceLeaves) {
      rl.mesh.rotation.z = rl.baseRz + 0.06 * gust * Math.sin(f * 0.1 + rl.phase);
      rl.mesh.rotation.x = rl.baseRx + 0.06 * gust * Math.cos(f * 0.09 + rl.phase);
    }
    for (const c of W.cloudRefs) c.mesh.position.x = c.baseX + 0.9 * Math.sin(f * 0.002 + c.phase);
    for (const r of W.ripples) {
      const k = (((f * 0.02 + r.phase) % 1) + 1) % 1;
      const s = 0.3 + 0.7 * k;
      r.mesh.scale.set(r.baseSx * s, r.baseSz * s, 1);
      (r.mesh.material as THREE.MeshBasicMaterial).opacity = 0.45 * (1 - k);
    }
    for (const l of W.windLeaves) {
      const x = -10 + ((((l.x0 + 10 + f * 0.045 * l.speed) % 20) + 20) % 20);
      l.mesh.position.set(x, l.y0 + 0.35 * Math.sin(f * 0.05 + l.phase), l.z0);
      l.mesh.rotation.z = f * 0.02 * l.speed + l.phase;
    }

    // ---- props per adegan ----
    W.sign.visible = scene.prop === "papan";
    W.diagram.visible = scene.prop === "diagram";
    W.prisma.visible = scene.prop === "prisma";

    void this.lastScene;
    this.lastScene = sceneId;
    void TOTAL;
  }
}
