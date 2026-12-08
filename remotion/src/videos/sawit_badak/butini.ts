// SawitBadak — Sawit vs Badak Sumatera, video Shorts baru.
// TIGA DUNIA dalam satu scene graph (offset sumbu x): hutan hujan Sumatera
// (x=0), kebun sawit (x=48), suaka margasatwa Rawa Singkil (x=96).
// Crossfade antar zona = dip overlay di SawitBadak.tsx (grammar RianShort).
// STYLE (dikunci dari referensi Bu Tini + analisis @kononkatanyaya):
//   - Karakter manusia: flat 2D cutout RianChar (kepala bulat SANGAT besar,
//     badan kecil, mata titik, outline hitam TEBAL, warna flat hangat,
//     mulut TERTUTUP (tanpa lip-sync).
//   - Badak: custom 3D dari primitif ber-outline (tubuh tambun berbulu,
//     dua cula kecil; badak Jawa satu cula, lebih kecil, lebih gelap).
//     Gerakan pose-to-pose tegas dan cepat, tahan di pose akhir —
//     HINDARI sway/drift sinus lambat (aturan pengguna 28 Nov 2026).
//   - Seeded PRNG mulberry32 (seed 20261128) — JANGAN pakai Math.random()
//     tanpa seed di mana pun (anti-kedip, terbukti 28 Nov 2026).
import * as THREE from "three";
import { STORY, FPS, SCENE_FRAMES, CAPTIONS, TOTAL, type PropKind, type PropState } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";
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
const rnd = mulberry32(20261128);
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
  // kulit batang sawit: cokelat dengan cincin-cincin bekas pelepah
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

// Papan suaka (aturan TEKS JELAS, pengguna 28 Nov 2026): teks putih tebal,
// harus TERBACA di shot wide.
function signReserveTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 288, (g, w, h) => {
    g.fillStyle = "#2e6b34";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 8;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 64px 'DejaVu Sans', sans-serif";
    g.fillText("SUAKA MARGASATWA", w / 2, 78);
    g.font = "900 72px 'DejaVu Sans', sans-serif";
    g.fillText("RAWA SINGKIL", w / 2, 178);
    g.font = "700 36px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffd21f";
    g.fillText("KAWASAN LINDUNG", w / 2, 252);
  });
}

function countBoardTexture(): THREE.CanvasTexture {
  return canvasTex(768, 512, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5a3a22";
    g.lineWidth = 10;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#2a2a2a";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 64px 'DejaVu Sans', sans-serif";
    g.fillText("BADAK SUMATERA", w / 2, 62);
    g.font = "700 44px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#5a3a22";
    g.fillText("SISA DI ALAM LIAR", w / 2, 128);
    // tiga baris kosong — angka 47 / 45 / 40 muncul satu per satu.
    // Baris (pusat tekstur y 220 / 320 / 420) -> papan y 1,67 / 1,34 / 1,02.
    for (const y of [270, 370, 470]) {
      g.strokeStyle = "#8a6a42";
      g.lineWidth = 4;
      g.beginPath();
      g.moveTo(90, y);
      g.lineTo(w - 90, y);
      g.stroke();
    }
  });
}

function countNumberTexture(n: string): THREE.CanvasTexture {
  return canvasTex(256, 128, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.fillStyle = "#c0353a";
    g.font = "900 92px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText(n, w / 2, h / 2 + 4);
  });
}

// Foto kenangan: potret badak profil (digambar 2D di kanvas) + caption.
function photoTexture(): THREE.CanvasTexture {
  return canvasTex(512, 640, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5a3a22";
    g.lineWidth = 10;
    g.strokeRect(8, 8, w - 16, h - 16);
    // langit foto
    g.fillStyle = "#cfe3c8";
    g.fillRect(24, 24, w - 48, 380);
    // badak profil (menghadap kanan): tubuh, kepala, cula, kaki, ekor
    g.fillStyle = "#8a7a6a";
    g.strokeStyle = "#241726";
    g.lineWidth = 7;
    g.beginPath(); // tubuh tambun
    g.ellipse(220, 270, 130, 78, 0, 0, Math.PI * 2);
    g.fill(); g.stroke();
    g.beginPath(); // kepala
    g.arc(350, 240, 52, 0, Math.PI * 2);
    g.fill(); g.stroke();
    g.fillStyle = "#e8dcc8"; // dua cula kecil
    g.beginPath();
    g.moveTo(388, 205); g.lineTo(404, 158); g.lineTo(416, 208); g.closePath();
    g.fill(); g.stroke();
    g.beginPath();
    g.moveTo(360, 196); g.lineTo(370, 162); g.lineTo(380, 198); g.closePath();
    g.fill(); g.stroke();
    g.fillStyle = "#8a7a6a"; // telinga
    g.beginPath();
    g.ellipse(318, 196, 16, 22, -0.4, 0, Math.PI * 2);
    g.fill(); g.stroke();
    g.fillStyle = "#111111"; // mata titik
    g.beginPath();
    g.arc(362, 232, 7, 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = "#241726"; // kaki
    g.lineWidth = 7;
    for (const lx of [140, 185, 260, 300]) {
      g.beginPath();
      g.moveTo(lx, 330); g.lineTo(lx, 388);
      g.stroke();
    }
    g.beginPath(); // ekor
    g.moveTo(96, 250); g.quadraticCurveTo(70, 300, 82, 340);
    g.stroke();
    // caption foto
    g.fillStyle = "#2a2a2a";
    g.font = "900 52px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.fillText("BADAK SUMATERA", w / 2, 470);
    g.font = "700 36px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#5a3a22";
    g.fillText("FOTO KENANGAN", w / 2, 530);
  });
}

// ---------------------------------------------------------------- characters
// PETANI SAWIT: kaos hijau, topi caping (cap warna jerami), celana gelap.
// RANGER: seragam hijau, topi rimba (cap hijau tua), sepatu gelap.
const PETANI_OUTFIT: Outfit = { jacket: "#4a7a3a", pants: "#3b3f52", boots: "#4a3426", hat: "cap", cap: "#d8b25a" };
const RANGER_OUTFIT: Outfit = { jacket: "#2e6b34", pants: "#3d4440", boots: "#2a2a2a", hat: "cap", cap: "#1e4a24" };
const SEED: Record<string, number> = { petani: 5, ranger: 3 };
const KICKS: Kick[] = [
  [38.8, 0.6], // "Kenapa?" — habitat terpotong
  [51.2, 0.5], // "Bahkan di dalam suaka..." — Rawa Singkil
  [72.8, 0.5], // "Tenang saja..." — foto badak
];

// ---------------------------------------------------------------- props
function buildRainTree(seed: number): THREE.Group {
  // pohon hujan tropis: batang tinggi + kanopi bola-bola hijau gelap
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

function mistTexture(): THREE.CanvasTexture {
  // kabut lembut: putih di tengah, memudar ke transparan di tepi —
  // bidang polos terbaca sebagai "dinding abu-abu" (still f60/f150).
  return canvasTex(256, 128, (g, w, h) => {
    const grad = g.createRadialGradient(w / 2, h / 2, 4, w / 2, h / 2, w / 2);
    grad.addColorStop(0, "rgba(255,255,255,0.85)");
    grad.addColorStop(0.55, "rgba(255,255,255,0.35)");
    grad.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
  });
}

function buildFern(): THREE.Group {
  // pakis: 6 daun kerucut pipih menyebar dari pangkal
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

function buildBush(r: number, color: number): THREE.Group {
  const b = outlined(new THREE.SphereGeometry(r, 16, 12), std(color, 0.9), 1.04);
  b.position.y = r * 0.55;
  const g = new THREE.Group();
  g.add(b);
  return g;
}

function buildPalm(seed: number, scale = 1): THREE.Group {
  // kelapa sawit: batang bersisik + 9 pelepah menjuntai + tandan buah.
  // scale < 1 = sawit muda (pita tengah kebun — ditanam ulang, lebih
  // pendek dari pohon hutan di pulau-pulau, supaya wide fragmentasi
  // adegan 5 bisa melihat pulau di atas pita sawit).
  const g = new THREE.Group();
  const trunk = mesh(
    new THREE.CylinderGeometry(0.13, 0.19, 3.4, 10),
    new THREE.MeshStandardMaterial({ map: barkTexture(), roughness: 1 })
  );
  trunk.position.y = 1.7;
  trunk.rotation.z = (rnd() - 0.5) * 0.1;
  g.add(trunk);
  const frondCols = [0x3f7a34, 0x4a8a3c];
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2 + seed * 0.35;
    const frond = mesh(new THREE.ConeGeometry(0.34, 1.7, 6), std(frondCols[i % 2], 0.9));
    frond.scale.set(1, 1, 0.14);
    // kerucut menunjuk +y; putar ke luar-bawah (droop ~70 derajat)
    frond.position.set(Math.cos(a) * 0.7, 3.45, Math.sin(a) * 0.7);
    frond.rotation.order = "YXZ";
    frond.rotation.y = -a + Math.PI / 2;
    frond.rotation.x = 1.2;
    g.add(frond);
  }
  // tandan buah segar (TBS): bola-bola oranye di pangkal pelepah
  const tbsCols = [0xd86a20, 0xc25a18, 0xe07a28];
  for (let i = 0; i < 3; i++) {
    const a = seed * 1.3 + i * 2.1;
    const b = outlined(new THREE.SphereGeometry(0.2, 12, 10), std(tbsCols[i % 3], 0.85), 1.05);
    b.position.set(Math.cos(a) * 0.28, 3.15, Math.sin(a) * 0.28);
    g.add(b);
  }
  g.scale.setScalar(scale);
  return g;
}

function buildTruck(): THREE.Group {
  // truk pengangkut TBS: bak + kabin + 4 roda + tumpukan tandan
  const g = new THREE.Group();
  const bed = outlined(new THREE.BoxGeometry(2.4, 0.8, 1.2), std(0x7a4a30), 1.03);
  bed.position.set(-0.4, 0.85, 0);
  g.add(bed);
  const cab = outlined(new THREE.BoxGeometry(1.1, 1.1, 1.1), std(0xd8b25a), 1.03);
  cab.position.set(1.35, 0.95, 0);
  g.add(cab);
  const shield = mesh(new THREE.PlaneGeometry(0.8, 0.55), std(0x9ac8d8, 0.4));
  shield.position.set(1.92, 1.1, 0);
  shield.rotation.y = Math.PI / 2;
  g.add(shield);
  for (const [x, z] of [[-1.2, 0.55], [-1.2, -0.55], [1.3, 0.55], [1.3, -0.55]] as const) {
    const wheel = mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.22, 14), std(0x1a1a1a, 0.8));
    wheel.rotation.x = Math.PI / 2;
    wheel.position.set(x, 0.32, z);
    g.add(wheel);
  }
  for (let i = 0; i < 5; i++) {
    const b = outlined(new THREE.SphereGeometry(0.2, 10, 8), std(i % 2 ? 0xd86a20 : 0xc25a18, 0.85), 1.05);
    b.position.set(-1.1 + i * 0.42, 1.35, (i % 2 ? 0.22 : -0.22));
    g.add(b);
  }
  return g;
}

function buildDodos(): THREE.Group {
  // dodos (sabit panen sawit): gagang kayu + bilah melengkung.
  // Bilah dibuat lebih gelap dan gagang lebih tebal — di still f500
  // bilah perak terangnya terbaca seperti bulan sabit putih melayang.
  const g = new THREE.Group();
  const handle = mesh(new THREE.CylinderGeometry(0.07, 0.08, 1.0, 8), std(0x6b4a2f));
  handle.position.y = 0.5;
  g.add(handle);
  const blade = mesh(new THREE.TorusGeometry(0.3, 0.05, 8, 14, Math.PI * 0.7), std(0x7a8088, 0.5));
  blade.position.set(0.16, 1.08, 0);
  blade.rotation.z = Math.PI * 0.15;
  g.add(blade);
  return g;
}

// ---------------------------------------------------------------- badak
// Badak Sumatera, custom 3D dari primitif ber-outline — BUKAN RianChar
// (RianChar menggambar manusia). Hadap lokal +x: kepala di +x, ekor di -x.
// Pusat kepala lokal (0.92, 1.02, 0) — dipakai scan anti-tembus.
// Varian: "badak" = Sumatera (dua cula, #8a7a6a), "badak2" = Jawa
// (satu cula, lebih kecil 0.92, lebih gelap #7a6a5c).
export type RhinoVariant = "badak" | "badak2";
type RhinoParts = {
  group: THREE.Group;
  head: THREE.Group;
  earL: THREE.Group;
  earR: THREE.Group;
  tail: THREE.Group;
  legFL: THREE.Group;
  legFR: THREE.Group;
  legBL: THREE.Group;
  legBR: THREE.Group;
};
function buildRhino(variant: RhinoVariant): RhinoParts {
  const skin = variant === "badak" ? 0x8a7a6a : 0x7a6a5c;
  const hornCol = 0xe8dcc8;
  const dark = 0x4a3a2a;
  const group = new THREE.Group();
  // tubuh tambun: bola diskala (panjang 1.66, tinggi 1.04, lebar 0.88)
  const body = outlined(new THREE.SphereGeometry(0.55, 22, 16), std(skin, 0.95), 1.04);
  body.scale.set(1.5, 0.95, 0.8);
  body.position.set(0, 0.82, 0);
  group.add(body);
  // kepala (pivot di leher, agar bisa menunduk / menoleh)
  const head = new THREE.Group();
  head.position.set(0.72, 1.0, 0);
  const skull = outlined(new THREE.SphereGeometry(0.3, 20, 14), std(skin, 0.95), 1.05);
  skull.scale.set(1.35, 0.95, 0.9);
  skull.position.set(0.2, 0.02, 0);
  head.add(skull);
  // moncong: kecil dan menempel di kepala, sedikit lebih gelap dari
  // tengkorak supaya moncongnya terbaca (sebelumnya bola besar sewarna
  // kepala — di close-up depan terbaca seperti bola terpisah, still f800).
  const snoutCol = shade(skin, 0.82);
  const snout = outlined(new THREE.SphereGeometry(0.16, 14, 10), std(snoutCol, 0.95), 1.05);
  snout.scale.set(1.25, 0.8, 0.85);
  snout.position.set(0.52, -0.08, 0);
  head.add(snout);
  // dua cula kecil DI ATAS MONCONG, menunjuk ke depan-atas — dari depan
  // cula harus terlihat di sisi moncong, bukan tersembunyi di belakangnya.
  // Cula dibuat BESAR (dulu r 0.085/0.06) — di wide f150/f950 cula hampir
  // tak terlihat dan badak terbaca seperti sapi.
  const hornF = mesh(new THREE.ConeGeometry(0.11, 0.38, 10), std(hornCol, 0.7));
  hornF.position.set(0.62, 0.1, 0);
  hornF.rotation.z = -1.1;
  head.add(hornF);
  if (variant === "badak") {
    const hornR = mesh(new THREE.ConeGeometry(0.08, 0.22, 10), std(hornCol, 0.7));
    hornR.position.set(0.42, 0.22, 0);
    hornR.rotation.z = -0.7;
    head.add(hornR);
  }
  // telinga: kecil, di SISI-BELAKANG kepala, menjuntai ke luar — bukan di
  // puncak (di f800 telinga di puncak terbaca seperti tanduk tambahan).
  // rotation.x 1.1 = telinga terkulai ke samping, bukan tegak ke atas.
  const mkEar = (z: number, side: 1 | -1) => {
    const ear = new THREE.Group();
    ear.position.set(-0.08, 0.18, z);
    const e = mesh(new THREE.ConeGeometry(0.06, 0.1, 8), std(skin, 0.9));
    e.scale.set(1, 1, 0.5);
    e.position.y = 0.04;
    ear.add(e);
    ear.rotation.x = side * 1.1;
    head.add(ear);
    return ear;
  };
  const earL = mkEar(0.32, 1);
  const earR = mkEar(-0.32, -1);
  // mata titik (gaya flat RianShort)
  for (const z of [0.24, -0.24]) {
    const eye = mesh(new THREE.SphereGeometry(0.045, 10, 8), basic(0x111111));
    eye.position.set(0.38, 0.1, z);
    head.add(eye);
  }
  group.add(head);
  // jambul bulu di punggung: garis surai rendah dan tipis (kotak 1,5 m
  // sebelumnya terbaca seperti papan gelap di punggung — still f1100).
  // Rumbai kecil di leher DIHAPUS — di still f650 terbaca seperti
  // duri-duri kecil di leher.
  const mane = mesh(new THREE.BoxGeometry(1.0, 0.04, 0.12), std(dark, 1));
  mane.position.set(0, 1.26, 0);
  group.add(mane);
  // ekor: batang tipis + rumbai, pivot di pangkal
  const tail = new THREE.Group();
  tail.position.set(-0.85, 0.95, 0);
  const tailRod = mesh(new THREE.CylinderGeometry(0.03, 0.025, 0.42, 8), std(dark, 1));
  tailRod.position.y = -0.2;
  tail.add(tailRod);
  const tuft = mesh(new THREE.SphereGeometry(0.075, 10, 8), std(dark, 1));
  tuft.position.y = -0.42;
  tail.add(tuft);
  tail.rotation.z = 0.5;
  group.add(tail);
  // kaki: 4 pivot di pinggul/bahu, silinder digantung (ayun = rotasi z)
  const mkLeg = (x: number, z: number) => {
    const pivot = new THREE.Group();
    pivot.position.set(x, 0.55, z);
    const leg = outlined(new THREE.CylinderGeometry(0.1, 0.09, 0.55, 10), std(skin, 0.95), 1.06);
    leg.position.y = -0.27;
    pivot.add(leg);
    group.add(pivot);
    return pivot;
  };
  const legFL = mkLeg(0.52, 0.26);
  const legFR = mkLeg(0.52, -0.26);
  const legBL = mkLeg(-0.52, 0.26);
  const legBR = mkLeg(-0.52, -0.26);
  // bayangan kontak di tanah (seperti RianChar)
  const shadow = new THREE.Mesh(
    new THREE.CircleGeometry(0.95, 24),
    new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.2, depthWrite: false })
  );
  shadow.rotation.x = -Math.PI / 2;
  shadow.scale.set(1.1, 0.55, 1);
  shadow.position.y = 0.015;
  group.add(shadow);
  return { group, head, earL, earR, tail, legFL, legFR, legBL, legBR };
}

// Pose badak, pose-to-pose tegas dan cepat (aturan 28 Nov 2026):
// 4 pose kunci per aksi; di dalam satu shot, transisi selesai di 30%
// pertama, lalu pose akhir DITAHAN 70% sisanya — sama seperti poseOpts.
type RhinoKey = {
  legFL?: number; legFR?: number; legBL?: number; legBR?: number;
  headPitch?: number; headYaw?: number; ear?: number; tail?: number; shiftX?: number;
};
const RHINO_KEYS: Record<string, RhinoKey[]> = {
  walk: [
    { legFL: 0.35, legFR: -0.35, legBL: -0.35, legBR: 0.35, headPitch: 0.05, shiftX: 0.08 },
    { legFL: -0.35, legFR: 0.35, legBL: 0.35, legBR: -0.35, headPitch: -0.05, shiftX: -0.08 },
    { legFL: 0.3, legFR: -0.3, legBL: -0.3, legBR: 0.3, headPitch: 0.08, ear: 0.2, shiftX: 0.06 },
    { legFL: -0.3, legFR: 0.3, legBL: 0.3, legBR: -0.3, headPitch: 0, tail: 0.3, shiftX: -0.06 },
  ],
  graze: [
    { headPitch: -0.5, legFL: 0.05, legFR: -0.05 },
    { headPitch: -0.38, legFL: -0.05, legFR: 0.05 },
    { headPitch: 0.15, headYaw: 0.3, ear: 0.25 }, // angkat kepala, menoleh
    { headPitch: -0.45, tail: 0.25 },
  ],
  look: [
    { headPitch: 0.1, headYaw: 0.3, ear: 0.2 },
    { headPitch: 0.15, headYaw: -0.3 },
    { headPitch: 0.05, headYaw: 0.2, ear: 0.3, tail: -0.2 },
    { headPitch: 0.12, headYaw: -0.15, tail: 0.2 },
  ],
  stand: [
    { ear: 0.2, tail: 0.3 },
    { ear: 0, tail: -0.3, headPitch: 0.05 },
    { headPitch: 0.08, tail: 0.2 },
    { ear: 0.25, tail: 0, headYaw: 0.15 },
  ],
};
function rhinoPose(action: string | undefined, shotIdx: number, lu: number): RhinoKey {
  const keys = RHINO_KEYS[action ?? "stand"] ?? RHINO_KEYS.stand;
  const a = keys[shotIdx % keys.length];
  const b = keys[(shotIdx + 1) % keys.length];
  const e = smooth(clamp01(lu / 0.30));
  const g = (x: number | undefined, y: number | undefined) => lerp(x ?? 0, y ?? 0, e);
  return {
    legFL: g(a.legFL, b.legFL), legFR: g(a.legFR, b.legFR),
    legBL: g(a.legBL, b.legBL), legBR: g(a.legBR, b.legBR),
    headPitch: g(a.headPitch, b.headPitch), headYaw: g(a.headYaw, b.headYaw),
    ear: g(a.ear, b.ear), tail: g(a.tail, b.tail), shiftX: g(a.shiftX, b.shiftX),
  };
}
function applyRhinoPose(p: RhinoParts, pose: RhinoKey) {
  p.legFL.rotation.z = pose.legFL ?? 0;
  p.legFR.rotation.z = pose.legFR ?? 0;
  p.legBL.rotation.z = pose.legBL ?? 0;
  p.legBR.rotation.z = pose.legBR ?? 0;
  p.head.rotation.z = pose.headPitch ?? 0;
  p.head.rotation.y = pose.headYaw ?? 0;
  p.earL.rotation.x = pose.ear ?? 0;
  p.earR.rotation.x = -(pose.ear ?? 0);
  p.tail.rotation.y = pose.tail ?? 0;
}

// ---------------------------------------------------------------- papan & foto
function buildSignReserve(): THREE.Group {
  const g = new THREE.Group();
  // papan 3,0 x 1,0 m (dulu 3,6 m — di medium shot ranger papan
  // terpotong kiri-kanan, still f1700). Tiang di LUAR papan (±1,65) dan
  // sedikit di belakang (z -0,1) — sebelumnya tiang di dalam rentang
  // papan dan permukaan silindernya menjorok ke depan bidang papan,
  // menutupi huruf "S" (still f1550).
  for (const x of [-1.65, 1.65]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 2.2, 10), std(0x5d4128));
    post.position.set(x, 1.1, -0.1);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(3.1, 1.05, 0.08), std(0x4a2e18));
  frame.position.set(0, 1.95, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(3.0, 1.0),
    new THREE.MeshStandardMaterial({ map: signReserveTexture(), roughness: 0.85 })
  );
  board.position.set(0, 1.95, 0.05);
  g.add(board);
  return g;
}

function buildCountBoard(): {
  group: THREE.Group;
  numbers: THREE.Mesh[];
} {
  const group = new THREE.Group();
  for (const x of [-1.25, 1.25]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 2.0, 10), std(0x5d4128));
    post.position.set(x, 1.0, 0);
    group.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(2.9, 1.75, 0.08), std(0x4a2e18));
  frame.position.set(0, 1.55, 0);
  group.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(2.8, 1.65),
    new THREE.MeshStandardMaterial({ map: countBoardTexture(), roughness: 0.85 })
  );
  board.position.set(0, 1.55, 0.05);
  group.add(board);
  // angka 47 / 45 / 40 — muncul satu per satu mengikuti hitungan narator.
  // Posisi y diselaraskan dengan baris tekstur (pusat baris y 1,67 / 1,34 /
  // 1,02); sebelumnya angka 47 menimpa subtitle "SISA DI ALAM LIAR".
  const numbers: THREE.Mesh[] = [];
  for (let i = 0; i < 3; i++) {
    const n = mesh(
      new THREE.PlaneGeometry(0.8, 0.4),
      new THREE.MeshBasicMaterial({ map: countNumberTexture(["47", "45", "40"][i]), transparent: true })
    );
    n.position.set(0.55, 1.67 - i * 0.33, 0.08);
    n.visible = false;
    group.add(n);
    numbers.push(n);
  }
  return { group, numbers };
}

function buildPhotoFrame(): THREE.Group {
  const g = new THREE.Group();
  // kuda-kuda (easel): dua kaki miring + palang. Miring hanya 0,08 rad —
  // sebelumnya 0,18 rad membuat ujung kaki menjorok ke DEPAN bidang foto
  // dan terbaca sebagai dua batang cokelat di atas foto (still f2300).
  for (const s of [-1, 1]) {
    const leg = mesh(new THREE.BoxGeometry(0.09, 2.1, 0.09), std(0x6b4a2f));
    leg.position.set(s * 0.55, 0.95, -0.12);
    leg.rotation.x = 0.08;
    leg.rotation.z = -s * 0.12;
    g.add(leg);
  }
  const frame = outlined(new THREE.BoxGeometry(1.8, 2.2, 0.07), std(0x5d4128), 1.03);
  frame.position.set(0, 1.35, 0);
  g.add(frame);
  const photo = mesh(
    new THREE.PlaneGeometry(1.65, 2.05),
    new THREE.MeshStandardMaterial({ map: photoTexture(), roughness: 0.85 })
  );
  photo.position.set(0, 1.35, 0.05);
  g.add(photo);
  return g;
}

// ---------------------------------------------------------------- dunia
// Layout (absolut): tanah y=0; hutan di x=0, kebun sawit di x=48, suaka di
// x=96. Tiap zona punya tanah sendiri (lingkaran r=17) supaya kamera yang
// melompat antar zona tidak melihat tanah zona lain.
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
  sunDisc: boolean; sunDiscPos: [number, number, number];
};
const LIGHTS: Record<string, LightParams> = {
  pagi: { bg: 0xd8e8c8, hemi: 0xe8f2d8, hemiGround: 0x3a4a2a, hemiInt: 1.15, sun: 0xffe8c0, sunInt: 1.15, amb: 0x8a7a68, ambInt: 0.45, sunDisc: true, sunDiscPos: [5.5, 5.5, -13.5] },
  siang: { bg: 0xa8d8e8, hemi: 0xf2f8ff, hemiGround: 0x4a5a3a, hemiInt: 1.35, sun: 0xfff2d0, sunInt: 1.6, amb: 0x9ab0c0, ambInt: 0.5, sunDisc: true, sunDiscPos: [6.5, 7.5, -13.5] },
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
  mist: THREE.Mesh[];
  mistBase: number[];
  sign: THREE.Group;
  countBoard: THREE.Group;
  countNumbers: THREE.Mesh[];
  photo: THREE.Group;
  truck: THREE.Group;
  dodos: THREE.Group;
} {
  const root = new THREE.Group();

  const hemi = new THREE.HemisphereLight(0xe8f2d8, 0x3a4a2a, 1.15);
  const sun = new THREE.DirectionalLight(0xffe8c0, 1.15);
  sun.position.set(6, 3, 6);
  const amb = new THREE.AmbientLight(0x8a7a68, 0.45);
  root.add(hemi, sun, amb);

  const sunDisc = mesh(
    new THREE.CircleGeometry(1.1, 32),
    new THREE.MeshBasicMaterial({ color: 0xffe9b0, transparent: true, opacity: 0.9, fog: false })
  );
  sunDisc.position.set(5.5, 5.5, -13.5);
  root.add(sunDisc);

  // ---- ZONA HUTAN (x=0) ----
  root.add(buildZoneGround(0, "#5a7a3a"));
  const treeSpots: [number, number, number][] = [
    [-5.5, -5.0, 1], [5.5, -5.2, 2], [-6.5, -1.0, 3], [6.5, -1.5, 4],
    [4.2, -7.0, 5], [-4.0, -7.2, 6], [7.5, 1.5, 7], [-7.5, 2.0, 8],
  ];
  for (const [x, z, seed] of treeSpots) {
    const tr = buildRainTree(seed);
    tr.position.set(x, 0, z);
    root.add(tr);
  }
  for (const [x, z] of [[-4.6, -3.4], [4.6, -3.6], [-5.2, 2.8], [5.2, 2.6], [-4.8, 3.4]] as const) {
    // pakis hanya di tepi zona — yang di tengah depan menutupi kamera
    // (still f1100: pakis raksasa di depan lensa).
    const fern = buildFern();
    fern.position.set(x, 0, z);
    root.add(fern);
  }
  for (const [x, z, s, c] of [[-3.8, -2.2, 0.6, 0x3a7a35], [3.9, -2.4, 0.65, 0x2f6b2f], [-4.4, 0.8, 0.5, 0x4a8a44]] as const) {
    const bush = buildBush(s, c);
    bush.position.set(x, 0, z);
    root.add(bush);
  }
  // sungai kecil di depan (z=6): jalur biru + kilau
  const river = mesh(new THREE.PlaneGeometry(16, 1.6), std(0x6a9ab8, 0.6));
  river.rotation.x = -Math.PI / 2;
  river.position.set(0, 0.02, 6.0);
  root.add(river);
  for (const [x, z, w] of [[-3, 5.7, 2.2], [2, 6.3, 1.8], [5, 5.8, 1.4]] as const) {
    const streak = mesh(new THREE.PlaneGeometry(w, 0.12), basic(0xa8c8d8));
    streak.rotation.x = -Math.PI / 2;
    streak.position.set(x, 0.03, z);
    root.add(streak);
  }
  // kabut pagi: 5 bidang lembut bergradien, RENDAH menempel di tanah
  // (y 0,35, tinggi 1,4) dan di belakang zona aksi (z -4..-1) — bidang
  // kabut yang tinggi/di depan foto terbaca sebagai garis abu-abu lurus
  // melintasi frame (still f2300: garis di tengah foto).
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

  // dua pohon latar tinggi di belakang (mengisi langit kosong di wide —
  // still f60/f150: 40% atas frame hanya langit polos).
  for (const [x, z] of [[-2.5, -8.5], [2.5, -8.5]] as const) {
    const tr = buildRainTree(9);
    tr.position.set(x, 0, z);
    tr.scale.setScalar(1.25);
    root.add(tr);
  }

  // ---- ZONA KEBUN SAWIT (x=48) ----
  root.add(buildZoneGround(48, "#7a8a4a"));
  // jalan tanah membujur (z) di sisi timur kebun — sempit (3 m) dan di
  // y=0.008 supaya tidak z-fighting dengan bayangan kontak karakter
  // (still f500: bayangan berbentuk bintang di atas jalan).
  const road = mesh(new THREE.PlaneGeometry(3.0, 15), std(0x8a6a4a, 1));
  road.rotation.x = -Math.PI / 2;
  road.position.set(50.0, 0.008, 1.0);
  root.add(road);
  // barisan sawit: pita tengah sawit MUDA (lokal x -1.5..1.5, tinggi
  // ~2,2 m) + baris luar sawit dewasa (lokal ±8.5, ±9.5). TIDAK ada sawit
  // di lokal ±2..±7 — di situlah dua pulau hutan (fragmentasi, adegan 5)
  // berdiri, supaya pulau dan sawit tidak bercampur (still f1400: kamera
  // di dalam rimbun batang sawit; f1250: pita sawit dewasa menutupi pulau
  // di wide). Pita tengah yang muda membuat wide adegan 5 bisa melihat
  // kedua pulau di atas pita.
  for (const lx of [-1.5, -0.5, 0.5, 1.5]) {
    for (const lz of [-5, -2.5, 0, 2.5]) {
      const palm = buildPalm(Math.round(lx * 2 + lz), 0.62);
      palm.position.set(48 + lx, 0, lz);
      root.add(palm);
    }
  }
  for (const lx of [-9.5, -8.5, 8.5, 9.5]) {
    for (const lz of [-5, -2.5, 0, 2.5]) {
      const palm = buildPalm(Math.round(lx * 2 + lz));
      palm.position.set(48 + lx, 0, lz);
      root.add(palm);
    }
  }
  // dua pulau hutan (fragmentasi, adegan 5): rumpun pohon di belakang
  // badak (z <= -2.6) + semak di belakang-kiri/kanan — badak berdiri
  // bebas di depan rumpun, tidak tertutup semak (still f1400: semak di
  // depan kamera menutupi badak).
  for (const [cx, seed0] of [[44.5, 11], [51.5, 21]] as const) {
    const treePos: [number, number][] = [[cx - 0.7, -2.6], [cx + 0.7, -2.6], [cx, -3.4]];
    for (let i = 0; i < 3; i++) {
      const tr = buildRainTree(seed0 + i);
      tr.position.set(treePos[i][0], 0, treePos[i][1]);
      root.add(tr);
    }
    const bush = buildBush(0.7, 0x3a7a35);
    bush.position.set(cx - 0.9, 0, -1.8);
    root.add(bush);
  }
  const truck = buildTruck();
  truck.position.set(49.8, 0, 2.2);
  truck.rotation.y = -0.3;
  root.add(truck);
  const dodos = buildDodos();
  // dodos TERBARING di tanah dekat kaki petani (bukan bersandar tegak) —
  // di still f500 bilah tegaknya terbaca seperti bulan sabit putih
  // melayang; alat yang terbaring di rumput tidak ambigu.
  dodos.position.set(46.3, 0.05, 2.4);
  dodos.rotation.set(-1.35, 0, -0.4);
  dodos.scale.setScalar(0.8);
  root.add(dodos);

  // ---- ZONA SUAKA RAWA SINGKIL (x=96) ----
  root.add(buildZoneGround(96, "#4a7a3a"));
  // sawit ILEGAL di dalam kawasan lindung: 5 pohon sawit mengelilingi papan
  for (const [lx, lz, s] of [[-4.5, -3.5, 31], [-2.5, -4.5, 32], [3.0, -3.8, 33], [4.8, -2.0, 34], [-5.2, 0.5, 35]] as const) {
    const palm = buildPalm(s);
    palm.position.set(96 + lx, 0, lz);
    root.add(palm);
  }
  // sisa hutan suaka: pohon hujan di tepi + semak
  for (const [x, z, seed] of [[-6.5, -5.5, 41], [6.8, -5.0, 42], [-7.0, 2.5, 43], [7.2, 2.0, 44]] as const) {
    const tr = buildRainTree(seed);
    tr.position.set(96 + x, 0, z);
    root.add(tr);
  }
  const sign = buildSignReserve();
  sign.position.set(96, 0, -2.5);
  root.add(sign);
  const cb = buildCountBoard();
  cb.group.position.set(96, 0, -2.0);
  root.add(cb.group);
  const photo = buildPhotoFrame();
  photo.position.set(0, 0, -1.5);
  root.add(photo);

  return { root, hemi, sun, amb, sunDisc, mist, mistBase, sign, countBoard: cb.group, countNumbers: cb.numbers, photo, truck, dodos };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xd8e8c8);
  private badak: RhinoParts;
  private badak2: RhinoParts;
  private petani: RianChar;
  private ranger: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;
  private tmpColorA = new THREE.Color();
  private tmpColorB = new THREE.Color();

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);

    // badak (custom 3D) + manusia (RianChar) — dibangun sekali, dipose per adegan
    this.badak = buildRhino("badak");
    this.badak2 = buildRhino("badak2");
    root.add(this.badak.group, this.badak2.group);
    this.petani = new RianChar(PETANI_OUTFIT, 5);
    this.ranger = new RianChar(RANGER_OUTFIT, 3);
    root.add(this.petani.group, this.ranger.group);
    void CAPTIONS;
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "petani": return this.petani;
      case "ranger": return this.ranger;
      default: return null;
    }
  }

  private rhinoByKey(key: string): RhinoParts | null {
    switch (key) {
      case "badak": return this.badak;
      case "badak2": return this.badak2;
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
    W.sunDisc.position.set(...A.sunDiscPos);
    void this.tmpColorA;
    void this.tmpColorB;
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f % SCENE_FRAMES;
    const u = t / SCENE_FRAMES;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    this.setLight(scene.light);

    // kabut pagi melayang pelan (hutan saja; deterministik dari frame)
    this.dunia.mist.forEach((m, i) => {
      m.position.x = this.dunia.mistBase[i] + Math.sin(f * 0.002 + i * 1.7) * 0.4;
    });

    // Rian camera: long shots (~7 s), one mid-scene reframe at 55%
    // (glide if small, cut if big), slow exponential push-in, 7-frame
    // kicks at the twist. See ../nov30_rian/rianCam.ts.
    const sceneLen = Math.min(SCENE_FRAMES, TOTAL - (sceneId - 1) * SCENE_FRAMES);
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
    for (const r of [this.badak, this.badak2]) r.group.visible = false;
    for (const c of [this.petani, this.ranger]) c.group.visible = false;
    for (const spec of scene.chars) {
      const rh = this.rhinoByKey(spec.key);
      if (rh) {
        rh.group.visible = true;
        rh.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
        rh.group.rotation.y = spec.ry ?? 0;
        rh.group.scale.setScalar(spec.scale ?? 1);
        const pose = rhinoPose(spec.action, shotIdx, lu);
        applyRhinoPose(rh, pose);
        rh.group.position.x += pose.shiftX ?? 0;
        continue;
      }
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY; // NO slow sinusoidal bob (user, 28 Nov 2026): poses change fast and hold, feet planted
      c.faceCamera(cam.position);
    }

    // props per adegan (papan suaka, papan hitung, foto, truk, dodos)
    this.dunia.sign.visible = sceneId === 6;
    this.dunia.countBoard.visible = sceneId === 7;
    this.dunia.countNumbers.forEach((n, i) => {
      n.visible = sceneId === 7 && u >= [0.15, 0.45, 0.75][i];
    });
    this.dunia.photo.visible = sceneId === 8 || sceneId === 9;
    this.dunia.truck.visible = sceneId === 2;
    this.dunia.dodos.visible = sceneId === 2;

    void this.lastScene;
    this.lastScene = sceneId;
    void this.tmpColorA;
  }
}
