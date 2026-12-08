// Nov30_1600 — kebun kopi Mbah Wiryo, slot 16:00 Minggu 30 Nov 2026.
// Varian BuTiniShort: dunia three.js (butini.ts) + komposisi
// (Nov30_1600.tsx) disalin dari folder butini/; yang berbeda hanya STORY
// + captions + VO ini. Dunia BUKAN warung: kebun kopi di lereng gunung
// (barisan pohon kopi berbuah merah/hijau, keranjang bambu, tampah
// jemuran, kabut sore, papan "KEBUN KOPI MBAH WIRYO").
// STYLE (dikunci dari referensi Bu Tini + analisis @kononkatanyaya):
//   - Karakter: flat 2D cutout, kepala bulat SANGAT besar (~setengah
//     tinggi total), badan kecil, mata titik, outline hitam TEBAL,
//     warna flat hangat, mulut TERTUTUP (tanpa lip-sync).
//   - Satu prop misteri: keranjang bambu buah kopi — state "merah"
//     (buah merah penuh, padat, matang) vs "hijau" (buah hijau kecil,
//     kisut, ringan, belum matang). Tidak ada jam dinding di dunia ini.
//   - Seeded PRNG mulberry32 (seed 20261128) — JANGAN pakai Math.random()
//     tanpa seed di mana pun (anti-kedip, terbukti 28 Nov 2026).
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

// Rumput + tanah kebun: hijau dengan bercak tanah cokelat + bintik rumput.
function grassTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#5a7a3a";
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

// Papan nama kebun (pola signTexture warung): papan hijau, teks putih
// tebal dua baris — harus TERBACA di shot wide.
function signKopiTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = "#1d5c2e";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 10;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.font = "900 92px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("KEBUN KOPI", w / 2, h / 2 - 52);
    g.fillText("MBAH WIRYO", w / 2, h / 2 + 52);
  });
}
// ---------------------------------------------------------------- characters
// RIANSHORT CHARACTERS (restyle 28 Nov 2026). The Bu Tini cutout builder
// (buildChar / setExpr / POSE_KEYS) is gone: characters are RianChar cards
// drawn by rian/toon.ts bodyFront — the same code that draws Rian
// (see ../nov30_rian/rianChar.ts). Outfits keep each person's identity.
// The world, props, signs, clocks, captions, scripts, titles, durations
// and VO are unchanged.
const WIRYO_OUTFIT = { ...ELDER }; // Mbah Wiryo: rambut + kumis putih, stout, jaket bata + caping (kerucut anyam di atas kartu)
const DONI_OUTFIT = { ...RIAN }; // Doni: anak muda, kaos putih, rambut hitam pendek
const SEED: Record<string, number> = { wiryo: 6, doni: 7 }; // head-shape seeds (1..7 = distinct bean heads)
const KICKS: Kick[] = [[50, 0.6], [60, 0.9]]; // 7-frame impact kicks at the twist / shock beats

// ---------------------------------------------------------------- kebun kopi
// Layout (units): tanah y=0; karakter berdiri di tanah z ~ -0.15 (belakang)
// atau z ~ 2.2 (depan, bila dua karakter berdampingan — pola anti-tembus);
// prop keranjang di (0.3, 0, 0.95); tampah jemuran di z=1.7;
// papan nama di (0, 2.55, -2.4); barisan pohon kopi di z=-3.4 / -4.8.
function buildKebunKopi(): {
  root: THREE.Group;
  bulb: THREE.Mesh;
  bulbLight: THREE.PointLight;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
} {
  const root = new THREE.Group();
  const wood = woodTexture();
  const weave = weaveTexture();

  // tanah kebun (rumput + tanah) + jalan tanah di tengah
  const grass = grassTexture();
  grass.wrapS = grass.wrapT = THREE.RepeatWrapping;
  grass.repeat.set(2, 2);
  const ground = mesh(new THREE.PlaneGeometry(18, 13), new THREE.MeshStandardMaterial({ map: grass, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(0, 0, 0.8);
  root.add(ground);
  const path = mesh(new THREE.PlaneGeometry(2.0, 9.5), std(0x8a6a4a, 1));
  path.rotation.x = -Math.PI / 2;
  path.position.set(0, 0.01, 1.2);
  root.add(path);

  // lereng + gunung di kejauhan (sore, berkabut)
  const hillMat = std(0x4a6a34, 1);
  const hillMat2 = std(0x3d5c2e, 1);
  const hillL = mesh(new THREE.SphereGeometry(4.5, 20, 12), hillMat);
  hillL.scale.set(1.2, 0.32, 0.7);
  hillL.position.set(-4.5, -0.4, -7.5);
  const hillR = mesh(new THREE.SphereGeometry(5, 20, 12), hillMat2);
  hillR.scale.set(1.3, 0.38, 0.7);
  hillR.position.set(4.5, -0.6, -8.5);
  root.add(hillL, hillR);
  const mtnMat = std(0x7a8a9a, 1);
  const mtnL = mesh(new THREE.ConeGeometry(4.2, 5.5, 4), mtnMat);
  mtnL.position.set(-6.5, 1.2, -11);
  mtnL.rotation.y = 0.4;
  const mtnR = mesh(new THREE.ConeGeometry(5, 6.5, 4), mtnMat);
  mtnR.position.set(6, 1.6, -12);
  mtnR.rotation.y = 0.8;
  root.add(mtnL, mtnR);

  // pohon kopi: batang + 3 gumpal dedaunan + buah merah/hijau (seeded)
  const leafMats = [std(0x3f7a2e, 0.95), std(0x4a8a35, 0.95), std(0x35682a, 0.95)];
  const buildCoffeeTree = (x: number, z: number, s: number, redRatio: number) => {
    const t = new THREE.Group();
    t.position.set(x, 0, z);
    const trunk = mesh(new THREE.CylinderGeometry(0.09 * s, 0.13 * s, 1.1 * s, 8), std(0x5a3a22, 0.95));
    trunk.position.y = 0.55 * s;
    t.add(trunk);
    const blobs: [number, number, number, number][] = [
      [0, 1.35, 0, 0.62], [-0.42, 1.1, 0.1, 0.48], [0.42, 1.12, -0.08, 0.5],
    ];
    blobs.forEach(([bx, by, bz, br], i) => {
      const b = mesh(new THREE.SphereGeometry(br * s, 14, 10), leafMats[i % leafMats.length]);
      b.scale.y = 0.75;
      b.position.set(bx * s, by * s, bz * s);
      t.add(b);
    });
    for (let i = 0; i < 16; i++) {
      const a = rnd() * Math.PI * 2;
      const rr = 0.25 + rnd() * 0.45;
      const red = rnd() < redRatio;
      const c = mesh(
        new THREE.SphereGeometry(0.05 * s, 8, 6),
        std(red ? 0xd83020 : 0x7ab648, 0.7)
      );
      c.position.set(Math.cos(a) * rr * s, (0.95 + rnd() * 0.55) * s, Math.sin(a) * rr * s * 0.8);
      t.add(c);
    }
    root.add(t);
  };
  // barisan belakang (celah di tengah supaya papan nama tidak tertutup)
  for (const x of [-4.2, -2.8, 2.8, 4.2]) buildCoffeeTree(x, -3.4, 1.0, 0.55);
  for (const x of [-4.6, -3.1, -1.5, 0, 1.5, 3.1, 4.6]) buildCoffeeTree(x, -4.8, 1.15, 0.5);
  // dua pohon pembingkai di depan (kiri-kanan, tidak menutup karakter)
  buildCoffeeTree(-3.7, 1.9, 1.2, 0.6);
  buildCoffeeTree(3.9, 2.1, 1.2, 0.45);

  // papan nama "KEBUN KOPI MBAH WIRYO" di dua tiang bambu
  const postMat = new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 });
  for (const x of [-1.75, 1.75]) {
    const post = mesh(new THREE.CylinderGeometry(0.07, 0.08, 3.1, 8), postMat);
    post.position.set(x, 1.55, -2.4);
    root.add(post);
  }
  const boardFrame = mesh(new THREE.BoxGeometry(3.7, 1.0, 0.08), std(0x4a2e18));
  boardFrame.position.set(0, 2.55, -2.4);
  root.add(boardFrame);
  const board = mesh(new THREE.PlaneGeometry(3.6, 0.92), new THREE.MeshStandardMaterial({ map: signKopiTexture(), roughness: 0.85 }));
  board.position.set(0, 2.55, -2.35);
  root.add(board);

  // tampah jemuran: dua tampah bambu di tanah — kiri buah MERAH, kanan
  // buah HIJAU (perbandingan penyelidikan Doni, adegan 5-6). Dressing
  // dunia, selalu terlihat; prop keranjanglah yang berganti state.
  const tampah = (x: number, red: boolean) => {
    const tray = mesh(new THREE.CylinderGeometry(0.58, 0.5, 0.07, 18), new THREE.MeshStandardMaterial({ map: weave, roughness: 1 }));
    tray.position.set(x, 0.05, 1.7);
    root.add(tray);
    for (let i = 0; i < 18; i++) {
      const a = rnd() * Math.PI * 2;
      const r = rnd() * 0.42;
      const c = mesh(
        new THREE.SphereGeometry(red ? 0.06 : 0.05, 8, 6),
        std(red ? (i % 5 === 0 ? 0xb02018 : 0xd83020) : 0x7ab648, 0.8)
      );
      if (!red) c.scale.y = 0.8; // hijau: kecil + kisut
      c.position.set(x + Math.cos(a) * r, 0.11, 1.7 + Math.sin(a) * r);
      root.add(c);
    }
  };
  tampah(-1.4, true);
  tampah(1.4, false);

  // keranjang bambu cadangan di dekat pohon + kain kotak-kotak di atasnya
  const basketMat = new THREE.MeshStandardMaterial({ map: weave, roughness: 1 });
  for (const [x, z] of [[-2.3, 0.7], [2.5, 0.3]] as const) {
    const b = mesh(new THREE.CylinderGeometry(0.34, 0.28, 0.32, 14), basketMat);
    b.position.set(x, 0.16, z);
    root.add(b);
  }
  const cloth = mesh(
    new THREE.PlaneGeometry(0.5, 0.45),
    new THREE.MeshStandardMaterial({ map: checkerTexture("#3a9a4a", "#f2f2e8"), roughness: 1, side: THREE.DoubleSide })
  );
  cloth.position.set(-2.3, 0.36, 0.7);
  cloth.rotation.x = -Math.PI / 2;
  cloth.rotation.z = 0.3;
  root.add(cloth);

  // kabut sore tipis: gumpalan putih transparan rendah di antara barisan
  const mistMat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.12, depthWrite: false });
  for (const [x, y, z, r] of [[-2.5, 0.55, -2.6, 2.0], [1.8, 0.7, -3.6, 2.4], [0, 0.45, -4.6, 2.8], [3.4, 0.6, -2.2, 1.7]] as const) {
    const m = mesh(new THREE.SphereGeometry(r, 16, 10), mistMat);
    m.scale.y = 0.16;
    m.position.set(x, y, z);
    root.add(m);
  }

  // lentera gantung di tiang bambu (cahaya hangat sore) + point light-nya
  const lampPost = mesh(new THREE.CylinderGeometry(0.06, 0.07, 2.7, 8), postMat);
  lampPost.position.set(-2.7, 1.35, -1.2);
  root.add(lampPost);
  const lampArm = mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.7, 8), postMat);
  lampArm.rotation.z = Math.PI / 2;
  lampArm.position.set(-2.4, 2.62, -1.2);
  root.add(lampArm);
  const cord = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.35, 6), basic(0x222222));
  cord.position.set(-2.1, 2.45, -1.2);
  root.add(cord);
  const bulb = mesh(new THREE.SphereGeometry(0.11, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffe9b0 }));
  bulb.position.set(-2.1, 2.22, -1.2);
  root.add(bulb);
  const bulbLight = new THREE.PointLight(0xffdf9a, 1.8, 7, 1.6);
  bulbLight.position.set(-2.1, 2.1, -1.0);
  root.add(bulbLight);

  // cahaya sore: matahari rendah hangat dari kanan, langit hangat
  const hemi = new THREE.HemisphereLight(0xffd9a0, 0x6a5a48, 1.05);
  root.add(hemi);
  const sun = new THREE.DirectionalLight(0xffc878, 1.3);
  sun.position.set(5, 4, 6);
  root.add(sun);
  root.add(new THREE.AmbientLight(0x8a7a68, 0.45));

  return { root, bulb, bulbLight, hemi, sun };
}

// ---------------------------------------------------------------- mystery prop
// Satu-satunya prop: keranjang bambu berisi buah kopi. apply(state)
// mengganti isi keranjang — merah = buah merah penuh/padat (matang),
// hijau = buah hijau kecil/kisut/ringan (belum matang).
export type PropHandle = {
  group: THREE.Group;
  apply: (state: PropState, digitalTime?: string | null) => void;
};

function buildKopi(): PropHandle {
  const group = new THREE.Group();
  const weave = weaveTexture();
  const basketMat = new THREE.MeshStandardMaterial({ map: weave, roughness: 1 });
  const basket = mesh(new THREE.CylinderGeometry(0.4, 0.32, 0.36, 16), basketMat);
  basket.position.y = 0.18;
  group.add(basket);
  const rim = mesh(new THREE.TorusGeometry(0.4, 0.025, 8, 24), std(0x8a6a3a, 0.9));
  rim.rotation.x = Math.PI / 2;
  rim.position.y = 0.36;
  group.add(rim);
  // buah merah: besar, montok, merah mengilap — sudah matang, gula penuh
  const red = new THREE.Group();
  for (let i = 0; i < 30; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rnd() * 0.3;
    const c = mesh(
      new THREE.SphereGeometry(0.065 + rnd() * 0.02, 12, 8),
      std(i % 5 === 0 ? 0xb02018 : 0xd83020, 0.55)
    );
    c.position.set(Math.cos(a) * r, 0.36 + rnd() * 0.16, Math.sin(a) * r);
    red.add(c);
  }
  // buah hijau: lebih kecil, pucat, agak gepeng (kisut) — belum matang
  const green = new THREE.Group();
  for (let i = 0; i < 26; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rnd() * 0.28;
    const c = mesh(
      new THREE.SphereGeometry(0.05 + rnd() * 0.015, 12, 8),
      std(i % 4 === 0 ? 0x9ab86a : 0x7ab648, 0.9)
    );
    c.scale.y = 0.8;
    c.position.set(Math.cos(a) * r, 0.35 + rnd() * 0.1, Math.sin(a) * r);
    green.add(c);
  }
  green.visible = false;
  group.add(red, green);
  const apply = (state: PropState) => {
    red.visible = state === "merah";
    green.visible = state === "hijau";
  };
  return { group, apply };
}

// Perangkat seduh (28 Nov 2026): teko tanah liat + cangkir kopi + uap.
// Dipakai adegan 8–9 — VO "Doni menyeduh kopi" mulai ~detik 75 (adegan 8)
// tapi adegan penyeduhan baru di adegan 9, jadi perangkat ini terlihat di
// KEDUA adegan. Posisi (0.55, 0, 1.1): di depan Doni, dalam jangkauan
// close-up seduh (target 0.3, 0.95, 0.7).
function buildBrewing(): { group: THREE.Group; steam: THREE.Mesh[] } {
  const group = new THREE.Group();
  // meja bambu rendah (28 Nov 2026): perangkat seduh HARUS terangkat —
  // versi di tanah (y=0) tertutup keranjang merah dari kamera close-up
  // (f2600: hanya cangkir mengintip di tepi bawah frame) dan target
  // close-up lama (y=0,95) jauh di atas perangkat. Meja mengangkat
  // teko/cangkir ke y 0,55–1,00 supaya terbaca jelas di wide maupun
  // close-up. Posisi grup dipindah ke (1,15, 0, 0,5): di kanan-depan
  // keranjang, bebas dari tampah jemuran (x=±1,4, z=1,7).
  const top = mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.05, 20), std(0x8a6a3a, 0.9));
  top.position.y = 0.55;
  group.add(top);
  const leg = mesh(new THREE.CylinderGeometry(0.09, 0.13, 0.55, 10), std(0x6a4a2e, 0.9));
  leg.position.y = 0.275;
  group.add(leg);
  // perangkat seduh di atas meja (y +0,575 dari posisi semula)
  const set = new THREE.Group();
  set.position.y = 0.575;
  group.add(set);
  // tampah bambu rendah (alas seduh)
  const tray = mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.06, 20), std(0x8a6a3a, 0.9));
  tray.position.y = 0.03;
  set.add(tray);
  // teko tanah liat: badan + cerat + tutup
  const pot = mesh(new THREE.SphereGeometry(0.16, 16, 12), std(0x6a4a2e, 0.8));
  pot.scale.y = 0.85;
  pot.position.set(-0.12, 0.17, 0);
  set.add(pot);
  const spout = mesh(new THREE.CylinderGeometry(0.03, 0.05, 0.18, 8), std(0x6a4a2e, 0.8));
  spout.rotation.z = 0.9;
  spout.position.set(0.06, 0.2, 0);
  set.add(spout);
  const lid = mesh(new THREE.SphereGeometry(0.05, 10, 8), std(0x4a2e18, 0.8));
  lid.position.set(-0.12, 0.31, 0);
  set.add(lid);
  // cangkir + kopi hitam
  const cup = mesh(new THREE.CylinderGeometry(0.09, 0.07, 0.1, 14), std(0xf2e8c8, 0.7));
  cup.position.set(0.2, 0.11, 0.05);
  set.add(cup);
  const coffee = mesh(new THREE.CircleGeometry(0.075, 14), std(0x2a1608, 0.4));
  coffee.rotation.x = -Math.PI / 2;
  coffee.position.set(0.2, 0.16, 0.05);
  set.add(coffee);
  // uap: 2 bola putih transparan di atas cangkir (naik-turun dari frame)
  const steam: THREE.Mesh[] = [];
  for (let i = 0; i < 2; i++) {
    const s = mesh(new THREE.SphereGeometry(0.045, 8, 6),
      new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.45, roughness: 1 }));
    s.position.set(0.2 + (i - 0.5) * 0.08, 0.3 + i * 0.12, 0.05);
    set.add(s);
    steam.push(s);
  }
  return { group, steam };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xf6d9a8);
  private wiryo: RianChar;
  private doni: RianChar;
  private props: Record<PropKind, PropHandle>;
  private brewing: ReturnType<typeof buildBrewing>;
  private kebun: ReturnType<typeof buildKebunKopi>;
  private camTarget = new THREE.Vector3();
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.kebun = buildKebunKopi();
    root.add(this.kebun.root);

    // karakter (dibangun sekali, dipose per adegan):
    // wiryo = kind "slamet" (rambut putih + kumis + caping) + sarung,
    // doni = kind "fajar" (anak muda, kaos, rambut hitam pendek).
    this.wiryo = new RianChar(WIRYO_OUTFIT, 6);
    this.doni = new RianChar(DONI_OUTFIT, 7);
    for (const c of [this.wiryo, this.doni]) {
      root.add(c.group);
    }
    // caping Wiryo: kerucut anyam di atas kartu (anak dari group wiryo,
    // jadi mengikuti billboard + bob). Puncak kartu ~1,68; dasar caping
    // 1,65 — duduk di atas kepala, bukan melayang.
    const caping = new THREE.Mesh(
      new THREE.ConeGeometry(0.4, 0.18, 20),
      new THREE.MeshStandardMaterial({ map: weaveTexture(), roughness: 0.9 }),
    );
    caping.position.set(0, 1.74, 0);
    this.wiryo.group.add(caping);

    // satu-satunya mystery prop: keranjang kopi di tanah depan karakter
    this.props = {
      kopi: buildKopi(),
    };
    for (const p of Object.values(this.props)) {
      p.group.position.set(0.3, 0, 0.95);
      p.group.visible = false;
      root.add(p.group);
    }

    // perangkat seduh (adegan 8–9)
    this.brewing = buildBrewing();
    this.brewing.group.position.set(1.15, 0, 0.5);
    this.brewing.group.visible = false;
    root.add(this.brewing.group);
  }

  private charByKey(key: string): RianChar {
    switch (key) {
      case "wiryo": return this.wiryo;
      case "doni": return this.doni;
      default: return this.wiryo;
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
      W.hemi.intensity = 0.55; W.hemi.color.set(0x5a6a8a);
      W.sun.intensity = 0.45; W.sun.color.set(0x8a9ac0);
      W.bulbLight.intensity = 3.2;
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
    for (const c of [this.wiryo, this.doni]) {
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

    // prop kopi (hanya satu yang aktif; state per adegan)
    for (const [kind, p] of Object.entries(this.props)) {
      const active = kind === scene.prop;
      p.group.visible = active;
      if (active) p.apply(scene.propState, scene.digitalTime ?? null);
    }

    // perangkat seduh hanya adegan 8–9 (VO "Doni menyeduh" ~detik 75+)
    this.brewing.group.visible = sceneId === 8 || sceneId === 9;
    this.brewing.steam.forEach((s, i) => {
      s.position.y = 0.3 + i * 0.12 + Math.sin(f * 0.08 + i * 2) * 0.04;
    });

    driveCam(cam, plan, t, f, KICKS);
    void u;
    void this.lastScene;
    this.lastScene = sceneId;
  }
}
