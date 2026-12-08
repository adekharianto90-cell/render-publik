// Dec05_1900 — Lapangan desa di tepi sawah, malam purnama. Bulan HERO.
// STYLE (panduan-gaya-ributapasih.md):
//   - Karakter manusia: flat 2D cutout RianChar (kepala bulat SANGAT besar,
//     badan kecil, mata titik, outline hitam TEBAL, warna flat hangat,
//     mulut TERTUTUP (tanpa lip-sync).
//   - Lingkungan lebih realistis bertekstur: rumput, sawah + air, jalan
//     tanah, rumah genteng merah, pohon kelapa, pagar bambu, papan
//     LAPANGAN DESA, pegunungan siluet, langit berbintang.
//   - Seeded PRNG mulberry32 (seed 20261205) — JANGAN pakai Math.random()
//     tanpa seed di mana pun (anti-kedip, terbukti 28 Nov 2026).
//   - Gerakan pose-to-pose tegas dan cepat, tahan di pose akhir —
//     HINDARI sway/drift sinus lambat (aturan pengguna 28 Nov 2026).
//     (Pengecualian: kunang-kunang berkedip di rumput — itu cahaya,
//     bukan karakter.)
// PROP UTAMA: BULAN — satu bulan yang dipindah per adegan (rendah +
// oranye raksasa saat terbit -> tinggi + pucat kecil saat naik).
// SPEKTAKULER (S9): bulan oranye RAKSASA terbit perlahan di balik siluet
// pohon kelapa, lalu naik + mengecil ke langit berbintang.
import * as THREE from "three";
import { STORY, FPS, SCENE_STARTS, SCENE_FRAMES, TOTAL } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";
import { type Outfit } from "../rian/toon";

export const BUTINI_FPS = FPS;
export const BUTINI_SCENE_FRAMES = SCENE_FRAMES;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

const std = (color: number, rough = 0.95) =>
  new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0 });
const basic = (color: number) => new THREE.MeshBasicMaterial({ color });

// Inverted-hull outline. Karakter: s = 1.07-1.09; prop 1.03-1.05.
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

// Rumput lapangan: hijau terang jenuh + bercak + bilah rumput.
function grassTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#4a9a3a";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 60; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 12 + rnd() * 42;
      g.fillStyle = `rgba(${40 + rnd() * 40},${120 + rnd() * 50},${30 + rnd() * 30},${0.15 + rnd() * 0.2})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.7, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 1600; i++) {
      g.strokeStyle = `rgba(${30 + rnd() * 50},${110 + rnd() * 60},${25 + rnd() * 30},${0.3 + rnd() * 0.4})`;
      g.lineWidth = 1 + rnd();
      const x = rnd() * w;
      const y = rnd() * h;
      g.beginPath();
      g.moveTo(x, y);
      g.lineTo(x + (rnd() - 0.5) * 4, y - 3 - rnd() * 5);
      g.stroke();
    }
  });
}

// Jalan tanah: cokelat muda + batu kerikil + jejak roda.
function dirtTexture(): THREE.CanvasTexture {
  return canvasTex(256, 512, (g, w, h) => {
    g.fillStyle = "#a08050";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) {
      g.fillStyle = `rgba(${120 + rnd() * 40},${90 + rnd() * 30},${50 + rnd() * 20},${0.2 + rnd() * 0.25})`;
      g.beginPath();
      g.ellipse(rnd() * w, rnd() * h, 10 + rnd() * 30, 8 + rnd() * 20, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 220; i++) {
      g.fillStyle = `rgba(${90 + rnd() * 60},${70 + rnd() * 40},${45 + rnd() * 25},${0.4 + rnd() * 0.4})`;
      g.beginPath();
      g.arc(rnd() * w, rnd() * h, 1.5 + rnd() * 3.5, 0, Math.PI * 2);
      g.fill();
    }
    // dua jejak roda memanjang
    g.fillStyle = "rgba(90,65,35,0.35)";
    g.fillRect(w * 0.22, 0, w * 0.1, h);
    g.fillRect(w * 0.68, 0, w * 0.1, h);
  });
}

// Air sawah: hijau-biru gelap + pantulan bulan (garis terang).
function waterTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#2a5a4a";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 50; i++) {
      g.fillStyle = `rgba(${30 + rnd() * 30},${90 + rnd() * 40},${70 + rnd() * 30},${0.15 + rnd() * 0.2})`;
      g.beginPath();
      g.ellipse(rnd() * w, rnd() * h, 16 + rnd() * 50, 10 + rnd() * 26, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 90; i++) {
      g.strokeStyle = `rgba(200,220,200,${0.08 + rnd() * 0.15})`;
      g.lineWidth = 1 + rnd() * 1.5;
      const y = rnd() * h;
      g.beginPath();
      g.moveTo(rnd() * w, y);
      g.lineTo(rnd() * w + 30 + rnd() * 60, y + (rnd() - 0.5) * 4);
      g.stroke();
    }
  });
}

// Batang kelapa: cokelat + cincin serat.
function trunkTexture(): THREE.CanvasTexture {
  return canvasTex(128, 256, (g, w, h) => {
    g.fillStyle = "#7a5a38";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 18) {
      g.fillStyle = "rgba(50,35,18,0.55)";
      g.fillRect(0, y, w, 4);
      g.fillStyle = "rgba(150,115,70,0.35)";
      g.fillRect(0, y + 4, w, 3);
    }
    for (let i = 0; i < 120; i++) {
      g.fillStyle = `rgba(${90 + rnd() * 50},${65 + rnd() * 35},${40 + rnd() * 20},${0.3 + rnd() * 0.3})`;
      g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 3, 1 + rnd() * 6);
    }
  });
}

// Genteng merah terakota: baris genteng melengkung.
function tileTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#b05030";
    g.fillRect(0, 0, w, h);
    const rows = 6;
    for (let r = 0; r < rows; r++) {
      const y = (r * h) / rows;
      for (let x = 0; x < w; x += 32) {
        const shade = 150 + rnd() * 50;
        g.fillStyle = `rgb(${shade},${Math.round(shade * 0.42)},${Math.round(shade * 0.25)})`;
        g.beginPath();
        g.arc(x + 16, y + h / rows, 15, Math.PI, 0);
        g.fill();
        g.fillStyle = "rgba(60,25,10,0.5)";
        g.fillRect(x, y + h / rows - 2, 32, 2);
      }
    }
  });
}

// Dinding plester krem hangat + bercak lembut.
function plasterTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#f0e6c8";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 14 + rnd() * 46;
      g.fillStyle = `rgba(${205 + rnd() * 30},${185 + rnd() * 25},${145 + rnd() * 25},${0.12 + rnd() * 0.16})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.7, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
  });
}

// Papan "LAPANGAN DESA": kayu + teks gelap. Teks PENDEK supaya terbaca
// utuh di shot lebar.
function signTexture(): THREE.CanvasTexture {
  return canvasTex(512, 128, (g, w, h) => {
    g.fillStyle = "#8a2a1a";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 6;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.font = "900 52px 'DejaVu Sans', Arial, sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("LAPANGAN DESA", w / 2, h / 2 + 2);
  });
}

// Papan "SAMA BESAR": dua lingkaran bulan sama besar + teks.
function samaBesarTexture(): THREE.CanvasTexture {
  return canvasTex(512, 288, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#6b4a2f";
    g.lineWidth = 8;
    g.strokeRect(5, 5, w - 10, h - 10);
    // dua bulan sama besar
    for (const x of [w * 0.28, w * 0.72]) {
      g.fillStyle = "#ffb060";
      g.beginPath();
      g.arc(x, h * 0.38, 52, 0, Math.PI * 2);
      g.fill();
      g.strokeStyle = "#111111";
      g.lineWidth = 4;
      g.stroke();
      g.fillStyle = "#d89040";
      g.beginPath();
      g.arc(x - 14, h * 0.38 - 10, 10, 0, Math.PI * 2);
      g.fill();
    }
    g.fillStyle = "#3a2a18";
    g.font = "900 54px 'DejaVu Sans', Arial, sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("SAMA BESAR", w / 2, h * 0.8);
  });
}

// ---------------------------------------------------------------- characters
// NADIA (11 th): baju pink, celana biru gelap, rambut hitam — skala 0,68.
// KAKEK JAYA (70 th): batik cokelat, sarung gelap, rambut + kumis putih.
const NADIA_OUTFIT: Outfit = { jacket: "#e86a8a", pants: "#3a4a6a", boots: "#f4f1ea", hat: "hair", hair: "#1a1512" };
const JAYA_OUTFIT: Outfit = { jacket: "#8a6a42", pants: "#2e2e2e", boots: "#4a3426", hat: "hair", hair: "#e8e8e8", moustache: "#e8e8e8" };
const SEED: Record<string, number> = { nadia: 11, jaya: 70 };
// Kick 7 frame di momen twist (kata kunci SETENGAH DERAJAT, 46,08 dtk)
// dan di momen spektakuler (awal S9, 65,90 dtk, bulan terbit raksasa).
const KICKS: Kick[] = [[46.08, 0.6], [65.9, 0.6]];

// ---------------------------------------------------------------- pohon kelapa
// Batang melengkung (3 segmen) + 7 pelepah + tandan kelapa.
// Siluet: material basic gelap (latar, z -13); hero: standard + outline.
function buildPalm(silhouette: boolean): THREE.Group {
  const g = new THREE.Group();
  const trunkMat = silhouette ? basic(0x16241a) : new THREE.MeshStandardMaterial({ map: trunkTexture(), roughness: 0.95 });
  const frondMat = silhouette ? basic(0x16241a) : std(0x3a8a34, 0.9);
  const trunkH = 6.2;
  // batang: 3 segmen miring bertahap (melengkung ke satu sisi)
  let x = 0;
  let lean = 0;
  for (let i = 0; i < 3; i++) {
    const seg = mesh(new THREE.CylinderGeometry(0.16 - i * 0.03, 0.2 - i * 0.03, trunkH / 3 + 0.1, 8), trunkMat);
    seg.position.set(x + lean * 0.4, (trunkH / 3) * (i + 0.5), 0);
    seg.rotation.z = -lean * 0.12;
    g.add(seg);
    x += lean * 0.8;
    lean += 0.35;
  }
  const topX = x + lean * 0.4;
  const topY = trunkH;
  // pelepah: 7 daun panjang menjuntai dari pucuk
  for (let i = 0; i < 7; i++) {
    const a = (i / 7) * Math.PI * 2;
    const frond = mesh(new THREE.ConeGeometry(0.28, 2.6, 6), frondMat);
    frond.scale.set(1, 1, 0.22);
    frond.position.set(topX + Math.cos(a) * 1.1, topY + 0.15 - Math.abs(Math.sin(a)) * 0.2, Math.sin(a) * 1.1);
    frond.rotation.z = Math.PI / 2 + Math.cos(a) * 0.55;
    frond.rotation.y = -a;
    // ujung pelepah menunduk
    frond.rotation.x = Math.sin(a) * 0.25;
    g.add(frond);
  }
  // tandan kelapa di bawah pucuk
  for (let i = 0; i < 4; i++) {
    const nut = mesh(new THREE.SphereGeometry(0.16, 10, 8), silhouette ? basic(0x16241a) : std(0x6a4a22, 0.9));
    nut.position.set(topX + (i % 2 ? 0.22 : -0.22), topY - 0.35, (i < 2 ? 0.18 : -0.18));
    g.add(nut);
  }
  return g;
}

// ---------------------------------------------------------------- rumah desa
// Dinding krem + atap genteng miring + pintu + jendela hangat.
function buildHouse(w: number, d: number, wallH: number): THREE.Group {
  const g = new THREE.Group();
  const wallTex = plasterTexture();
  wallTex.wrapS = wallTex.wrapT = THREE.RepeatWrapping;
  const walls = outlined(new THREE.BoxGeometry(w, wallH, d), new THREE.MeshStandardMaterial({ map: wallTex, roughness: 1 }), 1.02);
  walls.position.y = wallH / 2;
  g.add(walls);
  // atap: dua bidang miring + segitiga gable
  const tileTex = tileTexture();
  tileTex.wrapS = tileTex.wrapT = THREE.RepeatWrapping;
  tileTex.repeat.set(2, 1);
  const roofMat = new THREE.MeshStandardMaterial({ map: tileTex, roughness: 0.9 });
  const slopeLen = Math.hypot(w / 2 + 0.5, 1.3);
  for (const s of [-1, 1]) {
    const slope = mesh(new THREE.BoxGeometry(slopeLen, 0.12, d + 0.6), roofMat);
    slope.position.set(s * (w / 4 + 0.1), wallH + 0.62, 0);
    // RONDE 1: tanda rotasi terbalik (slope miring ke ATAS keluar, slab
    // gelap mencuat ke langit) — slope kanan harus TURUN ke kanan.
    slope.rotation.z = -s * Math.atan2(1.3, w / 2 + 0.5);
    g.add(slope);
  }
  // gable segitiga di depan/belakang
  const tri = new THREE.Shape();
  tri.moveTo(-w / 2, 0);
  tri.lineTo(w / 2, 0);
  tri.lineTo(0, 1.3);
  tri.closePath();
  const triGeo = new THREE.ShapeGeometry(tri);
  for (const s of [-1, 1]) {
    const gable = mesh(triGeo, new THREE.MeshStandardMaterial({ map: wallTex, roughness: 1 }));
    gable.position.set(0, wallH, s * (d / 2 + 0.01));
    if (s < 0) gable.rotation.y = Math.PI;
    g.add(gable);
  }
  // pintu kayu + jendela hangat (lampu menyala di dalam)
  const door = outlined(new THREE.BoxGeometry(0.9, 1.9, 0.08), std(0x6b4a2f, 0.9), 1.03);
  door.position.set(-w / 4, 0.95, d / 2 + 0.03);
  g.add(door);
  for (const wx of [w / 4]) {
    // jendela hangat: bingkai kayu + kaca menyala di depannya
    const winFrame = mesh(new THREE.BoxGeometry(1.0, 1.0, 0.04), std(0x5d4128, 0.9));
    winFrame.position.set(wx, 1.5, d / 2);
    g.add(winFrame);
    const glow2 = mesh(new THREE.PlaneGeometry(0.84, 0.84), basic(0xffc860));
    glow2.position.set(wx, 1.5, d / 2 + 0.03);
    g.add(glow2);
  }
  return g;
}

// ---------------------------------------------------------------- dunia
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
  starOp: number;
};
const LIGHTS: Record<string, LightParams> = {
  senja: { bg: 0x4a2a4d, hemi: 0x8a6a8a, hemiGround: 0x3a2a1a, hemiInt: 1.0, sun: 0xff9a4a, sunInt: 1.1, amb: 0x5a3a5a, ambInt: 0.55, starOp: 0.25 },
  malam: { bg: 0x0e1a3a, hemi: 0x3a4a7a, hemiGround: 0x1a2418, hemiInt: 1.3, sun: 0x8aa0d0, sunInt: 1.0, amb: 0x2e3c5c, ambInt: 0.8, starOp: 1.0 },
};

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  moon: THREE.Group;
  moonDisc: THREE.Mesh;
  moonGlow: THREE.Mesh;
  stars: THREE.Mesh[];
  starMats: THREE.MeshBasicMaterial[];
  lantern: THREE.Group;
  lanternLight: THREE.PointLight;
  paperRoll: THREE.Group;
  fireflies: THREE.Mesh[];
  sunsetGlow: THREE.Mesh;
  samaBoard: THREE.Group;
} {
  const root = new THREE.Group();

  const hemi = new THREE.HemisphereLight(0x8a6a8a, 0x3a2a1a, 1.0);
  const sun = new THREE.DirectionalLight(0xff9a4a, 1.1);
  sun.position.set(-4, 3, -8); // cahaya senja/bulan dari barat-utara
  const amb = new THREE.AmbientLight(0x5a3a5a, 0.55);
  root.add(hemi, sun, amb);

  // ---- tanah rumput (x -14..14, z -14..16) ----
  const grassTex = grassTexture();
  grassTex.wrapS = grassTex.wrapT = THREE.RepeatWrapping;
  grassTex.repeat.set(4, 4);
  const ground = mesh(new THREE.PlaneGeometry(28, 30), new THREE.MeshStandardMaterial({ map: grassTex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(0, 0, 1);
  root.add(ground);

  // ---- sawah di barat (x -12..-4, z -6..6): air + baris padi ----
  const waterTex = waterTexture();
  waterTex.wrapS = waterTex.wrapT = THREE.RepeatWrapping;
  waterTex.repeat.set(2, 2);
  const paddy = mesh(
    new THREE.PlaneGeometry(8, 12),
    new THREE.MeshStandardMaterial({ map: waterTex, roughness: 0.25, metalness: 0.25 }),
  );
  paddy.rotation.x = -Math.PI / 2;
  paddy.position.set(-8, 0.02, 0);
  root.add(paddy);
  // pematang sawah (dua gundukan tanah di tepi)
  for (const z of [-6, 6]) {
    const bund = mesh(new THREE.BoxGeometry(8, 0.18, 0.4), std(0x8a6a42, 1));
    bund.position.set(-8, 0.09, z);
    root.add(bund);
  }
  // baris padi: rumpun hijau muda di atas air
  const shootMat = std(0x6ab84a, 0.9);
  for (let ix = 0; ix < 10; ix++) {
    for (let iz = 0; iz < 14; iz++) {
      if ((ix + iz) % 3 === 0) continue;
      const shoot = mesh(new THREE.ConeGeometry(0.09, 0.42, 5), shootMat);
      shoot.position.set(-11.5 + ix * 0.8 + (rnd() - 0.5) * 0.2, 0.22, -5.5 + iz * 0.85 + (rnd() - 0.5) * 0.2);
      root.add(shoot);
    }
  }

  // ---- jalan tanah (x -1,2..1,2, z -12..14) ----
  const dirtTex = dirtTexture();
  dirtTex.wrapS = dirtTex.wrapT = THREE.RepeatWrapping;
  dirtTex.repeat.set(1, 4);
  const path = mesh(new THREE.PlaneGeometry(2.4, 26), new THREE.MeshStandardMaterial({ map: dirtTex, roughness: 1 }));
  path.rotation.x = -Math.PI / 2;
  path.position.set(0, 0.03, 1);
  root.add(path);
  // batu tepi jalan
  for (let i = 0; i < 16; i++) {
    for (const s of [-1, 1]) {
      const stone = mesh(new THREE.SphereGeometry(0.09 + rnd() * 0.05, 8, 6), std(0x9a9a8a, 1));
      stone.scale.y = 0.6;
      stone.position.set(s * (1.35 + rnd() * 0.15), 0.05, -11 + i * 1.6 + rnd() * 0.5);
      root.add(stone);
    }
  }

  // ---- pegunungan siluet di horizon (z -13,2) ----
  const ridgeMat = basic(0x1a2440);
  const peaks: [number, number][] = [[-13, 2.2], [-9, 3.1], [-5, 1.8], [-1, 2.8], [3, 1.9], [7, 3.0], [11, 2.1], [14, 2.6]];
  for (let i = 0; i < peaks.length - 1; i++) {
    const [x0, y0] = peaks[i];
    const [x1, y1] = peaks[i + 1];
    const tri = new THREE.Shape();
    tri.moveTo(x0, 0);
    tri.lineTo((x0 + x1) / 2, Math.max(y0, y1) + 0.4);
    tri.lineTo(x1, 0);
    tri.closePath();
    const m = mesh(new THREE.ShapeGeometry(tri), ridgeMat);
    m.position.set(0, 0, -13.2);
    root.add(m);
  }
  // pita dasar pegunungan (menutup celah di bawah segitiga)
  const ridgeBase = mesh(new THREE.PlaneGeometry(28, 1.2), ridgeMat);
  ridgeBase.position.set(0, 0.6, -13.2);
  root.add(ridgeBase);

  // ---- baris kelapa siluet di horizon (z -12,5..-13) ----
  for (let i = 0; i < 6; i++) {
    const palm = buildPalm(true);
    palm.scale.setScalar(0.8 + rnd() * 0.35);
    palm.position.set(-12 + i * 4.6 + (rnd() - 0.5) * 1.2, 0, -12.6);
    root.add(palm);
  }

  // ---- kelapa hero: (-3,5, -10,5) + (2,5, -11) ----
  const heroPalm1 = buildPalm(false);
  heroPalm1.position.set(-3.5, 0, -10.5);
  root.add(heroPalm1);
  const heroPalm2 = buildPalm(false);
  heroPalm2.scale.setScalar(0.85);
  heroPalm2.rotation.y = 1.2;
  heroPalm2.position.set(2.5, 0, -11);
  root.add(heroPalm2);

  // ---- rumah A (-6,5, -8) + rumah B (6,5, -9) ----
  const houseA = buildHouse(4.2, 3.4, 2.6);
  houseA.position.set(-6.5, 0, -8);
  houseA.rotation.y = 0.12;
  root.add(houseA);
  const houseB = buildHouse(3.8, 3.2, 2.4);
  houseB.position.set(6.5, 0, -9);
  houseB.rotation.y = -0.1;
  root.add(houseB);

  // ---- pagar bambu di timur jalan (x 3,5, z -6..4) ----
  const fence = new THREE.Group();
  fence.position.set(3.5, 0, -1);
  const bambooMat = std(0xb8a05a, 0.9);
  for (let i = 0; i < 7; i++) {
    const post = mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.1, 6), bambooMat);
    post.position.set(0, 0.55, -5 + i * 1.6);
    fence.add(post);
  }
  for (const y of [0.45, 0.9]) {
    const rail = mesh(new THREE.CylinderGeometry(0.035, 0.035, 10, 6), bambooMat);
    rail.rotation.x = Math.PI / 2;
    rail.position.set(0, y, 0);
    fence.add(rail);
  }
  root.add(fence);

  // ---- papan LAPANGAN DESA (2,2, -3,5) menghadap kamera ----
  // RONDE 1: di (2,2, -2,5) lebar 2,2 — tertutup kepala Jaya + terpotong
  // tepi kanan. Dipindah mundur + dipersempit (1,6 m, span 1,4..3,0)
  // supaya terbaca utuh di shot lebar S1.
  const sign = new THREE.Group();
  sign.position.set(2.2, 0, -3.5);
  for (const s of [-1, 1]) {
    const post = mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.5, 8), std(0x5d4128, 0.9));
    post.position.set(s * 0.65, 0.75, 0);
    sign.add(post);
  }
  const board = mesh(new THREE.PlaneGeometry(1.6, 0.45), new THREE.MeshStandardMaterial({ map: signTexture(), roughness: 0.9 }));
  board.position.set(0, 1.5, 0.05);
  sign.add(board);
  root.add(sign);

  // ---- papan SAMA BESAR (-2,3, -3,5) — hanya S7 ----
  // RONDE 1: di (-2,8, -3,5) lebar 1,8 — terpotong tepi kiri di S7 shot-0.
  const samaBoard = new THREE.Group();
  samaBoard.position.set(-2.3, 0, -3.5);
  const sbPost = mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.3, 8), std(0x5d4128, 0.9));
  sbPost.position.set(0, 0.65, 0);
  samaBoard.add(sbPost);
  const sb = mesh(new THREE.PlaneGeometry(1.6, 0.9), new THREE.MeshStandardMaterial({ map: samaBesarTexture(), roughness: 0.9 }));
  sb.position.set(0, 1.35, 0.05);
  samaBoard.add(sb);
  samaBoard.visible = false;
  root.add(samaBoard);

  // ---- rumput liar + bunga di lapangan ----
  const tuftMat = std(0x3a8a2e, 0.95);
  for (let i = 0; i < 46; i++) {
    const x = -12 + rnd() * 24;
    const z = -11 + rnd() * 22;
    if (Math.abs(x) < 1.6 && z > -12) continue; // jangan di jalan
    if (x > -12 && x < -4 && z > -6 && z < 6) continue; // jangan di sawah
    const tuft = mesh(new THREE.ConeGeometry(0.12 + rnd() * 0.08, 0.35 + rnd() * 0.25, 5), tuftMat);
    tuft.position.set(x, 0.18, z);
    root.add(tuft);
  }
  const flowerCols = [0xe86a8a, 0xffd21f, 0xffffff, 0xc05a8a];
  for (let i = 0; i < 14; i++) {
    const x = -9 + rnd() * 18;
    const z = -8 + rnd() * 14;
    if (Math.abs(x) < 1.6) continue;
    const stem = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.3, 5), std(0x2e7a2e, 0.9));
    stem.position.set(x, 0.15, z);
    root.add(stem);
    const bloom = mesh(new THREE.SphereGeometry(0.07, 8, 6), std(flowerCols[i % flowerCols.length], 0.8));
    bloom.position.set(x, 0.33, z);
    root.add(bloom);
  }

  // ---- bulan + halo + kawah (posisi/skala/warna diatur per adegan) ----
  const moon = new THREE.Group();
  const moonDisc = mesh(new THREE.CircleGeometry(0.5, 32), new THREE.MeshBasicMaterial({ color: 0xff9a3c }));
  moon.add(moonDisc);
  const moonGlow = mesh(
    new THREE.CircleGeometry(0.85, 32),
    new THREE.MeshBasicMaterial({ color: 0xff9a3c, transparent: true, opacity: 0.35, depthWrite: false }),
  );
  moonGlow.position.z = -0.01;
  moon.add(moonGlow);
  for (const [x, y, r] of [[-0.14, 0.12, 0.09], [0.16, -0.14, 0.07], [0.05, 0.2, 0.05]] as const) {
    const crater = mesh(new THREE.CircleGeometry(r, 12), new THREE.MeshBasicMaterial({ color: 0xd89040 }));
    crater.position.set(x, y, 0.005);
    moon.add(crater);
  }
  moon.position.set(-2.5, 1.6, -12.5);
  root.add(moon);

  // ---- bintang (z -13,5, y 3..9) ----
  const stars: THREE.Mesh[] = [];
  const starMats: THREE.MeshBasicMaterial[] = [];
  for (let i = 0; i < 42; i++) {
    const mat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.25 });
    const s = mesh(new THREE.CircleGeometry(0.02 + rnd() * 0.03, 6), mat);
    s.position.set(-13 + rnd() * 26, 3 + rnd() * 6, -13.5);
    root.add(s);
    stars.push(s);
    starMats.push(mat);
  }

  // ---- cahaya senja di horizon barat (hanya senja) ----
  const sunsetGlow = mesh(
    new THREE.CircleGeometry(2.2, 24),
    new THREE.MeshBasicMaterial({ color: 0xff8a3a, transparent: true, opacity: 0.35, depthWrite: false }),
  );
  sunsetGlow.position.set(-8, 1.2, -13.0);
  root.add(sunsetGlow);

  // ---- lentera hangat (hanya S10-S11) ----
  const lantern = new THREE.Group();
  lantern.position.set(0.2, 0, 0.3);
  const lampBody = outlined(new THREE.BoxGeometry(0.22, 0.3, 0.22), std(0x8a5a2a, 0.8), 1.04);
  lampBody.position.y = 0.22;
  lantern.add(lampBody);
  const lampGlow = mesh(new THREE.PlaneGeometry(0.16, 0.22), basic(0xffc860));
  lampGlow.position.set(0, 0.22, 0.12);
  lantern.add(lampGlow);
  const lampTop = mesh(new THREE.ConeGeometry(0.18, 0.12, 4), std(0x5d4128, 0.9));
  lampTop.position.y = 0.43;
  lampTop.rotation.y = Math.PI / 4;
  lantern.add(lampTop);
  lantern.visible = false;
  root.add(lantern);
  const lanternLight = new THREE.PointLight(0xffb45a, 0, 6, 1.6);
  lanternLight.position.set(0.2, 0.5, 0.3);
  root.add(lanternLight);

  // ---- gulungan kertas teropong (hanya S6) ----
  // RONDE 1: silinder terbuka r 0,07-0,08, panjang 0,42 — di close-up
  // terbaca sebagai pipa raksasa mengambang dengan lubang hitam.
  // Dibangun ulang: tabung PADAT lebih kecil (r 0,055, panjang 0,32)
  // + cincin gulungan di ujung jauh, dipegang di mata Nadia.
  const paperRoll = new THREE.Group();
  const tube = outlined(new THREE.CylinderGeometry(0.055, 0.055, 0.32, 12), std(0xf4ecd8, 0.9), 1.04);
  paperRoll.add(tube);
  const rollRim = mesh(new THREE.CylinderGeometry(0.062, 0.062, 0.05, 12), std(0xd8c8a8, 0.9));
  rollRim.position.set(0, 0.15, 0);
  paperRoll.add(rollRim);
  paperRoll.visible = false;
  root.add(paperRoll);

  // ---- kunang-kunang (berkedip diskrit per frame) ----
  const fireflies: THREE.Mesh[] = [];
  for (let i = 0; i < 18; i++) {
    const f = mesh(
      new THREE.SphereGeometry(0.035, 6, 5),
      new THREE.MeshBasicMaterial({ color: 0xd8ff9a, transparent: true, opacity: 0.9 }),
    );
    f.position.set(-6 + rnd() * 12, 0.3 + rnd() * 0.9, -4 + rnd() * 7);
    root.add(f);
    fireflies.push(f);
  }

  return { root, hemi, sun, amb, moon, moonDisc, moonGlow, stars, starMats, lantern, lanternLight, paperRoll, fireflies, sunsetGlow, samaBoard };
}

// Posisi bulan per adegan: [x, y, skala, warna cakram].
// S5 + S9 dianimasikan sepanjang adegan (lihat update()).
function moonPose(sceneId: number, u: number, shotIdx: number): [number, number, number, number] {
  switch (sceneId) {
    case 1: return [-2.5, 1.6, 1.6, 0xff9a3c];
    case 2: return [-3.0, 2.0, 3.0, 0xff9a3c];
    case 3: return [-2.5, 2.2, 2.2, 0xffb060];
    case 4: return [-5.0, 2.0, 2.6, 0xff9a3c];
    case 5: {
      // naik + mengecil: y 2,0 -> 5,0; skala 2,6 -> 1,2; oranye -> pucat
      const y = lerp(2.0, 5.0, u);
      const s = lerp(2.6, 1.2, u);
      const c = u < 0.5 ? 0xff9a3c : 0xffc080;
      return [-3.0 + u * 2.5, y, s, c];
    }
    case 6: return [0.5, 3.0, 0.9, 0xffe9a8];
    case 7: return [-1.0, 3.5, 1.0, 0xffe9a8];
    case 8:
      return shotIdx === 1 ? [0, 5.5, 1.0, 0xffe9a8] : [-3.0, 1.8, 2.4, 0xff9a3c];
    case 9: {
      // terbit raksasa (u 0 -> 0,6) lalu naik + mengecil (u 0,6 -> 1)
      if (u < 0.6) {
        const k = smooth(u / 0.6);
        return [-2.5, lerp(1.0, 3.2, k), lerp(3.4, 2.0, k), 0xff9a3c];
      }
      const k = smooth((u - 0.6) / 0.4);
      return [-2.5 + k * 0.8, lerp(3.2, 4.8, k), lerp(2.0, 1.1, k), k < 0.5 ? 0xff9a3c : 0xffc080];
    }
    case 10: return [1.5, 5.5, 1.0, 0xffe9a8];
    case 11: return [1.5, 5.5, 1.0, 0xffe9a8];
    default: return [-2.5, 2.2, 1.6, 0xffb060];
  }
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x4a2a4d);
  private nadia: RianChar;
  private jaya: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private samaBoard: THREE.Group | null = null;
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);
    this.samaBoard = this.dunia.samaBoard;

    this.nadia = new RianChar(NADIA_OUTFIT, 11);
    this.jaya = new RianChar(JAYA_OUTFIT, 70);
    root.add(this.nadia.group, this.jaya.group);
    void TOTAL;
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "nadia": return this.nadia;
      case "jaya": return this.jaya;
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
    for (const m of W.starMats) m.opacity = A.starOp;
    W.sunsetGlow.visible = kind === "senja";
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    this.setLight(scene.light);

    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // driveCam DULU, baru karakter (faceCamera memakai cam.position).
    driveCam(cam, plan, t, f, KICKS);

    // sembunyikan semua karakter, tampilkan yang ada di adegan ini
    for (const c of [this.nadia, this.jaya]) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      c.group.scale.setScalar(spec.key === "nadia" ? 0.68 : (spec.scale ?? 1));
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY; // NO slow sinusoidal bob: poses change fast and hold, feet planted
      c.faceCamera(cam.position);
    }

    // ---- bulan HERO (posisi/skala/warna per adegan) ----
    const W = this.dunia;
    const [mx, my, ms, mc] = moonPose(sceneId, u, shotIdx);
    W.moon.position.set(mx, my, -12.5);
    W.moon.scale.setScalar(ms);
    (W.moonDisc.material as THREE.MeshBasicMaterial).color.set(mc);
    (W.moonGlow.material as THREE.MeshBasicMaterial).color.set(mc);

    // ---- papan SAMA BESAR: hanya S7 ----
    if (this.samaBoard) this.samaBoard.visible = sceneId === 7;

    // ---- lentera hangat: hanya S10-S11 ----
    W.lantern.visible = sceneId === 10 || sceneId === 11;
    W.lanternLight.intensity = sceneId === 10 || sceneId === 11 ? 1.4 : 0;

    // ---- gulungan kertas teropong: hanya S6 ----
    const PR = W.paperRoll;
    PR.visible = sceneId === 6;
    if (sceneId === 6) {
      if (shotIdx === 0) {
        // di tangan Nadia (medium): miring ke arah bulan
        // RONDE 3: Nadia pindah -0,6 -> -0,8 (jauhi papan) — teropong ikut
        PR.position.set(-0.52, 0.85, -0.55);
        PR.rotation.set(-0.7, 0, -0.25);
      } else {
        // close-up: ujung dekat di mata Nadia, ujung jauh miring ke
        // arah bulan (RONDE 1: tabung besar mengambang di samping kepala)
        PR.position.set(-0.7, 0.96, -0.58);
        PR.rotation.set(-1.0, 0, 0.1);
      }
    }

    // ---- kunang-kunang: berkedip diskrit (bukan drift sinus) ----
    for (let i = 0; i < W.fireflies.length; i++) {
      const fl = W.fireflies[i];
      fl.visible = scene.light === "malam" && ((f + i * 7) % 50) < 25;
    }

    void this.lastScene;
    this.lastScene = sceneId;
  }
}
