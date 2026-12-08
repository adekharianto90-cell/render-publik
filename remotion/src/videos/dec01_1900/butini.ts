// Dec01_1900 — teras + depan rumah Pak Somad, slot 19:00 Senin 1 Des 2026.
// Varian Nov30_1600 (butini.ts kebun kopi): dunia three.js + komposisi
// mengikuti pola yang sama; yang berbeda hanya dunia + STORY + captions +
// VO. Dunia BUKAN kebun: rumah kampung (dinding plester krem, pintu kayu,
// jendela + tirai, atap miring), teras ubin, pagar rendah + gapura jalan,
// jalan kampung, papan "RUMAH PAK SOMAD", lampu teras kuning redup,
// bulan subuh / matahari pagi, ember + kain lap, kursi teras.
// STYLE (dikunci dari referensi Bu Tini + @kononkatanyaya + RianShort):
//   - Karakter: RianChar bean-head (rianChar.ts), kepala bulat SANGAT
//     besar, badan kecil, mata titik, outline hitam TEBAL, warna flat
//     hangat, mulut TERTUTUP (tanpa lip-sync).
//   - Satu prop misteri: sepeda ontel hijau tua — state "bersih"
//     (mengkilap, tetesan air, teras basah) vs "berdebu" (kusam, debu
//     cokelat, tanpa tetesan). Tidak ada jam dinding di dunia ini.
//   - Seeded PRNG mulberry32 (seed 20261203) — JANGAN pakai Math.random()
//     tanpa seed di mana pun (anti-kedip, terbukti 28 Nov 2026).
import * as THREE from "three";
import { STORY, FPS, SCENE_FRAMES, CAPTIONS, TOTAL, type PropKind, type PropState } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";
import { ELDER, RIAN, KID } from "../rian/toon";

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
const rnd = mulberry32(20261203);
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

function plasterTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#e8dcc0";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 700; i++) {
      g.fillStyle = `rgba(${120 + rnd() * 60},${100 + rnd() * 50},${70 + rnd() * 40},${0.05 + rnd() * 0.12})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 2 + rnd() * 4);
    }
    // retak halus + noda lembap di bawah
    for (let i = 0; i < 6; i++) {
      g.strokeStyle = `rgba(90,70,50,${0.15 + rnd() * 0.15})`;
      g.lineWidth = 1 + rnd();
      const x = rnd() * w;
      g.beginPath();
      g.moveTo(x, rnd() * h * 0.5);
      g.lineTo(x + (rnd() - 0.5) * 40, h * 0.5 + rnd() * h * 0.5);
      g.stroke();
    }
  });
}

function tileTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    const s = 64;
    for (let y = 0; y < h / s; y++) {
      for (let x = 0; x < w / s; x++) {
        g.fillStyle = (x + y) % 2 ? "#b0704a" : "#c89068";
        g.fillRect(x * s, y * s, s, s);
        g.strokeStyle = "#8a5a3a";
        g.lineWidth = 3;
        g.strokeRect(x * s + 1, y * s + 1, s - 2, s - 2);
      }
    }
  });
}

function roadTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#3d3a36";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 500; i++) {
      g.fillStyle = `rgba(${90 + rnd() * 60},${85 + rnd() * 50},${75 + rnd() * 40},${0.15 + rnd() * 0.25})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 3);
    }
    // debu kampung di tepi jalan
    for (let i = 0; i < 24; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 8 + rnd() * 26;
      g.fillStyle = `rgba(150,125,90,${0.12 + rnd() * 0.18})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.5, rnd() * 3, 0, Math.PI * 2);
      g.fill();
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

// Papan nama rumah (pola signTexture warung): papan hijau, teks putih
// tebal satu baris — harus TERBACA di shot wide.
function signRumahTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = "#1d5c2e";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 10;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.font = "900 82px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("RUMAH PAK SOMAD", w / 2, h / 2);
  });
}

// ---------------------------------------------------------------- characters
// RIANSHORT CHARACTERS (restyle 28 Nov 2026). Karakter adalah RianChar
// cards dari rian/toon.ts bodyFront. Outfit menjaga identitas tiap orang.
// Pak Somad di teras rumah TIDAK memakai caping (caping hanya untuk
// petani di kebun — Wiryo di nov30_1600).
const BUDI_OUTFIT = { ...RIAN }; // Budi: pemuda, kaos putih, rambut hitam pendek
const SOMAD_OUTFIT = { ...ELDER }; // Pak Somad: rambut + kumis putih, stout, jaket bata
const ANAK_OUTFIT = { ...KID }; // Budi kecil 12 tahun: jaket oranye, topi merah
const SEED: Record<string, number> = { budi: 7, somad: 6, anak: 8 }; // head-shape seeds (1..9 = distinct bean heads)
const KICKS: Kick[] = [[52, 0.7], [57, 0.9]]; // 7-frame impact kicks: tangan Budi berhenti (52 dtk) + teh hangat keluar (57 dtk)

// ---------------------------------------------------------------- teras
// Layout (units): tanah y=0; teras ubin z -3.2..1.2; pagar z=2.8 (gap
// gerbang x -0.9..0.9); jalan z 3.0..7.0; fasad rumah z=-3.4; sepeda
// ontel di (0.3, 0, 0.95) menghadap +x; ember di (-1.05, 0, 1.35); meja
// teh di (1.7, 0, 1.5); kursi teras di (-1.8, 0, -0.9); jendela
// (x=-1.4, y 1.75) + pintu (x=1.6); papan nama di (0, 2.95, -3.22).
function buildTeras(): {
  root: THREE.Group;
  bulb: THREE.Mesh;
  bulbLight: THREE.PointLight;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  moon: THREE.Mesh;
  sunDisc: THREE.Mesh;
  stars: THREE.Group;
} {
  const root = new THREE.Group();
  const wood = woodTexture();
  const plaster = plasterTexture();
  const tiles = tileTexture();
  tiles.wrapS = tiles.wrapT = THREE.RepeatWrapping;
  tiles.repeat.set(4, 3);
  const road = roadTexture();
  road.wrapS = road.wrapT = THREE.RepeatWrapping;
  road.repeat.set(3, 1);

  // halaman tanah + teras ubin + jalan kampung
  const yard = mesh(new THREE.PlaneGeometry(20, 12), new THREE.MeshStandardMaterial({ map: road, roughness: 1 }));
  yard.rotation.x = -Math.PI / 2;
  yard.position.set(0, -0.01, 1.0);
  root.add(yard);
  const terrace = mesh(new THREE.PlaneGeometry(7.2, 4.4), new THREE.MeshStandardMaterial({ map: tiles, roughness: 0.9 }));
  terrace.rotation.x = -Math.PI / 2;
  terrace.position.set(0, 0.01, -1.0);
  root.add(terrace);
  const street = mesh(new THREE.PlaneGeometry(20, 4.2), std(0x3d3a36, 1));
  street.rotation.x = -Math.PI / 2;
  street.position.set(0, 0.02, 5.1);
  root.add(street);

  // fasad rumah: dinding plester + atap miring + lis
  const wallMat = new THREE.MeshStandardMaterial({ map: plaster, roughness: 0.95 });
  const wall = mesh(new THREE.BoxGeometry(9, 3.6, 0.35), wallMat);
  wall.position.set(0, 1.8, -3.4);
  root.add(wall);
  const roof = mesh(new THREE.BoxGeometry(9.8, 0.16, 2.6), std(0x7a3a28, 0.9));
  roof.rotation.x = -0.38;
  roof.position.set(0, 4.0, -2.9);
  root.add(roof);
  const ridge = mesh(new THREE.BoxGeometry(9.8, 0.14, 0.3), std(0x5a2a1a, 0.9));
  ridge.position.set(0, 4.42, -3.95);
  root.add(ridge);
  const trim = mesh(new THREE.BoxGeometry(9, 0.12, 0.06), std(0x4a2e18, 0.9));
  trim.position.set(0, 3.62, -3.2);
  root.add(trim);

  // pintu kayu (x=1.6) + gagang
  const doorMat = new THREE.MeshStandardMaterial({ map: wood, roughness: 0.85 });
  const door = mesh(new THREE.BoxGeometry(1.15, 2.3, 0.1), doorMat);
  door.position.set(1.6, 1.15, -3.2);
  root.add(door);
  for (const y of [0.6, 1.6]) {
    const panel = mesh(new THREE.BoxGeometry(0.85, 0.7, 0.03), std(0x4a2e1a, 0.9));
    panel.position.set(1.6, y, -3.13);
    root.add(panel);
  }
  const knob = mesh(new THREE.SphereGeometry(0.05, 10, 8), std(0xd8b83a, 0.4));
  knob.position.set(1.15, 1.15, -3.12);
  root.add(knob);

  // jendela (x=-1.4): kusen kayu, kaca gelap, tirai krem setengah terbuka
  const winFrame = mesh(new THREE.BoxGeometry(1.4, 1.6, 0.1), std(0x4a2e18, 0.9));
  winFrame.position.set(-1.4, 1.75, -3.2);
  root.add(winFrame);
  const glass = mesh(new THREE.PlaneGeometry(1.2, 1.4), new THREE.MeshStandardMaterial({ color: 0x1a2438, roughness: 0.25, metalness: 0.4 }));
  glass.position.set(-1.4, 1.75, -3.13);
  root.add(glass);
  const curtain = mesh(new THREE.PlaneGeometry(0.55, 1.35), new THREE.MeshStandardMaterial({ map: checkerTexture("#f2e8c8", "#e0d0a8"), roughness: 1, side: THREE.DoubleSide }));
  curtain.position.set(-1.68, 1.75, -3.1);
  root.add(curtain);
  const barV = mesh(new THREE.BoxGeometry(0.05, 1.4, 0.03), std(0x4a2e18, 0.9));
  barV.position.set(-1.4, 1.75, -3.11);
  root.add(barV);
  const barH = mesh(new THREE.BoxGeometry(1.2, 0.05, 0.03), std(0x4a2e18, 0.9));
  barH.position.set(-1.4, 1.75, -3.11);
  root.add(barH);

  // papan nama "RUMAH PAK SOMAD" di fasad, di atas pintu-jendela
  const boardFrame = mesh(new THREE.BoxGeometry(3.7, 1.0, 0.08), std(0x4a2e18));
  boardFrame.position.set(0, 2.95, -3.22);
  root.add(boardFrame);
  const board = mesh(new THREE.PlaneGeometry(3.6, 0.92), new THREE.MeshStandardMaterial({ map: signRumahTexture(), roughness: 0.85 }));
  board.position.set(0, 2.95, -3.17);
  root.add(board);

  // lampu teras kuning di samping pintu + point light-nya
  const lampPost = mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.3, 8), std(0x222222, 0.7));
  lampPost.position.set(2.45, 2.55, -3.15);
  root.add(lampPost);
  const bulb = mesh(new THREE.SphereGeometry(0.11, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffe9b0 }));
  bulb.position.set(2.45, 2.38, -3.12);
  root.add(bulb);
  const bulbLight = new THREE.PointLight(0xffdf9a, 3.0, 8, 1.6);
  bulbLight.position.set(2.45, 2.3, -2.8);
  root.add(bulbLight);

  // pagar rendah putih + tiang gerbang (gap x -0.9..0.9)
  const fenceMat = std(0xe8e4d8, 0.85);
  for (const x of [-4.5, -3.0, -1.5, 1.5, 3.0, 4.5]) {
    const post = mesh(new THREE.CylinderGeometry(0.06, 0.07, 1.05, 8), fenceMat);
    post.position.set(x, 0.52, 2.8);
    root.add(post);
  }
  for (const x of [-1.2, 1.2]) {
    const post = mesh(new THREE.CylinderGeometry(0.08, 0.09, 1.25, 8), fenceMat);
    post.position.set(x, 0.62, 2.8);
    root.add(post);
    const ball = mesh(new THREE.SphereGeometry(0.1, 10, 8), std(0x1d5c2e, 0.8));
    ball.position.set(x, 1.3, 2.8);
    root.add(ball);
  }
  for (const [cx, len] of [[-2.85, 3.3], [2.85, 3.3]] as const) {
    for (const y of [0.55, 0.9]) {
      const rail = mesh(new THREE.BoxGeometry(len, 0.08, 0.05), fenceMat);
      rail.position.set(cx, y, 2.8);
      root.add(rail);
    }
  }

  // semak + pohon kecil di sisi rumah
  const leafMats = [std(0x3f7a2e, 0.95), std(0x4a8a35, 0.95)];
  const bush = (x: number, z: number, s: number) => {
    const b = new THREE.Group();
    b.position.set(x, 0, z);
    for (const [bx, by, bz, br] of [[0, 0.4, 0, 0.5], [-0.35, 0.3, 0.1, 0.38], [0.35, 0.32, -0.08, 0.4]] as const) {
      const m = mesh(new THREE.SphereGeometry(br * s, 12, 8), leafMats[(bx > 0 ? 1 : 0)]);
      m.scale.y = 0.8;
      m.position.set(bx * s, by * s, bz * s);
      b.add(m);
    }
    root.add(b);
  };
  bush(-3.6, -2.2, 1.0);
  // Semak kanan DIPINDAH dari (3.8, -2.0): dari kamera kiri ia tepat di
  // belakang sepeda dan tampak seperti "tumor hijau" di dalam segitiga
  // rangka (terukur 1 Des 2026, still f2300/f2600). Posisi baru (4.4, 0.5)
  // di halaman kanan, di depan teras — tidak pernah segaris dengan sepeda
  // dari kamera mana pun (sudut > 20° dari sumbu bidik sepeda).
  bush(4.4, 0.5, 1.0);
  const trunk = mesh(new THREE.CylinderGeometry(0.1, 0.14, 1.6, 8), std(0x5a3a22, 0.95));
  trunk.position.set(-4.6, 0.8, -0.5);
  root.add(trunk);
  for (const [bx, by, bz, br] of [[0, 2.0, 0, 0.8], [-0.5, 1.7, 0.1, 0.55], [0.5, 1.75, -0.1, 0.6]] as const) {
    const m = mesh(new THREE.SphereGeometry(br, 12, 8), leafMats[0]);
    m.scale.y = 0.75;
    m.position.set(-4.6 + bx, by, -0.5 + bz);
    root.add(m);
  }

  // bulan subuh + matahari pagi + bintang (visibilitas diatur setLight)
  const moon = mesh(new THREE.CircleGeometry(0.5, 24), new THREE.MeshBasicMaterial({ color: 0xf2ead8 }));
  moon.position.set(-5.5, 6.0, -11);
  root.add(moon);
  const sunDisc = mesh(new THREE.CircleGeometry(0.7, 24), new THREE.MeshBasicMaterial({ color: 0xffd76a }));
  sunDisc.position.set(5.5, 6.5, -11);
  root.add(sunDisc);
  const stars = new THREE.Group();
  for (let i = 0; i < 42; i++) {
    const s = mesh(new THREE.SphereGeometry(0.03 + rnd() * 0.03, 6, 4), new THREE.MeshBasicMaterial({ color: 0xffffff }));
    s.position.set(-8 + rnd() * 16, 3.5 + rnd() * 4.5, -10.5);
    stars.add(s);
  }
  root.add(stars);

  // cahaya default: subuh
  const hemi = new THREE.HemisphereLight(0x5a6a8a, 0x3a3230, 0.5);
  root.add(hemi);
  const sun = new THREE.DirectionalLight(0x8a9ac0, 0.3);
  sun.position.set(5, 4, 6);
  root.add(sun);
  root.add(new THREE.AmbientLight(0x4a4a58, 0.4));

  return { root, bulb, bulbLight, hemi, sun, moon, sunDisc, stars };
}

// ---------------------------------------------------------------- mystery prop
// Sepeda ontel hijau tua. apply(state) mengganti tampilan rangka —
// bersih = hijau mengilap + tetesan air; berdebu = hijau kusam kecokelatan
// + gumpalan debu, tanpa tetesan. Roda, rangka, setang, sadel, boncengan
// dan rantai sama di kedua state (satu sepeda yang sama).
export type PropHandle = {
  group: THREE.Group;
  apply: (state: PropState, digitalTime?: string | null) => void;
};

function tube(a: THREE.Vector3, b: THREE.Vector3, r: number, mat: THREE.Material): THREE.Mesh {
  const d = new THREE.Vector3().subVectors(b, a);
  const len = d.length();
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 8), mat);
  m.position.copy(a).addScaledVector(d, 0.5);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
  return m;
}

function buildSepeda(): PropHandle {
  const group = new THREE.Group();
  const frameMat = new THREE.MeshStandardMaterial({ color: 0x1e6b34, roughness: 0.35, metalness: 0.3 });
  const darkMat = std(0x222222, 0.6);
  const chromeMat = new THREE.MeshStandardMaterial({ color: 0xc8c8c8, roughness: 0.3, metalness: 0.7 });

  // roda: ban torus + jari-jari + hub (belakang x=-0.85, depan x=0.85)
  const wheel = (x: number) => {
    const w = new THREE.Group();
    w.position.set(x, 0.36, 0);
    const tire = mesh(new THREE.TorusGeometry(0.36, 0.028, 8, 28), darkMat);
    w.add(tire);
    const rim = mesh(new THREE.TorusGeometry(0.33, 0.012, 6, 28), chromeMat);
    w.add(rim);
    for (const a of [0, Math.PI / 3, (2 * Math.PI) / 3]) {
      const spoke = mesh(new THREE.BoxGeometry(0.015, 0.66, 0.015), chromeMat);
      spoke.rotation.z = a;
      w.add(spoke);
    }
    const hub = mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.07, 8), darkMat);
    hub.rotation.x = Math.PI / 2;
    w.add(hub);
    // spatbor (lengkung di atas roda)
    const fender = mesh(new THREE.TorusGeometry(0.4, 0.02, 6, 12, Math.PI), frameMat);
    fender.rotation.z = 0;
    w.add(fender);
    return w;
  };
  group.add(wheel(-0.85), wheel(0.85));

  // rangka: bottom bracket (-0.1, 0.42), sadel (-0.45, 0.95),
  // head tube (0.72, 0.98)-(0.78, 0.78), hub belakang (-0.85, 0.36)
  const bb = new THREE.Vector3(-0.1, 0.42, 0);
  const seat = new THREE.Vector3(-0.45, 0.95, 0);
  const headTop = new THREE.Vector3(0.72, 0.98, 0);
  const headBot = new THREE.Vector3(0.78, 0.78, 0);
  const rearHub = new THREE.Vector3(-0.85, 0.36, 0);
  const frontHub = new THREE.Vector3(0.85, 0.36, 0);
  group.add(tube(bb, seat, 0.025, frameMat));
  group.add(tube(bb, headBot, 0.025, frameMat));
  group.add(tube(seat, headTop, 0.022, frameMat));
  group.add(tube(seat, rearHub, 0.018, frameMat));
  group.add(tube(bb, rearHub, 0.018, frameMat));
  group.add(tube(headBot, frontHub, 0.02, frameMat));
  group.add(tube(headTop, headBot, 0.03, frameMat));
  // setang + gagang
  const handle = mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.44, 8), chromeMat);
  handle.rotation.x = Math.PI / 2;
  handle.position.set(0.72, 1.06, 0);
  group.add(handle);
  group.add(tube(headTop, new THREE.Vector3(0.72, 1.06, 0), 0.02, chromeMat));
  for (const z of [-0.2, 0.2]) {
    const grip = mesh(new THREE.CylinderGeometry(0.028, 0.028, 0.09, 8), darkMat);
    grip.rotation.x = Math.PI / 2;
    grip.position.set(0.72, 1.06, z);
    group.add(grip);
  }
  // bel kecil di setang
  const bell = mesh(new THREE.SphereGeometry(0.035, 10, 8), new THREE.MeshStandardMaterial({ color: 0xd8b83a, roughness: 0.35, metalness: 0.6 }));
  bell.position.set(0.68, 1.09, 0.1);
  group.add(bell);
  // sadel + tiang sadel
  const saddle = mesh(new THREE.BoxGeometry(0.26, 0.05, 0.12), darkMat);
  saddle.position.set(-0.48, 1.0, 0);
  group.add(saddle);
  // boncengan belakang
  const rack = mesh(new THREE.BoxGeometry(0.5, 0.03, 0.3), chromeMat);
  rack.position.set(-0.95, 0.78, 0);
  group.add(rack);
  // chainring + rantai (dua garis tipis ke hub belakang)
  const ring = mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.02, 16), chromeMat);
  ring.rotation.x = Math.PI / 2;
  ring.position.set(-0.1, 0.42, 0.03);
  group.add(ring);
  const chainMat = std(0x555555, 0.5);
  group.add(tube(new THREE.Vector3(-0.1, 0.53, 0.04), new THREE.Vector3(-0.85, 0.4, 0.04), 0.008, chainMat));
  group.add(tube(new THREE.Vector3(-0.1, 0.31, 0.04), new THREE.Vector3(-0.85, 0.32, 0.04), 0.008, chainMat));
  // pedal
  for (const [px, py] of [[-0.22, 0.3], [0.02, 0.54]] as const) {
    const pedal = mesh(new THREE.BoxGeometry(0.1, 0.03, 0.07), darkMat);
    pedal.position.set(px, py, 0.08);
    group.add(pedal);
  }

  // tetesan air (hanya saat bersih): butir kecil mengilap di rangka
  const drops = new THREE.Group();
  const dropMat = new THREE.MeshStandardMaterial({ color: 0xd8ecff, roughness: 0.1, metalness: 0.2, transparent: true, opacity: 0.85 });
  for (let i = 0; i < 14; i++) {
    const d = mesh(new THREE.SphereGeometry(0.018 + rnd() * 0.016, 8, 6), dropMat);
    const t = rnd();
    d.position.set(lerp(-0.45, 0.72, t), lerp(0.95, 0.98, t) + (rnd() - 0.5) * 0.06, (rnd() - 0.5) * 0.07);
    drops.add(d);
  }
  for (let i = 0; i < 6; i++) {
    const d = mesh(new THREE.SphereGeometry(0.016 + rnd() * 0.014, 8, 6), dropMat);
    d.position.set(-0.85 + (rnd() - 0.5) * 0.5, 0.36 + (rnd() - 0.5) * 0.6, 0.05);
    drops.add(d);
  }
  group.add(drops);
  // debu (hanya saat berdebu): gumpalan cokelat pipih MENEMPEL di rangka
  // (top tube / down tube / seat tube / chainstay / fork) — sebelumnya
  // tersebar acak di kotak rangka sehingga tampak seperti batu/tanah
  // melayang di sekitar sepeda (terukur 1 Des 2026, still 2200 f2000).
  const dust = new THREE.Group();
  const dustMat = std(0x8a7355, 1);
  const dustTubes: [THREE.Vector3, THREE.Vector3][] = [
    [seat, headTop], [bb, headBot], [bb, seat], [seat, rearHub], [headBot, frontHub],
  ];
  for (let i = 0; i < 12; i++) {
    const d = mesh(new THREE.SphereGeometry(0.03 + rnd() * 0.035, 8, 6), dustMat);
    d.scale.y = 0.45;
    const [a, b] = dustTubes[i % dustTubes.length];
    const t = 0.15 + rnd() * 0.7;
    d.position.set(lerp(a.x, b.x, t), lerp(a.y, b.y, t) + 0.01, (rnd() - 0.5) * 0.05);
    dust.add(d);
  }
  dust.visible = false;
  group.add(dust);

  const apply = (state: PropState) => {
    if (state === "bersih") {
      frameMat.color.set(0x1e6b34);
      frameMat.roughness = 0.35;
      drops.visible = true;
      dust.visible = false;
    } else {
      frameMat.color.set(0x5a6b4a);
      frameMat.roughness = 1;
      drops.visible = false;
      dust.visible = true;
    }
  };
  return { group, apply };
}

// Ember plastik biru + gayung + kain lap kotak-kotak di bibir ember.
function buildBucket(): THREE.Group {
  const group = new THREE.Group();
  const bucket = mesh(new THREE.CylinderGeometry(0.24, 0.19, 0.3, 16), std(0x2a6ab5, 0.7));
  bucket.position.y = 0.15;
  group.add(bucket);
  const water = mesh(new THREE.CircleGeometry(0.21, 16), new THREE.MeshStandardMaterial({ color: 0x7ab8d8, roughness: 0.15, metalness: 0.1 }));
  water.rotation.x = -Math.PI / 2;
  water.position.y = 0.27;
  group.add(water);
  const scoop = mesh(new THREE.CylinderGeometry(0.09, 0.07, 0.1, 12), std(0xd83020, 0.7));
  scoop.position.set(0.16, 0.32, 0.1);
  scoop.rotation.z = -0.3;
  group.add(scoop);
  const cloth = mesh(
    new THREE.PlaneGeometry(0.36, 0.3),
    new THREE.MeshStandardMaterial({ map: checkerTexture("#3a9a4a", "#f2f2e8"), roughness: 1, side: THREE.DoubleSide })
  );
  cloth.position.set(-0.1, 0.32, 0.14);
  cloth.rotation.set(-0.5, 0.2, 0.15);
  group.add(cloth);
  return group;
}

// Meja teh rendah + nampan + 2 gelas teh hangat + teko + uap.
// Dipakai adegan 6-7 — VO "membawa dua gelas teh hangat" ~detik 55.
function buildTea(): { group: THREE.Group; steam: THREE.Mesh[] } {
  const group = new THREE.Group();
  const top = mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.05, 20), std(0x8a6a3a, 0.9));
  top.position.y = 0.55;
  group.add(top);
  const leg = mesh(new THREE.CylinderGeometry(0.08, 0.12, 0.55, 10), std(0x6a4a2e, 0.9));
  leg.position.y = 0.275;
  group.add(leg);
  const tray = mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.03, 20), std(0xd8b83a, 0.6));
  tray.position.y = 0.59;
  group.add(tray);
  // teko tanah liat
  const pot = mesh(new THREE.SphereGeometry(0.13, 16, 12), std(0x6a4a2e, 0.8));
  pot.scale.y = 0.85;
  pot.position.set(-0.16, 0.7, -0.05);
  group.add(pot);
  const spout = mesh(new THREE.CylinderGeometry(0.025, 0.04, 0.15, 8), std(0x6a4a2e, 0.8));
  spout.rotation.z = 0.9;
  spout.position.set(-0.01, 0.73, -0.05);
  group.add(spout);
  // 2 gelas teh hangat
  const steam: THREE.Mesh[] = [];
  for (const [gx, gz] of [[0.14, 0.1], [0.2, -0.12]] as const) {
    const cup = mesh(new THREE.CylinderGeometry(0.06, 0.05, 0.11, 12), std(0xf2e8c8, 0.6));
    cup.position.set(gx, 0.66, gz);
    group.add(cup);
    const tea = mesh(new THREE.CircleGeometry(0.05, 12), std(0xb5651d, 0.3));
    tea.rotation.x = -Math.PI / 2;
    tea.position.set(gx, 0.71, gz);
    group.add(tea);
    const s = mesh(new THREE.SphereGeometry(0.035, 8, 6),
      new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.45, roughness: 1 }));
    s.position.set(gx, 0.82, gz);
    group.add(s);
    steam.push(s);
  }
  return { group, steam };
}

// Tas sekolah merah (flashback adegan 5) + jejak air di teras (adegan 7).
function buildSchoolbag(): THREE.Group {
  const group = new THREE.Group();
  const bag = mesh(new THREE.BoxGeometry(0.3, 0.4, 0.12), std(0xd83020, 0.85));
  bag.position.y = 0.2;
  bag.rotation.x = -0.15;
  group.add(bag);
  const flap = mesh(new THREE.BoxGeometry(0.3, 0.14, 0.13), std(0x8a1a10, 0.85));
  flap.position.set(0, 0.32, 0.01);
  flap.rotation.x = -0.15;
  group.add(flap);
  return group;
}

function buildFootprints(): THREE.Group {
  const group = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ color: 0x2a3a4a, transparent: true, opacity: 0.5, depthWrite: false });
  for (const [x, z] of [[-0.15, 2.5], [-0.45, 2.1], [-0.2, 1.7], [-0.5, 1.35]] as const) {
    const p = mesh(new THREE.CircleGeometry(0.09, 12), mat);
    p.rotation.x = -Math.PI / 2;
    p.scale.set(1, 1.6, 1);
    p.position.set(x, 0.015, z);
    group.add(p);
  }
  return group;
}

// Kursi kayu teras (adegan 3: Somad duduk/bersandar, memegang lutut).
function buildChair(): THREE.Group {
  const group = new THREE.Group();
  const wood = woodTexture();
  const mat = new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 });
  const seat = mesh(new THREE.BoxGeometry(0.5, 0.06, 0.45), mat);
  seat.position.y = 0.45;
  group.add(seat);
  const back = mesh(new THREE.BoxGeometry(0.5, 0.55, 0.05), mat);
  back.position.set(0, 0.75, -0.2);
  group.add(back);
  for (const [lx, lz] of [[-0.2, -0.17], [0.2, -0.17], [-0.2, 0.17], [0.2, 0.17]] as const) {
    const leg = mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.45, 8), mat);
    leg.position.set(lx, 0.225, lz);
    group.add(leg);
  }
  return group;
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x1d2739);
  private budi: RianChar;
  private somad: RianChar;
  private anak: RianChar;
  private props: Record<PropKind, PropHandle>;
  private bucket: THREE.Group;
  private tea: ReturnType<typeof buildTea>;
  private schoolbag: THREE.Group;
  private footprints: THREE.Group;
  private wetPatch: THREE.Mesh;
  private teras: ReturnType<typeof buildTeras>;
  private camTarget = new THREE.Vector3();
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.teras = buildTeras();
    root.add(this.teras.root);

    // karakter (dibangun sekali, dipose per adegan):
    // budi = kind "fajar" (pemuda, kaos putih), somad = kind "slamet"
    // (rambut putih + kumis, stout), anak = kind kid (Budi kecil).
    this.budi = new RianChar(BUDI_OUTFIT, 7);
    this.somad = new RianChar(SOMAD_OUTFIT, 6);
    this.anak = new RianChar(ANAK_OUTFIT, 8);
    for (const c of [this.budi, this.somad, this.anak]) {
      root.add(c.group);
    }

    // satu-satunya mystery prop: sepeda ontel di depan teras
    this.props = {
      sepeda: buildSepeda(),
    };
    for (const p of Object.values(this.props)) {
      p.group.position.set(0.3, 0, 0.95);
      p.group.visible = false;
      root.add(p.group);
    }

    // ember + kain lap (selalu terlihat — alat mencuci Budi)
    // Posisi DIPINDAH 1 Des 2026 dari (-1.3, 1.5) ke (-1.05, 1.35): di
    // posisi lama ember tersembunyi di balik tiang gerbang dari kamera
    // depan-kiri (still 1900 f500) — kini terbaca di semua shot depan.
    this.bucket = buildBucket();
    this.bucket.position.set(-1.05, 0, 1.35);
    root.add(this.bucket);

    // meja teh (adegan 6-7)
    this.tea = buildTea();
    this.tea.group.position.set(1.7, 0, 1.5);
    this.tea.group.visible = false;
    root.add(this.tea.group);

    // tas sekolah (flashback adegan 5)
    this.schoolbag = buildSchoolbag();
    this.schoolbag.position.set(1.2, 0, 2.1);
    this.schoolbag.visible = false;
    root.add(this.schoolbag);

    // jejak air di teras (adegan 7 — "dari jejak air di teras")
    this.footprints = buildFootprints();
    this.footprints.visible = false;
    root.add(this.footprints);

    // teras basah mengilap di bawah sepeda (saat sepeda bersih)
    this.wetPatch = mesh(
      new THREE.PlaneGeometry(2.8, 1.7),
      new THREE.MeshStandardMaterial({ color: 0x2a3a4a, roughness: 0.25, metalness: 0.1, transparent: true, opacity: 0.55 })
    );
    this.wetPatch.rotation.x = -Math.PI / 2;
    this.wetPatch.position.set(0.3, 0.012, 1.0);
    root.add(this.wetPatch);

    // kursi teras (dressing dunia, adegan 3)
    const chair = buildChair();
    chair.position.set(-1.8, 0, -0.9);
    root.add(chair);
  }

  private charByKey(key: string): RianChar {
    switch (key) {
      case "budi": return this.budi;
      case "somad": return this.somad;
      case "anak": return this.anak;
      default: return this.budi;
    }
  }

  private setLight(kind: string) {
    const W = this.teras;
    if (kind === "malam") {
      this.background.set(0x141c2c);
      W.hemi.intensity = 0.5; W.hemi.color.set(0x4a5a7a);
      W.sun.intensity = 0.3; W.sun.color.set(0x6a7a9a);
      W.bulbLight.intensity = 3.4;
      W.moon.visible = true; W.sunDisc.visible = false; W.stars.visible = true;
    } else if (kind === "subuh") {
      this.background.set(0x1d2739);
      // subuh diterangkan 1 Des 2026 (hemi 0.5->0.62, sun 0.3->0.42):
      // close-up sepeda di subuh sebelumnya nyaris siluet hitam (f150/f800/f1400).
      W.hemi.intensity = 0.62; W.hemi.color.set(0x5a6a8a);
      W.sun.intensity = 0.42; W.sun.color.set(0x8a9ac0);
      W.bulbLight.intensity = 3.0;
      W.moon.visible = true; W.sunDisc.visible = false; W.stars.visible = true;
    } else if (kind === "fajar") {
      this.background.set(0x7d5a52);
      W.hemi.intensity = 0.8; W.hemi.color.set(0xffb98a);
      W.sun.intensity = 0.8; W.sun.color.set(0xffb060);
      W.bulbLight.intensity = 1.5;
      W.moon.visible = true; W.sunDisc.visible = false; W.stars.visible = false;
    } else if (kind === "siang") {
      this.background.set(0xcfe4f0);
      W.hemi.intensity = 1.3; W.hemi.color.set(0xffffff);
      W.sun.intensity = 1.5; W.sun.color.set(0xfff8e8);
      W.bulbLight.intensity = 0.3;
      W.moon.visible = false; W.sunDisc.visible = true; W.stars.visible = false;
    } else {
      // pagi (default)
      this.background.set(0xf6d9a8);
      W.hemi.intensity = 1.15; W.hemi.color.set(0xfff2d8);
      W.sun.intensity = 1.25; W.sun.color.set(0xffe8c0);
      W.bulbLight.intensity = 0.6;
      W.moon.visible = false; W.sunDisc.visible = true; W.stars.visible = false;
    }
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f % SCENE_FRAMES;
    const u = t / SCENE_FRAMES;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    this.setLight(scene.light);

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
    for (const c of [this.budi, this.somad, this.anak]) {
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

    // prop sepeda (hanya satu yang aktif; state per adegan)
    for (const [kind, p] of Object.entries(this.props)) {
      const active = kind === scene.prop;
      p.group.visible = active;
      if (active) p.apply(scene.propState, scene.digitalTime ?? null);
    }
    // teras basah hanya saat sepeda bersih (baru dicuci)
    this.wetPatch.visible = scene.propState === "bersih";

    // meja teh hanya adegan 6-7 (VO "membawa dua gelas teh hangat" ~detik 55+)
    this.tea.group.visible = sceneId === 6 || sceneId === 7;
    this.tea.steam.forEach((s, i) => {
      s.position.y = 0.82 + Math.sin(f * 0.08 + i * 2) * 0.04;
    });

    // tas sekolah hanya flashback (adegan 5); jejak air hanya adegan 7
    this.schoolbag.visible = sceneId === 5;
    this.footprints.visible = sceneId === 7;

    driveCam(cam, plan, t, f, KICKS);
    void u;
    void this.lastScene;
    this.lastScene = sceneId;
  }
}
