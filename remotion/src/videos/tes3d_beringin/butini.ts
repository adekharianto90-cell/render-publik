// Tes3dBeringin — Alun-alun desa dengan BERINGIN RAKSASA di (0, 0, -2.5).
// Batang berlubang + celah kayu bercahaya (glow teal), kanopi rimbun
// berlapis, akar menjalar, jalan batu, rumah beratap genteng, menara
// jam (jarum saja, tanpa angka), umbul-umbul, papan "ALUN-ALUN".
// Gaya hibrida 2 Des: karakter flat RianChar; lingkungan bertekstur
// (kulit kayu, batu, genteng, daun) + depth fg/mg/bg; cahaya per babak:
// siang (S1) -> senja (S2-S3) -> malam hujan (S4-S5) -> magis (S5,
// glow meledak) -> hangat (S6).
// Seeded PRNG mulberry32 (seed 20261128) — JANGAN pakai Math.random()
// (anti-kedip). Gerakan karakter pose-to-pose tegas dan cepat
// (poseOpts: transisi selesai di 30% pertama shot, tahan 70% sisanya),
// TANPA sway/drift sinus lambat. Mulut tertutup, tanpa lip-sync.
// update() memanggil driveCam DULU baru loop karakter faceCamera
// (perbaikan bug faceCamera — jangan dibalik).
// BEAT 5 (adegan 5): glow sebagai fungsi frame lokal — membangun (u<0,15)
// -> PUNCAK di jendela keyword (u 0,15-0,30, puncak 1,95 di u=0,225)
// -> bertahan 1,45; swarm 320 kunang-kunang + sayap bergetar
// (osilasi kecil cepat); kamera shot 2 MASUK ke dalam lubang batang
// (interior cavity BackSide).
import * as THREE from "three";
import { STORY, FPS, TOTAL, SCENE_STARTS, SCENE_FRAMES } from "./story";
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

// Kulit kayu beringin: alur vertikal cokelat bergradasi + bintik lumut.
function barkTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    const grad = g.createLinearGradient(0, 0, w, 0);
    grad.addColorStop(0, "#5d4128");
    grad.addColorStop(0.5, "#7a5a36");
    grad.addColorStop(1, "#4a3018");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 60; i++) {
      const x = rnd() * w;
      g.fillStyle = `rgba(${30 + rnd() * 40},${20 + rnd() * 25},${10 + rnd() * 15},${0.25 + rnd() * 0.4})`;
      g.fillRect(x, 0, 3 + rnd() * 9, h);
    }
    for (let i = 0; i < 46; i++) {
      const x = rnd() * w;
      g.fillStyle = `rgba(${170 + rnd() * 40},${130 + rnd() * 30},${80 + rnd() * 20},${0.15 + rnd() * 0.25})`;
      g.fillRect(x, rnd() * h, 2 + rnd() * 5, 30 + rnd() * 120);
    }
    for (let i = 0; i < 120; i++) {
      g.fillStyle = `rgba(${70 + rnd() * 40},${110 + rnd() * 40},${50 + rnd() * 30},${0.2 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(rnd() * w, rnd() * h, 4 + rnd() * 14, 3 + rnd() * 8, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
  });
}

// Kanopi: hijau berlapis + highlight daun.
function leafTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#2f6b2f";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 260; i++) {
      const v = 40 + rnd() * 60;
      g.fillStyle = `rgba(${30 + rnd() * 30},${90 + v},${30 + rnd() * 25},${0.35 + rnd() * 0.4})`;
      g.beginPath();
      g.ellipse(rnd() * w, rnd() * h, 6 + rnd() * 16, 4 + rnd() * 10, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 60; i++) {
      g.fillStyle = `rgba(190,220,120,${0.15 + rnd() * 0.25})`;
      g.beginPath();
      g.ellipse(rnd() * w, rnd() * h, 3 + rnd() * 8, 2 + rnd() * 5, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
  });
}

// Papan nama alun-alun (aturan TEKS JELAS): teks putih tebal, harus
// TERBACA UTUH di shot wide adegan 1 dan 6.
function signTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 512, (g, w, h) => {
    g.fillStyle = "#2e5a34";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 10;
    g.strokeRect(12, 12, w - 24, h - 24);
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 150px 'DejaVu Sans', sans-serif";
    g.fillText("ALUN-ALUN", w / 2, 170);
    g.font = "700 84px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffd21f";
    g.fillText("DESA KAMI", w / 2, 360);
  });
}

// Umbul-umbul: garis vertikal warna-warni.
function umbulTexture(colors: string[]): THREE.CanvasTexture {
  return canvasTex(128, 512, (g, w, h) => {
    const n = colors.length;
    for (let i = 0; i < n; i++) {
      g.fillStyle = colors[i];
      g.fillRect((i * w) / n, 0, w / n + 1, h);
    }
    g.fillStyle = "rgba(255,255,255,0.25)";
    g.fillRect(0, 0, 14, h);
  });
}

// Glow radial teal (additive) — cahaya kunang-kunang keluar dari celah.
// Fade cepat ke tepi supaya batas persegi bidang glow tidak terbaca.
function glowTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    const grad = g.createRadialGradient(w / 2, h / 2, 4, w / 2, h / 2, w / 2);
    grad.addColorStop(0, "rgba(190,255,228,0.95)");
    grad.addColorStop(0.3, "rgba(90,255,215,0.5)");
    grad.addColorStop(0.55, "rgba(40,200,170,0.12)");
    grad.addColorStop(0.8, "rgba(20,120,100,0.02)");
    grad.addColorStop(1, "rgba(20,120,100,0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
  });
}

// Titik bulat lembut untuk kunang-kunang (PointsMaterial tanpa map
// merender KOTAK — terlihat seperti konfeti, bukan cahaya).
function dotTexture(): THREE.CanvasTexture {
  return canvasTex(64, 64, (g, w, h) => {
    const grad = g.createRadialGradient(w / 2, h / 2, 1, w / 2, h / 2, w / 2);
    grad.addColorStop(0, "rgba(255,255,255,1)");
    grad.addColorStop(0.4, "rgba(255,255,255,0.7)");
    grad.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
  });
}

// ---------------------------------------------------------------- karakter
// DIMAS: anak 10 th, kaos putih, celana pendek biru (skala 0,8).
// IBU: kebaya merah marun + sanggul. ANAK: kaos kuning (skala 0,72).
// WARGA1: batik cokelat. WARGA2: kaos hijau.
const DIMAS_OUTFIT: Outfit = { jacket: "#f4f1ea", pants: "#2f4a7a", boots: "#4a3426", hat: "hair", hair: "#1a1512" };
const IBU_OUTFIT: Outfit = { jacket: "#a83a4a", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#241812", dress: "#a83a4a", skin: "#eec39a" };
const ANAK_OUTFIT: Outfit = { jacket: "#e8c020", pants: "#3b5b9a", boots: "#4a3426", hat: "hair", hair: "#1a1512" };
const WARGA1_OUTFIT: Outfit = { jacket: "#8a5a3a", pants: "#2e2a24", boots: "#4a3426", hat: "hair", hair: "#3a3a3a" };
const WARGA2_OUTFIT: Outfit = { jacket: "#3f7a4a", pants: "#2e2a24", boots: "#4a3426", hat: "hair", hair: "#1a1512" };
const SEED: Record<string, number> = { dimas: 3, ibu: 5, anak: 7, warga1: 2, warga2: 6 };
// Kick 7 frame di awal jendela keyword 5 (45,1 dtk — glow meledak).
const KICKS: Kick[] = [[45.1, 0.6]];

// Posisi jalan Dimas adegan 4: jauh (awal shot 1) -> dekat lubang (akhir
// shot 1, tahan di shot 2). Hanya Dimas di adegan 4 — aman dari overlap.
const DIMAS_FAR: [number, number, number] = [2.6, 0, 2.8];
const DIMAS_NEAR: [number, number, number] = [0.9, 0, -0.6];

// ---------------------------------------------------------------- props
function buildBeringin(): {
  group: THREE.Group;
  glowPlane: THREE.Mesh;
  glowSprite: THREE.Mesh;
  glowSpriteBig: THREE.Mesh;
  crackPoints: THREE.Points;
  swarm: THREE.Points;
  swarmBase: Float32Array;
  swarmSeed: Float32Array;
  innerShell: THREE.Group;
} {
  const g = new THREE.Group();
  const barkMat = new THREE.MeshStandardMaterial({ map: barkTexture(), roughness: 1 });
  // batang utama (r bawah 1,25 -> r atas 0,85, tinggi 6,5)
  const trunk = mesh(new THREE.CylinderGeometry(0.85, 1.25, 6.5, 14), barkMat);
  trunk.position.y = 3.25;
  g.add(trunk);
  // dahan-dahan besar ke kanopi
  for (const [x, y, z, rx, rz, len] of [
    [-1.4, 6.2, -0.3, 0.2, 0.9, 2.6],
    [1.5, 6.4, 0.2, -0.15, -0.95, 2.7],
    [0.2, 6.6, -1.2, 0.9, 0.1, 2.4],
    [-0.3, 6.5, 1.3, -0.85, -0.1, 2.3],
  ] as const) {
    const branch = mesh(new THREE.CylinderGeometry(0.22, 0.38, len, 10), barkMat);
    branch.position.set(x, y, z);
    branch.rotation.set(rx, 0, rz);
    g.add(branch);
  }
  // akar menjalar di tanah (6 akar papan radiating dari pangkal batang)
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2 + 0.3;
    const root = mesh(new THREE.BoxGeometry(0.5, 0.28, 2.2), barkMat);
    root.position.set(Math.sin(a) * 1.7, 0.1, Math.cos(a) * 1.7);
    root.rotation.y = a;
    root.rotation.x = 0.06;
    g.add(root);
  }
  // akar gantung (aerial roots) dari kanopi
  for (let i = 0; i < 8; i++) {
    const a = rnd() * Math.PI * 2;
    const r = 1.6 + rnd() * 1.8;
    const len = 1.2 + rnd() * 1.6;
    const ar = mesh(new THREE.CylinderGeometry(0.05, 0.08, len, 6), std(0x6a4a30));
    ar.position.set(Math.sin(a) * r, 6.2 - len / 2, Math.cos(a) * r);
    g.add(ar);
  }
  // kanopi rimbun berlapis (10 gumpalan, tekstur daun)
  const leafMat = new THREE.MeshStandardMaterial({ map: leafTexture(), roughness: 1 });
  const blobs: [number, number, number, number][] = [
    [0, 8.2, 0, 3.0], [-2.6, 7.6, 0.6, 2.2], [2.7, 7.8, -0.4, 2.3],
    [0.4, 9.6, 0.2, 2.4], [-1.6, 8.9, -1.4, 1.9], [1.8, 9.0, 1.2, 1.9],
    [-3.4, 6.9, -1.2, 1.6], [3.5, 7.0, 1.0, 1.6], [0, 7.4, -2.6, 1.9], [0.2, 7.5, 2.7, 1.8],
  ];
  blobs.forEach(([x, y, z, r], i) => {
    const b = outlined(new THREE.SphereGeometry(r, 18, 14), leafMat, 1.03);
    b.position.set(x, y, z);
    b.scale.y = 0.82;
    g.add(b);
    void i;
  });

  // ---- LUBANG + CELAH BERCAHAYA (depan batang, menghadap +z) ----
  // Permukaan batang di y=1,5 ada di z = -2,5 + 1,16 = -1,34 (relatif
  // ke grup pohon di z=-2,5: permukaan lokal z = +1,16).
  // Susun (dari belakang ke depan, koordinat LOKAL grup pohon):
  // glow plane z=1,19 -> papan sisi gelap z=1,21 -> slat kayu z=1,24.
  // SENGAJA tanpa bingkai atas/bawah dan tanpa bentuk persegi utuh —
  // bingkai kotak membuat lubang terbaca sebagai PINTU (r1).
  const glowTex = glowTexture();
  const glowPlane = mesh(
    new THREE.PlaneGeometry(1.3, 1.7),
    new THREE.MeshBasicMaterial({ map: glowTex, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })
  );
  glowPlane.position.set(0, 1.5, 1.19);
  g.add(glowPlane);
  // papan sisi gelap (kiri/kanan saja, sedikit miring, tidak simetris)
  const frameMat = std(0x2a1a0e, 1);
  for (const [x, ry] of [[-0.68, 0.05], [0.68, -0.04]] as const) {
    const b = mesh(new THREE.BoxGeometry(0.1, 1.7, 0.06), frameMat);
    b.position.set(x, 1.5, 1.21);
    b.rotation.z = ry;
    g.add(b);
  }
  // slat kayu vertikal di depan glow (celah-celah tempat cahaya keluar):
  // tinggi + kemiringan bervariasi supaya tidak terbaca sebagai jeruji.
  const slatMat = new THREE.MeshStandardMaterial({ map: barkTexture(), roughness: 1 });
  const slatSpec: [number, number, number][] = [
    [-0.44, 1.35, 0.04], [-0.17, 1.58, -0.03], [0.1, 1.45, 0.05], [0.37, 1.6, -0.04],
  ];
  slatSpec.forEach(([x, hgt, rz]) => {
    const s = mesh(new THREE.BoxGeometry(0.15, hgt, 0.07), slatMat);
    s.position.set(x, 1.5, 1.24);
    s.rotation.z = rz;
    g.add(s);
  });

  // glow sprite di depan celah (halo saat glow kuat) + halo besar redup
  const glowSprite = mesh(
    new THREE.PlaneGeometry(2.4, 2.4),
    new THREE.MeshBasicMaterial({ map: glowTex, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })
  );
  glowSprite.position.set(0, 1.5, 1.32);
  g.add(glowSprite);
  const glowSpriteBig = mesh(
    new THREE.PlaneGeometry(5.0, 5.0),
    new THREE.MeshBasicMaterial({ map: glowTex, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })
  );
  glowSpriteBig.position.set(0, 1.6, 1.3);
  g.add(glowSpriteBig);

  // kunang-kunang di celah (terlihat dari luar, redup di S2, terang di S5/S6)
  const crackN = 48;
  const crackPos = new Float32Array(crackN * 3);
  const crackSeed = new Float32Array(crackN);
  for (let i = 0; i < crackN; i++) {
    crackPos[i * 3] = -0.5 + rnd() * 1.0;
    crackPos[i * 3 + 1] = 0.85 + rnd() * 1.3;
    crackPos[i * 3 + 2] = 1.26 + rnd() * 0.12;
    crackSeed[i] = rnd() * 100;
  }
  const crackGeo = new THREE.BufferGeometry();
  crackGeo.setAttribute("position", new THREE.BufferAttribute(crackPos, 3));
  const crackPoints = new THREE.Points(crackGeo, new THREE.PointsMaterial({
    color: 0x8affd8, size: 0.07, map: dotTexture(), transparent: true, opacity: 0,
    blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true,
  }));
  g.add(crackPoints);

  // ---- INTERIOR CAVITY (untuk shot 2 adegan 5: kamera di dalam) ----
  // Dinding dalam BackSide (terlihat hanya dari dalam) + tutup atas/bawah.
  // Batang luar FrontSide — dari dalam ia ter-cull, jadi kamera di dalam
  // hanya melihat shell ini + swarm.
  const innerShell = new THREE.Group();
  const innerMat = new THREE.MeshStandardMaterial({ map: barkTexture(), color: 0x8a6a4a, roughness: 1, side: THREE.BackSide });
  const wall = mesh(new THREE.CylinderGeometry(1.0, 1.05, 3.2, 16, 1, true), innerMat);
  wall.position.y = 1.6;
  innerShell.add(wall);
  const capTop = mesh(new THREE.CircleGeometry(1.0, 16), new THREE.MeshStandardMaterial({ color: 0x3a2812, roughness: 1, side: THREE.BackSide }));
  capTop.rotation.x = Math.PI / 2;
  capTop.position.y = 3.2;
  innerShell.add(capTop);
  const capBottom = mesh(new THREE.CircleGeometry(1.05, 16), new THREE.MeshStandardMaterial({ color: 0x4a3018, roughness: 1, side: THREE.BackSide }));
  capBottom.rotation.x = -Math.PI / 2;
  capBottom.position.y = 0.02;
  innerShell.add(capBottom);
  g.add(innerShell);

  // ---- SWARM KUNANG-KUNANG (320 titik di dalam batang) ----
  // Bias ke PARUH BELAKANG rongga (z lokal negatif): kamera shot 2
  // adegan 5 ada di z lokal +0,95 — titik di dekat lensa akan tampak
  // raksasa (sizeAttenuation). Ukuran 0,03 (bukan 0,1).
  const swarmN = 320;
  const swarmBase = new Float32Array(swarmN * 3);
  const swarmSeed = new Float32Array(swarmN);
  for (let i = 0; i < swarmN; i++) {
    const a = Math.PI + (rnd() - 0.5) * Math.PI * 0.9; // menghadap -z
    const r = 0.8 * Math.sqrt(rnd());
    swarmBase[i * 3] = Math.sin(a) * r;
    swarmBase[i * 3 + 1] = 0.35 + rnd() * 2.5;
    swarmBase[i * 3 + 2] = Math.cos(a) * r - 0.1;
    swarmSeed[i] = rnd() * 100;
  }
  const swarmGeo = new THREE.BufferGeometry();
  swarmGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(swarmBase), 3));
  const swarm = new THREE.Points(swarmGeo, new THREE.PointsMaterial({
    color: 0x8affd8, size: 0.03, map: dotTexture(), transparent: true, opacity: 0,
    blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true,
  }));
  g.add(swarm);

  return { group: g, glowPlane, glowSprite, glowSpriteBig, crackPoints, swarm, swarmBase, swarmSeed, innerShell };
}

function buildHouse(tint: number): THREE.Group {
  const g = new THREE.Group();
  const walls = mesh(new THREE.BoxGeometry(3.4, 2.4, 2.6), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 1, color: tint }));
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
  const door = mesh(new THREE.PlaneGeometry(0.9, 1.7), std(0x6b4a2f));
  door.position.set(-0.6, 0.85, 1.32);
  g.add(door);
  for (const wx of [0.8, 1.35]) {
    const frame = mesh(new THREE.BoxGeometry(0.86, 0.86, 0.05), std(0xf2e8c8));
    frame.position.set(wx, 1.6, 1.29);
    g.add(frame);
    const win = mesh(new THREE.PlaneGeometry(0.7, 0.7), std(0x3a5a7a, 0.4));
    win.position.set(wx, 1.6, 1.32);
    g.add(win);
  }
  return g;
}

function buildClockTower(): THREE.Group {
  // Menara jam: jarum saja, TANPA angka (anti salah baca).
  const g = new THREE.Group();
  const tower = mesh(new THREE.BoxGeometry(1.7, 6.4, 1.7), std(0xd8c8a8, 0.95));
  tower.position.y = 3.2;
  g.add(tower);
  const trim = mesh(new THREE.BoxGeometry(1.9, 0.25, 1.9), std(0x8a3420));
  trim.position.y = 5.4;
  g.add(trim);
  const roof = mesh(new THREE.ConeGeometry(1.5, 1.4, 4), std(0x8a3420));
  roof.position.y = 7.1;
  roof.rotation.y = Math.PI / 4;
  g.add(roof);
  // muka jam: lingkaran putih + 2 jarum hitam (menunjuk ~19:00: jarum
  // pendek ke bawah-kiri, jarum panjang ke atas)
  const face = mesh(new THREE.CircleGeometry(0.62, 32), basic(0xf8f4e8));
  face.position.set(0, 4.6, 0.86);
  g.add(face);
  const rim = mesh(new THREE.TorusGeometry(0.62, 0.06, 8, 32), std(0x4a2e18));
  rim.position.set(0, 4.6, 0.86);
  g.add(rim);
  const hourHand = mesh(new THREE.BoxGeometry(0.07, 0.34, 0.03), basic(0x1a1a1a));
  hourHand.position.set(-0.1, 4.5, 0.89);
  hourHand.rotation.z = 0.5;
  g.add(hourHand);
  const minHand = mesh(new THREE.BoxGeometry(0.05, 0.5, 0.03), basic(0x1a1a1a));
  minHand.position.set(0, 4.82, 0.89);
  g.add(minHand);
  const pin = mesh(new THREE.CircleGeometry(0.05, 12), basic(0x1a1a1a));
  pin.position.set(0, 4.6, 0.9);
  g.add(pin);
  return g;
}

function buildUmbul(colors: string[], h = 4.6): THREE.Group {
  const g = new THREE.Group();
  const pole = mesh(new THREE.CylinderGeometry(0.05, 0.07, h, 8), std(0x8a7a3a));
  pole.position.y = h / 2;
  g.add(pole);
  const banner = mesh(
    new THREE.PlaneGeometry(0.55, 2.4),
    new THREE.MeshStandardMaterial({ map: umbulTexture(colors), roughness: 0.9, side: THREE.DoubleSide })
  );
  banner.position.set(0.3, h - 1.4, 0);
  g.add(banner);
  return g;
}

function buildSign(): THREE.Group {
  const g = new THREE.Group();
  for (const x of [-0.68, 0.68]) {
    const post = mesh(new THREE.CylinderGeometry(0.08, 0.1, 1.9, 10), std(0x5d4128));
    post.position.set(x, 0.95, -0.1);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(1.7, 1.1, 0.08), std(0x4a2e18));
  frame.position.set(0, 1.6, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(1.6, 1.0),
    new THREE.MeshStandardMaterial({ map: signTexture(), roughness: 0.85 })
  );
  board.position.set(0, 1.6, 0.05);
  g.add(board);
  return g;
}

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

// ---------------------------------------------------------------- dunia
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
  sunDisc: boolean; sunDiscPos: [number, number, number]; sunDiscColor: number;
  moonDisc: boolean;
};
const LIGHTS: Record<string, LightParams> = {
  siang: { bg: 0x9fd4e8, hemi: 0xf2f8ff, hemiGround: 0x4a5a3a, hemiInt: 1.3, sun: 0xfff2d0, sunInt: 1.6, amb: 0x9ab0c0, ambInt: 0.5, sunDisc: true, sunDiscPos: [5.5, 7.5, -13.5], sunDiscColor: 0xffe9b0, moonDisc: false },
  senja: { bg: 0xffc98a, hemi: 0xffe0b0, hemiGround: 0x5a4a2a, hemiInt: 1.4, sun: 0xffb060, sunInt: 1.5, amb: 0xffd9a0, ambInt: 0.55, sunDisc: true, sunDiscPos: [-6.0, 4.2, -13.5], sunDiscColor: 0xffd080, moonDisc: false },
  malam: { bg: 0x0e1a2e, hemi: 0x2a3a55, hemiGround: 0x1a2418, hemiInt: 1.0, sun: 0xbfd4ff, sunInt: 0.5, amb: 0x223044, ambInt: 0.9, sunDisc: false, sunDiscPos: [0, 0, 0], sunDiscColor: 0xffffff, moonDisc: true },
  magis: { bg: 0x06181c, hemi: 0x0f2a28, hemiGround: 0x0a1a14, hemiInt: 0.85, sun: 0x66ffcc, sunInt: 0.3, amb: 0x0a2a26, ambInt: 0.85, sunDisc: false, sunDiscPos: [0, 0, 0], sunDiscColor: 0xffffff, moonDisc: true },
  hangat: { bg: 0x1a2438, hemi: 0xffe8c0, hemiGround: 0x3a2a1a, hemiInt: 1.1, sun: 0xffd090, sunInt: 0.8, amb: 0xffc890, ambInt: 0.7, sunDisc: false, sunDiscPos: [0, 0, 0], sunDiscColor: 0xffffff, moonDisc: true },
};

// Intensitas glow beat 5 (u = progres adegan 5, 0..1):
// membangun 0,25->1,6 (u<0,15) -> PUNCAK 1,95 di u=0,225 (jendela
// keyword 45,1-48,1 dtk = u 0,146-0,288) -> bertahan ~1,45.
function glowS5(u: number, f: number): number {
  if (u < 0.15) return lerp(0.25, 1.6, smooth(u / 0.15));
  if (u < 0.3) return 1.6 + 0.35 * Math.sin(((u - 0.15) / 0.15) * Math.PI);
  return 1.45 + 0.08 * Math.sin(f * 0.15);
}
// Glow di luar beat 5 (celah redup / pohon masih bercahaya).
function glowOther(sceneId: number): number {
  switch (sceneId) {
    case 1: return 0;
    case 2: return 0.35;
    case 3: return 0.3;
    case 4: return 0.5;
    case 6: return 0.9;
    default: return 0;
  }
}

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  sunDisc: THREE.Mesh;
  moonDisc: THREE.Mesh;
  beringin: ReturnType<typeof buildBeringin>;
  sign: THREE.Group;
  rain: THREE.Mesh[];
  rainBase: Float32Array;
  glowLight: THREE.PointLight;
  innerLight: THREE.PointLight;
  warmLight: THREE.PointLight;
  spot: THREE.SpotLight;
  beam: THREE.Mesh;
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xf2f8ff, 0x4a5a3a, 1.3);
  const sun = new THREE.DirectionalLight(0xfff2d0, 1.6);
  sun.position.set(6, 4, 6);
  const amb = new THREE.AmbientLight(0x9ab0c0, 0.5);
  root.add(hemi, sun, amb);
  const sunDisc = mesh(
    new THREE.CircleGeometry(1.1, 32),
    new THREE.MeshBasicMaterial({ color: 0xffe9b0, transparent: true, opacity: 0.9, fog: false })
  );
  sunDisc.position.set(5.5, 7.5, -13.5);
  root.add(sunDisc);
  const moonDisc = mesh(
    new THREE.CircleGeometry(0.8, 32),
    new THREE.MeshBasicMaterial({ color: 0xe8eef8, transparent: true, opacity: 0.95, fog: false })
  );
  moonDisc.position.set(-6.0, 8.0, -13.5);
  moonDisc.visible = false;
  root.add(moonDisc);

  // tanah rumput + jalan batu (fg) + jalan setapak ke pohon
  const tex = grassTexture();
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  const ground = mesh(new THREE.CircleGeometry(18, 32), new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  root.add(ground);
  const roadTex = cobbleTexture();
  roadTex.wrapS = roadTex.wrapT = THREE.RepeatWrapping;
  roadTex.repeat.set(4, 1);
  const road = mesh(new THREE.PlaneGeometry(22, 2.6), new THREE.MeshStandardMaterial({ map: roadTex, roughness: 1 }));
  road.rotation.x = -Math.PI / 2;
  road.position.set(0, 0.01, 3.9);
  root.add(road);
  const pathTex = cobbleTexture();
  pathTex.wrapS = pathTex.wrapT = THREE.RepeatWrapping;
  pathTex.repeat.set(1, 2);
  const path = mesh(new THREE.PlaneGeometry(2.4, 5.2), new THREE.MeshStandardMaterial({ map: pathTex, roughness: 1 }));
  path.rotation.x = -Math.PI / 2;
  path.position.set(0, 0.012, 1.3);
  root.add(path);

  // ---- BERINGIN RAKSASA (pusat alun-alun) ----
  const beringin = buildBeringin();
  beringin.group.position.set(0, 0, -2.5);
  root.add(beringin.group);

  // rumah-rumah di sekeliling alun-alun (bg)
  const houseSpecs: [number, number, number, number][] = [
    [-6.6, -6.8, 0.35, 0xffffff],
    [6.8, -6.4, -0.45, 0xf2e0c8],
    [8.6, 1.8, -1.1, 0xffffff],
    [-8.8, 2.2, 1.0, 0xe8d8b8],
  ];
  for (const [x, z, ry, tint] of houseSpecs) {
    const h = buildHouse(tint);
    h.position.set(x, 0, z);
    h.rotation.y = ry;
    root.add(h);
  }
  // menara jam (bg kiri belakang)
  const tower = buildClockTower();
  tower.position.set(-4.9, 0, -8.8);
  root.add(tower);

  // umbul-umbul di tepi jalan + tepi alun-alun
  const umbulSpecs: [number, number, string[]][] = [
    [-3.6, 3.4, ["#d83a2a", "#f2e8c8", "#e8a020"]],
    [3.6, 3.4, ["#2a7a4a", "#f2e8c8", "#d83a2a"]],
    [-5.4, -0.6, ["#e8a020", "#d83a2a", "#2a5a9a"]],
    [5.4, -0.6, ["#2a5a9a", "#f2e8c8", "#2a7a4a"]],
  ];
  for (const [x, z, cols] of umbulSpecs) {
    const u = buildUmbul(cols);
    u.position.set(x, 0, z);
    root.add(u);
  }

  // papan ALUN-ALUN (fg kiri, menghadap kamera wide)
  const sign = buildSign();
  sign.position.set(-1.9, 0, -0.2);
  root.add(sign);

  // pepohonan latar + bukit jauh (bg)
  for (const [x, z, seed] of [[-9.5, -11, 1], [9.5, -11.5, 2], [-12.5, -4, 3], [12.5, -5, 4], [0.5, -13.5, 5]] as const) {
    const tr = buildRainTree(seed);
    tr.position.set(x, 0, z);
    root.add(tr);
  }
  for (const [x, z, r, c] of [[-10, -15, 7, 0x4a6a8a], [0, -16, 8, 0x3a5a7a], [10, -15, 7, 0x4a6a8a]] as const) {
    const hill = mesh(new THREE.SphereGeometry(r, 20, 14), std(c, 1));
    hill.scale.y = 0.32;
    hill.position.set(x, -0.6, z);
    root.add(hill);
  }
  // bunga + rumput liar (fg)
  const flowerCols = [0xd84a6a, 0xe8a020, 0xc25a7a, 0xe8e0f0];
  for (let i = 0; i < 12; i++) {
    const fx = -6.5 + rnd() * 13;
    const fz = -1.5 + rnd() * 6.5;
    if (Math.hypot(fx, fz + 2.5) < 2.2) continue; // jangan menutupi pangkal pohon
    const stem = mesh(new THREE.CylinderGeometry(0.015, 0.02, 0.28, 6), std(0x3f7a34));
    stem.position.set(fx, 0.14, fz);
    root.add(stem);
    const bloom = outlined(new THREE.SphereGeometry(0.05, 10, 8), std(flowerCols[i % 4], 0.8), 1.08);
    bloom.position.set(fx, 0.3, fz);
    root.add(bloom);
  }
  for (let i = 0; i < 16; i++) {
    const gx = -7 + rnd() * 14;
    const gz = 2.0 + rnd() * 4.5;
    const tuft = mesh(new THREE.ConeGeometry(0.09, 0.35, 6), std(i % 2 ? 0x4a7a34 : 0x5a8a3c, 0.9));
    tuft.position.set(gx, 0.17, gz);
    root.add(tuft);
  }

  // hujan: 140 tetes (S2 ringan 50, S4-S6 deras 140)
  const rain: THREE.Mesh[] = [];
  const rainBase = new Float32Array(140 * 3);
  for (let i = 0; i < 140; i++) {
    rainBase[i * 3] = -8 + rnd() * 16;
    rainBase[i * 3 + 1] = rnd() * 4.5;
    rainBase[i * 3 + 2] = -6 + rnd() * 12;
    const drop = mesh(new THREE.BoxGeometry(0.015, 0.35, 0.015), new THREE.MeshBasicMaterial({ color: 0xbfd8e8, transparent: true, opacity: 0.4 }));
    drop.position.set(rainBase[i * 3], rainBase[i * 3 + 1], rainBase[i * 3 + 2]);
    root.add(drop);
    rain.push(drop);
  }

  // cahaya: glow teal di depan celah + di dalam batang + hangat penutup
  const glowLight = new THREE.PointLight(0x54ffd0, 0, 9, 1.6);
  glowLight.position.set(0, 1.6, -0.9);
  root.add(glowLight);
  const innerLight = new THREE.PointLight(0x54ffd0, 0, 6, 1.4);
  innerLight.position.set(0, 1.6, -2.5);
  root.add(innerLight);
  const warmLight = new THREE.PointLight(0xffc070, 0, 14, 1.5);
  warmLight.position.set(0, 2.5, 4);
  root.add(warmLight);

  // senter Dimas (hanya adegan 4): spotlight + kerucut cahaya
  const spot = new THREE.SpotLight(0xfff2c8, 0, 12, 0.42, 0.5, 1.2);
  spot.position.set(0, 1, 0);
  const spotTarget = new THREE.Object3D();
  spotTarget.position.set(0, 1.5, -1.35);
  root.add(spotTarget);
  spot.target = spotTarget;
  root.add(spot);
  const beam = mesh(
    new THREE.ConeGeometry(0.45, 1, 16, 1, true),
    new THREE.MeshBasicMaterial({ color: 0xfff2c8, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })
  );
  root.add(beam);

  return { root, hemi, sun, amb, sunDisc, moonDisc, beringin, sign, rain, rainBase, glowLight, innerLight, warmLight, spot, beam };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x9fd4e8);
  private dimas: RianChar;
  private ibu: RianChar;
  private anak: RianChar;
  private warga1: RianChar;
  private warga2: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);
    this.dimas = new RianChar(DIMAS_OUTFIT, 3);
    this.ibu = new RianChar(IBU_OUTFIT, 5);
    this.anak = new RianChar(ANAK_OUTFIT, 7);
    this.warga1 = new RianChar(WARGA1_OUTFIT, 2);
    this.warga2 = new RianChar(WARGA2_OUTFIT, 6);
    root.add(this.dimas.group, this.ibu.group, this.anak.group, this.warga1.group, this.warga2.group);
    // sanggul Ibu: bola kecil di belakang kepala (anak grup, ikut
    // menghadap kamera bersama kartu karakter)
    const bun = mesh(new THREE.SphereGeometry(0.1, 12, 10), std(0x2a1a12, 0.9));
    bun.position.set(0, 1.66, -0.2);
    this.ibu.group.add(bun);
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "dimas": return this.dimas;
      case "ibu": return this.ibu;
      case "anak": return this.anak;
      case "warga1": return this.warga1;
      case "warga2": return this.warga2;
      default: return null;
    }
  }

  private setLight(kind: string) {
    const W = this.dunia;
    const A = LIGHTS[kind] ?? LIGHTS.siang;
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
    (W.sunDisc.material as THREE.MeshBasicMaterial).color.set(A.sunDiscColor);
    W.moonDisc.visible = A.moonDisc;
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

    const all = [this.dimas, this.ibu, this.anak, this.warga1, this.warga2];
    for (const c of all) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      // Dimas adegan 4 BERJALAN mendekat: jauh (awal shot 1) -> dekat
      // lubang (akhir shot 1, tahan di shot 2). Pose-to-pose, bukan drift.
      let px = spec.x, py = spec.y ?? 0, pz = spec.z ?? -0.15;
      if (sceneId === 4 && spec.key === "dimas") {
        const k = smooth(clamp01(t / 150));
        px = lerp(DIMAS_FAR[0], DIMAS_NEAR[0], k);
        pz = lerp(DIMAS_FAR[2], DIMAS_NEAR[2], k);
      }
      c.group.position.set(px, py, pz);
      const scale = spec.scale ?? 1;
      c.group.scale.setScalar(scale);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY;
      c.faceCamera(cam.position);
    }

    // ---- GLOW + KUNANG-KUNANG ----
    const B = this.dunia.beringin;
    const glow = sceneId === 5 ? glowS5(u, f) : glowOther(sceneId);
    const glowMat = B.glowPlane.material as THREE.MeshBasicMaterial;
    glowMat.opacity = sceneId === 1 ? 0 : clamp01(glow / 1.2);
    const spriteMat = B.glowSprite.material as THREE.MeshBasicMaterial;
    spriteMat.opacity = clamp01(glow * 0.32);
    const bigMat = B.glowSpriteBig.material as THREE.MeshBasicMaterial;
    bigMat.opacity = clamp01(glow * 0.15);
    this.dunia.glowLight.intensity = glow * 2.2;
    this.dunia.innerLight.intensity = sceneId === 5 ? glow * 3.2 : glow * 0.8;
    this.dunia.warmLight.intensity = sceneId === 6 ? 1.4 : 0;
    // kunang-kunang di celah: redup S2-S3, terang S4-S6
    const crackMat = B.crackPoints.material as THREE.PointsMaterial;
    const crackOp: Record<number, number> = { 1: 0, 2: 0.5, 3: 0.4, 4: 0.65, 5: 0.95, 6: 0.85 };
    crackMat.opacity = crackOp[sceneId] ?? 0;
    B.crackPoints.visible = sceneId >= 2;
    // swarm padat HANYA di dalam batang (adegan 5): sayap bergetar =
    // osilasi kecil cepat (frekuensi tinggi, amplitudo 0,06).
    const swarmMat = B.swarm.material as THREE.PointsMaterial;
    swarmMat.opacity = sceneId === 5 ? clamp01(0.25 + 0.75 * (glow / 1.6)) : 0;
    B.swarm.visible = sceneId === 5;
    if (sceneId === 5) {
      const pos = B.swarm.geometry.attributes.position as THREE.BufferAttribute;
      const arr = pos.array as Float32Array;
      for (let i = 0; i < 320; i++) {
        const s = B.swarmSeed[i];
        arr[i * 3] = B.swarmBase[i * 3] + 0.06 * Math.sin(f * 0.9 + s);
        arr[i * 3 + 1] = B.swarmBase[i * 3 + 1] + 0.05 * Math.sin(f * 1.3 + s * 1.7);
        arr[i * 3 + 2] = B.swarmBase[i * 3 + 2] + 0.06 * Math.cos(f * 0.8 + s * 2.3);
      }
      pos.needsUpdate = true;
    }
    // interior cavity hanya relevan di adegan 5 (selalu ada di dunia,
    // tapi tak terlihat dari luar karena dinding batang menutupinya)
    B.innerShell.visible = true;

    // ---- HUJAN ----
    // S2: ringan (50 tetes, lambat). S4-S6: deras (140 tetes, cepat).
    // Di shot 2 adegan 5 (kamera DI DALAM batang) hujan disembunyikan —
    // tetes di luar batang akan tampak melayang di dalam rongga.
    const insideTrunk = sceneId === 5 && shotIdx === 1;
    const rainCount = sceneId === 2 ? 50 : sceneId >= 4 ? 140 : 0;
    const rainSpeed = sceneId === 2 ? 0.22 : 0.45;
    this.dunia.rain.forEach((drop, i) => {
      drop.visible = !insideTrunk && i < rainCount;
      if (drop.visible) {
        const base = this.dunia.rainBase;
        const y = 4.5 - (((f * rainSpeed + i * 0.83) % 4.5));
        drop.position.set(base[i * 3], y, base[i * 3 + 2]);
        drop.rotation.z = 0.12;
      }
    });

    // ---- SENTER DIMAS (hanya adegan 4) ----
    const spot = this.dunia.spot;
    const beam = this.dunia.beam;
    const showSpot = sceneId === 4;
    spot.intensity = showSpot ? 60 : 0;
    (beam.material as THREE.MeshBasicMaterial).opacity = showSpot ? 0.16 : 0;
    beam.visible = showSpot;
    if (showSpot) {
      const dx = this.dimas.group.position.x;
      const dz = this.dimas.group.position.z;
      const hand = new THREE.Vector3(dx + 0.15, 0.95, dz - 0.25);
      const hole = new THREE.Vector3(0, 1.5, -1.35);
      spot.position.copy(hand);
      const dir = new THREE.Vector3().subVectors(hole, hand);
      const len = dir.length();
      beam.position.copy(hand).addScaledVector(dir, 0.5);
      beam.scale.set(1, len, 1);
      beam.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().normalize().negate());
    }

    // ---- props ----
    this.dunia.sign.visible = scene.prop === "papan";

    void this.lastScene;
    this.lastScene = sceneId;
    void TOTAL;
  }
}
