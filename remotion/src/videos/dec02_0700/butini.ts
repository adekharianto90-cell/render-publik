// Dec02_0700 — Halaman rumah Mbah Wiji: kebun kecil di tepi jalan desa.
// SATU dunia (x=0): rumah + teras, pagar bambu, jalan batu, RUMPUN
// PUTRI MALU prop utama di (0, 0, -1.2) — daun BISA menguncup:
// tiap anak daun (leaflet) melipat ke atas mengikuti timing beat
// (lipatan berurutan ujung -> pangkal di adegan 6; terkulai di adegan 3;
// diagram makro pulvinus di adegan 7).
// Gaya hibrida 2 Des: karakter flat RianChar; lingkungan bertekstur
// (tanah, batu, bambu, genteng) + depth fg/mg/bg; cahaya pagi cerah
// (adegan 1-3) -> sore keemasan (adegan 4-10).
// Seeded PRNG mulberry32 (seed 20261202) — JANGAN pakai Math.random()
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

function grassTexture(base = "#5f7d3c"): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = base;
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) {
      const x = rnd() * w, y = rnd() * h, r = 12 + rnd() * 42;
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

function cobbleTexture(): THREE.CanvasTexture {
  // jalan batu bulat desa: batu abu-abu bergradasi + sela tanah
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#7a6a52";
    g.fillRect(0, 0, w, h);
    for (let row = 0; row < 5; row++) {
      for (let col = 0; col < 8; col++) {
        const x = col * 64 + (row % 2 ? 32 : 0) + 6;
        const y = row * 52 + 6;
        const v = 130 + rnd() * 60;
        g.fillStyle = `rgb(${v | 0},${(v * 0.95) | 0},${(v * 0.85) | 0})`;
        g.beginPath();
        g.ellipse(x + 26, y + 20, 28, 20, (rnd() - 0.5) * 0.4, 0, Math.PI * 2);
        g.fill();
        g.fillStyle = "rgba(255,255,255,0.18)";
        g.beginPath();
        g.ellipse(x + 18, y + 12, 12, 7, -0.4, 0, Math.PI * 2);
        g.fill();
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
// di shot wide adegan 1 dan 4.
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
    g.font = "900 92px 'DejaVu Sans', sans-serif";
    g.fillText("RUMAH MBAH WIJI", w / 2, 120);
    g.font = "700 52px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffd21f";
    g.fillText("KEBUN PUTRI MALU", w / 2, 250);
    g.font = "700 40px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffffff";
    g.fillText("DILARANG MENYENTUH", w / 2, 330);
  });
}

// Diagram makro pulvinus (adegan 7, TWIST): penampang pangkal daun,
// sel-sel motorik, panah air keluar, label besar.
function diagramTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#f6ecd2";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5a3a22";
    g.lineWidth = 10;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#2a2a2a";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 84px 'DejaVu Sans', sans-serif";
    g.fillText("PULVINUS", w / 2, 72);
    // pangkal daun: sel-sel motorik (lingkaran) berisi air
    const cells: [number, number, number][] = [
      [300, 260, 62], [420, 240, 54], [520, 280, 60], [360, 360, 58],
      [480, 370, 56], [580, 350, 44], [300, 460, 48], [440, 470, 52], [560, 460, 46],
    ];
    for (const [x, y, r] of cells) {
      g.fillStyle = "#9fd4ff";
      g.strokeStyle = "#2f5f6a";
      g.lineWidth = 6;
      g.beginPath();
      g.arc(x, y, r, 0, Math.PI * 2);
      g.fill();
      g.stroke();
      g.fillStyle = "#ffffff";
      g.beginPath();
      g.arc(x - r * 0.3, y - r * 0.3, r * 0.3, 0, Math.PI * 2);
      g.fill();
    }
    // tangkai daun (garis tebal) masuk dari kiri atas ke gumpalan sel
    g.strokeStyle = "#3f7a34";
    g.lineWidth = 26;
    g.beginPath();
    g.moveTo(60, 180);
    g.lineTo(300, 250);
    g.stroke();
    // panah air keluar (biru) ke kanan bawah + tetesan
    g.strokeStyle = "#2f7fc2";
    g.lineWidth = 12;
    g.beginPath();
    g.moveTo(620, 330);
    g.lineTo(760, 420);
    g.stroke();
    g.fillStyle = "#2f7fc2";
    g.beginPath();
    g.moveTo(760, 420);
    g.lineTo(716, 402);
    g.lineTo(742, 452);
    g.closePath();
    g.fill();
    for (const [x, y] of [[790, 470], [830, 500], [760, 520]] as const) {
      g.fillStyle = "#6cc0f0";
      g.beginPath();
      g.arc(x, y, 14, 0, Math.PI * 2);
      g.fill();
    }
    // daun melipat seperti payung (sketsa kanan atas)
    g.strokeStyle = "#3f7a34";
    g.lineWidth = 10;
    g.beginPath();
    g.moveTo(830, 170);
    g.lineTo(880, 260);
    g.lineTo(930, 180);
    g.moveTo(880, 260);
    g.lineTo(880, 330);
    g.stroke();
    g.fillStyle = "#c0353a";
    g.font = "900 56px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.fillText("AIR KELUAR", 700, 560);
    g.fillStyle = "#2f5f6a";
    g.font = "700 44px 'DejaVu Sans', sans-serif";
    g.fillText("TEKANAN TURUN — DAUN MELIPAT", 60, 600);
  });
}

// ---------------------------------------------------------------- karakter
// RAKA: pemuda, kaos putih (RIAN). MBAH WIJI: nenek, kebaya cokelat +
// sanggul (dress cokelat, rambut uban; sanggul = bola kecil di belakang
// kepala, dipasang sebagai anak grup Wiji di constructor).
const RAKA_OUTFIT: Outfit = { jacket: "#f4f1ea", pants: "#3b5b9a", boots: "#4a3426", hat: "hair", hair: "#1a1512" };
const WIJI_OUTFIT: Outfit = { jacket: "#8a5a3a", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#cfc8c0", dress: "#8a5a3a", skin: "#eec39a" };
const SEED: Record<string, number> = { raka: 2, wiji: 4 };
// Kick 7 frame di awal beat 7 (twist, 60,16 dtk — saat kata PULVINUS).
const KICKS: Kick[] = [[60.16, 0.6]];

// ---------------------------------------------------------------- tanaman
type Leaflet = { group: THREE.Group; side: 1 | -1 };
type Stalk = {
  pivot: THREE.Group;
  rachis: THREE.Group;
  leaflets: Leaflet[];
  baseTilt: number;
  baseYaw: number;
};
const LEAF_GEO = new THREE.SphereGeometry(1, 10, 8);
LEAF_GEO.translate(0.5, 0, 0);

function buildStalk(seed: number): Stalk {
  const pivot = new THREE.Group();
  const baseYaw = seed * 1.1;
  const baseTilt = 0.22 + (seed % 3) * 0.09;
  pivot.rotation.y = baseYaw;
  // batang utama (tipis, hijau kecokelatan) + duri kecil
  const stem = mesh(new THREE.CylinderGeometry(0.025, 0.035, 0.55, 8), std(0x5a7a3a));
  stem.position.y = 0.27;
  pivot.add(stem);
  for (let i = 0; i < 3; i++) {
    const thorn = mesh(new THREE.ConeGeometry(0.015, 0.05, 6), std(0x8a7a5a));
    thorn.position.set(0.03, 0.15 + i * 0.15, 0);
    thorn.rotation.z = -0.9;
    pivot.add(thorn);
  }
  // rachis (tangkai daun) menjulur dari ujung batang
  const rachis = new THREE.Group();
  rachis.position.y = 0.55;
  rachis.rotation.z = 0.4;
  const rib = mesh(new THREE.CylinderGeometry(0.018, 0.022, 1.0, 8), std(0x4a6a34));
  rib.position.y = 0.5;
  rachis.add(rib);
  // pulvinus: tonjolan pangkal daun (oranye kecokelatan) — bintang adegan 7
  const pulv = outlined(new THREE.SphereGeometry(0.055, 12, 10), std(0xc08a3a, 0.8), 1.08);
  pulv.position.y = 0.02;
  rachis.add(pulv);
  // 5 pasang anak daun sepanjang rachis (indeks 0 = ujung)
  const leaflets: Leaflet[] = [];
  const leafCols = [0x4a8a3c, 0x3f7a34, 0x558f42];
  for (let i = 0; i < 5; i++) {
    const y = 0.18 + i * 0.17;
    for (const side of [1, -1] as const) {
      const grp = new THREE.Group();
      grp.position.y = y;
      const leaf = mesh(LEAF_GEO, std(leafCols[(i + seed) % 3], 0.9));
      leaf.scale.set(0.15, 0.02, 0.085);
      if (side === -1) leaf.rotation.y = Math.PI;
      grp.add(leaf);
      rachis.add(grp);
      leaflets.push({ group: grp, side });
    }
  }
  pivot.add(rachis);
  return { pivot, rachis, leaflets, baseTilt, baseYaw };
}

// Lipatan daun per adegan (u = progres adegan 0..1, i = indeks anak daun
// 0..4 dari ujung, f = frame global untuk flutter angin).
function foldFor(sceneId: number, u: number, i: number, f: number): number {
  switch (sceneId) {
    case 1: return 0;
    case 2: return smooth((u - 0.25) / 0.25); // sentuh ~30% adegan, menguncup cepat
    case 3: return smooth((u - 0.12) / 0.3); // tersenggol, seluruh tangkai menutup
    case 4: return 0.88 + 0.08 * Math.sin(f * 0.25 + i * 1.3); // angin sore: menutup sendiri
    case 5: // pelan (menutup pelan) lalu keras (menutup cepat)
      return u < 0.5 ? 0.55 * smooth((u - 0.08) / 0.35) : 0.15 + 0.85 * smooth((u - 0.52) / 0.15);
    case 6: return smooth((u * 1.35 - i * 0.13) / 0.2); // menyebar berurutan ujung -> pangkal
    case 7: return smooth((u - 0.1) / 0.3); // melipat seperti payung ditutup
    case 8: // serangga hinggap -> menutup -> pergi -> membuka lagi
      if (u < 0.25) return 0;
      if (u < 0.42) return smooth((u - 0.25) / 0.17);
      if (u < 0.62) return 1;
      return 1 - smooth((u - 0.62) / 0.28);
    case 9: return 0.08; // sehat, tegak lagi
    default: return 0;
  }
}
function droopFor(sceneId: number, u: number, f: number): number {
  switch (sceneId) {
    case 3: return smooth((u - 0.12) / 0.3); // seluruh tangkai TERKULAI
    case 2: return 0.5 * smooth((u - 0.25) / 0.25);
    case 7: return 0.8 * smooth((u - 0.1) / 0.3);
    case 8: return 0.6 * foldFor(8, u, 0, f);
    case 4: return 0.35;
    default: return 0.12;
  }
}

// ---------------------------------------------------------------- props
function buildRainTree(seed: number): THREE.Group {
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
  // pintu + jendela (bingkai putih, kaca biru gelap)
  const door = mesh(new THREE.PlaneGeometry(0.9, 1.7), std(0x6b4a2f));
  door.position.set(-0.6, 0.85, 1.31);
  g.add(door);
  const doorFrame = mesh(new THREE.BoxGeometry(1.06, 1.86, 0.06), std(0xf2e8c8));
  doorFrame.position.set(-0.6, 0.85, 1.29);
  g.add(doorFrame);
  // pintu digambar ulang di depan bingkai (bingkai hanya tepi)
  door.position.z = 1.33;
  for (const wx of [0.8, 1.35]) {
    const win = mesh(new THREE.PlaneGeometry(0.7, 0.7), std(0x3a5a7a, 0.4));
    win.position.set(wx, 1.6, 1.31);
    g.add(win);
    const frame = mesh(new THREE.BoxGeometry(0.86, 0.86, 0.05), std(0xf2e8c8));
    frame.position.set(wx, 1.6, 1.29);
    g.add(frame);
    win.position.z = 1.32;
  }
  // teras: pelataran kayu di depan pintu
  const terrace = mesh(new THREE.BoxGeometry(2.2, 0.14, 1.4), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 1 }));
  terrace.position.set(-0.3, 0.07, 1.9);
  g.add(terrace);
  // jemuran kecil di samping rumah: tali + 2 kain
  const pole1 = mesh(new THREE.CylinderGeometry(0.04, 0.05, 1.6, 8), std(0x5d4128));
  pole1.position.set(-2.2, 0.8, 0.8);
  g.add(pole1);
  const pole2 = pole1.clone();
  pole2.position.set(-2.2, 0.8, -0.8);
  g.add(pole2);
  const line = mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.6, 6), std(0x2a2a2a));
  line.rotation.x = Math.PI / 2;
  line.position.set(-2.2, 1.55, 0);
  g.add(line);
  for (const [z, c] of [[0.35, 0xd8b25a], [-0.35, 0x7a9ac2]] as const) {
    const cloth = mesh(new THREE.PlaneGeometry(0.5, 0.6), std(c, 0.9));
    cloth.position.set(-2.2, 1.22, z);
    g.add(cloth);
  }
  return g;
}

function buildFence(): THREE.Group {
  // pagar bambu: tiang-tiang vertikal + 2 rel horizontal, di belakang
  // tanaman (z=-4), rendah (1,15 m) supaya tidak menutupi wide
  const g = new THREE.Group();
  const tex = bambooTexture();
  for (let x = -7; x <= 7; x += 0.55) {
    const post = mesh(new THREE.CylinderGeometry(0.05, 0.055, 1.15, 8), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 }));
    post.position.set(x, 0.57, 0);
    g.add(post);
  }
  for (const y of [0.35, 0.9]) {
    const rail = mesh(new THREE.CylinderGeometry(0.04, 0.04, 14, 8), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 }));
    rail.rotation.z = Math.PI / 2;
    rail.position.set(0, y, 0.06);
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

function buildDiagram(): THREE.Group {
  const g = new THREE.Group();
  for (const x of [-1.25, 1.25]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 1.9, 10), std(0x5d4128));
    post.position.set(x, 0.95, -0.1);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(2.7, 1.7, 0.08), std(0x4a2e18));
  frame.position.set(0, 1.35, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(2.6, 1.6),
    new THREE.MeshStandardMaterial({ map: diagramTexture(), roughness: 0.85 })
  );
  board.position.set(0, 1.35, 0.05);
  g.add(board);
  return g;
}

function buildWateringCan(): THREE.Group {
  const g = new THREE.Group();
  const body = outlined(new THREE.BoxGeometry(0.42, 0.3, 0.26), std(0x3f7a8a, 0.7), 1.04);
  body.position.y = 0.15;
  g.add(body);
  const spout = mesh(new THREE.CylinderGeometry(0.03, 0.045, 0.5, 8), std(0x3f7a8a, 0.7));
  spout.position.set(0.38, 0.22, 0);
  spout.rotation.z = -0.9;
  g.add(spout);
  const handle = mesh(new THREE.TorusGeometry(0.14, 0.025, 8, 16, Math.PI), std(0x2a5a68, 0.7));
  handle.position.set(-0.21, 0.3, 0);
  handle.rotation.z = Math.PI / 2;
  g.add(handle);
  return g;
}

function buildInsect(): THREE.Group {
  // serangga MERAH (kumbang) — harus TERLIHAT di atas daun hijau
  // (hitam kecil 0,07 nyaris tak terlihat, f2560 r1)
  const g = new THREE.Group();
  const body = outlined(new THREE.SphereGeometry(0.11, 12, 10), std(0xc23a2a, 0.7), 1.08);
  body.scale.set(1.4, 0.8, 0.9);
  g.add(body);
  for (const s of [-1, 1]) {
    const wing = mesh(new THREE.PlaneGeometry(0.24, 0.1), new THREE.MeshBasicMaterial({ color: 0xd8ecf2, transparent: true, opacity: 0.55, side: THREE.DoubleSide }));
    wing.position.set(-0.02, 0.08, s * 0.1);
    wing.rotation.x = s * 0.5;
    g.add(wing);
  }
  return g;
}

// ---------------------------------------------------------------- dunia
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
  sunDisc: boolean; sunDiscPos: [number, number, number];
};
const LIGHTS: Record<string, LightParams> = {
  pagi: { bg: 0xa8d8e8, hemi: 0xf2f8ff, hemiGround: 0x4a5a3a, hemiInt: 1.3, sun: 0xfff2d0, sunInt: 1.5, amb: 0x9ab0c0, ambInt: 0.5, sunDisc: true, sunDiscPos: [4.5, 6.8, -13.5] },
  sore: { bg: 0xffd9a0, hemi: 0xffe8c0, hemiGround: 0x5a4a2a, hemiInt: 1.5, sun: 0xffc070, sunInt: 1.6, amb: 0xffd9a0, ambInt: 0.55, sunDisc: true, sunDiscPos: [-5.0, 4.5, -13.5] },
};

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  sunDisc: THREE.Mesh;
  mimosa: Stalk[];
  mimosaRoot: THREE.Group;
  sign: THREE.Group;
  diagram: THREE.Group;
  can: THREE.Group;
  insect: THREE.Group;
  rain: THREE.Mesh[];
  droplets: THREE.Mesh[];
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xf2f8ff, 0x4a5a3a, 1.3);
  const sun = new THREE.DirectionalLight(0xfff2d0, 1.5);
  sun.position.set(6, 4, 6);
  const amb = new THREE.AmbientLight(0x9ab0c0, 0.5);
  root.add(hemi, sun, amb);
  const sunDisc = mesh(
    new THREE.CircleGeometry(1.1, 32),
    new THREE.MeshBasicMaterial({ color: 0xffe9b0, transparent: true, opacity: 0.9, fog: false })
  );
  sunDisc.position.set(6.5, 7.5, -13.5);
  root.add(sunDisc);

  // tanah rumput + jalan batu di depan (fg) + tanah kosong belakang rumah
  const tex = grassTexture();
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  const ground = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  root.add(ground);
  const roadTex = cobbleTexture();
  roadTex.wrapS = roadTex.wrapT = THREE.RepeatWrapping;
  roadTex.repeat.set(4, 1);
  const road = mesh(new THREE.PlaneGeometry(20, 2.6), new THREE.MeshStandardMaterial({ map: roadTex, roughness: 1 }));
  road.rotation.x = -Math.PI / 2;
  road.position.set(0, 0.01, 3.9);
  root.add(road);

  // rumah (bg, kanan belakang) + teras
  const house = buildHouse();
  house.position.set(3.4, 0, -6.6);
  root.add(house);
  // pagar bambu di belakang tanaman
  const fence = buildFence();
  fence.position.set(0, 0, -4.2);
  root.add(fence);
  // papan nama rumah di kiri rumah, menghadap jalan
  const sign = buildSign();
  sign.position.set(0.9, 0, -3.9);
  root.add(sign);

  // pepohonan latar (bg) + semak + bunga (mg/fg)
  for (const [x, z, seed] of [[-6.2, -5.5, 1], [6.8, -5.2, 2], [-7.2, 1.2, 3], [7.4, 0.8, 4]] as const) {
    const tr = buildRainTree(seed);
    tr.position.set(x, 0, z);
    root.add(tr);
  }
  for (const [x, z, s, c] of [[-4.6, -3.0, 0.6, 0x3a7a35], [4.4, -3.2, 0.65, 0x2f6b2f], [-5.4, 1.6, 0.5, 0x4a8a44], [5.6, 1.4, 0.55, 0x558f42]] as const) {
    const bush = buildBush(s, c);
    bush.position.set(x, 0, z);
    root.add(bush);
  }
  // bunga-bunga kecil di tepi kebun
  const flowerCols = [0xd84a6a, 0xe8a020, 0xc25a7a, 0xe8e0f0];
  for (let i = 0; i < 10; i++) {
    const fx = -5.5 + rnd() * 11;
    const fz = -3.2 + rnd() * 4.4;
    if (Math.hypot(fx, fz + 1.2) < 1.4) continue; // jangan menutupi rumpun utama
    const stem = mesh(new THREE.CylinderGeometry(0.015, 0.02, 0.35, 6), std(0x3f7a34));
    stem.position.set(fx, 0.17, fz);
    root.add(stem);
    const bloom = outlined(new THREE.SphereGeometry(0.07, 10, 8), std(flowerCols[i % 4], 0.8), 1.08);
    bloom.position.set(fx, 0.38, fz);
    root.add(bloom);
  }
  // rumput liar (fg): kerucut-kerucut kecil di depan
  for (let i = 0; i < 14; i++) {
    const gx = -6 + rnd() * 12;
    const gz = 1.8 + rnd() * 3.4;
    const tuft = mesh(new THREE.ConeGeometry(0.09, 0.35, 6), std(i % 2 ? 0x4a7a34 : 0x5a8a3c, 0.9));
    tuft.position.set(gx, 0.17, gz);
    root.add(tuft);
  }

  // ---- RUMPUN PUTRI MALU (prop utama) di (0, 0, -1.2) ----
  const mimosaRoot = new THREE.Group();
  mimosaRoot.position.set(0, 0, -1.2);
  const mimosa: Stalk[] = [];
  const stalkOffsets: [number, number][] = [[0, 0], [-0.45, 0.15], [0.45, 0.12], [-0.25, -0.3], [0.28, -0.28]];
  stalkOffsets.forEach(([ox, oz], i) => {
    const s = buildStalk(i + 1);
    s.pivot.position.set(ox, 0, oz);
    s.pivot.rotation.z = s.baseTilt * (i % 2 ? 1 : -1) * 0.7;
    mimosaRoot.add(s.pivot);
    mimosa.push(s);
  });
  // tanah gembur di bawah rumpun
  const soil = mesh(new THREE.CircleGeometry(0.9, 24), std(0x6a4a30, 1));
  soil.rotation.x = -Math.PI / 2;
  soil.position.y = 0.015;
  mimosaRoot.add(soil);
  root.add(mimosaRoot);

  // diagram pulvinus (hanya adegan 7), di kanan tanaman — x 1,2 supaya
  // papan (lebar 2,6 m) muat di wide adegan 7 (di x 1,7 judulnya
  // terpotong di tepi kanan, f1900 r1)
  const diagram = buildDiagram();
  diagram.position.set(1.2, 0, -2.1);
  diagram.rotation.y = -0.15;
  root.add(diagram);

  // gayung/siram (hanya adegan 9), di dekat kaki Raka
  const can = buildWateringCan();
  can.position.set(-0.45, 0, -0.1);
  can.rotation.y = 0.5;
  root.add(can);

  // serangga (hanya adegan 8)
  const insect = buildInsect();
  root.add(insect);

  // hujan rintik (hanya adegan 4): 36 garis tipis jatuh
  const rain: THREE.Mesh[] = [];
  for (let i = 0; i < 36; i++) {
    const drop = mesh(new THREE.BoxGeometry(0.02, 0.5, 0.02), new THREE.MeshBasicMaterial({ color: 0xbfd8e8, transparent: true, opacity: 0.55 }));
    drop.position.set(-5 + (i * 0.29) % 10, 2 + (i % 5), -3 + (i * 0.37) % 7);
    root.add(drop);
    rain.push(drop);
  }

  // tetesan air keluar dari pulvinus (hanya adegan 7)
  const droplets: THREE.Mesh[] = [];
  for (let i = 0; i < 5; i++) {
    const d = mesh(new THREE.SphereGeometry(0.045, 10, 8), new THREE.MeshBasicMaterial({ color: 0x6cc0f0 }));
    d.position.set(0.15 + i * 0.12, 0.55 - i * 0.05, -1.05);
    d.visible = false;
    root.add(d);
    droplets.push(d);
  }

  return { root, hemi, sun, amb, sunDisc, mimosa, mimosaRoot, sign, diagram, can, insect, rain, droplets };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xa8d8e8);
  private raka: RianChar;
  private wiji: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);
    this.raka = new RianChar(RAKA_OUTFIT, 2);
    this.wiji = new RianChar(WIJI_OUTFIT, 4);
    root.add(this.raka.group, this.wiji.group);
    // sanggul Mbah Wiji: bola kecil di belakang kepala (anak grup, ikut
    // menghadap kamera bersama kartu karakter)
    const bun = mesh(new THREE.SphereGeometry(0.1, 12, 10), std(0x8a8078, 0.9));
    bun.position.set(0, 1.66, -0.2);
    this.wiji.group.add(bun);
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "raka": return this.raka;
      case "wiji": return this.wiji;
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

    for (const c of [this.raka, this.wiji]) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY;
      c.faceCamera(cam.position);
    }

    // ---- RUMPUN PUTRI MALU: lipatan daun mengikuti timing beat ----
    const droop = droopFor(sceneId, u, f);
    for (const stalk of this.dunia.mimosa) {
      stalk.pivot.rotation.z = stalk.baseTilt * 0.7 + droop * 0.45;
      stalk.rachis.rotation.x = -droop * 0.55;
      stalk.leaflets.forEach((lf, li) => {
        const idx = Math.floor(li / 2); // 0 = ujung .. 4 = pangkal
        const fold = foldFor(sceneId, u, idx, f);
        lf.group.rotation.z = lf.side * fold * 1.15;
      });
    }

    // ---- props per adegan ----
    this.dunia.sign.visible = scene.prop === "papan";
    this.dunia.diagram.visible = sceneId === 7;
    this.dunia.can.visible = sceneId === 9;
    // hujan rintik hanya adegan 4 (turun deterministik dari frame)
    this.dunia.rain.forEach((drop, i) => {
      drop.visible = sceneId === 4;
      if (sceneId === 4) {
        // kecepatan 0,31: geser 6,2 m per 20 frame (mod 4,5 = 1,7) supaya
        // hujan jelas BERGERAK antar frame (0,22 memberi 4,4 ~ periode
        // 4,5 — hujan tampak beku di pasangan f780/f800)
        const y = 4.5 - (((f * 0.31 + i * 0.83) % 4.5));
        drop.position.y = y;
        drop.rotation.z = 0.12;
      }
    });
    // serangga adegan 8: hinggap (u 0.1-0.3) -> diam -> terbang pergi (u 0.6-0.85)
    const ins = this.dunia.insect;
    ins.visible = sceneId === 8;
    if (sceneId === 8) {
      if (u < 0.12) {
        ins.position.set(lerp(1.6, 0.25, smooth(u / 0.12)), lerp(2.2, 0.95, smooth(u / 0.12)), lerp(1.2, -1.0, smooth(u / 0.12)));
      } else if (u < 0.58) {
        ins.position.set(0.25, 0.95, -1.0);
      } else {
        const k = smooth((u - 0.58) / 0.27);
        ins.position.set(lerp(0.25, 2.4, k), lerp(0.95, 2.6, k), lerp(-1.0, 1.6, k));
      }
    }
    // tetesan air pulvinus adegan 7: muncul saat u 0.4-0.6, jatuh sedikit
    this.dunia.droplets.forEach((d, i) => {
      d.visible = sceneId === 7 && u >= 0.35 + i * 0.05;
      if (d.visible) d.position.y = 0.55 - i * 0.05 - Math.max(0, u - 0.5) * 0.5;
    });

    void this.lastScene;
    this.lastScene = sceneId;
    void TOTAL;
  }
}
