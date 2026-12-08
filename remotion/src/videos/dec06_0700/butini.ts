// Dec06_0700 — Lapangan desa berumput di pagi hari: pagar bambu,
// pohon kelapa di tepi, matahari terbit di timur, papan nama
// "LAPANGAN DESA SUKAMAJU", saung, jalan setapak.
// PROP KUNCI: BAYANGAN PANJANG di tanah — bayangan tiap karakter adalah
// bentuk datar gelap yang MENEMPEL di tanah dan TERSAMBUNG dengan kaki
// (badan meruncing + kepala bulat di ujung jauh); panjang + arahnya
// berubah per adegan: pagi membentang jauh ke barat, siang menempel
// pendek, sore memanjang lagi ke timur. Pensil penanda di ujung bayangan
// (adegan 6, tertancap di tanah, tidak melayang) + jejak langkah kaki.
// Papan panah "BARAT" (adegan 4), diagram sinar miring/tegak (adegan 7),
// JAM MATAHARI kuno — dial batu + gnomon + bayangan gnomon sebagai
// jarum jam (adegan 8), papan arah pagi/sore (adegan 9).
// Gaya hibrida 2 Des: karakter flat RianChar; lingkungan bertekstur
// (rumput, tanah, bambu) + depth fg/mg/bg; cahaya berubah per babak:
// pagi keemasan (1) -> siang terang (2) -> pagi (3-4) -> siang lalu
// sore di tengah adegan (5) -> pagi (6) -> pagi lalu siang di tengah
// adegan (7) -> emas (8) -> emas lalu sore di tengah adegan (9) ->
// terik matahari terbit (10, spektakuler) -> hangat (11).
// Seeded PRNG mulberry32 (seed 20261206) — JANGAN pakai Math.random()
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

function grassTexture(): THREE.CanvasTexture {
  // rumput lapangan desa: hijau terang jenuh (palet RibutApaSih) +
  // bercak hijau tua/muda + helai rumput
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#4a7a34";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 46; i++) {
      const x = rnd() * w, y = rnd() * h, r = 12 + rnd() * 42;
      g.fillStyle = `rgba(${40 + rnd() * 30},${90 + rnd() * 40},${30 + rnd() * 20},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 26; i++) {
      const x = rnd() * w, y = rnd() * h, r = 10 + rnd() * 30;
      g.fillStyle = `rgba(${90 + rnd() * 40},${130 + rnd() * 40},${40 + rnd() * 20},${0.2 + rnd() * 0.25})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 900; i++) {
      g.fillStyle = `rgba(${50 + rnd() * 40},${110 + rnd() * 50},${35 + rnd() * 25},${0.25 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 4);
    }
  });
}

function soilTexture(): THREE.CanvasTexture {
  // jalan setapak tanah kering: cokelat terang + bercak
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#8a6a42";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 50; i++) {
      const x = rnd() * w, y = rnd() * h, r = 14 + rnd() * 46;
      g.fillStyle = `rgba(${140 + rnd() * 40},${105 + rnd() * 30},${60 + rnd() * 20},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 700; i++) {
      g.fillStyle = `rgba(${160 + rnd() * 60},${125 + rnd() * 40},${70 + rnd() * 25},${0.3 + rnd() * 0.4})`;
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

function bambooTexture(): THREE.CanvasTexture {
  // bilah bambu: kuning kehijauan + ruas gelap
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#c8b25a";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 60; i++) {
      g.fillStyle = `rgba(${150 + rnd() * 50},${130 + rnd() * 40},${60 + rnd() * 30},${0.25 + rnd() * 0.3})`;
      const x = rnd() * w;
      g.fillRect(x, 0, 3 + rnd() * 4, h);
    }
    for (let y = 0; y < h; y += 64) {
      g.fillStyle = "rgba(90,70,25,0.6)";
      g.fillRect(0, y, w, 6);
    }
  });
}

// Papan nama lapangan (aturan TEKS JELAS): teks putih tebal, harus TERBACA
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
    g.fillText("LAPANGAN DESA", w / 2, 130);
    g.font = "700 54px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffd21f";
    g.fillText("SUKAMAJU", w / 2, 270);
  });
}

// Papan diagram TWIST (adegan 7): harus TERBACA UTUH di shot lebar.
// "SINAR MIRING → BAYANGAN PANJANG / SINAR TEGAK → BAYANGAN PENDEK".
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
    g.fillText("BAYANGAN", w / 2, 100);
    g.font = "900 58px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#1a5a8a";
    g.fillText("SINAR MIRING  →  PANJANG", w / 2, 240);
    g.fillStyle = "#b05a1a";
    g.fillText("SINAR TEGAK  →  PENDEK", w / 2, 340);
    // kotak kuning penekanan
    g.fillStyle = "#ffd21f";
    g.fillRect(100, 430, w - 200, 130);
    g.strokeStyle = "#2e5a2e";
    g.lineWidth = 6;
    g.strokeRect(100, 430, w - 200, 130);
    g.fillStyle = "#2e5a2e";
    g.font = "900 46px 'DejaVu Sans', sans-serif";
    g.fillText("PAGI PANJANG • SIANG PENDEK", w / 2, 497);
  });
}

// Papan panah BARAT (adegan 4): penanda arah bayangan pagi.
function panahTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#a87f4a";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 8;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 96px 'DejaVu Sans', sans-serif";
    g.fillText("← BARAT", w / 2, h / 2);
  });
}

// Papan arah (adegan 9): pagi menghadap barat, sore menghadap timur.
function arahTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 512, (g, w, h) => {
    g.fillStyle = "#fdf6d8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#3d5a2e";
    g.lineWidth = 10;
    g.strokeRect(12, 12, w - 24, h - 24);
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 80px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#1a5a8a";
    g.fillText("PAGI  →  BARAT", w / 2, 150);
    g.fillStyle = "#b05a1a";
    g.fillText("SORE  →  TIMUR", w / 2, 300);
    g.font = "700 52px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#5a6a4a";
    g.fillText("bayangan penanda arah", w / 2, 430);
  });
}

// Label jam matahari (adegan 8). Font 48px (bukan 64px): "JAM MATAHARI"
// 12 huruf pada 64px meluber melewati kanvas 512px (font fallback di
// Chromium headless lebih lebar) sehingga J dan I terpotong DI DALAM
// tekstur — terbaca "AM MATAHAR" di SEMUA shot S8 r3 padahal papannya
// utuh di frame. Pada 48px lebar teks ~432px < 512px, margin aman.
function sundialLabelTexture(): THREE.CanvasTexture {
  return canvasTex(512, 160, (g, w, h) => {
    g.fillStyle = "#3d5a2e";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 6;
    g.strokeRect(6, 6, w - 12, h - 12);
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 48px 'DejaVu Sans', sans-serif";
    g.fillText("JAM MATAHARI", w / 2, h / 2);
  });
}

// ---------------------------------------------------------------- karakter
// NARA: anak 10 thn, kaos putih + celana pendek biru, skala 0,75.
// KAKEK KARSO: pensiunan guru 66 thn, kemeja batik cokelat, sarung gelap,
// rambut + kumis abu-abu, stout, caping kerucut 3D (pola Dec04_0700).
const NARA_OUTFIT: Outfit = { jacket: "#f2f2f2", pants: "#3b5b9a", boots: "#4a3426", hat: "hair", hair: "#1a1512", build: "kid" };
const KARSO_OUTFIT: Outfit = { jacket: "#8a5a3a", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#cfc8c0", moustache: "#cfc8c0", build: "stout" };
const SEED: Record<string, number> = { nara: 5, karso: 13 };
// Kick 7 frame di awal adegan 7 (twist, 53,63 dtk) dan adegan 10
// (spektakuler, 86,43 dtk).
const KICKS: Kick[] = [[53.63, 0.5], [86.43, 0.6]];

// ---------------------------------------------------------------- bayangan
// Bayangan karakter di tanah: bentuk datar gelap (badan meruncing +
// kepala bulat di ujung jauh) yang MENEMPEL di tanah dan TERSAMBUNG
// dengan kaki. Badan dibuat sepanjang 1 satuan lalu di-scale x =
// panjang bayangan; kepala lingkaran diposisikan di ujung (tidak ikut
// scale supaya tetap bulat).
type ShadowRig = { group: THREE.Group; body: THREE.Mesh; head: THREE.Mesh };

function buildShadow(): ShadowRig {
  const group = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ color: 0x14240f, transparent: true, opacity: 0.45, depthWrite: false });
  // badan: poligon meruncing, x 0..1 (kaki -> ujung), lebar +-0,32 -> +-0,15
  const shape = new THREE.Shape();
  shape.moveTo(0, -0.32);
  shape.lineTo(0.5, -0.25);
  shape.lineTo(0.9, -0.15);
  shape.lineTo(1.02, 0);
  shape.lineTo(0.9, 0.15);
  shape.lineTo(0.5, 0.25);
  shape.lineTo(0, 0.32);
  shape.closePath();
  const body = mesh(new THREE.ShapeGeometry(shape, 8), mat);
  body.rotation.x = -Math.PI / 2;
  body.position.y = 0.02;
  group.add(body);
  const head = mesh(new THREE.CircleGeometry(0.34, 24), mat);
  head.rotation.x = -Math.PI / 2;
  head.position.set(1.24, 0.02, 0);
  group.add(head);
  return { group, body, head };
}

function applyShadow(rig: ShadowRig, x: number, z: number, len: number, dir: number) {
  rig.group.position.set(x, 0, z);
  rig.group.rotation.y = dir < 0 ? Math.PI : 0;
  rig.body.scale.set(Math.max(0.1, len), 1, 1);
  rig.head.position.x = Math.max(0.1, len) + 0.22;
}

// ---------------------------------------------------------------- props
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
  // papan diagram sinar miring/tegak (adegan 7): 3,4 x 2,0 m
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

function buildPanah(): THREE.Group {
  // papan panah BARAT (adegan 4): 1,8 x 0,9 m di tepi bayangan
  const g = new THREE.Group();
  for (const x of [-0.75, 0.75]) {
    const post = mesh(new THREE.CylinderGeometry(0.07, 0.09, 1.3, 10), std(0x5d4128));
    post.position.set(x, 0.65, -0.08);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(1.9, 1.0, 0.07), std(0x4a2e18));
  frame.position.set(0, 1.15, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(1.8, 0.9),
    new THREE.MeshStandardMaterial({ map: panahTexture(), roughness: 0.85 })
  );
  board.position.set(0, 1.15, 0.045);
  g.add(board);
  return g;
}

function buildArah(): THREE.Group {
  // papan arah (adegan 9): 2,6 x 1,3 m
  const g = new THREE.Group();
  for (const x of [-1.15, 1.15]) {
    const post = mesh(new THREE.CylinderGeometry(0.08, 0.1, 1.6, 10), std(0x5d4128));
    post.position.set(x, 0.8, -0.08);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(2.7, 1.4, 0.08), std(0x4a2e18));
  frame.position.set(0, 1.35, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(2.6, 1.3),
    new THREE.MeshStandardMaterial({ map: arahTexture(), roughness: 0.85 })
  );
  board.position.set(0, 1.35, 0.05);
  g.add(board);
  return g;
}

function buildSundial(): THREE.Group {
  // JAM MATAHARI kuno (adegan 8): dial batu + gnomon miring + bayangan
  // gnomon di atas dial sebagai jarum jam + papan label di samping.
  const g = new THREE.Group();
  const base = mesh(new THREE.CylinderGeometry(0.95, 1.05, 0.22, 24), std(0x9a9a92, 1));
  base.position.y = 0.11;
  g.add(base);
  const dial = mesh(new THREE.CircleGeometry(0.88, 24), new THREE.MeshStandardMaterial({ color: 0xf2e8c8, roughness: 0.9 }));
  dial.rotation.x = -Math.PI / 2;
  dial.position.y = 0.225;
  g.add(dial);
  // 12 penanda jam di tepi dial
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const tick = mesh(new THREE.BoxGeometry(0.05, 0.02, i % 3 === 0 ? 0.18 : 0.1), std(0x3a3a3a, 0.9));
    tick.position.set(Math.cos(a) * 0.76, 0.235, Math.sin(a) * 0.76);
    tick.rotation.y = -a;
    g.add(tick);
  }
  // gnomon: bilah miring 30 derajat ke utara (-z), tertancap di tengah dial
  const gnomon = mesh(new THREE.BoxGeometry(0.07, 0.55, 0.3), std(0x5a4a30, 0.8));
  gnomon.position.set(0, 0.42, -0.06);
  gnomon.rotation.x = -0.5;
  g.add(gnomon);
  // bayangan gnomon di atas dial, menunjuk ke barat (-x, pagi): jarum jam
  const gShadow = mesh(new THREE.PlaneGeometry(0.72, 0.14), new THREE.MeshBasicMaterial({ color: 0x14240f, transparent: true, opacity: 0.4, depthWrite: false }));
  gShadow.rotation.x = -Math.PI / 2;
  gShadow.rotation.z = 0;
  gShadow.position.set(-0.42, 0.24, 0.02);
  g.add(gShadow);
  // papan label di samping dial
  const label = new THREE.Group();
  for (const x of [-0.6, 0.6]) {
    const post = mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.9, 8), std(0x5d4128));
    post.position.set(x, 0.45, 0);
    label.add(post);
  }
  const lframe = mesh(new THREE.BoxGeometry(1.5, 0.5, 0.05), std(0x4a2e18));
  lframe.position.set(0, 0.85, 0);
  label.add(lframe);
  const lboard = mesh(
    new THREE.PlaneGeometry(1.4, 0.42),
    new THREE.MeshStandardMaterial({ map: sundialLabelTexture(), roughness: 0.85 })
  );
  lboard.position.set(0, 0.85, 0.03);
  label.add(lboard);
  // papan label tepat di belakang dial (utara), menghadap selatan —
  // r2: di samping kiri (-1.6, -0.9) teks "JAM MATAHARI" terpotong di
  // semua shot (wide f2050/f2400 + close-up f2180/f2315).
  label.position.set(0, 0, -1.6);
  label.rotation.y = 0;
  g.add(label);
  return g;
}

function buildPencil(): THREE.Group {
  // pensil penanda ujung bayangan (adegan 6): tertancap tegak di tanah,
  // ujung bawah MENYENTUH tanah (tidak melayang), bendera merah kecil
  // di atas supaya terlihat dari jauh.
  const g = new THREE.Group();
  const body = mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.42, 10), std(0xf2c618, 0.7));
  body.position.y = 0.24;
  g.add(body);
  const woodTip = mesh(new THREE.ConeGeometry(0.045, 0.1, 10), std(0xe8c890, 0.8));
  woodTip.position.y = 0.5;
  g.add(woodTip);
  const graphite = mesh(new THREE.ConeGeometry(0.02, 0.05, 8), std(0x2a2a2a, 0.6));
  graphite.position.y = 0.56;
  g.add(graphite);
  const eraser = mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.06, 10), std(0xd8352a, 0.7));
  eraser.position.y = 0.03;
  g.add(eraser);
  // bendera merah kecil di ujung atas
  const pole = mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.22, 6), std(0x3a3a3a, 0.7));
  pole.position.set(0, 0.68, 0);
  g.add(pole);
  const flagShape = new THREE.Shape();
  flagShape.moveTo(0, 0);
  flagShape.lineTo(0.22, 0.05);
  flagShape.lineTo(0, 0.11);
  flagShape.closePath();
  const flag = mesh(new THREE.ShapeGeometry(flagShape), new THREE.MeshBasicMaterial({ color: 0xd8352a, side: THREE.DoubleSide }));
  flag.position.set(0.012, 0.72, 0);
  g.add(flag);
  return g;
}

function buildFootprints(): THREE.Group {
  // jejak langkah kaki Nara sepanjang bayangan (adegan 6): 5 tapak gelap
  // menempel di tanah, berpasangan kiri-kanan menyusuri garis bayangan.
  const g = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ color: 0x2a3a1a, transparent: true, opacity: 0.5, depthWrite: false });
  for (let i = 0; i < 5; i++) {
    const print = mesh(new THREE.CircleGeometry(0.18, 12), mat);
    print.rotation.x = -Math.PI / 2;
    print.scale.set(1, 1.8, 1);
    print.position.set(-0.9 - i * 1.05, 0.025, (i % 2 ? 0.14 : -0.14));
    g.add(print);
  }
  return g;
}

function buildCoconutTree(seed: number): THREE.Group {
  const g = new THREE.Group();
  const trunk = mesh(new THREE.CylinderGeometry(0.14, 0.22, 4.2, 10), std(0x6a4a2e, 1));
  trunk.position.y = 2.1;
  trunk.rotation.z = 0.06;
  g.add(trunk);
  // pelepah kelapa — ATURAN BARU 1 Des 16:12 WIB: daun DIRIMBUNKAN
  // (7 -> 10 pelepah), bentuk lebih mirip daun asli: lebih panjang dan
  // lebih sempit, ujung lebih terkulai.
  for (let i = 0; i < 10; i++) {
    const a = (i / 10) * Math.PI * 2 + seed;
    const frond = outlined(new THREE.SphereGeometry(1, 12, 8), std(i % 2 ? 0x3a7a35 : 0x2f6b2f, 0.9), 1.03);
    frond.scale.set(0.26, 0.06, 1.25);
    frond.position.set(Math.cos(a) * 0.85, 4.25 - (i % 2) * 0.12, Math.sin(a) * 0.85);
    frond.rotation.y = -a;
    frond.rotation.x = 0.45;
    g.add(frond);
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
  const trunk = mesh(new THREE.CylinderGeometry(0.16, 0.2, 2.2, 10), std(0x7a9a4a, 0.9));
  trunk.position.y = 1.1;
  g.add(trunk);
  // daun pisang — ATURAN BARU 1 Des 16:12 WIB: daun DIRIMBUNKAN
  // (5 -> 7 daun), bentuk lebih mirip daun asli: lebih panjang dan
  // lebih sempit, ujung lebih terkulai.
  for (let i = 0; i < 7; i++) {
    const a = (i / 7) * Math.PI * 2;
    const leaf = outlined(new THREE.SphereGeometry(1, 14, 10), std(0x4a8a3c, 0.85), 1.03);
    leaf.scale.set(0.32, 0.05, 1.45);
    leaf.position.set(Math.cos(a) * 0.9, 2.4, Math.sin(a) * 0.9);
    leaf.rotation.y = -a;
    leaf.rotation.x = 0.55;
    g.add(leaf);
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

function buildPagarBambu(): THREE.Group {
  // pagar bambu di tepi lapangan (belakang + sisi kiri): tiang tegak
  // MENYENTUH tanah + 2 bilah horizontal yang tersambung utuh.
  const g = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ map: bambooTexture(), roughness: 0.9 });
  const addRun = (x0: number, z0: number, x1: number, z1: number) => {
    const dx = x1 - x0, dz = z1 - z0;
    const len = Math.hypot(dx, dz);
    const n = Math.max(2, Math.round(len / 1.5) + 1);
    const ang = Math.atan2(dx, dz);
    for (let i = 0; i < n; i++) {
      const t = i / (n - 1);
      const post = mesh(new THREE.CylinderGeometry(0.06, 0.07, 1.4, 8), mat);
      post.position.set(x0 + dx * t, 0.7, z0 + dz * t);
      g.add(post);
    }
    for (const y of [0.55, 1.05]) {
      const rail = mesh(new THREE.CylinderGeometry(0.05, 0.05, len, 8), mat);
      rail.position.set((x0 + x1) / 2, y, (z0 + z1) / 2);
      // silinder (sumbu Y) -> horizontal sepanjang run: Rx(90°) memetakan
      // sumbu Y ke +Z, lalu Ry(ang) memutarnya ke arah run (sin ang, cos ang).
      rail.rotation.order = "YXZ";
      rail.rotation.y = ang;
      rail.rotation.x = Math.PI / 2;
      g.add(rail);
    }
  };
  addRun(-9, -6.5, 9, -6.5);
  addRun(-9, -6.5, -9, 2.0);
  addRun(9, -6.5, 9, 2.0);
  return g;
}

// ---------------------------------------------------------------- dunia
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
  sunDisc: number; sunDiscOp: number;
  sunPos: [number, number, number]; sunDiscPos: [number, number, number]; sunDiscScale: number;
};
const LIGHTS: Record<string, LightParams> = {
  pagi: { bg: 0xf2d8a0, hemi: 0xfff0d0, hemiGround: 0x5a4a30, hemiInt: 1.3, sun: 0xffdf90, sunInt: 1.6, amb: 0xc0a880, ambInt: 0.55, sunDisc: 0xffd970, sunDiscOp: 0.95, sunPos: [8, 6, 2], sunDiscPos: [7, 4.5, -13.5], sunDiscScale: 1.4 },
  siang: { bg: 0x9fd8f0, hemi: 0xffffff, hemiGround: 0x4a5a3a, hemiInt: 1.4, sun: 0xffffff, sunInt: 1.9, amb: 0xaac0d0, ambInt: 0.5, sunDisc: 0xfff8d0, sunDiscOp: 1.0, sunPos: [2, 12, 3], sunDiscPos: [2, 9.5, -13.5], sunDiscScale: 1.0 },
  sore: { bg: 0xe8b078, hemi: 0xffe0b0, hemiGround: 0x5a4028, hemiInt: 1.25, sun: 0xffc070, sunInt: 1.6, amb: 0xb09070, ambInt: 0.55, sunDisc: 0xffb050, sunDiscOp: 0.95, sunPos: [-8, 6, 2], sunDiscPos: [-7, 4.5, -13.5], sunDiscScale: 1.4 },
  emas: { bg: 0xe8c890, hemi: 0xfff0d0, hemiGround: 0x5a4a30, hemiInt: 1.3, sun: 0xffdf90, sunInt: 1.7, amb: 0xc0a880, ambInt: 0.55, sunDisc: 0xffd970, sunDiscOp: 0.95, sunPos: [7, 8, 3], sunDiscPos: [5.5, 5.5, -13.5], sunDiscScale: 1.2 },
  terik: { bg: 0x9fd8f0, hemi: 0xffffff, hemiGround: 0x4a5a3a, hemiInt: 1.4, sun: 0xffffff, sunInt: 1.9, amb: 0xaac0d0, ambInt: 0.5, sunDisc: 0xffe080, sunDiscOp: 1.0, sunPos: [8, 5, 2], sunDiscPos: [7, 3.2, -13.5], sunDiscScale: 2.2 },
  hangat: { bg: 0xc8e0d8, hemi: 0xfff4e0, hemiGround: 0x5a5a3a, hemiInt: 1.25, sun: 0xffe8b0, sunInt: 1.5, amb: 0xa8b0a0, ambInt: 0.5, sunDisc: 0xffe9b0, sunDiscOp: 0.9, sunPos: [6, 8, 3], sunDiscPos: [5.5, 5.5, -13.5], sunDiscScale: 1.0 },
};

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  sunDisc: THREE.Mesh;
  sign: THREE.Group;
  panah: THREE.Group;
  diagram: THREE.Group;
  sundial: THREE.Group;
  arah: THREE.Group;
  pencil: THREE.Group;
  footprints: THREE.Group;
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xfff0d0, 0x5a4a30, 1.3);
  const sun = new THREE.DirectionalLight(0xffdf90, 1.6);
  sun.position.set(8, 6, 2);
  const amb = new THREE.AmbientLight(0xc0a880, 0.55);
  root.add(hemi, sun, amb);
  // matahari terbit di langit timur (+x)
  const sunDisc = mesh(
    new THREE.CircleGeometry(1.1, 32),
    new THREE.MeshBasicMaterial({ color: 0xffd970, transparent: true, opacity: 0.95, fog: false })
  );
  sunDisc.position.set(7, 4.5, -13.5);
  sunDisc.scale.setScalar(1.4);
  root.add(sunDisc);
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

  // lapangan berumput (fg) + jalan setapak tanah kering
  const tex = grassTexture();
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  const ground = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  root.add(ground);
  const path = mesh(new THREE.PlaneGeometry(2.2, 9), new THREE.MeshStandardMaterial({ map: soilTexture(), roughness: 1 }));
  path.rotation.x = -Math.PI / 2;
  path.position.set(-3.4, 0.015, 2.5);
  root.add(path);

  // pagar bambu di tepi lapangan
  root.add(buildPagarBambu());

  // saung (bg kanan)
  const saung = buildSaung();
  saung.position.set(4.5, 0, -5.5);
  saung.rotation.y = -0.25;
  root.add(saung);
  // papan nama lapangan (kiri)
  const sign = buildSign();
  sign.position.set(-0.8, 0, -3.4);
  sign.rotation.y = 0.15;
  root.add(sign);
  // papan panah BARAT (adegan 4): di tepi bayangan pagi
  const panah = buildPanah();
  panah.position.set(-4.5, 0, 1.2);
  panah.rotation.y = 0.1;
  root.add(panah);
  // papan diagram (adegan 7) + papan arah (adegan 9): di tengah belakang
  const diagram = buildDiagram();
  diagram.position.set(0, 0, -3.0);
  root.add(diagram);
  const arah = buildArah();
  arah.position.set(0, 0, -3.0);
  root.add(arah);
  // jam matahari kuno (adegan 8)
  const sundial = buildSundial();
  sundial.position.set(1.2, 0, -1.5);
  root.add(sundial);
  // pensil penanda ujung bayangan (adegan 6) — posisi di-set per frame
  const pencil = buildPencil();
  root.add(pencil);
  // jejak langkah kaki (adegan 6) — posisi relatif ke kaki Nara
  const footprints = buildFootprints();
  root.add(footprints);

  // pohon kelapa + pisang (bg)
  const coco1 = buildCoconutTree(1);
  coco1.position.set(-6.5, 0, -4.0);
  root.add(coco1);
  const coco2 = buildCoconutTree(3);
  coco2.position.set(6.8, 0, -3.0);
  root.add(coco2);
  const coco3 = buildCoconutTree(5);
  coco3.position.set(-7.5, 0, 1.5);
  coco3.scale.setScalar(0.9);
  root.add(coco3);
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
  // rumput liar (fg) — ATURAN BARU 1 Des 16:12 WIB: PERBANYAK helai
  // rumput, warna hijau terang jenuh (palet RibutApaSih). 14 helai lama
  // dipertahankan posisinya (seed sama), ditambah 20 helai baru dengan
  // PRNG terpisah supaya urutan rnd() elemen lain tidak bergeser.
  for (let i = 0; i < 14; i++) {
    const gx = -6 + rnd() * 12;
    const gz = 2.0 + rnd() * 3.2;
    const tuft = mesh(new THREE.ConeGeometry(0.07, 0.25, 6), std(i % 2 ? 0x46a832 : 0x5cbf3a, 0.9));
    tuft.position.set(gx, 0.12, gz);
    root.add(tuft);
  }
  const rndGrass = mulberry32(20261207);
  // Posisi kaki karakter di semua adegan — helai rumput TIDAK BOLEH
  // tumbuh < 1,0 m dari kaki karakter (r4: helai di (-1.24, 1.43)
  // menutupi kaki kanan Nara di close-up f500). Helai yang terlalu
  // dekat dilewati (rnd tetap dikonsumsi supaya posisi sisanya stabil).
  const CHAR_SPOTS: ReadonlyArray<readonly [number, number]> = [
    [1.2, 0.6], [-1.3, 0.6], [-0.6, 0.4], [-1.0, 0.5], [1.0, 0.6],
    [-1.6, 0.2], [-0.7, 0.5], [1.0, -0.6], [0.2, 0.6],
    [3.6, -0.9], [1.8, -0.8], [3.4, -0.9], [1.9, -0.9], [3.2, -0.9],
    [3.0, -2.0], [3.2, -1.2], [2.0, -0.8],
  ];
  for (let i = 0; i < 20; i++) {
    const gx = -6.5 + rndGrass() * 13;
    const gz = -1.0 + rndGrass() * 6.2;
    const h = 0.25 + rndGrass() * 0.12;
    if (CHAR_SPOTS.some(([cx, cz]) => Math.hypot(gx - cx, gz - cz) < 1.0)) continue;
    const tuft = mesh(new THREE.ConeGeometry(0.08, h, 6), std(i % 2 ? 0x46a832 : 0x5cbf3a, 0.9));
    tuft.position.set(gx, h / 2, gz);
    root.add(tuft);
  }
  // bunga liar kecil di lapangan (fg)
  const flowerCols = [0xe85a7a, 0xffd21f, 0xffffff, 0xe87a3a];
  for (let i = 0; i < 12; i++) {
    const fx = -5 + rnd() * 10;
    const fz = -1 + rnd() * 4;
    const stem = mesh(new THREE.CylinderGeometry(0.015, 0.02, 0.3, 6), std(0x4a7a34, 0.9));
    stem.position.set(fx, 0.15, fz);
    root.add(stem);
    const bloom = mesh(new THREE.SphereGeometry(0.06, 8, 6), std(flowerCols[i % flowerCols.length], 0.8));
    bloom.position.set(fx, 0.32, fz);
    root.add(bloom);
  }

  return { root, hemi, sun, amb, sunDisc, sign, panah, diagram, sundial, arah, pencil, footprints };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xf2d8a0);
  private nara: RianChar;
  private karso: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private naraShadow: ShadowRig;
  private karsoShadow: ShadowRig;
  private lastScene = -1;
  private dummy = new THREE.Object3D();

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);
    this.nara = new RianChar(NARA_OUTFIT, 5);
    this.karso = new RianChar(KARSO_OUTFIT, 13);
    root.add(this.nara.group, this.karso.group);
    // bayangan panjang tiap karakter (menempel di tanah, tersambung kaki)
    this.naraShadow = buildShadow();
    this.karsoShadow = buildShadow();
    root.add(this.naraShadow.group, this.karsoShadow.group);
    // caping Kakek Karso: kerucut jerami + tepian — anak dari grup karakter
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
    this.karso.group.add(caping);
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "nara": return this.nara;
      case "karso": return this.karso;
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
    W.sun.position.set(...A.sunPos);
    W.amb.color.set(A.amb);
    W.amb.intensity = A.ambInt;
    (W.sunDisc.material as THREE.MeshBasicMaterial).color.set(A.sunDisc);
    (W.sunDisc.material as THREE.MeshBasicMaterial).opacity = A.sunDiscOp;
    W.sunDisc.position.set(...A.sunDiscPos);
    W.sunDisc.scale.setScalar(A.sunDiscScale);
  }

  /** Panjang + arah bayangan per adegan. dir -1 = ke barat (-x, pagi),
   *  +1 = ke timur (+x, sore). Adegan 5, 7, 9 beralih di tengah adegan. */
  private shadowSpec(sceneId: number, u: number, who: "nara" | "karso"): { len: number; dir: number } {
    const base: Record<number, [number, number]> = {
      1: [7.0, 6.0], 2: [0.6, 0.7], 3: [6.0, 5.0], 4: [7.5, 6.0],
      6: [6.5, 5.0], 8: [3.5, 3.0], 10: [9.0, 7.0], 11: [4.0, 3.5],
    };
    if (sceneId === 5) {
      // u < 0,54 (siang): bayangan menyusut merayap ke kaki;
      // u >= 0,54 (sore): memanjang lagi ke timur.
      if (u < 0.54) {
        const k = clamp01(u / 0.5);
        return who === "nara"
          ? { len: lerp(7.0, 0.6, k), dir: -1 }
          : { len: lerp(6.0, 0.7, k), dir: -1 };
      }
      const k = clamp01((u - 0.54) / 0.46);
      return who === "nara"
        ? { len: lerp(0.6, 6.0, k), dir: 1 }
        : { len: lerp(0.7, 5.0, k), dir: 1 };
    }
    if (sceneId === 7) {
      // u < 0,52 (pagi, sinar miring): panjang; u >= 0,52 (siang, sinar
      // tegak): pendek.
      return who === "nara"
        ? { len: u < 0.52 ? 7.0 : 0.6, dir: -1 }
        : { len: u < 0.52 ? 6.0 : 0.7, dir: -1 };
    }
    if (sceneId === 9) {
      // u < 0,39 (emas): ke barat; u >= 0,39 (sore): ke timur.
      return who === "nara"
        ? { len: u < 0.39 ? 4.0 : 5.5, dir: u < 0.39 ? -1 : 1 }
        : { len: u < 0.39 ? 3.5 : 4.5, dir: u < 0.39 ? -1 : 1 };
    }
    const pair = base[sceneId] ?? [4.0, 3.5];
    return { len: who === "nara" ? pair[0] : pair[1], dir: -1 };
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    // Cahaya beralih di tengah adegan 5 (u 0,54, "Ketiga"), 7 (u 0,52,
    // "Siang hari") dan 9 (u 0,39, "pagi menghadap barat, sore menghadap
    // timur") — tepat di awal kalimat yang menyebut waktu baru.
    const lightKind =
      sceneId === 5 ? (u < 0.54 ? "siang" : "sore")
      : sceneId === 7 ? (u < 0.52 ? "pagi" : "siang")
      : sceneId === 9 ? (u < 0.39 ? "emas" : "sore")
      : scene.light;
    this.setLight(lightKind);

    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // driveCam DULU, baru karakter: faceCamera memakai cam.position.
    driveCam(cam, plan, t, f, KICKS);

    for (const c of [this.nara, this.karso]) c.group.visible = false;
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

    // ---- BAYANGAN PANJANG di tanah (menempel, tersambung kaki) ----
    const naraSpec = scene.chars.find((c) => c.key === "nara");
    const karsoSpec = scene.chars.find((c) => c.key === "karso");
    if (naraSpec) {
      const s = this.shadowSpec(sceneId, u, "nara");
      applyShadow(this.naraShadow, naraSpec.x, naraSpec.z ?? -0.15, s.len, s.dir);
      this.naraShadow.group.visible = true;
    } else {
      this.naraShadow.group.visible = false;
    }
    if (karsoSpec) {
      const s = this.shadowSpec(sceneId, u, "karso");
      applyShadow(this.karsoShadow, karsoSpec.x, karsoSpec.z ?? -0.15, s.len, s.dir);
      this.karsoShadow.group.visible = true;
    } else {
      this.karsoShadow.group.visible = false;
    }

    // ---- pensil penanda + jejak langkah (adegan 6) ----
    const s6 = sceneId === 6;
    this.dunia.pencil.visible = s6;
    if (s6 && naraSpec) {
      const s = this.shadowSpec(6, u, "nara");
      // ujung bayangan Nara (ke barat): pensil tertancap di tanah
      this.dunia.pencil.position.set(naraSpec.x + s.dir * s.len, 0, naraSpec.z ?? -0.15);
    }
    this.dunia.footprints.visible = s6;
    if (s6 && naraSpec) {
      // jejak menyusuri garis bayangan dari kaki Nara ke arah barat
      this.dunia.footprints.position.set(naraSpec.x, 0, naraSpec.z ?? -0.15);
    }

    // ---- props per adegan ----
    this.dunia.sign.visible = scene.prop === "papan";
    this.dunia.panah.visible = scene.prop === "panah";
    this.dunia.diagram.visible = scene.prop === "diagram";
    this.dunia.sundial.visible = scene.prop === "sundial";
    this.dunia.arah.visible = scene.prop === "arah";

    void this.lastScene;
    this.lastScene = sceneId;
    void TOTAL;
    void this.dummy;
  }
}
