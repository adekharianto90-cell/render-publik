// Nov30_2200 — Kebun Bambu Pak Darno (slot 22:00, 30 Nov 2026).
// Disalin dari src/videos/butini/butini.ts lalu diadaptasi: dunia warung
// diganti KEBUN BAMBU malam hari (rumpun bambu, bulan purnama besar,
// papan nama "KEBUN BAMBU PAK DARNO", lentera), 6 mystery prop diganti
// 1 prop "bambu" (utuh vs berlubang dimakan bubuk), karakter darno
// (kind slamet + ikat kepala) & joko (kind fajar). PERTAHANKAN: helpers,
// materials, seeded PRNG mulberry32 (ANTI-KEDIP — jangan pakai
// Math.random() tanpa seed), canvas textures, buildChar + setExpr +
// POSE_KEYS + logika update() (light, cutFramesFor, poseChar, setCam).
// Gaya: kepala bulat besar, badan kecil, outline hitam tebal, warna flat,
// mulut tertutup, tanpa lip-sync; caption putih outline hitam kata
// kunci kuning (lihat story.ts / captions.ts).
import * as THREE from "three";
import { STORY, FPS, SCENE_FRAMES, CAPTIONS, TOTAL, type PropKind, type PropState } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";
import { ELDER, RIAN } from "../rian/toon";

export const BUTINI_FPS = FPS;
export const BUTINI_SCENE_FRAMES = SCENE_FRAMES;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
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
const rnd = mulberry32(20261128);

// ---------------------------------------------------------------- canvas textures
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

function woodTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#5a3a22";
    g.fillRect(0, 0, w, h);
    // plank seams (horizontal) + grain
    for (let p = 0; p < 4; p++) {
      const y = p * (h / 4);
      g.fillStyle = "#4a2e1a";
      g.fillRect(0, y, w, 3);
      g.fillStyle = "#6b4a2e";
      g.fillRect(0, y + 3, w, 5);
    }
    for (let i = 0; i < 90; i++) {
      g.strokeStyle = `rgba(40,22,10,${0.12 + rnd() * 0.2})`;
      g.lineWidth = 1 + rnd() * 2;
      const y = rnd() * h;
      g.beginPath();
      g.moveTo(0, y);
      g.bezierCurveTo(w * 0.3, y + (rnd() - 0.5) * 8, w * 0.7, y + (rnd() - 0.5) * 8, w, y);
      g.stroke();
    }
  });
}

function mintWallTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#a9c4a4";
    g.fillRect(0, 0, w, h);
    // peeling / stained patches (brown-grey blotches, as in the reference)
    // BIG irregular patches with clear contrast — this is what makes the
    // wall detail "kerasa" (Pasar Tiang Petir reference, 28 Nov 2026).
    for (let i = 0; i < 30; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 18 + rnd() * 60;
      g.fillStyle = `rgba(${120 + rnd() * 40},${100 + rnd() * 30},${80 + rnd() * 20},${0.18 + rnd() * 0.25})`;
      g.beginPath();
      g.ellipse(x, y, r, r * (0.5 + rnd() * 0.7), rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 12; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 6 + rnd() * 18;
      g.fillStyle = `rgba(140,160,130,${0.2 + rnd() * 0.2})`;
      g.beginPath();
      g.arc(x, y, r, 0, Math.PI * 2);
      g.fill();
    }
  });
}

function brickTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#8a7a72";
    g.fillRect(0, 0, w, h);
    const bw = 64;
    const bh = 32;
    for (let row = 0; row < h / bh; row++) {
      for (let col = -1; col < w / bw + 1; col++) {
        const x = col * bw + (row % 2 ? bw / 2 : 0);
        const y = row * bh;
        const tones = ["#a85f4e", "#9a6a58", "#b0705a", "#8f5a4a", "#a06a5a"];
        g.fillStyle = tones[(row * 7 + col + 20) % tones.length];
        g.fillRect(x + 2, y + 2, bw - 4, bh - 4);
      }
    }
  });
}

function tileTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#9aa0a0";
    g.fillRect(0, 0, w, h);
    const s = 128;
    for (let y = 0; y < h / s; y++) {
      for (let x = 0; x < w / s; x++) {
        g.fillStyle = ["#a8adae", "#969b9c", "#a2a7a8"][(x + y) % 3];
        g.fillRect(x * s + 3, y * s + 3, s - 6, s - 6);
      }
    }
  });
}

function roofTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#b8a894";
    g.fillRect(0, 0, w, h);
    // corrugation stripes
    for (let x = 0; x < w; x += 32) {
      g.fillStyle = "rgba(90,70,55,0.35)";
      g.fillRect(x, 0, 8, h);
      g.fillStyle = "rgba(230,220,200,0.25)";
      g.fillRect(x + 16, 0, 8, h);
    }
    // rust blotches — more and bigger, like the Pasar Tiang Petir roofs
    for (let i = 0; i < 40; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 10 + rnd() * 40;
      g.fillStyle = `rgba(${140 + rnd() * 40},${60 + rnd() * 20},${30 + rnd() * 15},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.5, 0, 0, Math.PI * 2);
      g.fill();
    }
  });
}

function weaveTexture(): THREE.CanvasTexture {
  return canvasTex(256, 128, (g, w, h) => {
    g.fillStyle = "#c8a468";
    g.fillRect(0, 0, w, h);
    const s = 16;
    for (let y = 0; y < h / s; y++) {
      for (let x = 0; x < w / s; x++) {
        g.fillStyle = (x + y) % 2 ? "#b8945a" : "#d8b878";
        g.fillRect(x * s + 1, y * s + 1, s - 2, s - 2);
      }
    }
  });
}

function limeTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#8fbf4a";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 260; i++) {
      g.fillStyle = `rgba(60,110,30,${0.25 + rnd() * 0.35})`;
      g.beginPath();
      g.arc(rnd() * w, rnd() * h, 1.5 + rnd() * 3.5, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 40; i++) {
      g.fillStyle = `rgba(190,230,120,${0.2 + rnd() * 0.25})`;
      g.beginPath();
      g.arc(rnd() * w, rnd() * h, 2 + rnd() * 5, 0, Math.PI * 2);
      g.fill();
    }
  });
}

function stripeTexture(c1: string, c2: string): THREE.CanvasTexture {
  return canvasTex(128, 128, (g, w, h) => {
    for (let i = 0; i < 8; i++) {
      g.fillStyle = i % 2 ? c1 : c2;
      g.fillRect(0, i * (h / 8), w, h / 8);
    }
  });
}

function checkerTexture(c1: string, c2: string): THREE.CanvasTexture {
  return canvasTex(128, 128, (g, w, h) => {
    const s = 32;
    for (let y = 0; y < h / s; y++) {
      for (let x = 0; x < w / s; x++) {
        g.fillStyle = (x + y) % 2 ? c1 : c2;
        g.fillRect(x * s, y * s, s, s);
      }
    }
  });
}

// Warung signboard (user, 28 Nov 2026): green board, bold white text —
// readable in wide shots, like the "KANTOR PASAR" sign in the Pasar Tiang
// Petir reference. Text is drawn with a canvas texture (deterministic,
// no random), so it stays sharp and identical on every render page.
function signTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 192, (g, w, h) => {
    g.fillStyle = "#1d5c2e";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 10;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.font = "900 104px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("WARUNG BU TINI", w / 2, h / 2 + 4);
  });
}

// Ledger book cover (user, 28 Nov 2026): "DAFTAR NAMA" + readable names.
function ledgerTexture(): THREE.CanvasTexture {
  return canvasTex(512, 384, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#1d5c2e";
    g.lineWidth = 8;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#1d5c2e";
    g.font = "900 62px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.fillText("DAFTAR", w / 2, 88);
    g.fillText("NAMA", w / 2, 162);
    g.fillStyle = "#333333";
    g.font = "700 38px 'DejaVu Sans', sans-serif";
    g.textAlign = "left";
    const names = ["1. Wati", "2. Fajar", "3. Slamet", "4. Sari"];
    names.forEach((n, i) => g.fillText(n, 64, 248 + i * 46));
  });
}

// Digital clock face: dark screen + green digits. Blank = clock stopped.
function digitsTexture(time: string | null): THREE.CanvasTexture {
  return canvasTex(512, 192, (g, w, h) => {
    g.fillStyle = "#16241a";
    g.fillRect(0, 0, w, h);
    g.fillStyle = "rgba(255,255,255,0.04)";
    g.fillRect(0, 0, w, h / 2);
    if (time) {
      g.fillStyle = "#7dff5e";
      g.font = "900 120px 'DejaVu Sans Mono', monospace";
      g.textAlign = "center";
      g.textBaseline = "middle";
      g.fillText(time, w / 2, h / 2 + 6);
    }
  });
}

// ---------------------------------------------------------------- characters
// RIANSHORT CHARACTERS (restyle 28 Nov 2026). The Bu Tini cutout builder
// (buildChar / setExpr / POSE_KEYS) is gone: characters are RianChar cards
// drawn by rian/toon.ts bodyFront — the same code that draws Rian
// (see ../nov30_rian/rianChar.ts). Outfits keep each person's identity.
// The world, props, signs, clocks, captions, scripts, titles, durations
// and VO are unchanged.
const DARNO_OUTFIT = { ...ELDER, jacket: "#3a5a3a" }; // Pak Darno: rambut + kumis putih, jaket hijau
const JOKO_OUTFIT = { ...RIAN }; // Joko: anak muda, kaos putih
const SEED: Record<string, number> = { darno: 5, joko: 6 }; // head-shape seeds (1..7 = distinct bean heads)
const KICKS: Kick[] = [[40, 0.9], [60, 0.6]]; // 7-frame impact kicks at the twist / shock beats

// ---------------------------------------------------------------- kebun bambu
// Layout (units): tanah kebun y=0, rumpun bambu di belakang (z -3..-5) dan
// sisi (x +/-4..5), bulan purnama di langit kiri-belakang, papan nama di
// tengah (z=-2.2), prop bambu di (0.3, 0, 0.95), karakter di z -0.15
// (belakang) atau 2.2 (depan). Semua adegan "malam" (cahaya bulan).

function groundTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#3a2e1e";
    g.fillRect(0, 0, w, h);
    // tanah gelap + bercak lumut/daun kering (seeded — anti-kedip)
    for (let i = 0; i < 160; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 4 + rnd() * 18;
      g.fillStyle = `rgba(${40 + rnd() * 50},${55 + rnd() * 45},${25 + rnd() * 25},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 90; i++) {
      g.fillStyle = `rgba(${120 + rnd() * 60},${90 + rnd() * 40},${40 + rnd() * 20},${0.3 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(rnd() * w, rnd() * h, 3 + rnd() * 7, 2 + rnd() * 4, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
  });
}

// Papan nama kebun (teks canvas deterministik — tetap tajam di semua frame).
function kebunSignTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 384, (g, w, h) => {
    g.fillStyle = "#1d4a2e";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 10;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#ffffff";
    g.font = "900 92px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("KEBUN BAMBU", w / 2, h / 2 - 78);
    g.fillText("PAK DARNO", w / 2, h / 2 + 78);
  });
}

function buildKebunBambu(): {
  root: THREE.Group;
  bulb: THREE.Mesh;
  bulbLight: THREE.PointLight;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
} {
  const root = new THREE.Group();

  // langit malam: bidang gelap jauh di belakang sebagai latar
  const sky = mesh(new THREE.PlaneGeometry(30, 14), basic(0x0e1830));
  sky.position.set(0, 5, -9.5);
  root.add(sky);

  // bintang (seeded — posisi tetap di semua frame)
  const starGeo = new THREE.CircleGeometry(0.045, 8);
  for (let i = 0; i < 70; i++) {
    const s = mesh(starGeo, basic(0xffffff));
    s.position.set(-8 + rnd() * 16, 3.2 + rnd() * 4.6, -9.2);
    const sc = 0.6 + rnd() * 1.1;
    s.scale.setScalar(sc);
    root.add(s);
  }

  // bulan purnama besar + halo + kawah
  const moonGlow = mesh(new THREE.CircleGeometry(1.45, 40), new THREE.MeshBasicMaterial({ color: 0xf5efc8, transparent: true, opacity: 0.22, depthWrite: false }));
  moonGlow.position.set(-3.4, 5.6, -9.0);
  root.add(moonGlow);
  const moon = mesh(new THREE.CircleGeometry(1.05, 40), basic(0xf7f1cf));
  moon.position.set(-3.4, 5.6, -8.9);
  root.add(moon);
  for (const [cx, cy, cr] of [[-3.7, 5.85, 0.16], [-3.1, 5.35, 0.12], [-3.35, 5.95, 0.09]] as const) {
    const crater = mesh(new THREE.CircleGeometry(cr, 16), basic(0xd8cf9e));
    crater.position.set(cx, cy, -8.88);
    root.add(crater);
  }

  // tanah kebun
  const ground = mesh(new THREE.PlaneGeometry(16, 12), new THREE.MeshStandardMaterial({ map: groundTexture(), roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(0, 0, 0.5);
  root.add(ground);

  // rumpun bambu: batang hijau + ruas (cincin) + daun di pucuk
  const stalkMat = std(0x4a8a3a, 0.9);
  const nodeMat = std(0x6aa84a, 0.9);
  const leafMat = std(0x2e5a26, 0.95);
  const mkStalk = (x: number, z: number, h: number, r: number, lean = 0) => {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.z = lean;
    const stem = mesh(new THREE.CylinderGeometry(r * 0.92, r, h, 10), stalkMat);
    stem.position.y = h / 2;
    g.add(stem);
    const nodes = Math.max(2, Math.floor(h / 0.9));
    for (let i = 1; i <= nodes; i++) {
      const ring = mesh(new THREE.CylinderGeometry(r * 1.1, r * 1.1, 0.07, 10), nodeMat);
      ring.position.y = (i * h) / (nodes + 0.5);
      g.add(ring);
    }
    // daun pucuk: 3 elips pipih mengembang
    for (let i = 0; i < 3; i++) {
      const leaf = mesh(new THREE.SphereGeometry(0.34, 10, 8), leafMat);
      leaf.scale.set(1.6, 0.22, 0.6);
      const a = (i / 3) * Math.PI * 2 + 0.5;
      leaf.position.set(Math.cos(a) * 0.35, h + 0.05, Math.sin(a) * 0.35);
      leaf.rotation.y = -a;
      leaf.rotation.z = 0.25;
      g.add(leaf);
    }
    root.add(g);
  };
  // baris belakang (lengkung) + sisi kiri/kanan; tengah dibiarkan lapang
  for (let i = 0; i < 11; i++) {
    const x = -5.2 + i * 1.04 + (rnd() - 0.5) * 0.5;
    const z = -3.4 - rnd() * 1.6;
    mkStalk(x, z, 4.6 + rnd() * 2.2, 0.13 + rnd() * 0.05, (rnd() - 0.5) * 0.08);
  }
  for (const sx of [-1, 1]) {
    for (let i = 0; i < 4; i++) {
      mkStalk(sx * (4.4 + rnd() * 0.9), -2.2 + i * 1.5 + (rnd() - 0.5) * 0.5, 4.2 + rnd() * 2.0, 0.12 + rnd() * 0.05, sx * 0.04);
    }
    // satu batang foreground pembingkai (jauh dari tengah agar tidak
    // menutupi karakter/prop)
    mkStalk(sx * 3.4, 1.6, 5.2, 0.15, sx * 0.05);
  }

  // daun kering berserak di tanah (seeded)
  const dryLeafMat = std(0x8a6a34, 1);
  for (let i = 0; i < 42; i++) {
    const leaf = mesh(new THREE.SphereGeometry(0.09, 8, 6), dryLeafMat);
    leaf.scale.set(1.8, 0.25, 0.7);
    leaf.position.set(-4.5 + rnd() * 9, 0.02, -2.5 + rnd() * 5);
    leaf.rotation.y = rnd() * Math.PI;
    root.add(leaf);
  }

  // papan nama "KEBUN BAMBU PAK DARNO" di antara dua tiang bambu
  for (const x of [-1.95, 1.95]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.1, 3.4, 10), stalkMat);
    post.position.set(x, 1.7, -2.2);
    root.add(post);
    const ring = mesh(new THREE.CylinderGeometry(0.105, 0.105, 0.06, 10), nodeMat);
    ring.position.set(x, 2.5, -2.2);
    root.add(ring);
  }
  const signFrame = mesh(new THREE.BoxGeometry(3.9, 1.15, 0.08), std(0x4a2e18));
  signFrame.position.set(0, 2.75, -2.2);
  root.add(signFrame);
  const sign = mesh(new THREE.PlaneGeometry(3.8, 1.05), new THREE.MeshStandardMaterial({ map: kebunSignTexture(), roughness: 0.85 }));
  sign.position.set(0, 2.75, -2.15);
  root.add(sign);

  // lentera bambu (tiang + lampu hangat) — satu-satunya cahaya hangat
  const pole = mesh(new THREE.CylinderGeometry(0.07, 0.09, 3.3, 10), stalkMat);
  pole.position.set(-2.7, 1.65, -1.4);
  root.add(pole);
  const arm = mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.7, 8), std(0x4a2e18));
  arm.rotation.z = Math.PI / 2;
  arm.position.set(-2.4, 3.25, -1.4);
  root.add(arm);
  const cord = mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.35, 6), basic(0x222222));
  cord.position.set(-2.1, 3.05, -1.4);
  root.add(cord);
  const bulb = mesh(new THREE.SphereGeometry(0.11, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffe9b0 }));
  bulb.position.set(-2.1, 2.82, -1.4);
  root.add(bulb);
  const bulbLight = new THREE.PointLight(0xffdf9a, 2.2, 7, 1.6);
  bulbLight.position.set(-2.1, 2.7, -1.2);
  root.add(bulbLight);

  // cahaya bulan: hemi biru redup + directional dingin (diatur per adegan
  // oleh setLight — semua adegan 30 Nov 22:00 memakai "malam")
  const hemi = new THREE.HemisphereLight(0x5a6a8a, 0x2a2418, 1.25);
  root.add(hemi);
  const sun = new THREE.DirectionalLight(0x8a9ac0, 0.85);
  sun.position.set(-4, 7, 4);
  root.add(sun);
  root.add(new THREE.AmbientLight(0x3a4258, 0.9));
  // Fill hangat dari arah kamera (30 Nov ronde 3): wajah karakter menghadap
  // kamera (+z) dan tidak tertangkap hemi (dari atas) maupun lentera yang
  // jauh — tanpa fill, wajah tetap nyaris hitam walau hemi/ambient dinaikkan.
  const fill = new THREE.DirectionalLight(0xffe8c8, 0.7);
  fill.position.set(0, 3, 7);
  root.add(fill);

  return { root, bulb, bulbLight, hemi, sun };
}

// A hand entering the frame from the top (plug a wire / take the fruit).

// ---------------------------------------------------------------- mystery prop: bambu
// Satu prop untuk cerita ini (story.ts memilih PropState per adegan):
// "utuh" = bambu keras utuh tidak berlubang (bambu Pak Darno, purnama),
// "berlubang" = bambu berlubang-lubang dimakan bubuk, rapuh + serbuk
// bubuk di pangkal + potongan roboh di samping (bambu Joko, siang hari).
export type PropHandle = {
  group: THREE.Group;
  apply: (state: PropState, digitalTime?: string | null) => void;
};

function buildBambu(): PropHandle {
  const group = new THREE.Group();
  // tunggul potongan (alas)
  const stump = mesh(new THREE.CylinderGeometry(0.34, 0.38, 0.26, 16), std(0x6a4a2e, 0.95));
  stump.position.y = 0.13;
  group.add(stump);
  const stumpTop = mesh(new THREE.CircleGeometry(0.3, 16), std(0xc8a468, 0.95));
  stumpTop.rotation.x = -Math.PI / 2;
  stumpTop.position.y = 0.265;
  group.add(stumpTop);

  // batang bambu tegak (1.15 m) + ruas + lubang dalam di ujung atas
  const stalkMat = std(0x4a8a3a, 0.9);
  const stalkMatPale = std(0x7a8a5a, 0.95);
  const stalk = mesh(new THREE.CylinderGeometry(0.15, 0.17, 1.15, 14), stalkMat);
  stalk.position.y = 0.26 + 0.575;
  group.add(stalk);
  for (const y of [0.62, 1.02]) {
    const ring = mesh(new THREE.CylinderGeometry(0.175, 0.175, 0.06, 14), std(0x6aa84a, 0.9));
    ring.position.y = y;
    group.add(ring);
  }
  const hollow = mesh(new THREE.CircleGeometry(0.12, 14), basic(0x1a2a12));
  hollow.rotation.x = -Math.PI / 2;
  hollow.position.y = 1.415;
  group.add(hollow);

  // lubang-lubang bubuk (hanya state berlubang): titik-titik hitam di
  // permukaan batang — posisi tetap, bukan random
  const holes = new THREE.Group();
  const holePos: [number, number, number][] = [
    [0.16, 0.55, 0.05], [-0.15, 0.75, 0.08], [0.1, 0.9, 0.13],
    [-0.12, 1.05, 0.1], [0.14, 1.2, 0.02], [-0.16, 0.45, -0.02],
    [0.05, 0.68, 0.15], [-0.05, 1.28, 0.12], [0.13, 1.05, -0.12],
  ];
  for (const [hx, hy, hz] of holePos) {
    const hole = mesh(new THREE.SphereGeometry(0.038, 8, 6), basic(0x14100c));
    hole.scale.z = 0.5;
    hole.position.set(hx, hy, hz);
    holes.add(hole);
  }
  holes.visible = false;
  group.add(holes);

  // serbuk bubuk di pangkal (hanya berlubang): gundukan kecil cokelat
  const dust = new THREE.Group();
  const pile = mesh(new THREE.SphereGeometry(0.16, 12, 8), std(0xa8845a, 1));
  pile.scale.set(1.4, 0.35, 1);
  pile.position.set(0.28, 0.05, 0.3);
  dust.add(pile);
  for (let i = 0; i < 10; i++) {
    const dot = mesh(new THREE.SphereGeometry(0.02, 6, 5), std(0xb8946a, 1));
    dot.position.set(0.1 + (i % 5) * 0.09, 0.02, 0.18 + Math.floor(i / 5) * 0.12);
    dust.add(dot);
  }
  dust.visible = false;
  group.add(dust);

  // potongan bambu roboh di samping (hanya berlubang): batang rebah +
  // ujung berongga yang terlihat
  const fallen = new THREE.Group();
  const log = mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.75, 12), stalkMatPale);
  log.rotation.z = Math.PI / 2 - 0.12;
  log.position.set(0.62, 0.14, 0.35);
  const logEnd = mesh(new THREE.CircleGeometry(0.11, 12), basic(0x1a2a12));
  logEnd.position.set(0.99, 0.19, 0.35);
  logEnd.rotation.y = Math.PI / 2 - 0.12;
  fallen.add(log, logEnd);
  fallen.visible = false;
  group.add(fallen);

  const apply = (state: PropState) => {
    const eaten = state === "berlubang";
    holes.visible = eaten;
    dust.visible = eaten;
    fallen.visible = eaten;
    stalk.material = eaten ? stalkMatPale : stalkMat;
  };
  return { group, apply };
}


// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x101c38);
  private darno: RianChar;
  private joko: RianChar;
  private props: Record<PropKind, PropHandle>;
  private kebun: ReturnType<typeof buildKebunBambu>;
  private camTarget = new THREE.Vector3();
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.kebun = buildKebunBambu();
    root.add(this.kebun.root);

    // characters (built once, posed per scene)
    // darno = kind slamet (rambut putih + kumis + ikat kepala, baju gelap);
    // joko = kind fajar (anak muda, kaos)
    this.darno = new RianChar(DARNO_OUTFIT, 5);
    this.joko = new RianChar(JOKO_OUTFIT, 6);
    for (const c of [this.darno, this.joko]) {
      root.add(c.group);
    }

    // all six mystery props (only the story's active one is visible)
    this.props = {
      bambu: buildBambu(),
    };
    for (const p of Object.values(this.props)) {
      p.group.position.set(0.3, 0, 0.95);
      p.group.visible = false;
      root.add(p.group);
    }

  }

  private charByKey(key: string): RianChar {
    switch (key) {
      case "darno": return this.darno;
      case "joko": return this.joko;
      default: return this.darno;
    }
  }

  private setLight(kind: string) {
    const W = this.kebun;
    if (kind === "siang") {
      W.hemi.intensity = 1.35; W.hemi.color.set(0xffffff);
      W.sun.intensity = 1.5; W.sun.color.set(0xfff8e8);
      W.bulbLight.intensity = 0.6;
    } else if (kind === "sore") {
      W.hemi.intensity = 1.05; W.hemi.color.set(0xffd9a0);
      W.sun.intensity = 1.3; W.sun.color.set(0xffc878);
      W.bulbLight.intensity = 1.8;
    } else if (kind === "malam") {
      W.hemi.intensity = 1.25; W.hemi.color.set(0x5a6a8a);
      W.sun.intensity = 0.85; W.sun.color.set(0x8a9ac0);
      W.bulbLight.intensity = 6.0;
    } else {
      // pagi (default)
      W.hemi.intensity = 1.15; W.hemi.color.set(0xfff2d8);
      W.sun.intensity = 1.25; W.sun.color.set(0xffe8c0);
      W.bulbLight.intensity = 1.2;
    }
  }



  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f % SCENE_FRAMES;
    const u = t / SCENE_FRAMES;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    this.setLight(scene.light);

    // camera shots first: the pose model is keyframed PER SHOT, so the
    // character loop below needs shotIdx + shot progress (lu) up front.
    // Hard cuts between shots at VO pauses (caption gaps) — the
    // framing/angle changes at every beat, never one static frame for a
    // Rian camera: long shots (~7 s), one mid-scene reframe at 55%
    // (glide if small, cut if big), slow exponential push-in, 7-frame
    // kicks at the twist. See ../nov30_rian/rianCam.ts.
    const sceneLen = Math.min(SCENE_FRAMES, TOTAL - (sceneId - 1) * SCENE_FRAMES);
    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // characters (Rian cards, drawn per frame from the pose keyframes)
    for (const c of [this.darno, this.joko]) {
      c.group.visible = false;
    }
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      c.group.visible = true;
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY; // NO slow sinusoidal bob (user, 28 Nov 2026): poses change fast and hold, feet planted
      c.faceCamera(cam.position);
    }

    // mystery prop (only the active one visible; state per scene)
    for (const [kind, p] of Object.entries(this.props)) {
      const active = kind === scene.prop;
      p.group.visible = active;
      if (active) p.apply(scene.propState, scene.digitalTime ?? null);
    }

    driveCam(cam, plan, t, f, KICKS);
    void this.lastScene;
    this.lastScene = sceneId;
  }
}
