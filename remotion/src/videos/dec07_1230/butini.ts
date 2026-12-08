// Dec07_1230 — Jalan desa dengan tiang listrik + kabel, sawah di latar:
// jalan tanah + tiang beton + DUA kabel (atas y 5,35, bawah y 4,85),
// 3 burung pipit bertengger di kabel atas, rumah desa + papan
// "JALAN DESA / DESA SUKAMAJU", diagram SAMA-vs-BEDA TEGANGAN
// (adegan 6-7), papan "AWAS! TEGANGAN TINGGI" (adegan 8), pohon
// kelapa + pisang, pagar bambu, bedeng bunga (id 16), RUMPUT HELAI
// (bilah individu ramping — BUKAN kerucut hijau; padi + rumput liar).
// Gaya hibrida 2 Des: karakter flat RianChar; lingkungan bertekstur
// (tanah, kayu, plester bata) + depth fg/mg/bg; cahaya sore keemasan
// -> siang terik -> senja keemasan, berubah per babak.
// Seeded PRNG mulberry32 (seed 20261207) — JANGAN pakai Math.random()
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
const rnd = mulberry32(20261207);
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

function dirtTexture(): THREE.CanvasTexture {
  // jalan tanah desa: cokelat muda + kerikil + jejak roda
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#8a6a42";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 120; i++) {
      const x = rnd() * w, y = rnd() * h, r = 8 + rnd() * 30;
      g.fillStyle = `rgba(${120 + rnd() * 40},${90 + rnd() * 30},${55 + rnd() * 20},${0.15 + rnd() * 0.2})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 500; i++) {
      g.fillStyle = `rgba(${70 + rnd() * 60},${55 + rnd() * 45},${35 + rnd() * 25},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 2 + rnd() * 4);
    }
    // dua jejak roda membujur
    for (const x of [w * 0.3, w * 0.7]) {
      g.fillStyle = "rgba(90,65,35,0.35)";
      g.fillRect(x - 18, 0, 36, h);
    }
  });
}

function paddyTexture(): THREE.CanvasTexture {
  // sawah: hijau terang jenuh + alur air bening antar bedeng
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#4f9a38";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 100; i++) {
      const x = rnd() * w, y = rnd() * h, r = 12 + rnd() * 40;
      g.fillStyle = `rgba(${60 + rnd() * 30},${150 + rnd() * 40},${45 + rnd() * 20},${0.2 + rnd() * 0.25})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let y = 0; y < h; y += 64) {
      g.fillStyle = "rgba(140,190,210,0.35)";
      g.fillRect(0, y, w, 10);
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

function plasterTexture(): THREE.CanvasTexture {
  // dinding rumah desa: plester krem + corak BATU BATA (ATURAN 1 Des id 4)
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#d8cbb0";
    g.fillRect(0, 0, w, h);
    const rb = mulberry32(20261209);
    for (let y = 0; y < h; y += 32) {
      const off = (y / 32) % 2 ? 32 : 0;
      for (let x = -64; x < w; x += 64) {
        g.fillStyle = `rgba(${170 + rb() * 30},${115 + rb() * 25},${75 + rb() * 20},${0.10 + rb() * 0.08})`;
        g.fillRect(x + off + 2, y + 2, 60, 28);
      }
      g.fillStyle = "rgba(120,80,50,0.4)";
      g.fillRect(0, y, w, 3);
      for (let x = -64; x < w; x += 64) {
        g.fillRect(x + off, y, 3, 32);
      }
    }
    for (let i = 0; i < 40; i++) {
      const x = rnd() * w, y = rnd() * h, r = 16 + rnd() * 50;
      g.fillStyle = `rgba(${150 + rnd() * 30},${130 + rnd() * 25},${95 + rnd() * 20},${0.08 + rnd() * 0.1})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.7, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    const grad = g.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "rgba(255,244,220,0.10)");
    grad.addColorStop(1, "rgba(60,40,20,0.20)");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
  });
}

function roofTexture(): THREE.CanvasTexture {
  // genteng merah terakota (palet RibutApaSih) — ATURAN 1 Des id 4 + id 8
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#b84a28";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 32) {
      for (let x = 0; x < w; x += 32) {
        g.fillStyle = `rgba(${205 + rnd() * 35},${95 + rnd() * 25},${45 + rnd() * 15},0.6)`;
        g.beginPath();
        g.arc(x + 16, y + 16, 14, 0, Math.PI * 2);
        g.fill();
        g.fillStyle = "rgba(255,220,170,0.35)";
        g.beginPath();
        g.arc(x + 12, y + 11, 5, 0, Math.PI * 2);
        g.fill();
      }
      g.fillStyle = "rgba(70,25,12,0.55)";
      g.fillRect(0, y + 28, w, 4);
    }
  });
}

// Papan nama jalan (aturan TEKS JELAS): teks putih tebal, harus TERBACA
// di shot wide adegan 1.
function signTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 384, (g, w, h) => {
    g.fillStyle = "#b03a2a";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 8;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 96px 'DejaVu Sans', sans-serif";
    g.fillText("JALAN DESA", w / 2, 118);
    g.font = "700 54px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffd21f";
    g.fillText("DESA SUKAMAJU", w / 2, 248);
    g.font = "700 40px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffffff";
    g.fillText("SELAMAT DATANG", w / 2, 328);
  });
}

// Papan diagram TWIST (adegan 6-7): harus TERBACA UTUH di shot lebar.
// "SATU KABEL — KEDUA KAKI SAMA TEGANGAN → AMAN" vs
// "DUA KABEL — BEDA TEGANGAN → BAHAYA".
function diagramTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#fdf6d8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#3d5a2e";
    g.lineWidth = 10;
    g.strokeRect(12, 12, w - 24, h - 24);
    g.fillStyle = "#1a5a8a";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 84px 'DejaVu Sans', sans-serif";
    g.fillText("SATU KABEL", w / 2, 90);
    g.font = "900 68px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#2e5a2e";
    g.fillText("KEDUA KAKI SAMA", w / 2, 185);
    g.font = "900 76px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#2e7a2e";
    g.fillText("TEGANGAN = AMAN", w / 2, 275);
    g.fillStyle = "#b03a2a";
    g.fillRect(60, 330, w - 120, 6);
    g.font = "900 84px 'DejaVu Sans', sans-serif";
    g.fillText("DUA KABEL", w / 2, 395);
    g.font = "900 68px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#7a2e2e";
    g.fillText("BEDA TEGANGAN", w / 2, 485);
    g.font = "900 76px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#b03a2a";
    g.fillText("= BAHAYA", w / 2, 575);
  });
}

// Papan bahaya (adegan 8): harus TERBACA UTUH di shot lebar.
// "AWAS! TEGANGAN TINGGI" + petir kuning.
function bahayaTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#ffd21f";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#1a1a1a";
    g.lineWidth = 12;
    g.strokeRect(14, 14, w - 28, h - 28);
    // petir kuning di atas teks
    g.fillStyle = "#b03a2a";
    g.beginPath();
    g.moveTo(w / 2 + 40, 60);
    g.lineTo(w / 2 - 50, 210);
    g.lineTo(w / 2 + 10, 210);
    g.lineTo(w / 2 - 40, 330);
    g.lineTo(w / 2 + 70, 170);
    g.lineTo(w / 2 + 5, 170);
    g.closePath();
    g.fill();
    g.fillStyle = "#1a1a1a";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 110px 'DejaVu Sans', sans-serif";
    g.fillText("AWAS!", w / 2, 420);
    g.font = "900 72px 'DejaVu Sans', sans-serif";
    g.fillText("TEGANGAN TINGGI", w / 2, 530);
  });
}

// ---------------------------------------------------------------- karakter
// BAGAS: anak 9 thn, kaos kuning + celana pendek biru, skala 0,75.
// ATURAN 1 Des id 12: motif kancing putih di kaos.
// PAK SLAMET: 60 thn, tukang listrik desa / pensiunan PLN, kemeja biru
// dongker lengan panjang digulung, celana cokelat, kumis tipis, rambut
// beruban. ATURAN 1 Des id 12: motif kancing putih di kemeja.
const BAGAS_OUTFIT: Outfit = { jacket: "#e8b83a", pants: "#33507a", boots: "#4a3426", hat: "hair", hair: "#1a1512", build: "kid", buttons: "#f2f2f2" };
const SLAMET_OUTFIT: Outfit = { jacket: "#2e4a7a", pants: "#6b4a2a", boots: "#3a2a1a", hat: "hair", hair: "#8a8a8a", moustache: "#8a8a8a", build: "stout", buttons: "#f2f2f2" };
const SEED: Record<string, number> = { bagas: 5, slamet: 9 };
const KICKS: Kick[] = [];

// ---------------------------------------------------------------- kabel
// Kabel atas y 5,35 (burung bertengger), kabel bawah y 4,85; tiang di
// x -5,5 dan +5,5, z -2,5. Lendutan kecil 0,06 di tengah bentang.
const CABLE_Z = -2.5;
const CABLE_TOP = 5.35;
const CABLE_LOW = 4.85;
function cableY(x: number, base: number, sag = 0.06): number {
  if (x < -5.5 || x > 5.5) return base - sag * 0.4;
  return base - sag * Math.sin((Math.PI * (x + 5.5)) / 11);
}
function buildCable(baseY: number): THREE.Group {
  const g = new THREE.Group();
  const pts: THREE.Vector3[] = [];
  for (let x = -14; x <= 14; x += 2) pts.push(new THREE.Vector3(x, cableY(x, baseY), CABLE_Z));
  const curve = new THREE.CatmullRomCurve3(pts);
  const tube = mesh(
    new THREE.TubeGeometry(curve, 64, 0.025, 6, false),
    new THREE.MeshStandardMaterial({ color: 0x2a2a2a, roughness: 0.6, metalness: 0.4 })
  );
  g.add(tube);
  return g;
}

function buildPole(x: number): THREE.Group {
  // tiang listrik beton + palang + isolator (bentuk asli: tiang lurus,
  // palang melintang, isolator keramik di ujung palang).
  const g = new THREE.Group();
  const pole = mesh(new THREE.CylinderGeometry(0.13, 0.18, 6.2, 12), std(0x9a9a92, 0.9));
  pole.position.y = 3.1;
  g.add(pole);
  // palang atas (kabel atas) + palang bawah (kabel bawah)
  for (const y of [5.5, 5.0]) {
    const arm = mesh(new THREE.BoxGeometry(0.12, 0.12, 1.4), std(0x6a5a42, 0.9));
    arm.position.set(0, y, CABLE_Z);
    g.add(arm);
    for (const z of [CABLE_Z - 0.6, CABLE_Z + 0.6]) {
      const ins = mesh(new THREE.CylinderGeometry(0.05, 0.07, 0.16, 10), std(0x7a3a2a, 0.7));
      ins.position.set(0, y + 0.12, z);
      g.add(ins);
    }
  }
  // pelat nomor tiang (teks disengaja, kecil)
  const plate = mesh(new THREE.BoxGeometry(0.3, 0.4, 0.02), std(0xd8d8d0, 0.8));
  plate.position.set(0, 2.2, 0.19);
  g.add(plate);
  g.position.set(x, 0, CABLE_Z);
  return g;
}

// ---------------------------------------------------------------- burung pipit
// Burung kecil 2D-ish di dunia 3D: badan + kepala + paruh + ekor +
// kaki kurus mencengkeram kabel + sayap (mengepak saat terbang).
// Asal grup di kaki (titik cengkeram kabel).
export type Bird = {
  group: THREE.Group; head: THREE.Group;
  wingL: THREE.Mesh; wingR: THREE.Mesh;
  phase: number; homeX: number;
};
function buildBird(seed: number): Bird {
  const g = new THREE.Group();
  const r = mulberry32(seed);
  const bodyCol = r() > 0.5 ? 0x6a5a4a : 0x7a6a55;
  const body = mesh(new THREE.SphereGeometry(0.09, 12, 10), std(bodyCol, 0.9));
  body.scale.set(1, 0.85, 1.45);
  body.position.y = 0.1;
  g.add(body);
  const belly = mesh(new THREE.SphereGeometry(0.07, 10, 8), std(0xd8c8a8, 0.9));
  belly.scale.set(0.9, 0.7, 1.2);
  belly.position.set(0, 0.07, 0.03);
  g.add(belly);
  const head = new THREE.Group();
  head.position.set(0, 0.19, 0.09);
  const skull = mesh(new THREE.SphereGeometry(0.055, 12, 10), std(bodyCol, 0.9));
  head.add(skull);
  const beak = mesh(new THREE.ConeGeometry(0.018, 0.06, 8), std(0xe8a83a, 0.8));
  beak.rotation.x = Math.PI / 2;
  beak.position.set(0, -0.01, 0.08);
  head.add(beak);
  for (const s of [-1, 1]) {
    const eye = mesh(new THREE.SphereGeometry(0.012, 8, 6), basic(0x111111));
    eye.position.set(s * 0.045, 0.015, 0.035);
    head.add(eye);
  }
  g.add(head);
  // ekor menjuntai ke belakang-atas
  const tail = mesh(new THREE.BoxGeometry(0.05, 0.015, 0.16), std(0x4a3a2a, 0.9));
  tail.position.set(0, 0.1, -0.16);
  tail.rotation.x = 0.5;
  g.add(tail);
  // kaki kurus mencengkeram kabel
  for (const s of [-1, 1]) {
    const leg = mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.05, 6), std(0xc8a83a, 0.9));
    leg.position.set(s * 0.025, 0.025, 0);
    g.add(leg);
  }
  // sayap (terlipat saat bertengger, mengepak saat terbang)
  const wingGeo = new THREE.BoxGeometry(0.015, 0.09, 0.14);
  const wingL = mesh(wingGeo, std(bodyCol, 0.9));
  wingL.position.set(-0.095, 0.12, 0);
  g.add(wingL);
  const wingR = mesh(wingGeo, std(bodyCol, 0.9));
  wingR.position.set(0.095, 0.12, 0);
  g.add(wingR);
  return { group: g, head, wingL, wingR, phase: seed * 1.3, homeX: 0 };
}

// ---------------------------------------------------------------- props
function buildSign(): THREE.Group {
  const g = new THREE.Group();
  for (const x of [-0.9, 0.9]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 2.4, 10), std(0x5d4128));
    post.position.set(x, 1.2, -0.1);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(2.1, 0.88, 0.08), std(0x4a2e18));
  frame.position.set(0, 1.85, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(2.0, 0.75),
    new THREE.MeshStandardMaterial({ map: signTexture(), roughness: 0.85 })
  );
  board.position.set(0, 1.85, 0.05);
  g.add(board);
  return g;
}

function buildBoard(tex: THREE.CanvasTexture): THREE.Group {
  // papan diagram/bahaya (adegan 6-8): 3,4 x 2,0 m, menghadap kamera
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
    new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 })
  );
  board.position.set(0, 1.6, 0.06);
  g.add(board);
  return g;
}

function buildCoconutTree(seed: number): THREE.Group {
  const g = new THREE.Group();
  const fronds: { mesh: THREE.Object3D; baseRx: number; phase: number }[] = [];
  g.userData.fronds = fronds;
  const trunk = mesh(new THREE.CylinderGeometry(0.14, 0.22, 4.2, 10), std(0x6a4a2e, 1));
  trunk.position.y = 2.1;
  trunk.rotation.z = 0.06;
  g.add(trunk);
  // pelepah kelapa rimbun (2 lapis: 8 luar + 4 dalam), hijau terang jenuh
  const leafGreens = [0x4fae3a, 0x3f9a2e];
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2 + seed;
    const frond = outlined(new THREE.SphereGeometry(1, 12, 8), std(leafGreens[i % 2], 0.9), 1.03);
    frond.scale.set(0.32, 0.06, 1.35);
    frond.position.set(Math.cos(a) * 0.95, 4.25 - (i % 2) * 0.12, Math.sin(a) * 0.95);
    frond.rotation.y = -a;
    frond.rotation.x = 0.42;
    g.add(frond);
    const rib = mesh(new THREE.BoxGeometry(0.05, 0.02, 2.5), std(0x2f5a24, 0.9));
    rib.position.set(Math.cos(a) * 0.95, 4.27 - (i % 2) * 0.12, Math.sin(a) * 0.95);
    rib.rotation.y = -a;
    rib.rotation.x = 0.42;
    g.add(rib);
    fronds.push({ mesh: frond, baseRx: 0.42, phase: seed + i * 1.7 });
    fronds.push({ mesh: rib, baseRx: 0.42, phase: seed + i * 1.7 });
  }
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2 + seed + 0.4;
    const frond = outlined(new THREE.SphereGeometry(1, 12, 8), std(leafGreens[(i + 1) % 2], 0.9), 1.03);
    frond.scale.set(0.3, 0.06, 1.2);
    frond.position.set(Math.cos(a) * 0.6, 4.55, Math.sin(a) * 0.6);
    frond.rotation.y = -a;
    frond.rotation.x = 0.15;
    g.add(frond);
    const rib = mesh(new THREE.BoxGeometry(0.05, 0.02, 2.2), std(0x2f5a24, 0.9));
    rib.position.set(Math.cos(a) * 0.6, 4.57, Math.sin(a) * 0.6);
    rib.rotation.y = -a;
    rib.rotation.x = 0.15;
    g.add(rib);
    fronds.push({ mesh: frond, baseRx: 0.15, phase: seed + i * 2.3 });
    fronds.push({ mesh: rib, baseRx: 0.15, phase: seed + i * 2.3 });
  }
  // ATURAN 1 Des id 14: kelapa LONJONG seperti buah asli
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
  const fronds: { mesh: THREE.Object3D; baseRx: number; phase: number }[] = [];
  g.userData.fronds = fronds;
  const trunk = mesh(new THREE.CylinderGeometry(0.16, 0.2, 2.2, 10), std(0x7a9a4a, 0.9));
  trunk.position.y = 1.1;
  g.add(trunk);
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    const leaf = outlined(new THREE.SphereGeometry(1, 14, 10), std(i % 2 ? 0x4aa832 : 0x58b53e, 0.85), 1.03);
    leaf.scale.set(0.42, 0.05, 1.55);
    leaf.position.set(Math.cos(a) * 1.0, 2.4, Math.sin(a) * 1.0);
    leaf.rotation.y = -a;
    leaf.rotation.x = 0.5;
    g.add(leaf);
    const rib = mesh(new THREE.BoxGeometry(0.06, 0.02, 2.9), std(0x2f5a24, 0.9));
    rib.position.set(Math.cos(a) * 1.0, 2.42, Math.sin(a) * 1.0);
    rib.rotation.y = -a;
    rib.rotation.x = 0.5;
    g.add(rib);
    fronds.push({ mesh: leaf, baseRx: 0.5, phase: i * 2.1 });
    fronds.push({ mesh: rib, baseRx: 0.5, phase: i * 2.1 });
  }
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2 + 0.5;
    const leaf = outlined(new THREE.SphereGeometry(1, 14, 10), std(0x58b53e, 0.85), 1.03);
    leaf.scale.set(0.38, 0.05, 1.35);
    leaf.position.set(Math.cos(a) * 0.6, 2.75, Math.sin(a) * 0.6);
    leaf.rotation.y = -a;
    leaf.rotation.x = 0.2;
    g.add(leaf);
    const rib = mesh(new THREE.BoxGeometry(0.05, 0.02, 2.5), std(0x2f5a24, 0.9));
    rib.position.set(Math.cos(a) * 0.6, 2.77, Math.sin(a) * 0.6);
    rib.rotation.y = -a;
    rib.rotation.x = 0.2;
    g.add(rib);
    fronds.push({ mesh: leaf, baseRx: 0.2, phase: i * 2.7 });
    fronds.push({ mesh: rib, baseRx: 0.2, phase: i * 2.7 });
  }
  // ATURAN 1 Des id 14: tandan pisang melengkung seperti pisang asli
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

function buildFence(x: number, z0: number, z1: number, rotY: number): THREE.Group {
  const g = new THREE.Group();
  const len = Math.abs(z1 - z0);
  const n = Math.max(2, Math.round(len / 1.2));
  for (let i = 0; i <= n; i++) {
    const post = mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.1, 8), std(0x9a7a42, 0.95));
    post.position.set(0, 0.55, -len / 2 + (i * len) / n);
    g.add(post);
    // ATURAN 1 Des id 7: ruas bambu FISIK — cincin di tiap tiang
    for (const ry of [0.3, 0.8]) {
      const ring = mesh(new THREE.TorusGeometry(0.058, 0.012, 6, 12), std(0x6a4a1e, 0.9));
      ring.rotation.x = Math.PI / 2;
      ring.position.set(0, ry, -len / 2 + (i * len) / n);
      g.add(ring);
    }
  }
  for (const y of [0.45, 0.9]) {
    const rail = mesh(new THREE.CylinderGeometry(0.035, 0.035, len, 8), std(0xb08a4a, 0.95));
    rail.rotation.x = Math.PI / 2;
    rail.position.set(0, y, 0);
    g.add(rail);
  }
  g.position.set(x, 0, (z0 + z1) / 2);
  g.rotation.y = rotY;
  return g;
}

// ATURAN 1 Des id 16: bedeng bunga — gundukan tanah + bunga warna-warni
const FLOWER_COLS = [0xe85a7a, 0xffd21f, 0xffffff, 0xe87a3a, 0xd23a2a, 0x9a5ac8];
type FlowerRef = { group: THREE.Group; baseRz: number; phase: number };
function buildFlowerBed(cx: number, cz: number, seed: number): { group: THREE.Group; refs: FlowerRef[] } {
  const g = new THREE.Group();
  const refs: FlowerRef[] = [];
  const r = mulberry32(seed);
  const soil = mesh(new THREE.BoxGeometry(1.7, 0.12, 0.8), std(0x4a3220, 1));
  soil.position.set(0, 0.06, 0);
  g.add(soil);
  for (let i = 0; i < 7; i++) {
    const fx = (r() - 0.5) * 1.4;
    const fz = (r() - 0.5) * 0.55;
    const h = 0.3 + r() * 0.14;
    const col = FLOWER_COLS[i % FLOWER_COLS.length];
    const f = new THREE.Group();
    f.position.set(fx, 0.1, fz);
    const stem = mesh(new THREE.CylinderGeometry(0.018, 0.024, h, 6), std(0x3f8a2e, 0.9));
    stem.position.y = h / 2;
    f.add(stem);
    const leaf = mesh(new THREE.SphereGeometry(0.07, 8, 6), std(0x4a9a34, 0.9));
    leaf.scale.set(1.6, 0.25, 0.8);
    leaf.position.set(0.07, h * 0.55, 0);
    leaf.rotation.z = -0.4;
    f.add(leaf);
    const bloom = new THREE.Group();
    bloom.position.y = h + 0.02;
    for (let k = 0; k < 5; k++) {
      const pa = (k / 5) * Math.PI * 2;
      const petal = mesh(new THREE.SphereGeometry(0.05, 8, 6), std(col, 0.8));
      petal.scale.set(1, 0.55, 1);
      petal.position.set(Math.cos(pa) * 0.06, 0, Math.sin(pa) * 0.06);
      bloom.add(petal);
    }
    const center = mesh(new THREE.SphereGeometry(0.045, 8, 6), std(col === 0xffd21f ? 0xe87a3a : 0xffd21f, 0.8));
    center.position.y = 0.015;
    bloom.add(center);
    f.add(bloom);
    g.add(f);
    refs.push({ group: f, baseRz: 0, phase: cx + cz + i * 1.3 });
  }
  g.position.set(cx, 0, cz);
  return { group: g, refs };
}

// RUMPUT HELAI: bilah individu ramping (BUKAN kerucut hijau) —
// geometri bidang meruncing ke ujung + sedikit melengkung, DoubleSide.
// Dipakai InstancedMesh supaya ratusan helai tetap murah.
function bladeGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(0.09, 1, 1, 3);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i) + 0.5; // 0..1 dari pangkal ke ujung
    pos.setX(i, pos.getX(i) * (1 - y * 0.85));
    pos.setZ(i, pos.getZ(i) + y * y * 0.14);
  }
  geo.computeVertexNormals();
  return geo;
}
const BLADE_GEO = bladeGeometry();
const BLADE_MAT = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, side: THREE.DoubleSide });
type BladeSeed = { x: number; z: number; h: number; ry: number; tilt: number; phase: number; mat: number };
function buildBlades(seeds: BladeSeed[]): THREE.InstancedMesh {
  const m = new THREE.InstancedMesh(BLADE_GEO, BLADE_MAT, seeds.length);
  const dummy = new THREE.Object3D();
  seeds.forEach((s, i) => {
    dummy.position.set(s.x, s.h / 2, s.z);
    dummy.rotation.set(s.tilt, s.ry, 0);
    dummy.scale.set(1, s.h, 1);
    dummy.updateMatrix();
    m.setMatrixAt(i, dummy.matrix);
    m.setColorAt(i, new THREE.Color(i % 2 ? 0x58b53e : 0x4fae3a));
  });
  m.instanceMatrix.needsUpdate = true;
  if (m.instanceColor) m.instanceColor.needsUpdate = true;
  return m;
}

function buildHouse(x: number, z: number, rotY: number): THREE.Group {
  // rumah desa sederhana: dinding plester bata + atap genteng + pintu + jendela
  const g = new THREE.Group();
  const wall = mesh(new THREE.BoxGeometry(5.0, 3.0, 4.0), new THREE.MeshStandardMaterial({ map: plasterTexture(), roughness: 0.95 }));
  wall.position.y = 1.5;
  g.add(wall);
  const door = mesh(new THREE.BoxGeometry(1.0, 2.1, 0.08), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 }));
  door.position.set(-1.2, 1.05, 2.02);
  g.add(door);
  const winFrame = mesh(new THREE.BoxGeometry(1.2, 1.2, 0.08), std(0x6a4a2a, 0.9));
  winFrame.position.set(1.2, 1.7, 2.0);
  g.add(winFrame);
  const glass = mesh(new THREE.PlaneGeometry(1.0, 1.0), new THREE.MeshStandardMaterial({ color: 0x9fb8c8, roughness: 0.12, metalness: 0.1 }));
  glass.position.set(1.2, 1.7, 2.05);
  g.add(glass);
  const roofMat = new THREE.MeshStandardMaterial({ map: roofTexture(), roughness: 0.95 });
  for (const s of [-1, 1]) {
    const slab = mesh(new THREE.BoxGeometry(5.8, 0.12, 2.6), roofMat);
    slab.position.set(0, 3.5, s * 1.05);
    slab.rotation.x = s * 0.42;
    g.add(slab);
  }
  const ridge = mesh(new THREE.BoxGeometry(5.8, 0.14, 0.24), std(0x8a3a20));
  ridge.position.set(0, 3.9, 0);
  g.add(ridge);
  g.position.set(x, 0, z);
  g.rotation.y = rotY;
  return g;
}

// ---------------------------------------------------------------- dunia
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
};
const LIGHTS: Record<string, LightParams> = {
  // sore keemasan (S1-4, S8-9): langit jingga hangat, matahari rendah
  sore: { bg: 0xe9b96f, hemi: 0xffe0b0, hemiGround: 0x5a6a3a, hemiInt: 1.1, sun: 0xffb85a, sunInt: 1.4, amb: 0xd8b890, ambInt: 0.5 },
  // siang terik (S5-7, penjelasan): langit biru cerah, matahari tegak
  siang: { bg: 0x7ec8e8, hemi: 0xdff4ff, hemiGround: 0x4a6a38, hemiInt: 1.2, sun: 0xffffff, sunInt: 1.6, amb: 0xcfe8f0, ambInt: 0.6 },
  // senja keemasan (S10 spektakuler, S11): langit jingga pekat
  senja: { bg: 0xd98a5a, hemi: 0xffc890, hemiGround: 0x4a3a2a, hemiInt: 1.0, sun: 0xff8a3a, sunInt: 1.3, amb: 0xc89070, ambInt: 0.5 },
};

type SwayRef = { mesh: THREE.Object3D; baseRx: number; phase: number };
type CloudRef = { mesh: THREE.Mesh; baseX: number; phase: number };

// Burung mana yang terlihat per adegan (indeks 0,1,2 — burung 0 = pipit
// utama; di S11 burung 0 sudah terbang pergi, tinggal 2 burung).
const BIRD_VIS: Record<number, number[]> = {
  1: [0], 2: [0, 1, 2], 3: [0, 1, 2], 4: [0, 1, 2], 5: [0], 6: [0],
  7: [0], 8: [0, 1], 9: [0], 10: [0, 1, 2], 11: [1, 2],
};
const BIRD_X = [-0.9, -2.2, 0.4]; // r1: burung 0 = pipit utama HARUS di -0.9 (semua kamera kabel menarget -0.9)

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  sign: THREE.Group;
  diagram: THREE.Group;
  bahaya: THREE.Group;
  birds: Bird[];
  feetDots: THREE.Mesh[];
  dangerDots: THREE.Mesh[];
  currentDots: THREE.Mesh[];
  clouds: THREE.Group;
  fronds: SwayRef[];
  cloudRefs: CloudRef[];
  flowers: FlowerRef[];
  roadBlades: THREE.InstancedMesh;
  roadSeeds: BladeSeed[];
  sunDisc: THREE.Mesh;
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xffe0b0, 0x5a6a3a, 1.1);
  const sun = new THREE.DirectionalLight(0xffb85a, 1.4);
  sun.position.set(8, 6, 4);
  const amb = new THREE.AmbientLight(0xd8b890, 0.5);
  root.add(hemi, sun, amb);

  // ---- langit: matahari + awan (bg) ----
  const sunDisc = mesh(new THREE.SphereGeometry(0.9, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffe9a8, fog: false }));
  sunDisc.position.set(9, 5.5, -14);
  root.add(sunDisc);
  const clouds = new THREE.Group();
  const cloudRefs: CloudRef[] = [];
  for (const [x, y, z, s, c] of [
    [-6, 8.0, -12, 2.2, 0xfff2dd], [-1, 9.0, -13, 2.8, 0xffe8c8], [4, 7.5, -12.5, 2.0, 0xfff2dd],
    [8, 8.5, -12, 2.4, 0xffe8c8], [-10, 7.0, -11, 1.8, 0xfff2dd], [10, 7.0, -11, 1.6, 0xffe8c8],
  ] as const) {
    const cloud = mesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.95, fog: false }));
    cloud.scale.set(s, s * 0.32, s * 0.55);
    cloud.position.set(x, y, z);
    clouds.add(cloud);
    cloudRefs.push({ mesh: cloud, baseX: x, phase: x * 0.7 });
  }
  root.add(clouds);
  // bukit hijau di kejauhan (bg, di bawah awan)
  for (const [x, z, s, c] of [[-8, -13, 4.5, 0x5a7a48], [2, -14, 5.5, 0x4a6a42], [10, -13, 4.0, 0x5a7a48]] as const) { // r1: diterangkan (tadinya 0x4a6a42/0x3d5a38 terlalu gelap)
    const hill = mesh(new THREE.SphereGeometry(1, 20, 12), std(c, 1));
    hill.scale.set(s, s * 0.35, s * 0.5);
    hill.position.set(x, 0, z);
    root.add(hill);
  }

  // ---- tanah dasar + jalan + sawah (fg/mg/bg) ----
  const baseTex = paddyTexture();
  baseTex.wrapS = baseTex.wrapT = THREE.RepeatWrapping;
  baseTex.repeat.set(2, 2);
  const base = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: baseTex, roughness: 0.95 }));
  base.rotation.x = -Math.PI / 2;
  root.add(base);
  // jalan tanah desa (membujur sepanjang x)
  const roadTex = dirtTexture();
  roadTex.wrapS = roadTex.wrapT = THREE.RepeatWrapping;
  roadTex.repeat.set(3, 1);
  const road = mesh(new THREE.PlaneGeometry(28, 5), new THREE.MeshStandardMaterial({ map: roadTex, roughness: 0.95 }));
  road.rotation.x = -Math.PI / 2;
  road.position.set(0, 0.02, 1.0);
  root.add(road);
  // sawah di latar (z -6,5..-14): petak hijau + alur air bening
  const paddyTex = paddyTexture();
  paddyTex.wrapS = paddyTex.wrapT = THREE.RepeatWrapping;
  paddyTex.repeat.set(2, 1);
  const paddy = mesh(new THREE.PlaneGeometry(28, 7.5), new THREE.MeshStandardMaterial({ map: paddyTex, roughness: 0.9 }));
  paddy.rotation.x = -Math.PI / 2;
  paddy.position.set(0, 0.03, -10.25);
  root.add(paddy);
  for (const [x, z] of [[-6, -8.5], [2, -9.5], [7, -8.0]] as const) {
    const water = mesh(new THREE.PlaneGeometry(3.5, 0.9), new THREE.MeshStandardMaterial({ color: 0x9fc8d8, transparent: true, opacity: 0.45, roughness: 0.1 }));
    water.rotation.x = -Math.PI / 2;
    water.position.set(x, 0.05, z);
    root.add(water);
  }

  // ---- RUMPUT HELAI: rumpun padi (helai demi helai) + rumput pinggir jalan
  const paddySeeds: BladeSeed[] = [];
  const pr = mulberry32(20261211);
  for (let row = 0; row < 3; row++) {
    const z = -7 - row * 2;
    for (let x = -10; x <= 10; x += 1.4) {
      for (let k = 0; k < 5; k++) {
        paddySeeds.push({
          x: x + (pr() - 0.5) * 0.7, z: z + (pr() - 0.5) * 0.7,
          h: 0.55 + pr() * 0.13, ry: pr() * Math.PI * 2,
          tilt: (pr() - 0.5) * 0.25, phase: x * 1.3 + z, mat: 0,
        });
      }
    }
  }
  const paddyBlades = buildBlades(paddySeeds);
  root.add(paddyBlades);
  // rumput liar pinggir jalan (ikut bergoyang kena angin, id 5)
  const roadSeeds: BladeSeed[] = [];
  const rr = mulberry32(20261212);
  for (let i = 0; i < 40; i++) {
    const side = i % 2 ? 1 : -1;
    roadSeeds.push({
      x: -7 + rr() * 14,
      z: side > 0 ? 3.8 + rr() * 1.4 : -4.4 - rr() * 1.2,
      h: 0.25 + rr() * 0.2, ry: rr() * Math.PI * 2,
      tilt: (rr() - 0.5) * 0.3, phase: i * 1.7, mat: 0,
    });
  }
  const roadBlades = buildBlades(roadSeeds);
  root.add(roadBlades);
  // semak hijau terang jenuh di tepi jalan
  for (const [x, z, s, c] of [[-4.8, -4.6, 0.72, 0x4fae3a], [4.9, -4.8, 0.78, 0x3f9a2e], [-5.4, 4.6, 0.6, 0x58b53e], [5.2, 4.8, 0.66, 0x4aa832]] as const) {
    const bush = outlined(new THREE.SphereGeometry(s, 16, 12), std(c, 0.9), 1.04);
    bush.position.set(x, s * 0.55, z);
    root.add(bush);
    const top = outlined(new THREE.SphereGeometry(s * 0.6, 14, 10), std(c, 0.9), 1.04);
    top.position.set(x + s * 0.25, s * 0.95, z);
    root.add(top);
  }

  // ---- tiang listrik + kabel ----
  root.add(buildPole(-5.5));
  root.add(buildPole(5.5));
  root.add(buildCable(CABLE_TOP));
  root.add(buildCable(CABLE_LOW));

  // ---- burung pipit di kabel atas ----
  const birds: Bird[] = [];
  for (let i = 0; i < 3; i++) {
    const b = buildBird(101 + i * 7);
    b.homeX = BIRD_X[i];
    b.group.position.set(BIRD_X[i], cableY(BIRD_X[i], CABLE_TOP), CABLE_Z);
    root.add(b.group);
    birds.push(b);
  }
  // titik potensial SAMA (kuning) di kedua kaki burung utama — adegan 5, 7
  const feetDots: THREE.Mesh[] = [];
  for (const dx of [-0.08, 0.08]) {
    const dot = mesh(new THREE.SphereGeometry(0.05, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffd21f, fog: false }));
    dot.position.set(-0.9 + dx, cableY(-0.9, CABLE_TOP) + 0.03, CABLE_Z);
    root.add(dot);
    feetDots.push(dot);
  }
  // titik BEDA tegangan (kuning vs MERAH) — adegan 8
  const dangerDots: THREE.Mesh[] = [];
  const dTop = mesh(new THREE.SphereGeometry(0.06, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffd21f, fog: false }));
  dTop.position.set(3.0, cableY(3.0, CABLE_TOP) + 0.03, CABLE_Z);
  root.add(dTop);
  dangerDots.push(dTop);
  const dLow = mesh(new THREE.SphereGeometry(0.06, 10, 8), new THREE.MeshBasicMaterial({ color: 0xe83a2a, fog: false }));
  dLow.position.set(3.0, cableY(3.0, CABLE_LOW) + 0.03, CABLE_Z);
  root.add(dLow);
  dangerDots.push(dLow);
  // kilau arus mengalir di kabel — adegan 10 spektakuler
  const currentDots: THREE.Mesh[] = [];
  for (let i = 0; i < 8; i++) { // r3: 5→8 dot, jarak 2,0 m supaya selalu ada dot di close-up
    const dot = mesh(new THREE.SphereGeometry(0.10, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffe95a, fog: false })); // r1: 0.07→0.10 supaya kilau terlihat
    dot.position.set(-8 + i * 2.0, cableY(-8 + i * 2.0, CABLE_TOP), CABLE_Z);
    root.add(dot);
    currentDots.push(dot);
  }

  // ---- rumah desa (mg) ----
  root.add(buildHouse(-8.5, -5.2, 0.3));
  const house2 = buildHouse(8.5, -5.8, -0.3);
  house2.scale.setScalar(0.85);
  root.add(house2);

  // ---- papan nama + papan diagram/bahaya ----
  const sign = buildSign();
  sign.position.set(-2.6, 0, 2.2); // r1: digeser ke tengah supaya tidak terpotong tepi kiri shot 1
  sign.rotation.y = 0.15;
  root.add(sign);
  const diagram = buildBoard(diagramTexture());
  diagram.position.set(0, 0.18, -2.9);
  root.add(diagram);
  const bahaya = buildBoard(bahayaTexture());
  bahaya.position.set(0, 0.18, -2.9);
  root.add(bahaya);

  // ---- pohon kelapa + pisang (bg) — pelepah/daun ikut bergoyang (id 5)
  const fronds: SwayRef[] = [];
  const collectFronds = (t: THREE.Group) => {
    for (const r of ((t.userData.fronds ?? []) as SwayRef[])) fronds.push(r);
  };
  const coco1 = buildCoconutTree(1);
  coco1.position.set(-7.5, 0, -4.5);
  root.add(coco1);
  collectFronds(coco1);
  const coco2 = buildCoconutTree(3);
  coco2.position.set(7.8, 0, -4.0);
  root.add(coco2);
  collectFronds(coco2);
  const banana = buildBanana();
  banana.position.set(-6.6, 0, 0.5);
  root.add(banana);
  collectFronds(banana);
  const banana2 = buildBanana();
  banana2.position.set(6.8, 0, 1.0);
  banana2.scale.setScalar(0.85);
  root.add(banana2);
  collectFronds(banana2);

  // ATURAN 1 Des id 16: bedeng bunga di halaman rumah (kiri + kanan jalan)
  const flowers: FlowerRef[] = [];
  for (const [bx, bz, bs] of [[-2.6, 3.9, 20261216], [2.8, 3.9, 20261217]] as const) {
    const bed = buildFlowerBed(bx, bz, bs);
    root.add(bed.group);
    for (const r of bed.refs) flowers.push(r);
  }
  // pagar bambu di kedua sisi jalan
  root.add(buildFence(-8.0, -5, 6, 0));
  root.add(buildFence(8.0, -5, 6, 0));

  return { root, hemi, sun, amb, sign, diagram, bahaya, birds, feetDots, dangerDots, currentDots, clouds, fronds, cloudRefs, flowers, roadBlades, roadSeeds, sunDisc };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xe9b96f);
  private bagas: RianChar;
  private slamet: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;
  private dummy = new THREE.Object3D();
  private cA = new THREE.Color();
  private cB = new THREE.Color();

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);
    this.bagas = new RianChar(BAGAS_OUTFIT, 5);
    this.slamet = new RianChar(SLAMET_OUTFIT, 9);
    root.add(this.bagas.group, this.slamet.group);
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "bagas": return this.bagas;
      case "slamet": return this.slamet;
      default: return null;
    }
  }

  private setLight(kind: string) {
    // ganti cahaya per babak (hard cut antar adegan, jadi langsung ganti)
    const W = this.dunia;
    const L = LIGHTS[kind] ?? LIGHTS.sore;
    this.background.set(L.bg);
    W.hemi.color.set(L.hemi);
    W.hemi.groundColor.set(L.hemiGround);
    W.hemi.intensity = L.hemiInt;
    W.sun.color.set(L.sun);
    W.sun.intensity = L.sunInt;
    W.amb.color.set(L.amb);
    W.amb.intensity = L.ambInt;
    // matahari: sore/senja rendah keemasan, siang tinggi putih
    (W.sunDisc.material as THREE.MeshBasicMaterial).color.set(kind === "siang" ? 0xfffbe8 : 0xffe9a8);
    W.sunDisc.position.set(kind === "siang" ? 2 : 9, kind === "siang" ? 10 : 5.5, -14);
    void kind;
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    this.setLight(scene.light);
    const W = this.dunia;

    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // driveCam DULU, baru karakter: faceCamera memakai cam.position.
    driveCam(cam, plan, t, f, KICKS);

    for (const c of [this.bagas, this.slamet]) c.group.visible = false;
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

    // ---- BURUNG: siapa terlihat, bertengger tenang, terbang di S10 ----
    const vis = BIRD_VIS[sceneId] ?? [0];
    W.birds.forEach((b, i) => {
      b.group.visible = vis.includes(i);
      if (!b.group.visible) return;
      if (sceneId === 10 && i === 0 && t >= 55) {
        // burung pipit terbang pergi (shot 2 adegan 10, mulai f2279):
        // naik + menjauh ke langit senja, sayap mengepak.
        const p = clamp01((t - 55) / 50); // r1: 90f→50f, terbang lebih cepat supaya terlihat naik di shot 2
        const e = p * p * (3 - 2 * p);
        b.group.position.set(
          lerp(b.homeX, -5.5, e),
          lerp(cableY(b.homeX, CABLE_TOP), 8.2, e),
          lerp(CABLE_Z, -8.5, e)
        );
        b.group.rotation.z = 0;
        b.group.rotation.x = -0.3 * e;
        const flap = Math.sin(f * 0.9) * 0.9;
        b.wingL.rotation.z = 0.12 + flap;
        b.wingR.rotation.z = -0.12 - flap;
        b.head.rotation.y = 0;
      } else {
        // bertengger: goyang kecil + kepala menoleh sesekali (bukan beku)
        b.group.position.set(b.homeX, cableY(b.homeX, CABLE_TOP), CABLE_Z);
        b.group.rotation.x = 0;
        b.group.rotation.z = 0.03 * Math.sin(f * 0.05 + b.phase);
        b.head.rotation.y = 0.35 * Math.sin(f * 0.02 + b.phase);
        b.wingL.rotation.z = 0.12;
        b.wingR.rotation.z = -0.12;
      }
    });

    // ---- TITIK POTENSIAL: kaki sama (kuning) / beda (kuning vs merah) ----
    for (const d of W.feetDots) d.visible = sceneId === 5 || sceneId === 7;
    for (const d of W.dangerDots) d.visible = sceneId === 8;
    // ---- KILAU ARUS: titik cahaya bergerak sepanjang kabel (S10) ----
    for (let i = 0; i < W.currentDots.length; i++) {
      const dot = W.currentDots[i];
      dot.visible = sceneId === 10;
      if (dot.visible) {
        const x = -8 + (((f * 0.08 + i * 2.0) % 16) + 16) % 16; // r1: 0.12→0.08 lebih lambat, terlihat; r3: jarak 2,0 m
        dot.position.set(x, cableY(x, CABLE_TOP) + 0.03, CABLE_Z);
        const pulse = 0.05 + 0.03 * Math.sin(f * 0.3 + i * 2);
        dot.scale.setScalar(pulse / 0.07);
      }
    }

    // ---- ANGIN (ATURAN 1 Des id 5): rumput, daun dan awan bergerak —
    // hembusan beramplop, goyang kecil dan tegas.
    const gust = 0.6 + 0.4 * Math.sin(f * 0.006);
    for (const fl of W.flowers) fl.group.rotation.z = fl.baseRz + 0.05 * gust * Math.sin(f * 0.11 + fl.phase);
    for (const fr of W.fronds) fr.mesh.rotation.x = fr.baseRx + 0.05 * gust * Math.sin(f * 0.09 + fr.phase);
    for (const c of W.cloudRefs) c.mesh.position.x = c.baseX + 0.9 * Math.sin(f * 0.002 + c.phase);
    // rumput pinggir jalan (InstancedMesh): goyang per helai
    for (let i = 0; i < W.roadSeeds.length; i++) {
      const s = W.roadSeeds[i];
      this.dummy.position.set(s.x, s.h / 2, s.z);
      this.dummy.rotation.set(s.tilt + 0.09 * gust * Math.sin(f * 0.11 + s.phase), s.ry, 0);
      this.dummy.scale.set(1, s.h, 1);
      this.dummy.updateMatrix();
      W.roadBlades.setMatrixAt(i, this.dummy.matrix);
    }
    W.roadBlades.instanceMatrix.needsUpdate = true;

    // ---- props per adegan ----
    this.dunia.sign.visible = scene.prop === "papan";
    this.dunia.diagram.visible = scene.prop === "diagram";
    this.dunia.bahaya.visible = scene.prop === "bahaya";

    void this.lastScene;
    this.lastScene = sceneId;
    void TOTAL;
    void this.cB;
    void smooth;
  }
}
