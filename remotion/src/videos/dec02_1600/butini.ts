// Dec02_1600 — kebun pisang Mbah Kirno, pagi hari (Rabu 2 Des 2026, 16:00).
// Dunia three.js + komposisi (Dec02_1600.tsx); pola disalin dari
// sawit_badak/butini.ts (world engine + update loop).
// STYLE hibrida 2 Des: karakter flat RianShort (RianChar dari
// rian/toon.ts bodyFront, kepala bulat besar, badan kecil, mata titik,
// outline hitam tebal, mulut TERTUTUP tanpa lip-sync); lingkungan lebih
// realistis bertekstur — daun pisang besar bergradasi + TETESAN AIR di
// ujung daun (droplet props yang menggantung dan menetes), tanah lembap +
// lingkaran tanah basah, kabut pagi tipis, rumah di belakang.
//   - Seeded PRNG mulberry32 (seed 20261202) — JANGAN pakai Math.random()
//     tanpa seed di mana pun (anti-kedip, terbukti 28 Nov 2026).
//   - Gerakan pose-to-pose CEPAT dan tegas (poseOpts, transisi 30% pertama
//     shot, tahan 70% sisanya); TANPA sway/drift sinus lambat.
//   - driveCam DULU baru karakter faceCamera (perbaikan bug 28 Nov:
//     kalau dibalik, karakter menghadap posisi kamera frame sebelumnya).
//   - Beat 6 MALAM (akar menyerap air, diagram tekanan akar), beat 7
//     kembali PAGI (makro hidatoda); dip di batas beat 6 dan beat 7
//     (di tsx). Beat 5: shot 1 pagi -> shot 2 SIANG (tetesan hilang).
import * as THREE from "three";
import { STORY, FPS, SCENE_FRAMES, SCENE_STARTS, CAPTIONS, TOTAL, type PropKind, type PropState } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick, type ShotPlan } from "../nov30_rian/rianCam";
import { type Outfit } from "../rian/toon";

export const BUTINI_FPS = FPS;
export const BUTINI_SCENE_FRAMES = SCENE_FRAMES;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };

const std = (color: number, rough = 0.95) =>
  new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0 });
const basic = (color: number) => new THREE.MeshBasicMaterial({ color });
const shade = (color: number, f: number) => {
  const c = new THREE.Color(color);
  c.multiplyScalar(f);
  return c.getHex();
};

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
    for (let i = 0; i < 46; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 8 + rnd() * 26;
      g.fillStyle = `rgba(${100 + rnd() * 30},${70 + rnd() * 20},${40 + rnd() * 15},${0.1 + rnd() * 0.12})`;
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

function stemTexture(): THREE.CanvasTexture {
  // batang semu pisang: hijau muda dengan garis-garis serat vertikal
  return canvasTex(256, 512, (g, w, h) => {
    g.fillStyle = "#7a9a4a";
    g.fillRect(0, 0, w, h);
    // pelepah batang pisang: cincin-cincin horizontal bekas pelepah,
    // bukan garis vertikal (r1: garis vertikal terbaca seperti bambu)
    for (let y = 0; y < h; y += 36) {
      g.fillStyle = "rgba(60,90,40,0.3)";
      g.fillRect(0, y, w, 6);
      g.fillStyle = "rgba(170,200,120,0.25)";
      g.fillRect(0, y + 6, w, 4);
    }
    for (let x = 0; x < w; x += 18) {
      g.fillStyle = `rgba(60,90,40,${0.06 + rnd() * 0.06})`;
      g.fillRect(x, 0, 4, h);
    }
    for (let i = 0; i < 40; i++) {
      g.fillStyle = `rgba(50,70,30,${0.15 + rnd() * 0.2})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 8 + rnd() * 16);
    }
  });
}

function leafTexture(): THREE.CanvasTexture {
  // daun pisang: gradasi hijau terang di tengah (tulang daun) ke hijau
  // gelap di tepi + urat-urat halus diagonal
  return canvasTex(256, 512, (g, w, h) => {
    const grad = g.createLinearGradient(0, 0, w, 0);
    grad.addColorStop(0, "#3a7a35");
    grad.addColorStop(0.5, "#7ab85a");
    grad.addColorStop(1, "#3a7a35");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "rgba(30,60,25,0.35)";
    g.lineWidth = 2;
    for (let y = 20; y < h; y += 26) {
      g.beginPath();
      g.moveTo(w / 2, y);
      g.lineTo(8, y + 22);
      g.moveTo(w / 2, y);
      g.lineTo(w - 8, y + 22);
      g.stroke();
    }
    g.fillStyle = "rgba(220,240,180,0.5)";
    g.fillRect(w / 2 - 4, 0, 8, h);
  });
}

function mistTexture(): THREE.CanvasTexture {
  return canvasTex(256, 128, (g, w, h) => {
    const grad = g.createRadialGradient(w / 2, h / 2, 4, w / 2, h / 2, w / 2);
    grad.addColorStop(0, "rgba(255,255,255,0.85)");
    grad.addColorStop(0.55, "rgba(255,255,255,0.35)");
    grad.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
  });
}

// Papan diagram tekanan akar (beat 6, MALAM): teks putih/kuning tebal,
// harus TERBACA di shot wide. Material MeshBasicMaterial supaya terbaca
// dalam gelap.
function rootBoardTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#16283e";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 8;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 72px 'DejaVu Sans', sans-serif";
    g.fillText("TEKANAN AKAR NAIK", w / 2, 62);
    // penampang tanah: cokelat bawah, akar putih, panah biru naik
    g.fillStyle = "#6b4a2f";
    g.fillRect(60, 300, w - 120, 280);
    g.fillStyle = "#8a6a42";
    g.fillRect(60, 300, w - 120, 14);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 10;
    g.beginPath(); // akar utama
    g.moveTo(512, 300);
    g.lineTo(512, 520);
    g.moveTo(512, 380);
    g.lineTo(380, 500);
    g.moveTo(512, 380);
    g.lineTo(640, 500);
    g.moveTo(512, 450);
    g.lineTo(420, 560);
    g.moveTo(512, 450);
    g.lineTo(600, 560);
    g.stroke();
    // batang pisang di atas tanah
    g.fillStyle = "#7a9a4a";
    g.fillRect(492, 130, 40, 175);
    g.fillStyle = "#4a8a35";
    g.beginPath();
    g.ellipse(420, 150, 110, 34, -0.5, 0, Math.PI * 2);
    g.ellipse(610, 150, 110, 34, 0.5, 0, Math.PI * 2);
    g.fill();
    // panah biru naik (air didorong ke atas)
    g.fillStyle = "#6ab8ff";
    for (const x of [440, 512, 584]) {
      g.beginPath();
      g.moveTo(x, 280);
      g.lineTo(x - 16, 320);
      g.lineTo(x - 6, 320);
      g.lineTo(x - 6, 380);
      g.lineTo(x + 6, 380);
      g.lineTo(x + 6, 320);
      g.lineTo(x + 16, 320);
      g.closePath();
      g.fill();
    }
    // label kiri-kanan
    g.fillStyle = "#ffd21f";
    g.font = "700 40px 'DejaVu Sans', sans-serif";
    g.textAlign = "left";
    g.fillText("AKAR MENYERAP AIR", 60, 150);
    g.fillText("DAUN TIDAK MENGUAP", 60, 205);
    g.fillStyle = "#6ab8ff";
    g.font = "900 44px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.fillText("AIR DIDORONG KE UJUNG DAUN", w / 2, 610 - 8);
  });
}

// Papan diagram langit vs akar (beat 8): kiri langit (X merah), kanan akar
// (centang hijau). Teks besar, terbaca di shot wide.
function skyBoardTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5a3a22";
    g.lineWidth = 8;
    g.strokeRect(8, 8, w - 16, h - 16);
    // panel kiri: langit biru + awan + hujan, X merah
    g.fillStyle = "#9ac8e8";
    g.fillRect(24, 24, 470, 460);
    g.fillStyle = "#ffffff";
    for (const [x, y, r] of [[140, 130, 55], [220, 110, 70], [300, 140, 50], [380, 120, 60]] as const) {
      g.beginPath();
      g.arc(x, y, r, 0, Math.PI * 2);
      g.fill();
    }
    g.fillStyle = "#4a8ac8";
    for (let i = 0; i < 5; i++) {
      g.beginPath();
      g.arc(90 + i * 80, 300 + (i % 2) * 40, 12, 0, Math.PI * 2);
      g.fill();
    }
    g.strokeStyle = "#c0353a";
    g.lineWidth = 26;
    g.beginPath();
    g.moveTo(350, 330); g.lineTo(450, 430);
    g.moveTo(450, 330); g.lineTo(350, 430);
    g.stroke();
    // panel kanan: tanah + akar, centang hijau
    g.fillStyle = "#6b4a2f";
    g.fillRect(530, 240, 470, 244);
    g.fillStyle = "#7a9a4a";
    g.fillRect(530, 24, 470, 216);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 10;
    g.beginPath();
    g.moveTo(765, 240); g.lineTo(765, 430);
    g.moveTo(765, 300); g.lineTo(660, 420);
    g.moveTo(765, 300); g.lineTo(870, 420);
    g.stroke();
    g.fillStyle = "#4a8a35";
    g.beginPath();
    g.ellipse(700, 130, 120, 36, -0.4, 0, Math.PI * 2);
    g.ellipse(840, 130, 120, 36, 0.4, 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = "#2e8b34";
    g.lineWidth = 26;
    g.beginPath();
    g.moveTo(660, 380); g.lineTo(730, 450); g.lineTo(880, 300);
    g.stroke();
    // label bawah — font 40 (r4: 52px membuat "DARI DALAM TANAMAN"
    // meluber melewati tepi kanan; r5: 46px membuat kedua label
    // bertabrakan di tengah panel — 40px muat di panel 470px)
    g.fillStyle = "#c0353a";
    g.font = "900 40px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.fillText("BUKAN DARI LANGIT", 259, 540);
    g.fillStyle = "#2e8b34";
    g.fillText("DARI DALAM TANAMAN", 765, 540);
    g.fillStyle = "#2a2a2a";
    g.font = "900 60px 'DejaVu Sans', sans-serif";
    g.fillText("AIR ITU DARI MANA?", w / 2, 606);
  });
}

// ---------------------------------------------------------------- characters
// MBAH KIRNO: petani pisang tua — caping jerami (cap), sarung gelap,
// kumis putih, badan stout. SINTA: gadis muda, kerudung KUNING (bonnet +
// dress kuning, pola Bu Tini di dec01_1600/butini.ts).
const KIRNO_OUTFIT: Outfit = { jacket: "#8a6a3a", pants: "#3b3f52", boots: "#4a3426", hat: "cap", cap: "#d8b25a", moustache: "#e8e0d0", hair: "#e8e0d0", skin: "#e8b98a", build: "stout" };
const SINTA_OUTFIT: Outfit = { jacket: "#e8c33d", pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: "#e8c33d", skin: "#f5c9a0" };
const SEED: Record<string, number> = { kirno: 6, sinta: 2 };
// Kick 7 frame di awal beat 7 (kata HIDATODA, 78.48 dtk).
const KICKS: Kick[] = [[78.48, 0.8]];

// ---------------------------------------------------------------- tanaman pisang
function leafShape(len: number, wid: number): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(0, 0);
  s.bezierCurveTo(wid * 0.55, len * 0.25, wid * 0.55, len * 0.7, 0, len);
  s.bezierCurveTo(-wid * 0.55, len * 0.7, -wid * 0.55, len * 0.25, 0, 0);
  return s;
}

function buildLeaf(len: number, wid: number, dropR: number): { group: THREE.Group; tip: THREE.Vector3; drop: THREE.Mesh; hl: THREE.Mesh } {
  const group = new THREE.Group();
  const geo = new THREE.ShapeGeometry(leafShape(len, wid), 12);
  // emissive kecil mengangkat daun yang menghadap menjauhi matahari
  // (r2: daun depan terbaca nyaris hitam)
  const mat = new THREE.MeshStandardMaterial({ map: leafTexture(), roughness: 0.85, side: THREE.DoubleSide, emissive: 0x1e3018, emissiveIntensity: 0.45 });
  const blade = new THREE.Mesh(geo, mat);
  group.add(blade);
  // tulang daun (garis tengah) — sedikit di depan bidang daun
  const rib = mesh(new THREE.BoxGeometry(0.03, len * 0.96, 0.015), std(0xc8e8a8, 0.9));
  rib.position.set(0, len * 0.48, 0.012);
  group.add(rib);
  // TETESAN di ujung daun: bola air menggantung (anak dari grup daun,
  // jadi ikut daun). Biru pucat TRANSPARAN mengilap — r2: bola putih
  // opaque r 0,06 terbaca seperti telur di close-up (f400).
  const drop = mesh(
    new THREE.SphereGeometry(dropR, 12, 10),
    new THREE.MeshStandardMaterial({ color: 0xbfe0ff, roughness: 0.05, metalness: 0, transparent: true, opacity: 0.75 })
  );
  drop.scale.set(1, 1.5, 1);
  drop.position.set(0, len * 0.97, 0.04);
  group.add(drop);
  const hl = mesh(new THREE.SphereGeometry(dropR * 0.3, 8, 6), basic(0xffffff));
  hl.position.set(-dropR * 0.3, len * 0.97 + dropR * 0.5, 0.04 + dropR * 0.8);
  group.add(hl);
  return { group, tip: new THREE.Vector3(0, len, 0), drop, hl };
}

function buildBanana(x: number, z: number, scale: number, seed: number): { group: THREE.Group; tipWorld: THREE.Vector3; drops: THREE.Mesh[] } {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.scale.setScalar(scale);
  // putar rumpun supaya tidak ada daun yang menjuntai TEPAT ke arah
  // kamera (r2: daun depan menggantung seperti celemek gelap di depan
  // batang); daun diagonal terbaca sebagai daun, bukan celemek.
  g.rotation.y = seed * 0.45;
  const drops: THREE.Mesh[] = [];
  const stemH = 2.4;
  const stem = mesh(
    new THREE.CylinderGeometry(0.22, 0.3, stemH, 12),
    new THREE.MeshStandardMaterial({ map: stemTexture(), roughness: 0.95 })
  );
  stem.position.y = stemH / 2;
  g.add(stem);
  // pelepah kering di pangkal daun (cincin cokelat)
  const collar = mesh(new THREE.TorusGeometry(0.26, 0.05, 8, 16), std(0x8a6a3a, 1));
  collar.rotation.x = Math.PI / 2;
  collar.position.y = stemH * 0.92;
  g.add(collar);
  let tipWorld = new THREE.Vector3(x, stemH + 1, z);
  const nLeaves = 7;
  let firstLeaf: THREE.Group | null = null;
  let firstLen = 2.0;
  for (let i = 0; i < nLeaves; i++) {
    const a = (i / nLeaves) * Math.PI * 2 + seed * 0.7;
    const len = 2.0 + rnd() * 0.4;
    const wid = 0.85 + rnd() * 0.15;
    const { group: leaf, drop, hl } = buildLeaf(len, wid, 0.035);
    drops.push(drop, hl);
    leaf.position.set(0, stemH, 0);
    leaf.rotation.order = "YXZ";
    leaf.rotation.y = -a + Math.PI / 2;
    // daun pisang MENJUNTAI ke luar-bawah: +Y diputar ~110-125 derajat
    // (cos negatif -> ujung daun turun, sin positif -> ke luar).
    // rotation.x ~0.95 SALAH: daun menunjuk ke ATAS seperti palem
    // (still f30 ronde 1: daun jadi duri-duri tegak).
    leaf.rotation.x = 1.85 + rnd() * 0.3;
    g.add(leaf);
    if (i === 0) { firstLeaf = leaf; firstLen = len; }
  }
  // daun muda tegak di tengah (gulungan baru, lebih terang) — dilebarkan
  // dan dimiringkan (r2: bilah 0,4 yang tegak lurus terbaca seperti antena).
  // rotation.y kecil supaya bilah MENGHADAP kamera (r3 f660: rotation.y
  // seed+0,8 memutar bilah ~103 derajat — terlihat dari SISI, tipis).
  const young = buildLeaf(1.5, 0.55, 0.03);
  // daun muda yang tegak TIDAK menetes (tetesan gutasi hanya di ujung
  // daun dewasa yang menjuntai) — r4: bola putih di ujung bilah muda
  // yang tegak terbaca seperti bola di ujung antena.
  young.drop.visible = false;
  young.hl.visible = false;
  young.group.position.set(0, stemH, 0);
  young.group.rotation.x = 0.5;
  young.group.rotation.y = 0.3;
  g.add(young.group);
  // ujung daun pertama (menghadap +x, dipakai tetesan jatuh) — hitung
  // SETELAH posisi/skala grup final, via matriks dunia.
  if (firstLeaf) {
    g.updateMatrixWorld(true);
    tipWorld = firstLeaf.localToWorld(new THREE.Vector3(0, firstLen, 0));
  }
  return { group: g, tipWorld, drops };
}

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

function buildHouse(): THREE.Group {
  // rumah kampung di belakang kebun: dinding krem, atap genteng merah,
  // pintu + jendela kayu, teras kecil.
  const g = new THREE.Group();
  const walls = outlined(new THREE.BoxGeometry(3.4, 2.2, 2.6), std(0xf2e0c0, 0.95), 1.02);
  walls.position.y = 1.1;
  g.add(walls);
  const roof = mesh(new THREE.ConeGeometry(2.9, 1.3, 4), std(0xb05030, 0.9));
  roof.position.y = 2.85;
  roof.rotation.y = Math.PI / 4;
  roof.scale.set(1, 1, 0.85);
  g.add(roof);
  const door = mesh(new THREE.BoxGeometry(0.9, 1.6, 0.06), std(0x6b4a2f, 0.9));
  door.position.set(0, 0.8, 1.32);
  g.add(door);
  for (const x of [-1.1, 1.1]) {
    const win = mesh(new THREE.BoxGeometry(0.7, 0.7, 0.06), std(0x8a6a3a, 0.8));
    win.position.set(x, 1.4, 1.32);
    g.add(win);
    const glass = mesh(new THREE.PlaneGeometry(0.55, 0.55), basic(0xffe9a8));
    glass.position.set(x, 1.4, 1.36);
    g.add(glass);
  }
  return g;
}

function buildGrassTuft(withDrops: boolean): { group: THREE.Group; drops: THREE.Group } {
  // rumpun rumput: 9 bilah tipis; bila withDrops, tiap ujung bilah punya
  // tetesan kecil (beat 5: rumput juga menetes di ujungnya).
  const g = new THREE.Group();
  const drops = new THREE.Group();
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2 + rnd() * 0.5;
    const hgt = 0.35 + rnd() * 0.25;
    const blade = mesh(new THREE.ConeGeometry(0.02, hgt, 6), std(i % 2 ? 0x4a8a35 : 0x5a9a44, 0.9));
    blade.position.set(Math.cos(a) * 0.12, hgt / 2, Math.sin(a) * 0.12);
    blade.rotation.z = Math.cos(a) * 0.25;
    blade.rotation.x = -Math.sin(a) * 0.25;
    g.add(blade);
    if (withDrops) {
      // tetesan rumput kecil + transparan (r2: bola putih r 0,028 di
      // ujung bilah tipis terbaca seperti lolipop putih)
      const d = mesh(new THREE.SphereGeometry(0.018, 8, 6), new THREE.MeshStandardMaterial({ color: 0xbfe0ff, roughness: 0.05, transparent: true, opacity: 0.75 }));
      d.scale.y = 1.4;
      d.position.set(Math.cos(a) * 0.2, hgt * 0.95, Math.sin(a) * 0.2);
      drops.add(d);
    }
  }
  g.add(drops);
  return { group: g, drops };
}

// ---------------------------------------------------------------- dunia
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
  sunDisc: boolean; moonDisc: boolean;
};
const LIGHTS: Record<string, LightParams> = {
  pagi: { bg: 0xe8f2d8, hemi: 0xfff2d8, hemiGround: 0x3a4a2a, hemiInt: 1.15, sun: 0xffe8c0, sunInt: 1.2, amb: 0x8a7a68, ambInt: 0.45, sunDisc: true, moonDisc: false },
  siang: { bg: 0x9ad0e8, hemi: 0xf2f8ff, hemiGround: 0x4a5a3a, hemiInt: 1.35, sun: 0xfff2d0, sunInt: 1.6, amb: 0x9ab0c0, ambInt: 0.5, sunDisc: true, moonDisc: false },
  malam: { bg: 0x0e1a2e, hemi: 0x2a3a5a, hemiGround: 0x141a12, hemiInt: 0.75, sun: 0x9ab0d0, sunInt: 0.5, amb: 0x2a3448, ambInt: 0.5, sunDisc: false, moonDisc: true },
};

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  sunDisc: THREE.Mesh;
  moonDisc: THREE.Mesh;
  mist: THREE.Mesh[];
  mistBase: number[];
  dewLeaf: THREE.Group;
  grass: THREE.Group;
  grassDropGroups: THREE.Group[];
  rootBoard: THREE.Group;
  macroLeaf: THREE.Group;
  skyBoard: THREE.Group;
  fallDrops: THREE.Mesh[];
  fallTip: THREE.Vector3;
  leafDrops: THREE.Mesh[];
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xfff2d8, 0x3a4a2a, 1.15);
  const sun = new THREE.DirectionalLight(0xffe8c0, 1.2);
  sun.position.set(6, 4, 6);
  const amb = new THREE.AmbientLight(0x8a7a68, 0.45);
  root.add(hemi, sun, amb);

  const sunDisc = mesh(
    new THREE.CircleGeometry(0.8, 32),
    new THREE.MeshBasicMaterial({ color: 0xffe9b0, transparent: true, opacity: 0.85, fog: false })
  );
  sunDisc.position.set(5.5, 5.5, -13.5);
  root.add(sunDisc);
  const moonDisc = mesh(
    new THREE.CircleGeometry(0.8, 32),
    new THREE.MeshBasicMaterial({ color: 0xe8eef8, transparent: true, opacity: 0.95, fog: false })
  );
  moonDisc.position.set(-5.5, 6.0, -13.5);
  moonDisc.visible = false;
  root.add(moonDisc);

  // tanah lembap kebun (lingkaran r=17) + jalur tanah
  const tex = grassTexture("#5a7a3a");
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  const ground = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  root.add(ground);
  const path = mesh(new THREE.PlaneGeometry(1.6, 12), std(0x9a7a55, 1));
  path.rotation.x = -Math.PI / 2;
  path.position.set(2.6, 0.008, 1.0);
  root.add(path);

  // LINGKARAN TANAH BASAH di bawah rumpun utama + di bawah rumpun muda
  // (r1: hitam pekat r 1,35 terbaca seperti lubang hitam — dilembutkan)
  const wetMat = new THREE.MeshStandardMaterial({ color: 0x4a3520, roughness: 0.5, transparent: true, opacity: 0.5 });
  const wet1 = mesh(new THREE.CircleGeometry(1.0, 28), wetMat);
  wet1.rotation.x = -Math.PI / 2;
  wet1.scale.set(1, 0.75, 1);
  wet1.position.set(0, 0.012, -0.6);
  root.add(wet1);
  const wet2 = mesh(new THREE.CircleGeometry(0.6, 24), wetMat);
  wet2.rotation.x = -Math.PI / 2;
  wet2.scale.set(1, 0.7, 1);
  wet2.position.set(1.8, 0.012, 0.2);
  root.add(wet2);
  // (kilau genangan dihapus r3: oval abu-abu di r1/r2 terbaca seperti batu)

  // rumpun pisang: utama (0,-1.5), muda (1.8,-0.5), kiri (-3.2,-2.5),
  // latar (±6,-6) + (4.5,-5). Tetesan ujung daun dikumpulkan supaya bisa
  // disembunyikan di siang hari (beat 5: "Tetesan itu hilang").
  const leafDrops: THREE.Mesh[] = [];
  const main = buildBanana(0, -1.5, 1, 1);
  leafDrops.push(...main.drops);
  root.add(main.group);
  const young = buildBanana(1.8, -0.5, 0.62, 2);
  leafDrops.push(...young.drops);
  root.add(young.group);
  const left = buildBanana(-3.2, -2.5, 0.9, 3);
  leafDrops.push(...left.drops);
  root.add(left.group);
  for (const [x, z, s, seed] of [[-6, -6, 1.1, 4], [6, -6, 1.05, 5], [4.5, -5, 0.9, 6], [-5, -4.5, 0.85, 7]] as const) {
    const b = buildBanana(x, z, s, seed);
    leafDrops.push(...b.drops);
    root.add(b.group);
  }
  // pohon latar di tepi
  for (const [x, z, seed] of [[-7.5, -2, 11], [7.5, -2, 12], [-7, 2.5, 13], [7.2, 2.5, 14]] as const) {
    const tr = buildRainTree(seed);
    tr.position.set(x, 0, z);
    root.add(tr);
  }
  // rumah di belakang kiri (r1: di (-4.5,-7.5) hanya pojoknya terlihat)
  const house = buildHouse();
  house.position.set(-3.2, 0, -8);
  root.add(house);
  // rumpun rumput tersebar (tanpa tetesan — yang bertetesan = prop S5)
  for (const [x, z] of [[-2.2, 1.8], [2.2, -2.8], [-1.2, -3.4], [3.4, 1.6], [-4.2, 0.4]] as const) {
    const tuft = buildGrassTuft(false);
    tuft.group.position.set(x, 0, z);
    root.add(tuft.group);
  }

  // kabut pagi: 5 bidang lembut, RENDAH menempel di tanah (y 0,35)
  const mist: THREE.Mesh[] = [];
  const mistBase: number[] = [];
  const mistTex = mistTexture();
  for (let i = 0; i < 5; i++) {
    const m = mesh(
      new THREE.PlaneGeometry(9, 1.4),
      new THREE.MeshBasicMaterial({ map: mistTex, transparent: true, opacity: 0.35, depthWrite: false })
    );
    m.position.set(-6 + i * 3, 0.35 + (i % 2) * 0.2, -4 + (i % 3) * 1.5);
    m.rotation.x = -0.15;
    root.add(m);
    mist.push(m);
    mistBase.push(m.position.x);
  }

  // ---- PROPS per adegan ----
  // daun berembun (beat 4): bilah daun besar condong ke kamera, tetesan
  // kecil menempel di SELURUH permukaan (bukan hanya ujung) — lawan dari
  // tetesan gutasi yang hanya di ujung.
  const dewLeaf = new THREE.Group();
  {
    const { group: leaf } = buildLeaf(2.2, 0.9, 0.05);
    leaf.rotation.x = 0.7;
    dewLeaf.add(leaf);
    // tetesan embun menempel di SELURUH permukaan daun — diletakkan
    // mengikuti lebar bilah (r2: x acak ±0,35 membuat sebagian tetesan
    // melayang di luar bilah yang menyempit di pangkal/ujung).
    // Tetesan harus ANAK dari grup daun (yang dimiringkan rotation.x
    // 0,7) — r3 f1100: tetesan anak grup dewLeaf melayang di udara di
    // atas bilah karena bilahnya miring tapi tetesannya tidak.
    for (let i = 0; i < 46; i++) {
      const y = 0.3 + rnd() * 1.6;
      const t = y / 2.2;
      const halfW = 0.42 * Math.sin(Math.PI * Math.min(0.92, Math.max(0.08, t)));
      const d = mesh(new THREE.SphereGeometry(0.02 + rnd() * 0.012, 8, 6), new THREE.MeshStandardMaterial({ color: 0xe8f4ff, roughness: 0.1 }));
      d.position.set((rnd() - 0.5) * 2 * halfW * 0.8, y, 0.05);
      leaf.add(d);
    }
  }
  dewLeaf.position.set(-2.2, 0.5, 0.0);
  dewLeaf.rotation.y = 0.5;
  dewLeaf.visible = false;
  root.add(dewLeaf);

  // rumput bertetesan (beat 5): 3 rumpun di depan Sinta
  const grass = new THREE.Group();
  const grassDropGroups: THREE.Group[] = [];
  for (const [x, z] of [[0.2, 1.0], [0.9, 1.5], [1.4, 0.8]] as const) {
    const tuft = buildGrassTuft(true);
    tuft.group.position.set(x, 0, z);
    grass.add(tuft.group);
    grassDropGroups.push(tuft.drops);
  }
  grass.visible = false;
  root.add(grass);

  // papan diagram tekanan akar (beat 6, malam)
  const rootBoard = new THREE.Group();
  {
    const frame = mesh(new THREE.BoxGeometry(3.5, 2.15, 0.08), std(0x4a2e18));
    frame.position.set(0, 1.55, 0);
    rootBoard.add(frame);
    const board = mesh(
      new THREE.PlaneGeometry(3.4, 2.05),
      new THREE.MeshBasicMaterial({ map: rootBoardTexture() })
    );
    board.position.set(0, 1.55, 0.05);
    rootBoard.add(board);
    for (const x of [-1.6, 1.6]) {
      const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 1.6, 10), std(0x5d4128));
      post.position.set(x, 0.4, -0.05);
      rootBoard.add(post);
    }
  }
  rootBoard.position.set(0, 0, -0.8);
  rootBoard.visible = false;
  root.add(rootBoard);
  // (panah 3D dihapus r4: kerucut biru besar di depan papan menutupi
  // teks diagram — panah sudah digambar DI DALAM tekstur papan)

  // makro hidatoda (beat 7): bilah daun RAKSASA miring ke kamera — ujung
  // daun + lubang hidatoda (titik-titik gelap) + tetesan besar yang
  // didorong keluar + panah biru kecil dari dalam daun.
  const macroLeaf = new THREE.Group();
  {
    const geo = new THREE.ShapeGeometry(leafShape(2.6, 1.5), 12);
    const blade = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: leafTexture(), roughness: 0.85, side: THREE.DoubleSide }));
    blade.position.y = -1.3;
    macroLeaf.add(blade);
    const rib = mesh(new THREE.BoxGeometry(0.05, 2.4, 0.02), std(0xc8e8a8, 0.9));
    rib.position.set(0, 0, 0.015);
    macroLeaf.add(rib);
    // lubang hidatoda: 5 titik gelap di dekat ujung daun
    for (let i = 0; i < 5; i++) {
      const pore = mesh(new THREE.CircleGeometry(0.035, 10), basic(0x1a2a1a));
      pore.position.set(-0.12 + i * 0.06, 1.05 + (i % 2) * 0.07, 0.03);
      macroLeaf.add(pore);
    }
    // tetesan BESAR di ujung daun — kecil + transparan biru (r3 f2400:
    // bola r 0,17 opaque abu-abu terbaca seperti telur raksasa).
    const big = mesh(new THREE.SphereGeometry(0.11, 16, 12), new THREE.MeshStandardMaterial({ color: 0x9fd0ff, roughness: 0.05, transparent: true, opacity: 0.7 }));
    big.scale.set(1, 1.4, 1);
    big.position.set(0, 1.32, 0.08);
    macroLeaf.add(big);
    const bigHl = mesh(new THREE.SphereGeometry(0.03, 8, 6), basic(0xffffff));
    bigHl.position.set(-0.03, 1.4, 0.17);
    macroLeaf.add(bigHl);
    // panah biru: air didorong keluar dari dalam daun — menunjuk KE ATAS
    // ke arah tetesan (r3: rotation.z -0,9 membuat ujungnya ke bawah-kiri)
    const arrow = mesh(new THREE.ConeGeometry(0.07, 0.32, 10), new THREE.MeshBasicMaterial({ color: 0x2a6ac8 }));
    arrow.position.set(0.25, 1.05, 0.06);
    arrow.rotation.z = -0.3;
    macroLeaf.add(arrow);
  }
  macroLeaf.position.set(1.2, 0.55, 1.0);
  macroLeaf.rotation.x = -0.25;
  macroLeaf.rotation.z = 0.12;
  macroLeaf.visible = false;
  root.add(macroLeaf);

  // papan diagram langit vs akar (beat 8)
  const skyBoard = new THREE.Group();
  {
    const frame = mesh(new THREE.BoxGeometry(3.6, 2.2, 0.08), std(0x4a2e18));
    frame.position.set(0, 1.55, 0);
    skyBoard.add(frame);
    const board = mesh(
      new THREE.PlaneGeometry(3.5, 2.1),
      new THREE.MeshStandardMaterial({ map: skyBoardTexture(), roughness: 0.85 })
    );
    board.position.set(0, 1.55, 0.05);
    skyBoard.add(board);
    for (const x of [-1.65, 1.65]) {
      const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 1.6, 10), std(0x5d4128));
      post.position.set(x, 0.4, -0.05);
      skyBoard.add(post);
    }
  }
  skyBoard.position.set(0, 0, -0.8);
  skyBoard.visible = false;
  root.add(skyBoard);

  // tetesan JATUH dari ujung daun rumpun utama (pagi): 2 bola yang
  // jatuh berulang, deterministik dari frame (update()).
  const fallDrops: THREE.Mesh[] = [];
  for (let i = 0; i < 2; i++) {
    const d = mesh(new THREE.SphereGeometry(0.03, 10, 8), new THREE.MeshStandardMaterial({ color: 0xbfe0ff, roughness: 0.05, transparent: true, opacity: 0.75 }));
    d.scale.y = 1.4;
    root.add(d);
    fallDrops.push(d);
  }

  return { root, hemi, sun, amb, sunDisc, moonDisc, mist, mistBase, dewLeaf, grass, grassDropGroups, rootBoard, macroLeaf, skyBoard, fallDrops, fallTip: main.tipWorld, leafDrops };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xe8f2d8);
  private kirno: RianChar;
  private sinta: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);

    this.kirno = new RianChar(KIRNO_OUTFIT, 6);
    this.sinta = new RianChar(SINTA_OUTFIT, 2);
    root.add(this.kirno.group, this.sinta.group);
    void CAPTIONS;
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "kirno": return this.kirno;
      case "sinta": return this.sinta;
      default: return null;
    }
  }

  private setLight(kind: string) {
    const W = this.dunia;
    const A = LIGHTS[kind] ?? LIGHTS.pagi;
    this.background.set(A.bg);
    W.hemi.color.set(A.hemi);
    W.hemi.groundColor.set(A.hemiGround);
    W.hemi.intensity = A.hemiInt;
    W.sun.color.set(A.sun);
    W.sun.intensity = A.sunInt;
    W.amb.color.set(A.amb);
    W.amb.intensity = A.ambInt;
    W.sunDisc.visible = A.sunDisc;
    W.moonDisc.visible = A.moonDisc;
    // kabut hanya di pagi hari
    W.mist.forEach((m) => { m.visible = kind === "pagi"; });
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    // Adegan BERVARIASI (bukan 300 frame seragam): t lokal dari
    // SCENE_STARTS, panjang dari SCENE_FRAMES.
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;

    // Rian camera: long shots, satu reframe di 55% (glide bila kecil,
    // cut bila besar), push-in eksponensial lambat, kick 7 frame.
    // PENGECUALIAN adegan 5: reframe + ganti cahaya PAGI->SIANG harus
    // tepat saat narasi "Ia memeriksa siang hari" (48.77 dtk = frame
    // 1463, t lokal 182) — bukan di 55% (frame 1675, 7 dtk terlambat;
    // still f1500 r2: caption "siang hari" tapi visual masih pagi).
    let plan: ShotPlan[] = planShots(scene, sceneLen);
    if (sceneId === 5) {
      const shots5 = scene.shots ?? [scene.cam];
      plan = [
        { shot: shots5[0], start: 0, len: 182 },
        { shot: shots5[1], start: 182, len: sceneLen - 182 },
      ];
    }
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // Beat 5: shot 1 pagi, shot 2 SIANG (tetesan hilang di siang terik).
    const lightKind = sceneId === 5 && shotIdx === 1 ? "siang" : scene.light;
    this.setLight(lightKind);

    // kabut pagi melayang pelan (deterministik dari frame)
    this.dunia.mist.forEach((m, i) => {
      m.position.x = this.dunia.mistBase[i] + Math.sin(f * 0.002 + i * 1.7) * 0.4;
    });

    // driveCam DULU, baru karakter: RianChar.faceCamera() memakai
    // cam.position — kalau driveCam belakangan, faceCamera memakai posisi
    // kamera frame SEBELUMNYA (lag 1 frame di video; di renderStill
    // karakter tampak seperti garis tipis).
    driveCam(cam, plan, t, f, KICKS);

    // sembunyikan semua karakter, tampilkan yang ada di adegan ini
    for (const c of [this.kirno, this.sinta]) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY; // pose-to-pose cepat, kaki menapak
      c.faceCamera(cam.position);
    }

    // props per adegan
    this.dunia.dewLeaf.visible = sceneId === 4;
    this.dunia.grass.visible = sceneId === 5;
    // tetesan rumput hanya di shot pagi (shot 1); di shot siang hilang
    this.dunia.grassDropGroups.forEach((d) => { d.visible = sceneId === 5 && shotIdx === 0; });
    this.dunia.rootBoard.visible = sceneId === 6;
    this.dunia.macroLeaf.visible = sceneId === 7;
    this.dunia.skyBoard.visible = sceneId === 8;

    // tetesan jatuh dari ujung daun rumpun utama — hanya di pagi hari
    // (bukan malam, bukan siang). Siklus 90 frame, deterministik.
    // Tetesan DI UJUNG DAUN juga hilang di siang hari (beat 5).
    const showFall = lightKind === "pagi";
    this.dunia.leafDrops.forEach((d) => { d.visible = showFall; });
    this.dunia.fallDrops.forEach((d, i) => {
      if (!showFall) { d.visible = false; return; }
      const cyc = ((f * 0.6 + i * 45) % 90) / 90;
      d.visible = cyc < 0.85;
      const tip = this.dunia.fallTip;
      d.position.set(tip.x, tip.y - cyc * tip.y, tip.z);
      const s = 1 - cyc * 0.3;
      d.scale.set(s, 1.4 * s, s);
    });

    void this.lastScene;
    this.lastScene = sceneId;
  }
}
