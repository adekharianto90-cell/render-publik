// Nov30_1900 — gardu ronda Pak Slamet rendered with code (Remotion + three.js).
// Adapted from src/videos/butini/butini.ts (Bu Tini warung world) for the
// 30 Nov 2026 19:00 slot: "Kenapa Penjaga Ronda Selalu Memukul Kentongan
// Tiga Kali, Padahal Tidak Ada Kebakaran? #viral".
// STYLE (locked, Bu Tini look): flat 2D-cutout characters with VERY large
// round heads (~half total height), small bodies, dot eyes, THICK black
// outlines, mouths CLOSED (no lip-sync). The world is a NIGHT guard post
// (gardu ronda): wooden posts + corrugated roof, hanging bamboo kentongan,
// warm hanging bulb, "GARDU RONDA RT 03" sign, sandi-kentongan board with
// the CORRECT Javanese codes (1 kematian, 2 maling, 3 kebakaran, 4 banjir,
// 5 hewan hilang, dara muluk = aman), bamboo fence, dark-blue night sky
// with crescent moon + stars. One mystery prop (kentongan, diam/pukul) and
// an analog wall clock (21:00 routine, 02:00 fire night).
// Seeded PRNG (mulberry32, seed 20261128) — NEVER unseeded random calls,
// or parallel render pages flicker (measured 28 Nov 2026).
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

// Gardu signboard: green board, bold white text —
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
    g.font = "900 80px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("GARDU RONDA RT 03", w / 2, h / 2 + 4);
  });
}

// Sandi-kentongan board (30 Nov 2026): CORRECT traditional Javanese codes —
// 1 = kematian, 2 = maling, 3 = kebakaran, 4 = banjir, 5 = hewan hilang,
// dara muluk = aman. (The wrong code list in analisis-konon-katanya.md
// section 6.4 — 1=maling, 2=sakit, 3=aman, 5=kebakaran — MUST NOT be used.)
function sandiTexture(): THREE.CanvasTexture {
  return canvasTex(512, 384, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#1d5c2e";
    g.lineWidth = 8;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#1d5c2e";
    g.font = "900 44px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.fillText("SANDI KENTONGAN", w / 2, 58);
    g.fillStyle = "#333333";
    g.font = "700 34px 'DejaVu Sans', sans-serif";
    g.textAlign = "left";
    const lines = ["1 = KEMATIAN", "2 = MALING", "3 = KEBAKARAN", "4 = BANJIR", "5 = HEWAN HILANG", "DARA MULUK = AMAN"];
    lines.forEach((n, i) => g.fillText(n, 40, 116 + i * 42));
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
const SLAMET_OUTFIT = { ...ELDER, jacket: "#3a5a3a" }; // Pak Slamet: rambut + kumis putih, jaket hijau tua
const AGUS_OUTFIT = { ...RIAN }; // Agus: pemuda ronda, kaos putih
const KROMO_OUTFIT = { ...ELDER, jacket: "#8a5a2a" }; // Mbah Kromo: orang tertua, baju cokelat
const SEED: Record<string, number> = { slamet: 2, agus: 3, kromo: 4 }; // head-shape seeds (1..7 = distinct bean heads)
const KICKS: Kick[] = [[60, 0.9], [70, 0.5]]; // 7-frame impact kicks at the twist / shock beats

// ---------------------------------------------------------------- gardu ronda
// Layout (units): gardu posts at x=+-2.4, back wall z=-2.7, kentongan beam
// at (0.35, 2.1, -0.5), characters stand at z ~ -0.15 (inside the gardu),
// front positions at z ~ 2.2. Night: dark-blue sky, warm bulb light.
function buildGarduRonda(): {
  root: THREE.Group;
  bulb: THREE.Mesh;
  bulbLight: THREE.PointLight;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
} {
  const root = new THREE.Group();
  const wood = woodTexture();

  // night sky backdrop + stars (seeded rnd — deterministic, no flicker)
  const sky = mesh(new THREE.PlaneGeometry(30, 14), basic(0x0d1830));
  sky.position.set(0, 5, -12);
  root.add(sky);
  for (let i = 0; i < 60; i++) {
    const s = mesh(new THREE.CircleGeometry(0.02 + rnd() * 0.035, 6), basic(0xffffff));
    s.position.set(-9 + rnd() * 18, 3.5 + rnd() * 6, -11.5);
    root.add(s);
  }
  // crescent moon: yellow disc + sky-coloured disc offset over it
  const moon = mesh(new THREE.CircleGeometry(0.55, 24), basic(0xf2e6b8));
  moon.position.set(-4.2, 6.2, -11);
  const moonCut = mesh(new THREE.CircleGeometry(0.5, 24), basic(0x0d1830));
  moonCut.position.set(-3.95, 6.35, -10.9);
  root.add(moon, moonCut);

  // ground: dark earth + brick paving path in front of the gardu
  const ground = mesh(new THREE.PlaneGeometry(16, 9), std(0x2e2a22, 1));
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(0, 0, -0.5);
  root.add(ground);
  const paving = mesh(new THREE.PlaneGeometry(11, 3.4), new THREE.MeshStandardMaterial({ map: brickTexture(), roughness: 1 }));
  paving.rotation.x = -Math.PI / 2;
  paving.position.set(0, 0.01, 4.1);
  root.add(paving);

  // back wooden plank wall (x -3.2..3.2, y 0..3.4)
  const wall = mesh(new THREE.BoxGeometry(6.4, 3.4, 0.18), new THREE.MeshStandardMaterial({ map: wood, roughness: 1 }));
  wall.position.set(0, 1.7, -2.7);
  root.add(wall);

  // bamboo fence (pagar bambu) left + right of the back wall
  const fenceMat = std(0x8a7a4a, 1);
  for (let i = 0; i < 8; i++) {
    const pole = mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.6, 8), fenceMat);
    pole.position.set(-5.6 + i * 0.35, 0.8, -2.9);
    root.add(pole);
    const pole2 = mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.6, 8), fenceMat);
    pole2.position.set(3.5 + i * 0.35, 0.8, -2.9);
    root.add(pole2);
  }
  for (const y of [0.6, 1.3]) {
    const rail = mesh(new THREE.CylinderGeometry(0.04, 0.04, 2.8, 8), fenceMat);
    rail.rotation.z = Math.PI / 2;
    rail.position.set(-4.4, y, -2.9);
    root.add(rail);
    const rail2 = rail.clone();
    rail2.position.x = 4.75;
    root.add(rail2);
  }

  // four posts + slanted corrugated roof + beams
  for (const [x, z] of [[-2.4, -2.2], [2.4, -2.2], [-2.4, 0.8], [2.4, 0.8]] as const) {
    const post = mesh(new THREE.BoxGeometry(0.22, 3.6, 0.22), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
    post.position.set(x, 1.8, z);
    root.add(post);
  }
  const roof = mesh(new THREE.PlaneGeometry(7.5, 4.6), new THREE.MeshStandardMaterial({ map: roofTexture(), roughness: 0.9, side: THREE.DoubleSide }));
  roof.rotation.x = Math.PI / 2 - 0.38;
  roof.position.set(0, 4.15, -0.7);
  root.add(roof);
  for (const x of [-2.4, 0, 2.4]) {
    const beam = mesh(new THREE.BoxGeometry(0.18, 0.18, 3.6), std(0x4a2e18));
    beam.position.set(x, 3.85, -0.7);
    beam.rotation.x = 0.38;
    root.add(beam);
  }

  // kentongan beam (the bamboo kentongan prop hangs from this, at y=2.1).
  // 28 Nov 2026: balok dipendekkan 2,2 -> 1,6 m dan digeser ke kanan
  // (pusat x 0,35 -> 0,85) — tiang kiri lama di x=-0,75 berdiri tepat di
  // depan ujung kanan teks papan sandi (x -0,81..-0,69) sehingga
  // "5 = HEWAN HILANG" jadi "HEWAN HIL..." dan "DARA MULUK = AMAN"
  // terpotong di SEMUA shot lebar + close-up. Tiang kiri kini x=0,05,
  // 0,2 m di kanan tepi papan (x=-0,15): papan terbaca utuh.
  const kBeam = mesh(new THREE.CylinderGeometry(0.07, 0.07, 1.6, 10), std(0x6a4a2e, 0.9));
  kBeam.rotation.z = Math.PI / 2;
  kBeam.position.set(0.85, 2.1, -0.5);
  root.add(kBeam);
  for (const x of [0.05, 1.65]) {
    const p = mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.1, 8), std(0x6a4a2e, 0.9));
    p.position.set(x, 1.05, -0.5);
    root.add(p);
  }

  // wooden bench along the back wall
  const bench = mesh(new THREE.BoxGeometry(2.6, 0.09, 0.55), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  bench.position.set(-1.2, 0.48, -2.2);
  root.add(bench);
  for (const x of [-2.3, -0.1]) {
    const leg = mesh(new THREE.BoxGeometry(0.09, 0.48, 0.5), std(0x4a2e18));
    leg.position.set(x, 0.24, -2.2);
    root.add(leg);
  }

  // sign "GARDU RONDA RT 03" hanging under the roof front.
  // POSISI 28 Nov 2026: y=3,1 (dulu 2,8) — tepi bawah papan tanda dulu
  // y=2,49 menutupi baris "1 = KEMATIAN" papan sandi (y~2,83) di shot
  // lebar (f1400/f2550): papan sandi tidak pernah terbaca utuh. Naik
  // 0,3 m memberi jarak sudut ~1,8 deg sehingga baris 1 terbaca penuh.
  const signFrame = mesh(new THREE.BoxGeometry(3.4, 0.62, 0.06), std(0x4a2e18));
  signFrame.position.set(0, 3.1, 0.55);
  root.add(signFrame);
  const sign = mesh(new THREE.PlaneGeometry(3.3, 0.54), new THREE.MeshStandardMaterial({ map: signTexture(), roughness: 0.85 }));
  sign.position.set(0, 3.1, 0.59);
  root.add(sign);
  for (const x of [-1.4, 1.4]) {
    const cord = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.7, 6), basic(0x222222));
    cord.position.set(x, 3.75, 0.55);
    root.add(cord);
  }

  // sandi-kentongan board on the back wall (left) — CORRECT Javanese codes.
  // POSISI 28 Nov 2026: (-1,15, 2,55) — dulu (-1,45, 2,15). Tepi bawah
  // papan kini y=1,80, di atas puncak kepala karakter (Rian ~1,68), jadi
  // baris "5 = HEWAN HILANG" (y~2,21) dan "DARA MULUK = AMAN" (y~2,06)
  // tidak pernah tertutup kepala di shot lebar. Dinding belakang y 0..3,4:
  // papan (1,80..3,30) masih muat; jam dinding di x=1,8 tidak terganggu.
  const sandiFrame = mesh(new THREE.BoxGeometry(2.0, 1.5, 0.05), std(0x4a2e18));
  sandiFrame.position.set(-1.15, 2.55, -2.58);
  root.add(sandiFrame);
  const sandi = mesh(new THREE.PlaneGeometry(1.9, 1.4), new THREE.MeshStandardMaterial({ map: sandiTexture(), roughness: 0.9 }));
  sandi.position.set(-1.15, 2.55, -2.55);
  root.add(sandi);

  // hanging bulb (warm yellow) + its point light
  const cord = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.7, 6), basic(0x222222));
  cord.position.set(-1.6, 3.6, -0.8);
  root.add(cord);
  const bulb = mesh(new THREE.SphereGeometry(0.11, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffd97a }));
  bulb.position.set(-1.6, 3.2, -0.8);
  root.add(bulb);
  const bulbLight = new THREE.PointLight(0xffc86a, 3.2, 8, 1.6);
  bulbLight.position.set(-1.6, 3.0, -0.6);
  root.add(bulbLight);

  // bushes / tree silhouettes at the sides (dark night green)
  for (const [x, z, r] of [[-4.6, -4.5, 1.1], [5.2, -4.0, 1.2], [-5.4, -1.5, 0.9]] as const) {
    const bush = mesh(new THREE.SphereGeometry(r, 14, 10), std(0x1e3a24, 1));
    bush.scale.y = 0.75;
    bush.position.set(x, r * 0.55, z);
    root.add(bush);
  }

  // lights: night (adjusted per scene by setLight; all scenes are "malam")
  const hemi = new THREE.HemisphereLight(0x5a6a8a, 0x2a241c, 0.85);
  root.add(hemi);
  const sun = new THREE.DirectionalLight(0x8a9ac0, 0.65); // moonlight
  sun.position.set(-4, 6, 6);
  root.add(sun);
  root.add(new THREE.AmbientLight(0x3a4258, 0.65));

  return { root, bulb, bulbLight, hemi, sun };
}

// Analog wall clock (for the 29 Nov stories). Hands rotate to the story time.
function buildWallClock(): { group: THREE.Group; setTime: (time: string | null) => void } {
  const group = new THREE.Group();
  const rim = mesh(new THREE.TorusGeometry(0.33, 0.035, 10, 32), std(0x222222, 0.6));
  group.add(rim);
  const face = mesh(new THREE.CircleGeometry(0.32, 32), basic(0xf8f6ee));
  face.position.z = 0.01;
  group.add(face);
  for (let i = 0; i < 12; i++) {
    const tick = mesh(new THREE.BoxGeometry(0.025, i % 3 === 0 ? 0.07 : 0.045, 0.01), basic(0x222222));
    const a = (i / 12) * Math.PI * 2;
    tick.position.set(Math.sin(a) * 0.27, Math.cos(a) * 0.27, 0.02);
    tick.rotation.z = -a;
    group.add(tick);
  }
  const hourHand = new THREE.Group();
  const hh = mesh(new THREE.BoxGeometry(0.035, 0.17, 0.01), basic(0x222222));
  hh.position.y = 0.075;
  hourHand.add(hh);
  // FIX 28 Nov 2026: hands must sit IN FRONT of the clock face (face z=0.01).
  // Previously at z=0 they were hidden behind the face disc, so the clock
  // showed no readable time in the render. 0.022 puts them ahead of the
  // face and the ticks (z=0.02), behind the centre pin (z=0.03).
  hourHand.position.z = 0.022;
  const minHand = new THREE.Group();
  const mh = mesh(new THREE.BoxGeometry(0.025, 0.26, 0.01), basic(0x222222));
  mh.position.y = 0.12;
  minHand.add(mh);
  minHand.position.z = 0.022;
  const pin = mesh(new THREE.CircleGeometry(0.025, 12), basic(0x222222));
  pin.position.z = 0.03;
  group.add(hourHand, minHand, pin);
  const setTime = (time: string | null) => {
    if (!time) { group.visible = false; return; }
    group.visible = true;
    const [h, m] = time.split(":").map(Number);
    hourHand.rotation.z = -(((h % 12) + m / 60) * Math.PI) / 6;
    minHand.rotation.z = -((m * Math.PI) / 30);
  };
  return { group, setTime };
}

// ---------------------------------------------------------------- mystery props
// Every prop is swappable per story (story.ts picks PropKind + PropState).
// apply(state) toggles fresh / wrinkled / failed visuals. The jamJeruk prop
// additionally takes the digital time to display (null = clock stopped).
export type PropHandle = {
  group: THREE.Group;
  apply: (state: PropState, digitalTime?: string | null) => void;
  striker?: THREE.Group;
};

function wire(points: [number, number, number][], color: number): THREE.Mesh {
  const curve = new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(...p)));
  return mesh(new THREE.TubeGeometry(curve, 20, 0.012, 6), std(color, 0.6));
}

// The ONE mystery prop for this story: the hanging bamboo kentongan.
// States: "diam" (still, striker resting) and "pukul" (swinging — the tube
// sways on its ropes and the striker swings into the tube end; the swing
// itself is driven per-frame in update() from the scene clock).
function buildKentongan(): PropHandle {
  const group = new THREE.Group();
  // hanging ropes from the beam down to the tube
  const ropeMat = std(0x8a7a5a, 1);
  for (const x of [-0.28, 0.28]) {
    const rope = mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.3, 6), ropeMat);
    rope.position.set(x, -0.15, 0);
    group.add(rope);
  }
  // bamboo tube, horizontal along X (group origin = the beam, y=2.1)
  const tube = mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.78, 16), std(0xc8a468, 0.85));
  tube.rotation.z = Math.PI / 2;
  tube.position.set(0, -0.5, 0);
  group.add(tube);
  // bamboo segment rings
  for (const x of [-0.26, 0, 0.26]) {
    const ring = mesh(new THREE.TorusGeometry(0.165, 0.018, 8, 20), std(0x8a6a34, 0.9));
    ring.position.set(x, -0.5, 0);
    ring.rotation.y = Math.PI / 2;
    group.add(ring);
  }
  // sound slit on top of the tube
  const slit = mesh(new THREE.BoxGeometry(0.42, 0.03, 0.07), basic(0x2a1a10));
  slit.position.set(0, -0.35, 0);
  group.add(slit);
  // striker (pemukul): pivoted at the beam, hangs beside the tube end
  const striker = new THREE.Group();
  striker.position.set(0.58, 0, 0);
  const stick = mesh(new THREE.CylinderGeometry(0.03, 0.035, 0.52, 8), std(0x6a4a2e, 0.9));
  stick.position.y = -0.26;
  const head = mesh(new THREE.SphereGeometry(0.06, 10, 8), std(0x8a5a34, 0.9));
  head.position.y = -0.52;
  striker.add(stick, head);
  striker.rotation.z = -0.08;
  group.add(striker);
  const apply = (_state: PropState) => { /* swing is driven per-frame in update() */ };
  return { group, apply, striker };
}

// Small fire at the village edge (scene 7 only): stone ring, logs, flame
// cones + a flickering orange point light (flicker driven in update()).
function buildFire(): { group: THREE.Group; light: THREE.PointLight } {
  const group = new THREE.Group();
  for (let i = 0; i < 7; i++) {
    const a = (i / 7) * Math.PI * 2;
    const st = mesh(new THREE.SphereGeometry(0.12, 10, 8), std(0x6a6a6a, 1));
    st.position.set(Math.cos(a) * 0.42, 0.08, Math.sin(a) * 0.42);
    group.add(st);
  }
  for (let i = 0; i < 3; i++) {
    const log = mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.7, 8), std(0x4a2e18, 1));
    log.rotation.z = Math.PI / 2;
    log.rotation.y = (i / 3) * Math.PI;
    log.position.y = 0.18;
    group.add(log);
  }
  const flameO = mesh(new THREE.ConeGeometry(0.28, 0.85, 12), new THREE.MeshBasicMaterial({ color: 0xe8641e }));
  flameO.position.y = 0.55;
  const flameY = mesh(new THREE.ConeGeometry(0.16, 0.55, 12), new THREE.MeshBasicMaterial({ color: 0xffd21f }));
  flameY.position.y = 0.5;
  group.add(flameO, flameY);
  const light = new THREE.PointLight(0xff7a2a, 3.0, 6, 1.8);
  light.position.set(0, 0.9, 0);
  group.add(light);
  group.visible = false;
  return { group, light };
}


// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x0d1830); // night sky blue
  private slamet: RianChar;
  private agus: RianChar;
  private kromo: RianChar;
  private props: Record<PropKind, PropHandle>;
  private wallClock: { group: THREE.Group; setTime: (t: string | null) => void };
  private fire: THREE.Group;
  private fireLight: THREE.PointLight;
  private gardu: ReturnType<typeof buildGarduRonda>;
  private camTarget = new THREE.Vector3();
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.gardu = buildGarduRonda();
    root.add(this.gardu.root);

    // wall clock (analog, for the 29 Nov stories; hidden when the story
    // uses the digital orange clock instead)
    // Position (28 Nov 2026): x=2.65, y=3.15 — clear of the shelf (ends x=2.2)
    // and of the clothesline (starts x=3.3). Previously at (2.35, 2.95) the
    // shelf board crossed the clock's left edge (seen in the frame-450 still).
    this.wallClock = buildWallClock();
    this.wallClock.group.position.set(1.8, 2.9, -2.55); // 30 Nov: geser dari x=2.5 supaya tiang belakang-kanan (x=2.4) tidak menutupi muka jam di close-up
    root.add(this.wallClock.group);

    // characters (built once, posed per scene)
    // Pak Slamet: penjaga ronda (rambut + kumis putih, jaket hijau tua).
    this.slamet = new RianChar(SLAMET_OUTFIT, 2);
    // Agus: pemuda ronda (kaos putih).
    this.agus = new RianChar(AGUS_OUTFIT, 3);
    // Mbah Kromo: orang tertua kampung (rambut + kumis putih, baju cokelat).
    this.kromo = new RianChar(KROMO_OUTFIT, 4);
    for (const c of [this.slamet, this.agus, this.kromo]) {
      root.add(c.group);
    }

    // the one mystery prop: the hanging bamboo kentongan
    this.props = { kentongan: buildKentongan() };
    for (const p of Object.values(this.props)) {
      // group origin = the beam it hangs from (y=2.1); tube hangs below.
      // 28 Nov 2026: x 0,35 -> 0,85 mengikuti balok yang digeser kanan
      // (tiang kiri balok menutupi teks papan sandi — lihat atas).
      p.group.position.set(0.85, 2.1, -0.5);
      p.group.visible = false;
      root.add(p.group);
    }

    // small fire at the village edge (visible only in scene 7)
    const fire = buildFire();
    this.fire = fire.group;
    this.fireLight = fire.light;
    this.fire.position.set(3.6, 0, -3.5);
    root.add(this.fire);
  }

  private charByKey(key: string): RianChar {
    switch (key) {
      case "slamet": return this.slamet;
      case "agus": return this.agus;
      case "kromo": return this.kromo;
      default: return this.slamet;
    }
  }

  private setLight(kind: string) {
    const W = this.gardu;
    if (kind === "siang") {
      W.hemi.intensity = 1.35; W.hemi.color.set(0xffffff);
      W.sun.intensity = 1.5; W.sun.color.set(0xfff8e8);
      W.bulbLight.intensity = 0.6;
    } else if (kind === "sore") {
      W.hemi.intensity = 1.05; W.hemi.color.set(0xffd9a0);
      W.sun.intensity = 1.3; W.sun.color.set(0xffc878);
      W.bulbLight.intensity = 1.8;
    } else if (kind === "malam") {
      W.hemi.intensity = 0.85; W.hemi.color.set(0x5a6a8a);
      W.sun.intensity = 0.65; W.sun.color.set(0x8a9ac0);
      W.bulbLight.intensity = 4.5;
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
    for (const c of [this.slamet, this.agus, this.kromo]) {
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
    // wall clock (analog) — hidden when the story uses the digital clock
    this.wallClock.setTime(scene.clockTime ?? null);

    // kentongan swing + striker: while the prop is "pukul" the bamboo tube
    // sways on its ropes and the striker swings into the tube end.
    const k = this.props.kentongan;
    if (scene.propState === "pukul") {
      k.group.rotation.z = Math.sin(t * 0.45) * 0.08;
      if (k.striker) k.striker.rotation.z = -0.55 + Math.sin(t * 0.45 + 0.5) * 0.45;
    } else {
      k.group.rotation.z = 0;
      if (k.striker) k.striker.rotation.z = -0.08;
    }

    // small fire at the village edge — only in the fire scene (scene 7)
    this.fire.visible = scene.id === 7;
    if (this.fire.visible) {
      this.fireLight.intensity = 2.6 + Math.sin(t * 0.9) * 0.6;
      this.fire.scale.y = 1 + Math.sin(t * 0.7) * 0.08;
    }

    driveCam(cam, plan, t, f, KICKS);
    void this.lastScene;
    this.lastScene = sceneId;
  }
}
