// Dec02_1900 — Batu Apung di Kali Jernih.
// DUA DUNIA dalam satu scene graph (offset sumbu x): sungai Kali Jernih
// (x=0, S1-S5) dan halaman/rumah Mbah Harjo (x=48, S6-S10).
// STYLE (panduan-gaya-ributapasih.md):
//   - Karakter manusia: flat 2D cutout RianChar (kepala bulat SANGAT besar,
//     badan kecil, mata titik, outline hitam TEBAL, warna flat hangat,
//     mulut TERTUTUP (tanpa lip-sync).
//   - Lingkungan lebih realistis bertekstur: air sungai bergradasi,
//     batu kali, kayu, ember seng, rak kamar, gunung berapi ber-lava.
//   - Seeded PRNG mulberry32 (seed 20261202) — JANGAN pakai Math.random()
//     tanpa seed di mana pun (anti-kedip, terbukti 28 Nov 2026).
//   - Gerakan pose-to-pose tegas dan cepat, tahan di pose akhir —
//     HINDARI sway/drift sinus lambat (aturan pengguna 28 Nov 2026).
//     (Pengecualian: batu apung yang mengapung MAY bobot pelan 0,015 m —
//     itu objek mengapung, bukan karakter.)
// PROP UTAMA: BATU APUNG PUTIH BERPORI — satu hero prop yang dipindah
// per adegan (mengapung di sungai -> ditekan -> timbangan -> ember ->
// dasar gunung -> rak kamar). Pori-pori dari tekstur kanvas seeded.
import * as THREE from "three";
import { STORY, FPS, SCENE_STARTS, SCENE_FRAMES, TOTAL } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";
import { type Outfit } from "../rian/toon";

export const BUTINI_FPS = FPS;
export const BUTINI_SCENE_FRAMES = SCENE_FRAMES;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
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

function grassTexture(base = "#5a7a3a"): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = base;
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

function barkTexture(): THREE.CanvasTexture {
  return canvasTex(256, 512, (g, w, h) => {
    g.fillStyle = "#6a5138";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 22) {
      g.fillStyle = "rgba(40,26,14,0.55)";
      g.fillRect(0, y, w, 5);
      g.fillStyle = "rgba(140,105,70,0.5)";
      g.fillRect(0, y + 5, w, 3);
    }
    for (let i = 0; i < 60; i++) {
      g.fillStyle = `rgba(30,20,10,${0.15 + rnd() * 0.25})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 6 + rnd() * 14);
    }
  });
}

// Air sungai: gradasi biru jernih (terang di tengah, lebih dalam di tepi)
// + garis-garis arus tipis.
function waterTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    const grad = g.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "#5a9ab8");
    grad.addColorStop(0.5, "#7fb8d0");
    grad.addColorStop(1, "#4a8aa8");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) {
      g.strokeStyle = `rgba(255,255,255,${0.12 + rnd() * 0.2})`;
      g.lineWidth = 1 + rnd() * 2;
      const y = rnd() * h;
      g.beginPath();
      g.moveTo(rnd() * w * 0.4, y);
      g.lineTo(w * 0.5 + rnd() * w * 0.5, y + (rnd() - 0.5) * 8);
      g.stroke();
    }
    for (let i = 0; i < 40; i++) {
      g.fillStyle = `rgba(20,60,90,${0.08 + rnd() * 0.12})`;
      g.beginPath();
      g.ellipse(rnd() * w, rnd() * h, 8 + rnd() * 26, 3 + rnd() * 6, 0, 0, Math.PI * 2);
      g.fill();
    }
  });
}

// Batu apung: putih gading + pori-pori gelap (lubang-lubang kecil seperti
// spons). Pori besar = lubang dalam, pori kecil = bintik permukaan.
function pumiceTexture(poreScale = 1): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#f2ede2";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 260 * poreScale; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = (2 + rnd() * 9) * poreScale;
      g.fillStyle = `rgba(${70 + rnd() * 40},${60 + rnd() * 30},${50 + rnd() * 25},${0.35 + rnd() * 0.4})`;
      g.beginPath();
      g.ellipse(x, y, r, r * (0.6 + rnd() * 0.5), rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 60 * poreScale; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = (6 + rnd() * 12) * poreScale;
      g.fillStyle = `rgba(40,32,24,${0.5 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.7, rnd() * 3, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = "rgba(255,255,255,0.35)";
      g.beginPath();
      g.ellipse(x - r * 0.3, y - r * 0.35, r * 0.45, r * 0.3, 0, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 500; i++) {
      g.fillStyle = `rgba(180,165,140,${0.2 + rnd() * 0.25})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 3);
    }
  });
}

// Papan nama rumah (aturan TEKS JELAS, pengguna 28 Nov 2026): teks putih
// tebal, harus TERBACA di shot wide.
function houseSignTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = "#2e6b34";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 8;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.textBaseline = "middle";
    // 76px: "RUMAH MBAH HARJO" 16 karakter x ~0,72 em = ~875 px < 1024 —
    // di 92px teksnya ~1060 px dan huruf R/O terpotong di tepi papan
    // (still f1560 ronde 2).
    g.font = "900 76px 'DejaVu Sans', sans-serif";
    g.fillText("RUMAH MBAH HARJO", w / 2, h / 2 + 4);
  });
}

// Papan diagram massa jenis: dua batang — BATU APUNG 0,5 (pendek) vs AIR 1,0.
function diagramTexture(): THREE.CanvasTexture {
  return canvasTex(832, 512, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5a3a22";
    g.lineWidth = 10;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#2a2a2a";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 72px 'DejaVu Sans', sans-serif";
    g.fillText("MASSA JENIS", w / 2, 70);
    // baris 1: batu apung (bar pendek, oranye)
    g.textAlign = "left";
    g.font = "900 56px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#2a2a2a";
    g.fillText("BATU APUNG", 60, 190);
    g.fillStyle = "#e07a28";
    g.fillRect(60, 225, 210, 64);
    g.strokeStyle = "#2a2a2a";
    g.lineWidth = 5;
    g.strokeRect(60, 225, 210, 64);
    g.fillStyle = "#c0353a";
    g.font = "900 64px 'DejaVu Sans', sans-serif";
    g.fillText("0,5", 300, 258);
    // baris 2: air (bar panjang, biru)
    g.fillStyle = "#2a2a2a";
    g.font = "900 56px 'DejaVu Sans', sans-serif";
    g.fillText("AIR", 60, 370);
    g.fillStyle = "#3a7ab8";
    g.fillRect(60, 405, 420, 64);
    g.strokeStyle = "#2a2a2a";
    g.lineWidth = 5;
    g.strokeRect(60, 405, 420, 64);
    g.fillStyle = "#2a5a8a";
    g.font = "900 64px 'DejaVu Sans', sans-serif";
    g.fillText("1,0", 510, 438);
  });
}

// Peta lautan: laut biru + ombak + Krakatau + batu apung hanyut.
function oceanTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 576, (g, w, h) => {
    const grad = g.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "#2a6a9a");
    grad.addColorStop(1, "#7fb8d8");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "rgba(255,255,255,0.75)";
    g.lineWidth = 7;
    for (let i = 0; i < 6; i++) {
      const y = 150 + i * 62;
      g.beginPath();
      for (let x = 0; x <= w; x += 16) {
        const yy = y + Math.sin(x * 0.02 + i * 1.7) * 12;
        if (x === 0) g.moveTo(x, yy); else g.lineTo(x, yy);
      }
      g.stroke();
    }
    // Krakatau: gunung kecil + asap di kiri atas
    g.fillStyle = "#4a3a30";
    g.beginPath();
    g.moveTo(90, 210); g.lineTo(170, 90); g.lineTo(250, 210); g.closePath();
    g.fill();
    g.fillStyle = "#c0353a";
    g.beginPath();
    g.moveTo(152, 122); g.lineTo(170, 90); g.lineTo(188, 122); g.closePath();
    g.fill();
    g.fillStyle = "rgba(240,240,240,0.9)";
    g.beginPath();
    g.ellipse(170, 70, 34, 16, 0, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.font = "900 64px 'DejaVu Sans', sans-serif";
    g.fillText("LAUTAN", w / 2, 80);
    g.font = "900 52px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffd21f";
    g.fillText("KRAKATAU", 170, 268);
    // batu apung hanyut: titik-titik putih berpori di laut
    for (let i = 0; i < 26; i++) {
      const x = 330 + rnd() * (w - 380);
      const y = 300 + rnd() * (h - 340);
      g.fillStyle = "#f2ede2";
      g.beginPath();
      g.ellipse(x, y, 12 + rnd() * 10, 8 + rnd() * 6, 0, 0, Math.PI * 2);
      g.fill();
      g.strokeStyle = "#2a2a2a";
      g.lineWidth = 3;
      g.stroke();
    }
    // panah hanyut
    g.strokeStyle = "#ffffff";
    g.lineWidth = 8;
    g.beginPath();
    g.moveTo(360, 520); g.lineTo(880, 520);
    g.stroke();
    g.fillStyle = "#ffffff";
    g.beginPath();
    g.moveTo(880, 520); g.lineTo(840, 500); g.lineTo(840, 540); g.closePath();
    g.fill();
  });
}

// Tekstur gunung berapi: batu gelap + retakan lava oranye di dekat puncak.
function volcanoTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#5a4a42";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 300; i++) {
      g.fillStyle = `rgba(${30 + rnd() * 40},${25 + rnd() * 30},${20 + rnd() * 25},${0.2 + rnd() * 0.3})`;
      g.fillRect(rnd() * w, rnd() * h, 3 + rnd() * 8, 3 + rnd() * 8);
    }
    for (let i = 0; i < 12; i++) {
      const x = rnd() * w;
      g.strokeStyle = `rgba(255,${90 + rnd() * 60},20,${0.55 + rnd() * 0.35})`;
      g.lineWidth = 3 + rnd() * 5;
      g.beginPath();
      g.moveTo(x, 0);
      g.lineTo(x + (rnd() - 0.5) * 60, 120 + rnd() * 160);
      g.stroke();
    }
  });
}

// ---------------------------------------------------------------- characters
// MBAH HARJO: kakek, peci hitam, baju putih, kumis putih, badan agak tambun.
// GILANG: anak 10 tahun, kaos merah, rambut hitam — skala grup 0,72.
const MBAH_OUTFIT: Outfit = { jacket: "#f4f1ea", pants: "#4a4a52", boots: "#4a3426", hat: "cap", cap: "#1a1a1a", moustache: "#e8e0d0", build: "stout" };
const GILANG_OUTFIT: Outfit = { jacket: "#d8402e", pants: "#3b5b9a", boots: "#f4f1ea", hat: "hair", hair: "#1a1512" };
const SEED: Record<string, number> = { mbah: 7, gilang: 11 };
// Kick 7 frame di momen twist: awal beat 7 (64,96 dtk, kata BATU APUNG).
const KICKS: Kick[] = [[64.96, 0.6]];

// ---------------------------------------------------------------- props
function buildRainTree(seed: number): THREE.Group {
  const g = new THREE.Group();
  const trunk = outlined(new THREE.CylinderGeometry(0.18, 0.28, 2.8, 10), std(0x5d4128), 1.08);
  trunk.position.y = 1.4;
  g.add(trunk);
  const greens = [0x2f6b2f, 0x3a7a35, 0x27632b];
  const blobs: [number, number, number, number][] = [
    [0, 3.6, 0, 1.25], [-0.9, 3.1, 0.2, 0.85], [0.9, 3.2, -0.2, 0.9],
    [0.1, 4.3, 0, 0.8], [-0.4, 3.9, 0.5, 0.7],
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

function buildFern(): THREE.Group {
  const g = new THREE.Group();
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    const leaf = mesh(new THREE.ConeGeometry(0.2, 0.9, 6), std(i % 2 ? 0x3a7a35 : 0x4a8a44, 0.9));
    leaf.scale.set(1, 1, 0.18);
    leaf.position.set(Math.cos(a) * 0.24, 0.38, Math.sin(a) * 0.24);
    leaf.rotation.z = Math.cos(a) * 0.7;
    leaf.rotation.x = -Math.sin(a) * 0.7;
    g.add(leaf);
  }
  return g;
}

// Batu apung hero: bola putih berpori (tekstur pori seeded), outline hitam.
function buildPumice(): THREE.Group {
  const g = new THREE.Group();
  const rock = outlined(
    new THREE.SphereGeometry(0.32, 22, 16),
    new THREE.MeshStandardMaterial({ map: pumiceTexture(1), roughness: 1 }),
    1.04,
  );
  rock.scale.set(1.25, 0.85, 1.0);
  g.add(rock);
  return g;
}

// Bongkahan besar (S4): batu apung terbelah — pori-pori besar terlihat.
function buildChunk(): THREE.Group {
  const g = new THREE.Group();
  const base = mesh(new THREE.CylinderGeometry(0.72, 0.8, 0.14, 18), std(0x8a7a6a, 1));
  base.position.y = 0.07;
  g.add(base);
  const rock = outlined(
    new THREE.SphereGeometry(0.55, 24, 18),
    new THREE.MeshStandardMaterial({ map: pumiceTexture(1.8), roughness: 1 }),
    1.03,
  );
  rock.scale.set(1.35, 0.8, 1.0);
  rock.position.y = 0.44;
  g.add(rock);
  // serpihan kecil di samping (hasil pecahan)
  const shard = outlined(
    new THREE.SphereGeometry(0.18, 14, 10),
    new THREE.MeshStandardMaterial({ map: pumiceTexture(1.4), roughness: 1 }),
    1.04,
  );
  shard.scale.set(1.4, 0.6, 1.0);
  shard.position.set(0.85, 0.16, 0.25);
  shard.rotation.y = 0.7;
  g.add(shard);
  return g;
}

// Neraca / timbangan (S5): tiang + balok miring (sisi batu putih NAIK =
// lebih ringan) + dua piringan. Batu putih diletakkan hero prop; batu
// biasa (abu-abu, lebih besar) menempel di piringan kanan.
function buildNeraca(): THREE.Group {
  const g = new THREE.Group();
  const post = mesh(new THREE.CylinderGeometry(0.06, 0.09, 1.3, 10), std(0x5d4128));
  post.position.y = 0.65;
  g.add(post);
  const foot = mesh(new THREE.CylinderGeometry(0.22, 0.26, 0.08, 12), std(0x4a2e18));
  foot.position.y = 0.04;
  g.add(foot);
  // balok miring: kiri naik (batu putih lebih ringan), kanan turun
  const beam = mesh(new THREE.BoxGeometry(1.7, 0.07, 0.07), std(0x6b4a2f));
  beam.position.y = 1.3;
  beam.rotation.z = -0.18;
  g.add(beam);
  const panL: [number, number] = [-0.79, 1.09];
  const panR: [number, number] = [0.79, 0.81];
  for (const [px, py] of [panL, panR]) {
    const topY = 1.3 + (px < 0 ? 0.14 : -0.14);
    const str = mesh(new THREE.CylinderGeometry(0.012, 0.012, topY - py, 6), std(0x2a2a2a, 0.8));
    str.position.set(px, (topY + py) / 2, 0);
    g.add(str);
    const pan = mesh(new THREE.CylinderGeometry(0.24, 0.18, 0.04, 16), std(0xb8a888, 0.6));
    pan.position.set(px, py, 0);
    g.add(pan);
  }
  // batu biasa (abu-abu) di piringan kanan — lebih rendah = lebih berat
  const grey = outlined(new THREE.SphereGeometry(0.26, 18, 12), std(0x8a8580, 1), 1.04);
  grey.scale.set(1.25, 0.85, 1.0);
  grey.position.set(panR[0], panR[1] + 0.26, 0);
  g.add(grey);
  return g;
}

// Ember seng (S6, S8): badan seng + bibir + air di dalam + gagang.
function buildEmber(): THREE.Group {
  const g = new THREE.Group();
  const body = mesh(
    new THREE.CylinderGeometry(0.42, 0.36, 0.6, 20),
    new THREE.MeshStandardMaterial({ color: 0x9aa0a4, roughness: 0.45, metalness: 0.4 }),
  );
  body.position.y = 0.3;
  g.add(body);
  const rim = mesh(new THREE.TorusGeometry(0.42, 0.025, 8, 24), std(0x7a8088, 0.5));
  rim.rotation.x = Math.PI / 2;
  rim.position.y = 0.6;
  g.add(rim);
  // gagang ember: setengah lingkaran menghadap kamera (bidang XY) —
  // diputar 90 deg (bidang ZY) ia terbaca seperti antena vertikal dari
  // depan (still f1560 ronde 2).
  const handle = mesh(new THREE.TorusGeometry(0.38, 0.025, 8, 24, Math.PI), std(0x6a7078, 0.5));
  handle.position.y = 0.6;
  g.add(handle);
  return g;
}

// Gunung berapi (S7): kerucut batu + kawah lava + 3 aliran lava di lereng
// + gelembung gas (bola batu apung kecil di aliran lava) + asap.
function buildVolcano(): {
  group: THREE.Group;
  bubbles: THREE.Mesh[];
  smoke: THREE.Mesh[];
  smokeBase: number[];
} {
  const group = new THREE.Group();
  const cone = mesh(
    new THREE.ConeGeometry(4.5, 5.5, 24),
    new THREE.MeshStandardMaterial({ map: volcanoTexture(), roughness: 1 }),
  );
  cone.position.y = 2.75;
  group.add(cone);
  const crater = mesh(
    new THREE.CircleGeometry(0.5, 20),
    new THREE.MeshBasicMaterial({ color: 0xff6a1a }),
  );
  crater.rotation.x = -Math.PI / 2;
  crater.position.y = 5.51;
  group.add(crater);
  const lavaMat = new THREE.MeshStandardMaterial({ color: 0xd84a00, emissive: 0xff5a00, emissiveIntensity: 0.8, roughness: 0.6 });
  const up = new THREE.Vector3(0, 1, 0);
  const ribbons: [number, number][] = [[0.4, 0.2], [2.4, -0.6], [4.4, 0.9]];
  for (const [ang, len] of ribbons) {
    const rim = new THREE.Vector3(Math.cos(ang) * 0.45, 5.35, Math.sin(ang) * 0.45);
    const base = new THREE.Vector3(Math.cos(ang) * 3.6, 0.35, Math.sin(ang) * 3.6);
    const dir = new THREE.Vector3().subVectors(base, rim);
    const L = dir.length();
    const bar = mesh(new THREE.BoxGeometry(0.5, L, 0.1), lavaMat);
    bar.position.copy(rim).addScaledVector(dir, 0.5);
    bar.quaternion.setFromUnitVectors(up, dir.clone().normalize());
    void len;
    group.add(bar);
  }
  // gelembung gas terperangkap: bola-bola batu apung kecil di aliran lava
  const bubbles: THREE.Mesh[] = [];
  const bubblePos: [number, number, number][] = [
    [1.2, 4.0, 0.5], [2.2, 2.6, -0.9], [3.1, 1.4, 0.7],
    [-1.6, 3.4, 1.1], [-2.6, 2.0, -0.6], [0.6, 3.0, -2.4],
  ];
  for (const [x, y, z] of bubblePos) {
    const b = mesh(
      new THREE.SphereGeometry(0.14, 12, 10),
      new THREE.MeshStandardMaterial({ map: pumiceTexture(1), roughness: 1 }),
    );
    b.position.set(x, y, z);
    group.add(b);
    bubbles.push(b);
  }
  // asap di atas kawah
  const smoke: THREE.Mesh[] = [];
  const smokeBase: number[] = [];
  for (let i = 0; i < 3; i++) {
    const s = mesh(
      new THREE.SphereGeometry(0.55 + i * 0.18, 12, 10),
      new THREE.MeshBasicMaterial({ color: 0xd8d8d8, transparent: true, opacity: 0.45, depthWrite: false }),
    );
    s.position.set((i - 1) * 0.5, 6.2 + i * 0.55, 0);
    s.scale.y = 0.75;
    group.add(s);
    smoke.push(s);
    smokeBase.push(s.position.y);
  }
  return { group, bubbles, smoke, smokeBase };
}

// Papan diagram massa jenis (S7 shot 2) + peta lautan (S8 shot 2).
function buildBoard(tex: THREE.CanvasTexture, w: number, h: number): THREE.Group {
  const g = new THREE.Group();
  for (const x of [-w / 2 - 0.12, w / 2 + 0.12]) {
    const post = mesh(new THREE.CylinderGeometry(0.08, 0.1, 1.9, 10), std(0x5d4128));
    post.position.set(x, 0.95, -0.08);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(w + 0.14, h + 0.14, 0.07), std(0x4a2e18));
  frame.position.set(0, 1.5, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(w, h),
    new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 }),
  );
  board.position.set(0, 1.5, 0.05);
  g.add(board);
  return g;
}

// Rumah Mbah Harjo (zona halaman): dinding + atap genteng + pintu +
// jendela + papan nama. Rak kamar menempel di dinding yang sama.
function buildHouse(): THREE.Group {
  const g = new THREE.Group();
  const wall = mesh(new THREE.BoxGeometry(7, 3.2, 0.3), std(0xe8dcc0, 0.95));
  wall.position.set(0, 1.6, 0);
  g.add(wall);
  // atap genteng: dua bidang miring + segitiga gable di depan (mengisi
  // segitiga di bawah bubungan — tanpa gable, atap terbaca seperti rangka
  // tipis dari depan, still f1560 ronde 2). Bubungan panjang DIHAPUS:
  // balok 7,4 m di y 4,55 menjorok 3,2 m ke luar lereng di tiap sisi dan
  // terbaca seperti batang melayang.
  for (const s of [-1, 1]) {
    const roof = mesh(new THREE.BoxGeometry(4.1, 0.14, 2.4), std(0xa85a3a, 0.9));
    roof.position.set(s * 1.85, 3.85, 0);
    roof.rotation.z = -s * 0.55;
    g.add(roof);
  }
  const gableShape = new THREE.Shape();
  gableShape.moveTo(-3.5, 3.2);
  gableShape.lineTo(3.5, 3.2);
  gableShape.lineTo(0, 4.9);
  gableShape.closePath();
  const gable = mesh(new THREE.ShapeGeometry(gableShape), std(0xe8dcc0, 0.95));
  gable.position.set(0, 0, 0.16);
  g.add(gable);
  // pintu kayu
  const door = mesh(new THREE.BoxGeometry(1.0, 2.0, 0.08), std(0x6b4a2f, 0.9));
  door.position.set(1.0, 1.0, 0.18);
  g.add(door);
  const knob = mesh(new THREE.SphereGeometry(0.05, 10, 8), std(0xd8b25a, 0.4));
  knob.position.set(1.35, 1.0, 0.24);
  g.add(knob);
  // jendela + kusen silang
  const win = mesh(new THREE.BoxGeometry(1.1, 1.1, 0.06), std(0x9ac8d8, 0.4));
  win.position.set(2.5, 1.7, 0.17);
  g.add(win);
  for (const [w, h, x, y] of [[1.2, 0.08, 2.5, 1.7], [0.08, 1.2, 2.5, 1.7]] as const) {
    const bar = mesh(new THREE.BoxGeometry(w, h, 0.08), std(0x5d4128, 0.9));
    bar.position.set(x, y, 0.19);
    g.add(bar);
  }
  // papan nama rumah
  const sign = mesh(
    new THREE.PlaneGeometry(3.0, 0.75),
    new THREE.MeshStandardMaterial({ map: houseSignTexture(), roughness: 0.85 }),
  );
  sign.position.set(0, 2.8, 0.17);
  g.add(sign);
  return g;
}

// Rak kamar (S9, S10): dua papan rak di dinding rumah + buku + batu apung
// (hero prop diletakkan di rak atas oleh update()).
function buildRak(): THREE.Group {
  const g = new THREE.Group();
  for (const y of [1.6, 1.15]) {
    const shelf = mesh(new THREE.BoxGeometry(1.4, 0.06, 0.4), std(0x8a6a42, 0.9));
    shelf.position.set(0, y, 0.2);
    g.add(shelf);
    for (const x of [-0.55, 0.55]) {
      const br = mesh(new THREE.BoxGeometry(0.06, 0.18, 0.3), std(0x6b4a2f));
      br.position.set(x, y - 0.12, 0.15);
      g.add(br);
    }
  }
  // buku-buku di rak bawah
  const bookCols = [0xc0353a, 0x2e6b34, 0x3a7ab8, 0xd8b25a];
  for (let i = 0; i < 4; i++) {
    const b = mesh(new THREE.BoxGeometry(0.14, 0.32, 0.26), std(bookCols[i], 0.9));
    b.position.set(-0.45 + i * 0.17, 1.34, 0.2);
    b.rotation.z = i === 3 ? -0.15 : 0;
    g.add(b);
  }
  // bingkai foto kecil di dinding
  const frame = mesh(new THREE.BoxGeometry(0.5, 0.62, 0.04), std(0x5d4128));
  frame.position.set(1.0, 1.9, 0.17);
  g.add(frame);
  const pic = mesh(new THREE.PlaneGeometry(0.4, 0.52), std(0x7fb8d0, 0.7));
  pic.position.set(1.0, 1.9, 0.2);
  g.add(pic);
  return g;
}

// ---------------------------------------------------------------- dunia
// Layout (absolut): tanah y=0; sungai di x=0, halaman/rumah di x=48.
// Sungai mengalir sepanjang sumbu x (air z -1,6..1,6); tepi selatan
// (z 2,2..4) tempat karakter berdiri; tepi utara pepohonan.
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
  sunDisc: boolean; sunDiscPos: [number, number, number];
};
const LIGHTS: Record<string, LightParams> = {
  siang: { bg: 0x9fd4e8, hemi: 0xf2f8ff, hemiGround: 0x4a5a3a, hemiInt: 1.35, sun: 0xfff2d0, sunInt: 1.6, amb: 0x9ab0c0, ambInt: 0.5, sunDisc: true, sunDiscPos: [6.5, 7.5, -13.5] },
  sore: { bg: 0xffd9a0, hemi: 0xffe8c0, hemiGround: 0x5a4a30, hemiInt: 1.5, sun: 0xffd9a0, sunInt: 1.4, amb: 0xffd9b0, ambInt: 0.55, sunDisc: true, sunDiscPos: [6.5, 6.0, -13.5] },
  warm: { bg: 0xffe9b8, hemi: 0xffe8c0, hemiGround: 0x4a5a3a, hemiInt: 1.8, sun: 0xfff2d0, sunInt: 1.5, amb: 0xfff0d8, ambInt: 0.5, sunDisc: true, sunDiscPos: [6.5, 7.5, -13.5] },
};

function buildZoneGround(cx: number, base: string): THREE.Group {
  const g = new THREE.Group();
  const tex = grassTexture(base);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  const ground = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(cx, 0, 0);
  g.add(ground);
  return g;
}

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  sunDisc: THREE.Mesh;
  streaks: THREE.Mesh[];
  streakBase: number[];
  splash: THREE.Mesh[];
  neraca: THREE.Group;
  ember: THREE.Group;
  emberWater: THREE.Mesh;
  chunk: THREE.Group;
  volcano: THREE.Group;
  volcanoBubbles: THREE.Mesh[];
  volcanoSmoke: THREE.Mesh[];
  volcanoSmokeBase: number[];
  diagram: THREE.Group;
  oceanmap: THREE.Group;
  house: THREE.Group;
  rak: THREE.Group;
  stick: THREE.Group;
  sinkStone: THREE.Group;
} {
  const root = new THREE.Group();

  const hemi = new THREE.HemisphereLight(0xf2f8ff, 0x4a5a3a, 1.35);
  const sun = new THREE.DirectionalLight(0xfff2d0, 1.6);
  sun.position.set(6, 3, 6);
  const amb = new THREE.AmbientLight(0x9ab0c0, 0.5);
  root.add(hemi, sun, amb);

  const sunDisc = mesh(
    new THREE.CircleGeometry(1.1, 32),
    new THREE.MeshBasicMaterial({ color: 0xffe9b0, transparent: true, opacity: 0.9, fog: false })
  );
  sunDisc.position.set(6.5, 7.5, -13.5);
  root.add(sunDisc);

  // ---- ZONA SUNGAI (x=0) ----
  root.add(buildZoneGround(0, "#5a7a3a"));
  // air sungai: bidang 18 x 3,4 m + garis arus yang hanyut (deterministik)
  const water = mesh(
    new THREE.PlaneGeometry(18, 3.4),
    new THREE.MeshStandardMaterial({ map: waterTexture(), roughness: 0.35, metalness: 0.05 })
  );
  water.rotation.x = -Math.PI / 2;
  water.position.set(0, 0.04, 0);
  root.add(water);
  const streaks: THREE.Mesh[] = [];
  const streakBase: number[] = [];
  for (let i = 0; i < 4; i++) {
    const s = mesh(new THREE.PlaneGeometry(2.2 + i * 0.5, 0.1), basic(0xd8ecf2));
    (s.material as THREE.MeshBasicMaterial).transparent = true;
    (s.material as THREE.MeshBasicMaterial).opacity = 0.55;
    s.rotation.x = -Math.PI / 2;
    s.position.set(-6 + i * 4, 0.06, -0.9 + i * 0.55);
    root.add(s);
    streaks.push(s);
    streakBase.push(s.position.x);
  }
  // tepi sungai: pasir basah di kedua sisi air
  for (const z of [-1.95, 1.95]) {
    const sand = mesh(new THREE.PlaneGeometry(18, 0.55), std(0xc8b088, 1));
    sand.rotation.x = -Math.PI / 2;
    sand.position.set(0, 0.02, z);
    root.add(sand);
  }
  // batu kali di tepi + di dalam air (puncaknya di atas permukaan)
  const rockSpots: [number, number, number, number][] = [
    [-6.5, -2.4, 0.5, 0.3], [-3.2, 2.5, 0.6, 0.35], [3.4, -2.3, 0.55, 0.3],
    [6.2, 2.6, 0.7, 0.4], [-7.5, 1.2, 0.45, 0.25], [7.8, -1.4, 0.5, 0.3],
    [-1.5, -1.3, 0.35, 0.18], [4.6, 1.2, 0.4, 0.2], [-5.0, 1.3, 0.38, 0.2],
  ];
  for (const [x, z, r, sy] of rockSpots) {
    const rock = outlined(new THREE.SphereGeometry(r, 16, 12), std(0x8a8580, 1), 1.03);
    rock.scale.set(1.3, sy / r + 0.55, 1.0);
    rock.position.set(x, sy * 0.4, z);
    root.add(rock);
  }
  // pepohonan tepi utara + latar jauh + bukit hijau
  for (const [x, z, seed] of [[-5.5, -5.0, 1], [5.5, -5.2, 2], [-6.5, -3.0, 3], [6.5, -3.5, 4], [-2.5, -8.5, 9], [2.5, -8.5, 10]] as const) {
    const tr = buildRainTree(seed);
    tr.position.set(x, 0, z);
    if (z < -8) tr.scale.setScalar(1.3);
    root.add(tr);
  }
  for (const [x, z] of [[-4.6, -3.4], [4.6, -3.6], [-5.2, 2.8], [5.2, 2.6]] as const) {
    const fern = buildFern();
    fern.position.set(x, 0, z);
    root.add(fern);
  }
  for (const [x, z, s, c] of [[-3.8, -2.2, 0.6, 0x3a7a35], [3.9, -2.4, 0.65, 0x2f6b2f], [-4.4, 3.6, 0.5, 0x4a8a44]] as const) {
    const bush = buildBush(s, c);
    bush.position.set(x, 0, z);
    root.add(bush);
  }
  // bukit hijau jauh di belakang sungai
  for (const [x, z, r, h] of [[-7, -13, 5, 3.2], [7, -13.5, 6, 3.8]] as const) {
    const hill = mesh(new THREE.ConeGeometry(r, h, 20), std(0x4a7a3a, 1));
    hill.position.set(x, h / 2 - 0.1, z);
    root.add(hill);
  }
  // awan
  for (const [x, y, z, s] of [[-5, 8.5, -12, 1.4], [4, 9.2, -12, 1.8], [0, 8.8, -13, 1.2]] as const) {
    const cl = mesh(
      new THREE.SphereGeometry(1, 14, 10),
      new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.85, fog: false }),
    );
    cl.scale.set(s, s * 0.35, 0.8);
    cl.position.set(x, y, z);
    root.add(cl);
  }
  // cipratan (S2): dua cincin di titik batu biasa tenggelam
  const splash: THREE.Mesh[] = [];
  for (let i = 0; i < 2; i++) {
    const ring = mesh(
      new THREE.RingGeometry(0.18 + i * 0.06, 0.24 + i * 0.06, 24),
      new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.7, side: THREE.DoubleSide, depthWrite: false }),
    );
    ring.rotation.x = -Math.PI / 2;
    ring.position.set(-1.2, 0.06, -0.3);
    ring.visible = false;
    root.add(ring);
    splash.push(ring);
  }
  // batu biasa yang tenggelam (S2): abu-abu, turun di bawah air
  const sinkStone = buildSinkStone();
  sinkStone.position.set(-1.2, 0.1, -0.3);
  sinkStone.visible = false;
  root.add(sinkStone);

  // neraca (S5) di tepi selatan
  const neraca = buildNeraca();
  neraca.position.set(0, 0, 3.1);
  root.add(neraca);
  // bongkahan besar (S4) di tepi selatan
  const chunk = buildChunk();
  chunk.position.set(0, 0, 2.9);
  root.add(chunk);
  // tongkat kayu (S3): silinder 2,4 m, diarahkan per frame dari tangan
  // Gilang ke batu — dibuat di sini, dipose di update().
  const stick = new THREE.Group();
  const stickMesh = mesh(new THREE.CylinderGeometry(0.045, 0.05, 2.4, 8), std(0x6b4a2f));
  stick.add(stickMesh);
  root.add(stick);

  // ---- ZONA HALAMAN / RUMAH (x=48) ----
  root.add(buildZoneGround(48, "#6a7a42"));
  // petak tanah halaman di depan rumah
  const dirt = mesh(new THREE.CircleGeometry(4.5, 24), std(0x9a7a52, 1));
  dirt.rotation.x = -Math.PI / 2;
  dirt.position.set(48, 0.01, -0.5);
  root.add(dirt);
  const house = buildHouse();
  house.position.set(48, 0, -6.2);
  root.add(house);
  // lantai kayu kamar di depan dinding rumah
  const floor = mesh(new THREE.PlaneGeometry(5.0, 4.0), std(0xa8845a, 0.9));
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(48, 0.02, -4.0);
  root.add(floor);
  const rak = buildRak();
  rak.position.set(46.8, 0, -6.0);
  root.add(rak);
  // pepohonan halaman
  for (const [x, z, seed] of [[40.5, -4.5, 21], [55.5, -5.0, 22], [39.5, 1.5, 23], [56.5, 1.0, 24]] as const) {
    const tr = buildRainTree(seed);
    tr.position.set(x, 0, z);
    root.add(tr);
  }
  for (const [x, z, s, c] of [[41.5, -2.5, 0.6, 0x3a7a35], [54.5, -2.8, 0.65, 0x2f6b2f], [42.0, 3.8, 0.5, 0x4a8a44]] as const) {
    const bush = buildBush(s, c);
    bush.position.set(x, 0, z);
    root.add(bush);
  }
  // awan sore
  for (const [x, y, z, s] of [[43, 8.5, -12, 1.4], [53, 9.2, -12, 1.8]] as const) {
    const cl = mesh(
      new THREE.SphereGeometry(1, 14, 10),
      new THREE.MeshBasicMaterial({ color: 0xffe8c0, transparent: true, opacity: 0.85, fog: false }),
    );
    cl.scale.set(s, s * 0.35, 0.8);
    cl.position.set(x, y, z);
    root.add(cl);
  }
  // ember seng (S6, S8)
  const ember = buildEmber();
  ember.position.set(48, 0, 2.6);
  root.add(ember);
  const emberWater = mesh(
    new THREE.CircleGeometry(0.4, 20),
    new THREE.MeshStandardMaterial({ color: 0x6fa8c8, roughness: 0.3, transparent: true, opacity: 0.85 }),
  );
  emberWater.rotation.x = -Math.PI / 2;
  emberWater.position.set(48, 0.42, 2.6);
  root.add(emberWater);
  // gunung berapi (S7) di belakang rumah — DIPERBESAR 1,35x (7,4 m) dan
  // dimundurkan ke z -13,5: dari kamera halaman, gunung 5,5 m TERTUTUP
  // TOTAL oleh atap rumah (garis pandang di atas bubungan tepat menyentuh
  // puncak 5,5 m — still f1980 ronde 2). Di -13,5 alasnya (r 6,1) tetap
  // 1 m di belakang dinding rumah, tidak menabrak rumah.
  const vol = buildVolcano();
  vol.group.scale.setScalar(1.35);
  vol.group.position.set(48, 0, -13.5);
  root.add(vol.group);
  // papan diagram massa jenis (S7)
  const diagram = buildBoard(diagramTexture(), 2.6, 1.6);
  diagram.position.set(51.3, 0, -2.6);
  root.add(diagram);
  // peta lautan (S8)
  const oceanmap = buildBoard(oceanTexture(), 3.2, 1.8);
  oceanmap.position.set(45.6, 0, -2.8);
  root.add(oceanmap);

  return {
    root, hemi, sun, amb, sunDisc, streaks, streakBase, splash, neraca, ember,
    emberWater, chunk, volcano: vol.group, volcanoBubbles: vol.bubbles,
    volcanoSmoke: vol.smoke, volcanoSmokeBase: vol.smokeBase,
    diagram, oceanmap, house, rak, stick, sinkStone,
  };
}

function buildSinkStone(): THREE.Group {
  const g = new THREE.Group();
  const rock = outlined(new THREE.SphereGeometry(0.22, 16, 12), std(0x7a756e, 1), 1.04);
  rock.scale.set(1.2, 0.85, 1.0);
  g.add(rock);
  return g;
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x9fd4e8);
  private mbah: RianChar;
  private gilang: RianChar;
  private pumice: THREE.Group;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;
  private tmpV = new THREE.Vector3();
  private tmpV2 = new THREE.Vector3();
  private tmpUp = new THREE.Vector3(0, 1, 0);

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);

    this.pumice = buildPumice();
    root.add(this.pumice);

    this.mbah = new RianChar(MBAH_OUTFIT, 7);
    this.gilang = new RianChar(GILANG_OUTFIT, 11);
    root.add(this.mbah.group, this.gilang.group);
    void TOTAL;
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "mbah": return this.mbah;
      case "gilang": return this.gilang;
      default: return null;
    }
  }

  private setLight(kind: string, zoneX: number) {
    const W = this.dunia;
    const A = LIGHTS[kind] ?? LIGHTS.siang;
    this.background.set(A.bg);
    W.hemi.color.set(A.hemi);
    W.hemi.groundColor.set(A.hemiGround);
    W.hemi.intensity = A.hemiInt;
    W.sun.color.set(A.sun);
    W.sun.intensity = A.sunInt;
    W.amb.color.set(A.amb);
    W.amb.intensity = A.ambInt;
    W.sunDisc.visible = A.sunDisc;
    W.sunDisc.position.set(zoneX + A.sunDiscPos[0], A.sunDiscPos[1], A.sunDiscPos[2]);
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    // Adegan bervariasi: t = frame lokal dari SCENE_STARTS, bukan f % 300.
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    const zoneX = sceneId <= 5 ? 0 : 48;
    this.setLight(scene.light, zoneX);

    // garis arus sungai hanyut mengikuti arus (deterministik dari frame)
    this.dunia.streaks.forEach((s, i) => {
      s.position.x = (((this.dunia.streakBase[i] + f * 0.015) % 18) + 18) % 18 - 9;
    });
    // gelembung lava berdenyut + asap naik pelan (deterministik)
    this.dunia.volcanoBubbles.forEach((b, i) => {
      const s = 1 + 0.25 * Math.sin(f * 0.06 + i * 1.3);
      b.scale.setScalar(s);
    });
    this.dunia.volcanoSmoke.forEach((s, i) => {
      s.position.y = this.dunia.volcanoSmokeBase[i] + Math.sin(f * 0.02 + i * 1.7) * 0.2;
    });

    // Rian camera: long shots (~7 s), one mid-scene reframe at 55%
    // (glide if small, cut if big), slow exponential push-in, 7-frame
    // kicks at the twist. See ../nov30_rian/rianCam.ts.
    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // driveCam DULU, baru karakter: RianChar.faceCamera() memakai
    // cam.position — kalau driveCam belakangan, faceCamera memakai posisi
    // kamera frame SEBELUMNYA. Di render video itu hanya lag 1 frame,
    // tapi di renderStill tiap still adalah halaman baru (kamera masih di
    // posisi default (0,0,5)) sehingga manusia menghadap BARAT dan tampak
    // seperti garis tipis dari kamera selatan (bukti: ranger jadi sliver
    // di f1700/f1850 ronde 6-7).
    driveCam(cam, plan, t, f, KICKS);

    // sembunyikan semua karakter, tampilkan yang ada di adegan ini
    for (const c of [this.mbah, this.gilang]) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      // Gilang anak kecil: skala grup 0,72 (kepala y = 1,44 x 0,72).
      c.group.scale.setScalar(spec.key === "gilang" ? 0.72 : (spec.scale ?? 1));
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY; // NO slow sinusoidal bob (user, 28 Nov 2026): poses change fast and hold, feet planted
      c.faceCamera(cam.position);
    }

    // ---- hero prop: BATU APUNG PUTIH (posisi per adegan) ----
    const P = this.pumice;
    P.visible = true;
    // Di ember (S6, S8) batu diperkecil 0,9x: dinding ember mengerucut
    // (r 0,42 atas -> 0,36 bawah) dan outline hitam batu (lebar 0,416)
    // MENEMBUS dinding di y ~0,4 — terbaca sebagai dua serpihan hitam di
    // tepi ember (still f1800/f2520 ronde 2-3).
    P.scale.setScalar(sceneId === 6 || sceneId === 8 ? 0.9 : 1);
    const bob = Math.sin(f * 0.08) * 0.015; // bobot pelan batu mengapung
    switch (sceneId) {
      case 1: P.position.set(0.3 + u * 0.8, 0.1 + bob, 0.2); break;
      // hanyut mengikuti arus — rentang DIBATASI (-1,2..1,2): dari -2..+2
      // batu hanyut keluar frame kanan di akhir shot 2 (still f800 ronde 2).
      case 2: P.position.set(-1.2 + u * 2.4, 0.1 + bob, 0.0); break;
      case 3: {
        // ditekan ke dasar di 40% pertama, ditahan, naik lagi di akhir
        const press = u < 0.4 ? smooth(u / 0.4) : u < 0.65 ? 1 : 1 - smooth((u - 0.65) / 0.25);
        P.position.set(-0.6, 0.1 - 0.38 * press, 0.6);
        break;
      }
      case 4: P.visible = false; break; // bongkahan besar (chunk) yang tampil
      case 5: P.position.set(-0.79, 1.38, 3.1); break; // piringan kiri neraca (naik = ringan)
      // ember (S6): batu mengapung TINGGI (pusat 0,52, kubah 0,09 m di
      // atas bibir ember 0,6), lalu TURUN SEDIKIT setelah seminggu
      // (drop 0,12 m -> kubah masih 0,05 m di atas bibir di akhir shot):
      // dengan pusat 0,48 kubah hanya 0,01 m di atas bibir di f1920
      // (still ronde 4) dan terbaca hampir tenggelam, padahal narasi
      // hanya "turun sedikit". Tenggelam total milik S8.
      case 6: P.position.set(48, 0.52 - u * 0.12, 2.6); break; // ember: turun sedikit
      case 7: P.position.set(44.3, 0.3, -8.3); break; // di kaki gunung berapi (alas r 6,1 di z -13,5)
      case 8: P.position.set(48, 0.48 - u * 0.36, 2.6); break; // ember: tenggelam
      case 9: case 10: P.position.set(46.8, 1.9, -5.85); break; // rak atas kamar
      default: P.position.set(0.3, 0.1, 0.2);
    }

    // ---- props per adegan ----
    const D = this.dunia;
    D.neraca.visible = sceneId === 5;
    D.chunk.visible = sceneId === 4;
    D.ember.visible = sceneId === 6 || sceneId === 8;
    D.emberWater.visible = sceneId === 6 || sceneId === 8;
    D.volcano.visible = sceneId === 7;
    D.diagram.visible = sceneId === 7;
    D.oceanmap.visible = sceneId === 8;
    D.rak.visible = sceneId === 9 || sceneId === 10;
    // tongkat S3: dari tangan Gilang ke batu (diarahkan tiap frame)
    D.stick.visible = sceneId === 3;
    if (sceneId === 3) {
      const hand = this.tmpV.set(-1.2, 1.0, 2.6);
      const stone = this.tmpV2.copy(P.position);
      const dir = this.tmpV2.sub(hand);
      const len = dir.length();
      D.stick.position.copy(hand).addScaledVector(dir, 0.5);
      D.stick.quaternion.setFromUnitVectors(this.tmpUp, dir.normalize());
      D.stick.scale.set(1, len / 2.4, 1);
    }
    // cipratan + batu biasa tenggelam (S2): cincin membesar lalu hilang,
    // batu turun di bawah air dalam 40 frame pertama.
    const splashOn = sceneId === 2 && t < 150;
    D.splash.forEach((r, i) => {
      r.visible = splashOn;
      if (splashOn) {
        const k = 1 + (t / 150) * 1.6 + i * 0.3;
        r.scale.setScalar(k);
        (r.material as THREE.MeshBasicMaterial).opacity = 0.7 * (1 - t / 150);
      }
    });
    D.sinkStone.visible = sceneId === 2 && t < 40;
    if (D.sinkStone.visible) D.sinkStone.position.y = 0.1 - t * 0.012;

    void this.lastScene;
    this.lastScene = sceneId;
  }
}
