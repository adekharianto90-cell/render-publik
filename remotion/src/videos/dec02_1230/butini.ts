// Dec02_1230 — dunia tepi Sungai Bakau MALAM.
// Satu zona (x=0): sungai membujur sumbu x (air z -1,5..2,0), tepi dekat
// z > 2,0 (karakter + sampan), tepi seberang z < -1,5. Pohon berembang
// UTAMA di (-2,8, 3,2); pohon SEBERANG di (3,8, -3,8). Bulan purnama,
// langit berbintang, akar bakau, sampan + lentera kuning hangat.
// KUNANG-KUNANG — kedipan SINKRON dari jam global (bukan random per
// kunang-kunang): satu periode 36 frame (1,2 dtk); semua titik di satu
// pohon memakai fase global yang sama; pohon seberang memakai offset fase
// (0,5 di adegan 3 = "lagu sendiri"; menyatu 0,5 -> 0 di adegan 7 twist).
// Per-point offset hanya dipakai selama transisi sinkronisasi adegan 7
// (menyusut 0 -> 0), di adegan lain offset = 0. Betina di bawah kanopi
// membalas dengan fase +0,5. JANGAN pakai Math.random() di tekstur —
// seeded PRNG mulberry32 (seed 20261202), pola sawit_badak/butini.ts.
// Karakter: RianChar flat (kepala bulat besar, badan kecil, mata titik,
// outline hitam tebal, mulut tertutup tanpa lip-sync). Gerakan pose-to-pose
// tegas dan cepat (poseOpts: transisi selesai di 30% pertama shot, tahan
// 70% sisanya) — TANPA sway/drift sinus lambat.
// Topi caping Pak Darma = kerucut 3D (toon.ts tidak punya topi caping;
// hat "cap" hanyalah topi bisbol) yang menempel di grup karakter.
// Kamera Rian (rianCam.ts): driveCam DULU, baru karakter faceCamera.
import * as THREE from "three";
import { STORY, FPS, SCENE_STARTS, SCENE_FRAMES, TOTAL } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";
import { type Outfit } from "../rian/toon";

export const BUTINI_FPS = FPS;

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

function groundTexture(): THREE.CanvasTexture {
  // tanah tepi sungai malam: hijau gelap + bercak lumpur cokelat
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#24361f";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 60; i++) {
      const x = rnd() * w, y = rnd() * h, r = 10 + rnd() * 40;
      g.fillStyle = `rgba(${40 + rnd() * 30},${55 + rnd() * 25},${28 + rnd() * 18},${0.25 + rnd() * 0.3})`;
      g.beginPath(); g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
    for (let i = 0; i < 500; i++) {
      g.fillStyle = `rgba(${20 + rnd() * 40},${35 + rnd() * 35},${18 + rnd() * 20},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 3);
    }
    for (let i = 0; i < 24; i++) { // bercak lumpur
      g.fillStyle = `rgba(${70 + rnd() * 25},${52 + rnd() * 18},${32 + rnd() * 12},${0.3 + rnd() * 0.3})`;
      g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 14 + rnd() * 26, 8 + rnd() * 14, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
  });
}

function waterTexture(): THREE.CanvasTexture {
  // air sungai malam: biru-hijau gelap bergradasi + riak horizontal
  return canvasTex(512, 256, (g, w, h) => {
    const grad = g.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "#0e2233");
    grad.addColorStop(0.5, "#122e3d");
    grad.addColorStop(1, "#0a1a26");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 90; i++) {
      const y = rnd() * h, x = rnd() * w, len = 20 + rnd() * 70;
      g.fillStyle = `rgba(${90 + rnd() * 60},${140 + rnd() * 50},${160 + rnd() * 40},${0.08 + rnd() * 0.16})`;
      g.fillRect(x, y, len, 1.5 + rnd() * 2);
    }
    for (let i = 0; i < 40; i++) {
      g.fillStyle = `rgba(180,210,220,${0.05 + rnd() * 0.1})`;
      g.fillRect(rnd() * w, rnd() * h, 30 + rnd() * 80, 1);
    }
  });
}

function barkTexture(): THREE.CanvasTexture {
  return canvasTex(256, 512, (g, w, h) => {
    g.fillStyle = "#4a3826";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 18) {
      g.fillStyle = "rgba(18,10,6,0.5)";
      g.fillRect(0, y, w, 4);
      g.fillStyle = "rgba(96,72,48,0.45)";
      g.fillRect(0, y + 4, w, 3);
    }
    for (let i = 0; i < 70; i++) {
      g.fillStyle = `rgba(20,12,6,${0.15 + rnd() * 0.3})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 6 + rnd() * 16);
    }
  });
}

function glowTexture(): THREE.CanvasTexture {
  // halo radial lembut untuk sprite cahaya (kunang-kunang / bulan / lentera)
  return canvasTex(256, 256, (g, w, h) => {
    const grad = g.createRadialGradient(w / 2, h / 2, 2, w / 2, h / 2, w / 2);
    grad.addColorStop(0, "rgba(255,255,255,0.9)");
    grad.addColorStop(0.35, "rgba(255,255,255,0.35)");
    grad.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
  });
}

// Diagram gelombang cahaya (adegan 7, TWIST): teks HARUS terbaca utuh —
// papan 3,2 m difoto dari ~7 m dengan noPush.
function diagramTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5a3a22";
    g.lineWidth = 10;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#2a2a2a";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 72px 'DejaVu Sans', sans-serif";
    g.fillText("TANPA PEMIMPIN", w / 2, 70);
    // baris atas: awal — titik-titik acak (fase berserak)
    g.font = "700 40px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#5a3a22";
    g.fillText("AWAL: ACAK", w / 2, 140);
    const r2 = mulberry32(77);
    for (let i = 0; i < 26; i++) {
      const x = 90 + i * 33;
      const y = 210 + (r2() - 0.5) * 90;
      g.fillStyle = i % 3 ? "#8a9a3a" : "#c8a83a";
      g.beginPath(); g.arc(x, y, 9, 0, Math.PI * 2); g.fill();
    }
    g.strokeStyle = "#8a6a42";
    g.lineWidth = 3;
    g.beginPath(); g.moveTo(70, 210); g.lineTo(w - 70, 210); g.stroke();
    // baris bawah: lama-lama — gelombang sinus rapi, titik sejajar
    g.fillStyle = "#5a3a22";
    g.fillText("LAMA-LAMA: SATU RITME", w / 2, 320);
    g.strokeStyle = "#2e6b34";
    g.lineWidth = 6;
    g.beginPath();
    for (let x = 70; x <= w - 70; x += 8) {
      const y = 420 + Math.sin((x - 70) / 884 * Math.PI * 4) * 55;
      if (x === 70) g.moveTo(x, y); else g.lineTo(x, y);
    }
    g.stroke();
    for (let i = 0; i < 13; i++) {
      const x = 90 + i * 68;
      const y = 420 + Math.sin((x - 70) / 884 * Math.PI * 4) * 55;
      g.fillStyle = "#7ac83a";
      g.beginPath(); g.arc(x, y, 12, 0, Math.PI * 2); g.fill();
      g.strokeStyle = "#2a2a2a"; g.lineWidth = 3;
      g.beginPath(); g.arc(x, y, 12, 0, Math.PI * 2); g.stroke();
    }
    // penutup papan
    g.fillStyle = "#c0353a";
    g.font = "900 52px 'DejaVu Sans', sans-serif";
    g.fillText("MENGIKUTI TETANGGA", w / 2, 550);
  });
}

// ---------------------------------------------------------------- characters
// PAK DARMA: nelayan tua — baju biru, kumis + rambut abu-abu, stout.
// Topi caping = kerucut 3D di grup karakter (bukan hat toon.ts).
// BIMO: pemuda — kaos hijau, rambut hitam pendek.
const DARMA_OUTFIT: Outfit = { jacket: "#3f6fb5", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#d8d0c0", moustache: "#d8d0c0", build: "stout" };
const BIMO_OUTFIT: Outfit = { jacket: "#4a7a3a", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#1a1512" };
const SEED: Record<string, number> = { darma: 7, bimo: 11 };
const KICKS: Kick[] = [
  [70.38, 0.6], // kata PTEROPTYX — momen twist (awal beat 7)
];

// ---------------------------------------------------------------- kunang-kunang
// Satu periode kedip = 36 frame (1,2 dtk): menyala ~40% siklus, padam sisanya.
const BLINK_PERIOD = 36;
const blinkShape = (p: number): number => {
  const x = p - Math.floor(p);
  if (x < 0.06) return x / 0.06;
  if (x < 0.42) return 1;
  if (x < 0.54) return 1 - (x - 0.42) / 0.12;
  return 0.1;
};

type FireflyField = {
  points: THREE.Points;
  offsets: Float32Array;
  baseCol: Float32Array;
  count: number;
};
function buildFireflies(
  cx: number, cy: number, cz: number, rx: number, ry: number, rz: number,
  count: number, size: number, seed: number, colA: [number, number, number], colB: [number, number, number],
): FireflyField {
  const r = mulberry32(seed);
  const pos = new Float32Array(count * 3);
  const col = new Float32Array(count * 3);
  const offsets = new Float32Array(count);
  const baseCol = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    // sebaran di dalam elipsoid kanopi (akar pangkat tiga supaya merata)
    const th = r() * Math.PI * 2, ph = Math.acos(2 * r() - 1), rr = Math.cbrt(r());
    pos[i * 3] = cx + rr * rx * Math.sin(ph) * Math.cos(th);
    pos[i * 3 + 1] = cy + rr * ry * Math.cos(ph);
    pos[i * 3 + 2] = cz + rr * rz * Math.sin(ph) * Math.sin(th);
    offsets[i] = r() * 0.5; // hanya dipakai saat transisi sinkronisasi (adegan 7)
    const m = r();
    baseCol[i * 3] = lerp(colA[0], colB[0], m);
    baseCol[i * 3 + 1] = lerp(colA[1], colB[1], m);
    baseCol[i * 3 + 2] = lerp(colA[2], colB[2], m);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
  // r2: map halo radial supaya titik kunang-kunang BULAT lembut, bukan
  // kotak piksel (r1: PointsMaterial tanpa map merender kotak).
  const mat = new THREE.PointsMaterial({
    size, vertexColors: true, transparent: true, map: glowTexture(),
    blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true,
  });
  const points = new THREE.Points(geo, mat);
  points.frustumCulled = false;
  return { points, offsets, baseCol, count };
}
function updateFireflies(fld: FireflyField, cycle: number, phaseOffset: number, syncU: number, amp: number) {
  const col = fld.points.geometry.getAttribute("color") as THREE.BufferAttribute;
  const arr = col.array as Float32Array;
  for (let i = 0; i < fld.count; i++) {
    const b = blinkShape(cycle + phaseOffset + fld.offsets[i] * (1 - syncU)) * amp;
    arr[i * 3] = fld.baseCol[i * 3] * b;
    arr[i * 3 + 1] = fld.baseCol[i * 3 + 1] * b;
    arr[i * 3 + 2] = fld.baseCol[i * 3 + 2] * b;
  }
  col.needsUpdate = true;
}

// ---------------------------------------------------------------- props
function buildBerembang(seed: number, scale = 1): { group: THREE.Group; canopy: [number, number, number] } {
  const g = new THREE.Group();
  const r = mulberry32(seed);
  const trunk = mesh(
    new THREE.CylinderGeometry(0.2, 0.32, 3.4, 10),
    new THREE.MeshStandardMaterial({ map: barkTexture(), roughness: 1 })
  );
  trunk.position.y = 1.7;
  g.add(trunk);
  // dahan menyebar dari puncak batang
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2 + seed * 0.4;
    const branch = mesh(new THREE.CylinderGeometry(0.05, 0.09, 1.9, 8), std(0x3d2c1e, 1));
    branch.position.set(Math.cos(a) * 0.75, 3.6, Math.sin(a) * 0.75);
    branch.rotation.order = "YXZ";
    branch.rotation.y = -a + Math.PI / 2;
    branch.rotation.x = 1.0;
    g.add(branch);
  }
  // kanopi: bola-bola hijau gelap (berembang rindang) — r2: hijau
  // diterangkan supaya kanopi terbaca sebagai daun, bukan void hitam
  const greens = [0x2a5230, 0x305c36, 0x224a2a, 0x38663e];
  const blobs: [number, number, number, number][] = [
    [0, 4.4, 0, 1.5], [-1.3, 3.9, 0.3, 1.05], [1.3, 4.0, -0.3, 1.1],
    [0.2, 5.1, 0.1, 0.95], [-0.5, 4.6, -0.8, 0.85], [0.6, 4.5, 0.9, 0.8],
    [-1.0, 4.9, -0.4, 0.7],
  ];
  blobs.forEach(([x, y, z, rad], i) => {
    const b = outlined(new THREE.SphereGeometry(rad, 18, 14), std(greens[(i + seed) % greens.length], 1), 1.03);
    b.position.set(x, y, z);
    g.add(b);
  });
  // akar bakau: kerucut miring keluar dari pangkal batang
  for (let i = 0; i < 7; i++) {
    const a = (i / 7) * Math.PI * 2 + r() * 0.5;
    const root = mesh(new THREE.ConeGeometry(0.11, 1.1, 8), std(0x4a3626, 1));
    root.position.set(Math.cos(a) * 0.55, 0.45, Math.sin(a) * 0.55);
    root.rotation.z = Math.cos(a) * 0.55;
    root.rotation.x = -Math.sin(a) * 0.55;
    g.add(root);
  }
  g.scale.setScalar(scale);
  return { group: g, canopy: [0, 4.3 * scale, 0] };
}

function buildSampan(): { group: THREE.Group; lantern: THREE.Group; lanternLight: THREE.PointLight } {
  const g = new THREE.Group();
  // lambung: kotak panjang + haluan/buritan kerucut
  const hull = outlined(new THREE.BoxGeometry(2.6, 0.34, 0.75), std(0x6b4a2f, 0.9), 1.03);
  hull.position.y = 0.18;
  g.add(hull);
  for (const s of [-1, 1]) {
    // haluan/buritan runcing — r2: 8 segmen (bukan 4) supaya tidak terbaca
    // sebagai piramida (r1 f1000/f2700: ujung sampan seperti limas cokelat)
    const tip = mesh(new THREE.ConeGeometry(0.32, 0.6, 8), std(0x5d4128, 0.9));
    tip.rotation.z = s * Math.PI / 2;
    tip.scale.set(1, 1, 0.45);
    tip.position.set(s * 1.55, 0.18, 0);
    g.add(tip);
  }
  // bibir sampan (gunwale) supaya lambung terbaca sebagai perahu, bukan peti
  for (const z of [-0.36, 0.36]) {
    const rail = mesh(new THREE.BoxGeometry(2.6, 0.07, 0.08), std(0x7a5238, 0.9));
    rail.position.set(0, 0.38, z);
    g.add(rail);
  }
  const inner = mesh(new THREE.BoxGeometry(2.3, 0.1, 0.6), std(0x4a2e18, 1));
  inner.position.y = 0.32;
  g.add(inner);
  for (const x of [-0.6, 0.5]) {
    const seat = mesh(new THREE.BoxGeometry(0.5, 0.06, 0.7), std(0x7a5238, 0.9));
    seat.position.set(x, 0.36, 0);
    g.add(seat);
  }
  // tiang lentera di buritan + lentera kuning hangat
  const pole = mesh(new THREE.CylinderGeometry(0.035, 0.045, 1.0, 8), std(0x4a2e18, 1));
  pole.position.set(-1.05, 0.85, 0);
  g.add(pole);
  const lantern = new THREE.Group();
  lantern.position.set(-1.05, 1.35, 0);
  const cage = outlined(new THREE.SphereGeometry(0.13, 12, 10), basic(0xffcf6a), 1.15);
  lantern.add(cage);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTexture(), color: 0xffc860, transparent: true, opacity: 0.55,
    blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  halo.scale.set(1.5, 1.5, 1);
  lantern.add(halo);
  g.add(lantern);
  const lanternLight = new THREE.PointLight(0xffc860, 6, 7, 2);
  lanternLight.position.set(-1.05, 1.35, 0);
  g.add(lanternLight);
  return { group: g, lantern, lanternLight };
}

function buildOar(): THREE.Group {
  const g = new THREE.Group();
  const shaft = mesh(new THREE.CylinderGeometry(0.035, 0.04, 1.7, 8), std(0x6b4a2f, 0.9));
  shaft.position.y = 0.85;
  g.add(shaft);
  const blade = mesh(new THREE.BoxGeometry(0.16, 0.55, 0.04), std(0x5d4128, 0.9));
  blade.position.y = 0.28;
  g.add(blade);
  return g;
}

function buildDiagram(): THREE.Group {
  const g = new THREE.Group();
  for (const x of [-1.75, 1.75]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 2.6, 10), std(0x5d4128));
    post.position.set(x, 1.3, -0.08);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(3.4, 2.15, 0.08), std(0x4a2e18));
  frame.position.set(0, 1.55, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(3.2, 2.0),
    new THREE.MeshStandardMaterial({ map: diagramTexture(), roughness: 0.85 })
  );
  board.position.set(0, 1.55, 0.05);
  g.add(board);
  return g;
}

// ---------------------------------------------------------------- dunia
function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  moon: THREE.Mesh;
  moonGlow: THREE.Sprite;
  mainGlow: THREE.Sprite;
  farGlow: THREE.Sprite;
  mainRefl: THREE.Mesh;
  farRefl: THREE.Mesh;
  sampan: THREE.Group;
  sampanLight: THREE.PointLight;
  oar: THREE.Group;
  diagram: THREE.Group;
  pairA: THREE.Sprite;
  pairB: THREE.Sprite;
  female: FireflyField;
  branch: FireflyField;
} {
  const root = new THREE.Group();
  // r2: cahaya dinaikkan — r1 dunia terlalu gelap (kanopi jadi void hitam,
  // kaki karakter + tanah tidak terbaca). Tetap malam, tapi terbaca.
  const hemi = new THREE.HemisphereLight(0x33455e, 0x141a12, 1.25);
  const sun = new THREE.DirectionalLight(0xbfd4ff, 1.05); // cahaya bulan
  sun.position.set(6, 8, 5);
  const amb = new THREE.AmbientLight(0x2a3444, 0.75);
  root.add(hemi, sun, amb);

  // tanah tepi sungai (lingkaran gelap) + air
  const groundTex = groundTexture();
  groundTex.wrapS = groundTex.wrapT = THREE.RepeatWrapping;
  groundTex.repeat.set(3, 3);
  const ground = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: groundTex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  root.add(ground);
  const waterTex = waterTexture();
  waterTex.wrapS = waterTex.wrapT = THREE.RepeatWrapping;
  waterTex.repeat.set(4, 1);
  const water = mesh(new THREE.PlaneGeometry(34, 3.5), new THREE.MeshStandardMaterial({ map: waterTex, roughness: 0.55, metalness: 0.1 }));
  water.rotation.x = -Math.PI / 2;
  water.position.set(0, 0.02, 0.25);
  root.add(water);

  // langit berbintang (titik di kubah, seeded)
  const starR = mulberry32(4242);
  const starCount = 320;
  const starPos = new Float32Array(starCount * 3);
  for (let i = 0; i < starCount; i++) {
    const th = starR() * Math.PI * 2, ph = starR() * Math.PI * 0.42;
    const rr = 26 + starR() * 8;
    starPos[i * 3] = rr * Math.sin(ph) * Math.cos(th);
    starPos[i * 3 + 1] = 3 + rr * Math.cos(ph) * 0.55;
    starPos[i * 3 + 2] = rr * Math.sin(ph) * Math.sin(th);
  }
  const starGeo = new THREE.BufferGeometry();
  starGeo.setAttribute("position", new THREE.BufferAttribute(starPos, 3));
  const stars = new THREE.Points(starGeo, new THREE.PointsMaterial({
    color: 0xdde8ff, size: 0.09, transparent: true, opacity: 0.85, fog: false,
  }));
  stars.frustumCulled = false;
  root.add(stars);

  // bulan purnama + halo — r3: pindah ke (11, 11, -14): dari posisi lama
  // (5,5, 7,5, -14) bulan selalu tertutup kanopi pohon seberang dari
  // semua sudut kamera tepi sungai (r1/r2 f780/f860 hanya halo terlihat)
  const moon = mesh(new THREE.CircleGeometry(1.25, 32), new THREE.MeshBasicMaterial({ color: 0xf2edd2, fog: false }));
  moon.position.set(11.0, 11.0, -14);
  root.add(moon);
  const moonGlow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTexture(), color: 0xfff2c8, transparent: true, opacity: 0.45,
    blending: THREE.AdditiveBlending, depthWrite: false, fog: false,
  }));
  moonGlow.position.set(11.0, 11.0, -14);
  moonGlow.scale.set(7, 7, 1);
  root.add(moonGlow);

  // pohon berembang utama + seberang + 2 siluet latar
  const main = buildBerembang(11, 1.0);
  main.group.position.set(-2.8, 0, 3.2);
  root.add(main.group);
  const far = buildBerembang(23, 1.15);
  far.group.position.set(3.8, 0, -3.8);
  root.add(far.group);
  for (const [x, z, s] of [[-8.5, -5.5, 1.2], [8.5, -6.0, 1.3], [-9.5, 5.0, 1.1]] as const) {
    const t = buildBerembang(31 + Math.round(x), s);
    t.group.position.set(x, 0, z);
    root.add(t.group);
  }
  // rumpun ilalang di tepi air (foreground / midground, seeded) — r2:
  // lewati x 0,2..1,6 supaya tidak ada ilalang yang menembus badan Bimo
  // di close-up adegan 10 (r1 f3420: kerucut gelap di depan torso Bimo)
  const reedR = mulberry32(99);
  for (let i = 0; i < 10; i++) {
    const x = -8 + reedR() * 16;
    if (x > 0.2 && x < 1.6) continue;
    const z = 2.1 + reedR() * 0.5;
    const reed = mesh(new THREE.ConeGeometry(0.14, 0.9 + reedR() * 0.5, 6), std(i % 2 ? 0x2a4a22 : 0x24401e, 1));
    reed.position.set(x, 0.45, z);
    reed.rotation.z = (reedR() - 0.5) * 0.3;
    root.add(reed);
  }

  // halo cahaya kunang-kunang di tiap kanopi (sprite menghadap kamera)
  const mkGlow = (x: number, y: number, z: number, s: number) => {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({
      map: glowTexture(), color: 0xb8ff4a, transparent: true, opacity: 0.3,
      blending: THREE.AdditiveBlending, depthWrite: false,
    }));
    sp.position.set(x, y, z);
    sp.scale.set(s, s, 1);
    root.add(sp);
    return sp;
  };
  const mainGlow = mkGlow(-2.8, 4.3, 3.2, 8);
  const farGlow = mkGlow(3.8, 4.5, -3.8, 7);

  // pantulan hijau kunang-kunang di air (di bawah tiap pohon)
  const mkRefl = (x: number, z: number, w: number) => {
    const m = mesh(new THREE.PlaneGeometry(w, 0.5), new THREE.MeshBasicMaterial({
      color: 0x9adf3a, transparent: true, opacity: 0.2, blending: THREE.AdditiveBlending, depthWrite: false,
    }));
    m.rotation.x = -Math.PI / 2;
    m.position.set(x, 0.035, z);
    root.add(m);
    return m;
  };
  const mainRefl = mkRefl(-2.8, 0.6, 4.5);
  const farRefl = mkRefl(3.8, -0.4, 4.0);

  // betina di bawah kanopi utama (membalas dari bawah, fase +0,5)
  const female = buildFireflies(-2.8, 0.65, 3.2, 1.7, 0.35, 1.7, 130, 0.13, 515, [0.75, 1.0, 0.35], [0.55, 0.9, 0.25]);
  root.add(female.points);
  // gugus serangga di dahan dekat (close-up adegan 5 shot 2)
  const branch = buildFireflies(-2.4, 3.4, 2.2, 0.9, 0.35, 0.5, 60, 0.2, 616, [0.9, 1.0, 0.4], [0.7, 1.0, 0.3]);
  root.add(branch.points);

  // sepasang kunang-kunang terang (adegan 8: betina menemukan jantan) —
  // r2: dipindah ke DEPAN kanopi (z 4,6/4,8 — r1 di z 3,0/3,4, tertutup
  // bola kanopi dari sudut kamera), diperbesar + lebih terang
  const mkPair = (x: number, y: number, z: number) => {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({
      map: glowTexture(), color: 0xd8ff5a, transparent: true, opacity: 0,
      blending: THREE.AdditiveBlending, depthWrite: false,
    }));
    sp.position.set(x, y, z);
    sp.scale.set(1.8, 1.8, 1);
    root.add(sp);
    return sp;
  };
  const pairA = mkPair(-2.2, 4.2, 4.6);
  const pairB = mkPair(-1.7, 3.9, 4.8);

  const sampanBuilt = buildSampan();
  root.add(sampanBuilt.group);
  const oar = buildOar();
  root.add(oar);
  const diagram = buildDiagram();
  diagram.position.set(0.3, 0, 1.8);
  root.add(diagram);

  return {
    root, hemi, sun, amb, moon, moonGlow, mainGlow, farGlow, mainRefl, farRefl,
    sampan: sampanBuilt.group, sampanLight: sampanBuilt.lanternLight, oar, diagram,
    pairA, pairB, female, branch,
  };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x0a1424);
  private darma: RianChar;
  private bimo: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private mainFlies: FireflyField;
  private farFlies: FireflyField;

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);

    // kunang-kunang kanopi: 520 titik pohon utama, 420 titik pohon seberang
    this.mainFlies = buildFireflies(-2.8, 4.3, 3.2, 2.3, 1.15, 2.3, 520, 0.16, 2026, [0.85, 1.0, 0.35], [0.6, 0.95, 0.25]);
    this.farFlies = buildFireflies(3.8, 4.5, -3.8, 2.5, 1.2, 2.5, 420, 0.16, 2027, [0.85, 1.0, 0.35], [0.6, 0.95, 0.25]);
    root.add(this.mainFlies.points, this.farFlies.points);

    this.darma = new RianChar(DARMA_OUTFIT, 7);
    this.bimo = new RianChar(BIMO_OUTFIT, 11);
    root.add(this.darma.group, this.bimo.group);

    // topi caping Pak Darma: kerucut jerami + tepian — anak dari grup
    // karakter, jadi ikut bergerak dan ikut menghadap kamera (simetris).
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
    this.darma.group.add(caping);
    void TOTAL;
    void SCENE_FRAMES;
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "darma": return this.darma;
      case "bimo": return this.bimo;
      default: return null;
    }
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;

    // ---- kunang-kunang: jam global, fase sama per pohon ----
    const cycle = f / BLINK_PERIOD;
    // amplitudo per adegan: S1 pohon menyala bertahap (u 0,2->0,5);
    // S4 bulan purnama -> meredup 0,35; S9 0,9; S10 0,8; lain 1.
    let amp = 1;
    if (sceneId === 1) amp = smooth((u - 0.2) / 0.3);
    else if (sceneId === 4) amp = 0.35;
    else if (sceneId === 9) amp = 0.9;
    else if (sceneId === 10) amp = 0.8;
    // offset fase pohon seberang: S3 = 0,5 ("lagu sendiri"); S7 menyatu
    // 0,5 -> 0 sepanjang adegan (twist); adegan lain 0,35 (tidak bersamaan).
    let farOffset = 0.35;
    let syncU = 1;
    if (sceneId === 3) farOffset = 0.5;
    else if (sceneId === 7) { farOffset = lerp(0.5, 0, smooth(u)); syncU = smooth(u); }
    updateFireflies(this.mainFlies, cycle, 0, 1, amp);
    updateFireflies(this.farFlies, cycle, farOffset, syncU, amp);
    // betina membalas dari bawah (fase +0,5), terlihat adegan 6 + 8
    const femaleAmp = sceneId === 6 || sceneId === 8 ? amp : 0;
    this.dunia.female.points.visible = femaleAmp > 0;
    if (femaleAmp > 0) updateFireflies(this.dunia.female, cycle, 0.5, 1, femaleAmp);
    updateFireflies(this.dunia.branch, cycle, 0, 1, amp);
    // halo + pantulan mengikuti kecerahan global tiap pohon
    const bMain = blinkShape(cycle) * amp;
    const bFar = blinkShape(cycle + farOffset) * amp;
    this.dunia.mainGlow.material.opacity = 0.12 + 0.5 * bMain;
    this.dunia.farGlow.material.opacity = 0.12 + 0.5 * bFar;
    (this.dunia.mainRefl.material as THREE.MeshBasicMaterial).opacity = 0.32 * bMain;
    (this.dunia.farRefl.material as THREE.MeshBasicMaterial).opacity = 0.32 * bFar;
    // bulan lebih besar + halo lebih kuat di adegan 4
    const moonBoost = sceneId === 4 ? 1.18 : 1;
    this.dunia.moon.scale.setScalar(moonBoost);
    (this.dunia.moonGlow.material as THREE.SpriteMaterial).opacity = sceneId === 4 ? 0.75 : 0.45;
    // sepasang kunang-kunang terang hanya di adegan 8
    const pairOn = sceneId === 8;
    this.dunia.pairA.visible = pairOn;
    this.dunia.pairB.visible = pairOn;
    if (pairOn) {
      const pb = 0.7 + 0.3 * blinkShape(cycle);
      (this.dunia.pairA.material as THREE.SpriteMaterial).opacity = pb;
      (this.dunia.pairB.material as THREE.SpriteMaterial).opacity = 0.7 + 0.3 * blinkShape(cycle + 0.5);
    }

    // ---- kamera Rian: driveCam DULU, baru karakter faceCamera ----
    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));
    driveCam(cam, plan, t, f, KICKS);

    // ---- karakter ----
    for (const c of [this.darma, this.bimo]) c.group.visible = false;
    // posisi sampan mengikuti Bimo di adegan 5 (mendekat 2,4 -> 0,8) dan 9
    let sampanX = 1.2;
    let sampanZ = 1.2;
    if (sceneId === 5) sampanX = lerp(2.4, 0.8, smooth(clamp01(u / 0.85)));
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      let x = spec.x;
      let y = spec.y ?? 0;
      const z = spec.z ?? -0.15;
      if (spec.key === "bimo" && (sceneId === 5 || sceneId === 9)) {
        x = sampanX;
        y = 0.28; // berdiri di dalam sampan (lambung menutupi kaki)
      }
      c.group.position.set(x, y, z);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY;
      c.faceCamera(cam.position);
      // dayung Bimo mengikuti posisi sampan
      if (spec.key === "bimo" && sceneId === 5) {
        this.dunia.oar.visible = true;
        this.dunia.oar.position.set(x + 0.55, 0.35, z + 0.35);
        // pose-to-pose (bukan sinus): dayung mencelup di 30% pertama shot,
        // tahan; arah berbalik tiap shot
        const e = smooth(clamp01(lu / 0.3));
        const a0 = shotIdx % 2 ? 0.5 : -0.5;
        const a1 = shotIdx % 2 ? -0.5 : 0.5;
        this.dunia.oar.rotation.x = lerp(a0, a1, e);
        this.dunia.oar.rotation.z = 0.35;
      }
    }
    if (sceneId !== 5) this.dunia.oar.visible = false;

    // ---- props ----
    const sampanOn = scene.prop === "sampan";
    this.dunia.sampan.visible = sampanOn;
    if (sampanOn) {
      this.dunia.sampan.position.set(sampanX, 0, sampanZ);
      // sampan bergoyang pelan di air — hanya translasi kecil, bukan sway karakter
      this.dunia.sampan.position.y = 0.02 * Math.sin(f * 0.05);
      this.dunia.sampan.rotation.z = 0.02 * Math.sin(f * 0.05);
    }
    this.dunia.diagram.visible = scene.prop === "diagram";
  }
}
