// Dec04_1900 — Kamar Gilang, malam hari. Cicak HERO.
// STYLE (panduan-gaya-ributapasih.md):
//   - Karakter manusia: flat 2D cutout RianChar (kepala bulat SANGAT besar,
//     badan kecil, mata titik, outline hitam TEBAL, warna flat hangat,
//     mulut TERTUTUP (tanpa lip-sync).
//   - Lingkungan lebih realistis bertekstur: lantai kayu, dinding plester,
//     plafon + balok, jendela + bulan + bintang, lampu gantung hangat,
//     kasur, meja + wajan berminyak, lemari, rak buku, pintu.
//   - Seeded PRNG mulberry32 (seed 20261204) — JANGAN pakai Math.random()
//     tanpa seed di mana pun (anti-kedip, terbukti 28 Nov 2026).
//   - Gerakan pose-to-pose tegas dan cepat, tahan di pose akhir —
//     HINDARI sway/drift sinus lambat (aturan pengguna 28 Nov 2026).
//     (Pengecualian: nyamuk berdengung di sekitar lampu + setae yang
//     menyala satu per satu — itu serangga/cahaya, bukan karakter.)
// PROP UTAMA: CICAK — satu cicak yang dipindah per adegan (di plafon ->
// di dinding -> di kaca jendela -> tergelincir di wajan berminyak ->
// dikupas dari dinding -> dekat lampu -> kaki MAKRO bercahaya).
// SPEKTAKULER (S9): kaki makro — telapak raksasa + ~75 setae (rambut
// halus) bercahaya yang menyala satu per satu lalu terkelupas dari
// satu sisi saat cicak melangkah.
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
const rnd = mulberry32(20261204);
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

// Lantai kayu: papan cokelat hangat + serat + sambungan.
function woodTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#8a6a42";
    g.fillRect(0, 0, w, h);
    const rows = 8;
    for (let r = 0; r < rows; r++) {
      const y = (r * h) / rows;
      g.fillStyle = `rgba(${120 + rnd() * 40},${85 + rnd() * 30},${50 + rnd() * 20},0.55)`;
      g.fillRect(0, y, w, h / rows - 2);
      g.fillStyle = "rgba(40,26,12,0.8)";
      g.fillRect(0, y + h / rows - 2, w, 2);
      for (let i = 0; i < 14; i++) {
        g.strokeStyle = `rgba(60,40,20,${0.15 + rnd() * 0.2})`;
        g.lineWidth = 1 + rnd() * 1.5;
        const yy = y + rnd() * (h / rows - 4);
        g.beginPath();
        g.moveTo(0, yy);
        g.bezierCurveTo(w * 0.3, yy + (rnd() - 0.5) * 6, w * 0.7, yy + (rnd() - 0.5) * 6, w, yy);
        g.stroke();
      }
      g.fillStyle = "rgba(40,26,12,0.7)";
      g.fillRect(rnd() * w, y, 2, h / rows - 2);
    }
  });
}

// Dinding plester krem hangat + bercak lembut + retak halus.
function plasterTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#e8dcc0";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 46; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 14 + rnd() * 46;
      g.fillStyle = `rgba(${200 + rnd() * 30},${180 + rnd() * 25},${140 + rnd() * 25},${0.12 + rnd() * 0.16})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.7, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 900; i++) {
      g.fillStyle = `rgba(${150 + rnd() * 60},${130 + rnd() * 50},${100 + rnd() * 40},${0.15 + rnd() * 0.25})`;
      g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 2, 1 + rnd() * 2);
    }
  });
}

// Plafon: putih gading + garis sambungan panel.
function ceilingTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#f0ead8";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 30; i++) {
      g.fillStyle = `rgba(200,190,160,${0.10 + rnd() * 0.12})`;
      g.beginPath();
      g.ellipse(rnd() * w, rnd() * h, 20 + rnd() * 50, 14 + rnd() * 30, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    g.strokeStyle = "rgba(160,150,120,0.5)";
    g.lineWidth = 2;
    for (let x = 0; x <= w; x += 128) {
      g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke();
    }
    for (let y = 0; y <= h; y += 128) {
      g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke();
    }
  });
}

// Karpet: merah bata + motif garis krem.
function rugTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#a03a2a";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#e8d0a0";
    g.lineWidth = 6;
    g.strokeRect(14, 14, w - 28, h - 28);
    g.lineWidth = 3;
    g.strokeRect(30, 30, w - 60, h - 60);
    for (let x = 50; x < w - 40; x += 46) {
      g.fillStyle = "#e8d0a0";
      g.save();
      g.translate(x, h / 2);
      g.rotate(Math.PI / 4);
      g.fillRect(-9, -9, 18, 18);
      g.restore();
    }
  });
}

// Plakat "KAMAR GILANG": papan krem + bingkai cokelat + teks gelap.
// Teks PENDEK (2 kata) supaya terbaca utuh di shot lebar.
function plaqueTexture(): THREE.CanvasTexture {
  return canvasTex(512, 128, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#6b4a2f";
    g.lineWidth = 10;
    g.strokeRect(5, 5, w - 10, h - 10);
    g.fillStyle = "#3a2a18";
    g.font = "900 62px 'DejaVu Sans', Arial, sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("KAMAR GILANG", w / 2, h / 2 + 2);
  });
}

// ---------------------------------------------------------------- characters
// PAK AGUS (42 th, ayah): batik cokelat, celana gelap, kumis tipis.
// GILANG (9 th): piyama biru, rambut hitam — skala 0,62.
const AGUS_OUTFIT: Outfit = { jacket: "#8a6a42", pants: "#3a3a3a", boots: "#4a3426", hat: "hair", hair: "#1a1512", moustache: "#2a2018" };
const GILANG_OUTFIT: Outfit = { jacket: "#4a7ab8", pants: "#2e4a6a", boots: "#f4f1ea", hat: "hair", hair: "#1a1512" };
const SEED: Record<string, number> = { agus: 7, gilang: 21 };
// Kick 7 frame di momen twist (awal S8, 48,24 dtk, VAN DER WAALS)
// dan di momen spektakuler (awal S9, 63,28 dtk, kaki makro).
const KICKS: Kick[] = [[48.24, 0.6], [63.28, 0.6]];

// ---------------------------------------------------------------- cicak
// Cicak dibangun dalam ruang lokal: badan sepanjang sumbu X (kepala +X),
// punggung +Y, perut -Y. Mount:
//   plafon: rotation.x = PI (perut ke atas, menempel plafon)
//   dinding: rotation.x = PI/2 (perut ke -Z, menempel dinding belakang)
//   meja: tanpa rotasi (perut ke bawah)
function buildGecko(): THREE.Group {
  const g = new THREE.Group();
  const skin = std(0x8fae76, 0.85);
  const belly = std(0xd8e8b8, 0.9);
  // badan: elips pipih
  const body = outlined(new THREE.SphereGeometry(0.16, 18, 12), skin, 1.05);
  body.scale.set(1.7, 0.42, 0.95);
  g.add(body);
  // perut terang (di bawah badan)
  const bel = mesh(new THREE.SphereGeometry(0.15, 16, 10), belly);
  bel.scale.set(1.6, 0.3, 0.85);
  bel.position.set(0, -0.045, 0);
  g.add(bel);
  // kepala: bulat agak pipih + moncong
  const head = outlined(new THREE.SphereGeometry(0.11, 16, 12), skin, 1.05);
  head.scale.set(1.25, 0.55, 0.9);
  head.position.set(0.3, 0.01, 0);
  g.add(head);
  // mata: putih + pupil hitam, di atas kepala (menghadap ke bawah saat di plafon)
  for (const z of [-0.06, 0.06]) {
    const eye = mesh(new THREE.SphereGeometry(0.032, 10, 8), std(0xf8f4ea, 0.4));
    eye.position.set(0.34, 0.055, z);
    g.add(eye);
    const pupil = mesh(new THREE.SphereGeometry(0.016, 8, 6), basic(0x111111));
    pupil.position.set(0.35, 0.075, z);
    g.add(pupil);
  }
  // bintik punggung (ciri cicak rumah)
  for (let i = 0; i < 5; i++) {
    const dot = mesh(new THREE.SphereGeometry(0.018, 8, 6), std(0x4a6a3a, 0.9));
    dot.position.set(-0.18 + i * 0.09, 0.062, (i % 2 ? 0.05 : -0.05));
    g.add(dot);
  }
  // ekor: meruncing ke belakang, melengkung
  const tailCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-0.24, 0, 0),
    new THREE.Vector3(-0.42, 0.01, 0.05),
    new THREE.Vector3(-0.58, 0.02, 0.02),
    new THREE.Vector3(-0.68, 0.03, -0.04),
  ]);
  const tail = outlined(new THREE.TubeGeometry(tailCurve, 10, 0.035, 6), skin, 1.05);
  g.add(tail);
  // 4 kaki: paha miring keluar + telapak pipih + 3 jari mungil
  for (const [lx, lz, s] of [[0.16, 1, 1], [0.16, -1, 1], [-0.18, 1, -1], [-0.18, -1, -1]] as const) {
    const leg = new THREE.Group();
    leg.position.set(lx, -0.02, lz * 0.1);
    const upper = mesh(new THREE.CylinderGeometry(0.018, 0.024, 0.14, 6), skin);
    upper.position.set(0, -0.03, lz * 0.05);
    upper.rotation.x = lz * 0.9;
    upper.rotation.z = s * 0.25;
    leg.add(upper);
    const foot = outlined(new THREE.SphereGeometry(0.045, 10, 8), skin, 1.05);
    foot.scale.set(1.1, 0.35, 1.3);
    foot.position.set(s * 0.02, -0.055, lz * 0.13);
    leg.add(foot);
    for (let t = -1; t <= 1; t++) {
      const toe = mesh(new THREE.CylinderGeometry(0.006, 0.009, 0.05, 5), skin);
      toe.position.set(s * 0.02 + t * 0.012, -0.06, lz * 0.19);
      toe.rotation.x = lz * 1.2;
      toe.rotation.z = t * 0.35;
      leg.add(toe);
    }
    g.add(leg);
  }
  return g;
}

// Kaki MAKRO spektakuler: telapak raksasa + 5 jari + ~75 setae bercahaya.
// Dibangun dalam ruang lokal "terkelupas": telapak di atas, setae
// menghadap KE BAWAH (ke arah kamera di bawah plafon) — kaki sedang
// terkelupas dari plafon, jadi hutan setaenya terlihat. Group luar
// dimiringkan -0,45 rad supaya jari-jari mengarah ke kamera.
// RONDE 1: group sempat diputar rotation.x = PI (seperti cicak di plafon)
// sehingga setae menghadap ke ATAS (tersembunyi) dan telapak terbaca
// sebagai balon kuning — JANGAN dibalik lagi.
type Hair = { mesh: THREE.Mesh; mat: THREE.MeshStandardMaterial; x01: number; phase: number };
function buildMacroFoot(): { group: THREE.Group; hairs: Hair[]; glow: THREE.Mesh } {
  const g = new THREE.Group();
  const skin = std(0x8fae76, 0.85);
  // telapak raksasa, pipih
  const pad = outlined(new THREE.SphereGeometry(0.42, 22, 16), skin, 1.04);
  pad.scale.set(1.15, 0.22, 0.95);
  pad.position.set(0, 0.12, 0);
  g.add(pad);
  // tungkai: dari belakang telapak naik keluar frame (kaki tersambung
  // ke badan, bukan balon melayang)
  const legStub = outlined(new THREE.CylinderGeometry(0.1, 0.17, 0.8, 12), skin, 1.04);
  legStub.rotation.z = 1.05;
  legStub.position.set(-0.55, 0.35, 0);
  g.add(legStub);
  // 5 jari meruncing ke depan (+X / ke arah kamera), mengipas ke ±Z
  const hairs: Hair[] = [];
  const toeDirs: [number, number][] = [[1, 0], [0.92, 0.5], [0.92, -0.5], [0.72, 0.85], [0.72, -0.85]];
  toeDirs.forEach(([dx, dz], ti) => {
    const toe = outlined(new THREE.CylinderGeometry(0.1, 0.15, 0.7, 10), skin, 1.04);
    toe.rotation.z = Math.PI / 2 - 0.3;
    toe.rotation.y = -Math.atan2(dz, dx) * 0.45;
    toe.position.set(0.62 + dx * 0.12, 0.1, dz * 0.38);
    g.add(toe);
    // setae di bawah tiap jari: 7 helai sejajar, menghadap ke bawah
    for (let i = 0; i < 7; i++) {
      const hx = 0.5 + i * 0.1;
      const hz = dz * 0.38 + (i % 2 ? 0.05 : -0.05);
      hairs.push(makeHair(hx, hz, 0.6 + i * 0.06));
    }
  });
  // setae di bawah telapak: grid elips
  for (let ix = -3; ix <= 3; ix++) {
    for (let iz = -3; iz <= 3; iz++) {
      const ex = ix / 3.5;
      const ez = iz / 3.5;
      if (ex * ex + ez * ez > 1) continue;
      hairs.push(makeHair(ix * 0.11, iz * 0.11, (ix + 3) * 0.1 + iz * 0.03));
    }
  }
  function makeHair(x: number, z: number, phaseSeed: number): Hair {
    const mat = new THREE.MeshStandardMaterial({
      color: 0x2a4a3a, roughness: 0.6, metalness: 0,
      emissive: 0x7dffb0, emissiveIntensity: 0.15,
    });
    // kerucut panjang menghadap ke BAWAH (ujung ke kamera)
    const m = new THREE.Mesh(new THREE.ConeGeometry(0.028, 0.24, 6), mat);
    m.position.set(x, -0.02, z);
    m.rotation.x = Math.PI;
    g.add(m);
    return { mesh: m, mat, x01: clamp01((x + 0.5) / 1.5), phase: phaseSeed };
  }
  // halo cahaya lembut di bawah kaki: cakram dengan gradasi radial
  // (tengah terang -> tepi transparan) — ronde 2: cakram polos terbaca
  // sebagai gelembung pucat bertepi keras.
  const glowTex = canvasTex(256, 256, (g, w, h) => {
    const grad = g.createRadialGradient(w / 2, h / 2, 8, w / 2, h / 2, w / 2);
    grad.addColorStop(0, "rgba(125,255,176,0.85)");
    grad.addColorStop(0.55, "rgba(125,255,176,0.35)");
    grad.addColorStop(1, "rgba(125,255,176,0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
  });
  const glow = mesh(
    new THREE.CircleGeometry(0.9, 24),
    new THREE.MeshBasicMaterial({ map: glowTex, transparent: true, opacity: 0.0, depthWrite: false }),
  );
  glow.rotation.x = Math.PI / 2; // menghadap ke bawah (kamera di bawah plafon)
  glow.position.set(0.35, -0.2, 0);
  g.add(glow);
  return { group: g, hairs, glow };
}

// Nyamuk kecil: badan gelap + 2 sayap transparan.
function buildMosquito(): THREE.Group {
  const g = new THREE.Group();
  const body = mesh(new THREE.SphereGeometry(0.03, 8, 6), basic(0x1a1a1a));
  body.scale.set(1.8, 0.7, 0.7);
  g.add(body);
  for (const s of [-1, 1]) {
    const wing = mesh(
      new THREE.PlaneGeometry(0.09, 0.035),
      new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.45, side: THREE.DoubleSide, depthWrite: false }),
    );
    wing.position.set(-0.01, 0.02, s * 0.04);
    wing.rotation.x = s * 0.5;
    g.add(wing);
  }
  return g;
}

// ---------------------------------------------------------------- dunia
// Layout kamar (absolut): lantai y=0; dinding belakang z=-4; plafon y=3,4;
// kamera selalu dari selatan (z>0). Kasur (-2,6, -2,9), jendela (1,4, 2,1),
// meja (2,6, -2,2), lampu gantung (0,3, 2,5, 0,6).
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
  moonX: number; moonY: number; lampInt: number;
};
const LIGHTS: Record<string, LightParams> = {
  malam: { bg: 0x1a2440, hemi: 0x4a5a8a, hemiGround: 0x2a2018, hemiInt: 1.0, sun: 0x8aa0d0, sunInt: 0.9, amb: 0x3a4a6a, ambInt: 0.5, moonX: 1.9, moonY: 2.5, lampInt: 0.9 },
  tengah: { bg: 0x141c33, hemi: 0x3a4a7a, hemiGround: 0x241c14, hemiInt: 0.9, sun: 0x7a90c0, sunInt: 0.8, amb: 0x2e3c5c, ambInt: 0.5, moonX: 1.4, moonY: 2.2, lampInt: 1.1 },
  akhir: { bg: 0x1c2238, hemi: 0x4a4a6a, hemiGround: 0x2e2418, hemiInt: 0.9, sun: 0x8a7a9a, sunInt: 0.7, amb: 0x3a3a55, ambInt: 0.55, moonX: 0.9, moonY: 1.7, lampInt: 1.5 },
};

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  lampLight: THREE.PointLight;
  moon: THREE.Group;
  moonDisc: THREE.Mesh;
  stars: THREE.Mesh[];
} {
  const root = new THREE.Group();

  const hemi = new THREE.HemisphereLight(0x4a5a8a, 0x2a2018, 1.0);
  const sun = new THREE.DirectionalLight(0x8aa0d0, 0.9);
  sun.position.set(1.4, 4.5, -5); // cahaya bulan masuk lewat jendela
  const amb = new THREE.AmbientLight(0x3a4a6a, 0.5);
  root.add(hemi, sun, amb);

  // ---- lantai kayu + karpet ----
  // Lantai/plafon/dinding samping DIPANJANGKAN ke selatan (z -4..9):
  // ronde 2: kamera wide di 11,5-15,2 m melihat melewati tepi selatan
  // lantai/plafon (pita biru gelap kosong di atas/bawah frame).
  const floorTex = woodTexture();
  floorTex.wrapS = floorTex.wrapT = THREE.RepeatWrapping;
  floorTex.repeat.set(2, 3);
  const floor = mesh(new THREE.PlaneGeometry(8, 13), new THREE.MeshStandardMaterial({ map: floorTex, roughness: 0.9 }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0, 0, 2.5);
  root.add(floor);
  const rug = mesh(new THREE.PlaneGeometry(3.0, 2.0), new THREE.MeshStandardMaterial({ map: rugTexture(), roughness: 1 }));
  rug.rotation.x = -Math.PI / 2;
  rug.position.set(0, 0.01, 0.5);
  root.add(rug);

  // ---- dinding: belakang (z=-4) + barat (x=-4) + timur (x=4) ----
  const wallTex = plasterTexture();
  wallTex.wrapS = wallTex.wrapT = THREE.RepeatWrapping;
  wallTex.repeat.set(2, 1);
  const wallMat = new THREE.MeshStandardMaterial({ map: wallTex, roughness: 1 });
  const backWall = mesh(new THREE.PlaneGeometry(8, 3.4), wallMat);
  backWall.position.set(0, 1.7, -4);
  root.add(backWall);
  const westWall = mesh(new THREE.PlaneGeometry(13, 3.4), wallMat);
  westWall.rotation.y = Math.PI / 2;
  westWall.position.set(-4, 1.7, 2.5);
  root.add(westWall);
  const eastWall = mesh(new THREE.PlaneGeometry(13, 3.4), wallMat);
  eastWall.rotation.y = -Math.PI / 2;
  eastWall.position.set(4, 1.7, 2.5);
  root.add(eastWall);
  // lis dinding bawah (wainscot cokelat)
  for (const [x, z, ry, len] of [[0, -3.98, 0, 8], [-3.98, 2.5, Math.PI / 2, 13], [3.98, 2.5, -Math.PI / 2, 13]] as const) {
    const lis = mesh(new THREE.BoxGeometry(len, 0.18, 0.04), std(0x6b4a2f, 0.9));
    lis.position.set(x, 0.09, z);
    lis.rotation.y = ry;
    root.add(lis);
  }

  // ---- plafon + balok kayu ----
  const ceilTex = ceilingTexture();
  ceilTex.wrapS = ceilTex.wrapT = THREE.RepeatWrapping;
  ceilTex.repeat.set(2, 3);
  const ceil = mesh(new THREE.PlaneGeometry(8, 13), new THREE.MeshStandardMaterial({ map: ceilTex, roughness: 1 }));
  ceil.rotation.x = Math.PI / 2; // menghadap ke bawah
  ceil.position.set(0, 3.4, 2.5);
  root.add(ceil);
  for (const z of [-2, 0.5, 3]) {
    const beam = mesh(new THREE.BoxGeometry(8, 0.18, 0.22), std(0x6b4a2f, 0.9));
    beam.position.set(0, 3.32, z);
    root.add(beam);
  }

  // ---- jendela (1,4, 2,1) + langit malam + bulan + bintang ----
  const win = new THREE.Group();
  win.position.set(1.4, 2.1, -3.96);
  // langit malam di balik kaca
  const sky = mesh(new THREE.PlaneGeometry(1.8, 1.6), basic(0x0e1a3a));
  sky.position.z = -0.02;
  win.add(sky);
  // kaca: biru transparan
  const glass = mesh(
    new THREE.PlaneGeometry(1.8, 1.6),
    new THREE.MeshStandardMaterial({ color: 0x8ab0d0, transparent: true, opacity: 0.18, roughness: 0.1, metalness: 0.1 }),
  );
  glass.position.z = 0.03;
  win.add(glass);
  // kusen + palang tengah
  const frameMat = std(0x5d4128, 0.9);
  for (const [w, h, x, y] of [[1.9, 0.1, 0, 0.82], [1.9, 0.1, 0, -0.82], [0.1, 1.7, -0.92, 0], [0.1, 1.7, 0.92, 0], [1.8, 0.07, 0, 0], [0.07, 1.6, 0, 0]] as const) {
    const f = mesh(new THREE.BoxGeometry(w, h, 0.08), frameMat);
    f.position.set(x, y, 0.02);
    win.add(f);
  }
  // gorden: dua panel kain merah bata di sisi jendela
  for (const s of [-1, 1]) {
    const curtain = mesh(new THREE.PlaneGeometry(0.42, 1.9), std(0x8a3a2a, 1));
    curtain.position.set(s * 1.12, 0, 0.05);
    win.add(curtain);
  }
  root.add(win);
  // bulan + halo (posisi diatur per light kind; selalu di dalam jendela)
  const moon = new THREE.Group();
  const moonDisc = mesh(new THREE.CircleGeometry(0.22, 24), basic(0xffe9a8));
  moon.add(moonDisc);
  const moonGlow = mesh(
    new THREE.CircleGeometry(0.34, 24),
    new THREE.MeshBasicMaterial({ color: 0xffe9a8, transparent: true, opacity: 0.15, depthWrite: false }),
  );
  moonGlow.position.z = -0.01;
  moon.add(moonGlow);
  // kawah bulan: 2 bercak
  for (const [x, y, r] of [[-0.06, 0.05, 0.045], [0.07, -0.07, 0.035]] as const) {
    const crater = mesh(new THREE.CircleGeometry(r, 12), basic(0xd8c088));
    crater.position.set(x, y, 0.005);
    moon.add(crater);
  }
  moon.position.set(1.9, 2.5, -3.97);
  root.add(moon);
  // bintang di langit jendela
  const stars: THREE.Mesh[] = [];
  for (let i = 0; i < 14; i++) {
    const s = mesh(new THREE.CircleGeometry(0.015 + rnd() * 0.02, 6), basic(0xffffff));
    s.position.set(0.6 + rnd() * 1.6, 1.5 + rnd() * 1.3, -3.97);
    root.add(s);
    stars.push(s);
  }

  // ---- plakat KAMAR GILANG di atas kasur (x -1,7 — ronde 2: di -2,0
  // huruf "K" masih terpotong tepi kiri di S3) ----
  const plaque = mesh(new THREE.PlaneGeometry(1.8, 0.45), new THREE.MeshStandardMaterial({ map: plaqueTexture(), roughness: 0.9 }));
  plaque.position.set(-1.7, 2.3, -3.93);
  root.add(plaque);

  // ---- kasur (-2,6, -2,9): rangka + matras + bantal + selimut ----
  const bed = new THREE.Group();
  bed.position.set(-2.6, 0, -2.9);
  const frame = outlined(new THREE.BoxGeometry(1.6, 0.35, 2.2), std(0x6b4a2f, 0.9), 1.03);
  frame.position.y = 0.28;
  bed.add(frame);
  const headboard = outlined(new THREE.BoxGeometry(1.6, 0.9, 0.1), std(0x5d4128, 0.9), 1.03);
  headboard.position.set(0, 0.75, -1.05);
  bed.add(headboard);
  const mattress = outlined(new THREE.BoxGeometry(1.5, 0.22, 2.1), std(0xf0ead8, 0.95), 1.03);
  mattress.position.y = 0.55;
  bed.add(mattress);
  const pillow = outlined(new THREE.BoxGeometry(0.9, 0.14, 0.45), std(0xffffff, 0.95), 1.04);
  pillow.position.set(0, 0.68, -0.75);
  bed.add(pillow);
  const blanket = mesh(new THREE.BoxGeometry(1.5, 0.1, 1.2), std(0x4a7ab8, 0.95));
  blanket.position.set(0, 0.66, 0.35);
  bed.add(blanket);
  // kaki kasur
  for (const [x, z] of [[-0.7, -1], [0.7, -1], [-0.7, 1], [0.7, 1]] as const) {
    const leg = mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.12, 8), std(0x4a3426));
    leg.position.set(x, 0.06, z);
    bed.add(leg);
  }
  root.add(bed);

  // ---- meja (2,6, -2,2) + wajan berminyak + kursi ----
  const table = new THREE.Group();
  table.position.set(2.6, 0, -2.2);
  const top = outlined(new THREE.BoxGeometry(1.4, 0.08, 0.9), std(0x7a5a38, 0.9), 1.03);
  top.position.y = 0.76;
  table.add(top);
  for (const [x, z] of [[-0.6, -0.35], [0.6, -0.35], [-0.6, 0.35], [0.6, 0.35]] as const) {
    const leg = mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.74, 8), std(0x5d4128));
    leg.position.set(x, 0.38, z);
    table.add(leg);
  }
  // wajan berminyak: wajan hitam + minyak berkilau + gagang.
  // Wajan di TEPI DEPAN meja (z lokal 0,25) supaya cicak yang
  // tergelincir di atasnya tidak tertutup badan Agus (ronde 2: cicak
  // di wajan (z lokal 0) tertutup Agus yang berdiri di depannya).
  const pan = outlined(new THREE.CylinderGeometry(0.26, 0.22, 0.08, 18), std(0x2a2a2a, 0.6), 1.03);
  pan.position.set(-0.45, 0.84, 0.25);
  table.add(pan);
  const oil = mesh(new THREE.CircleGeometry(0.22, 18), new THREE.MeshStandardMaterial({ color: 0xd8a020, roughness: 0.05, metalness: 0.4 }));
  oil.rotation.x = -Math.PI / 2;
  oil.position.set(-0.45, 0.885, 0.25);
  table.add(oil);
  const handle = mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.4, 6), std(0x2a2a2a, 0.6));
  handle.rotation.z = Math.PI / 2;
  handle.position.set(0.0, 0.84, 0.25);
  table.add(handle);
  // gelas kaca di meja
  const glassCup = mesh(
    new THREE.CylinderGeometry(0.07, 0.06, 0.16, 12),
    new THREE.MeshStandardMaterial({ color: 0xb0d0e0, transparent: true, opacity: 0.5, roughness: 0.1 }),
  );
  glassCup.position.set(0.45, 0.88, 0.15);
  table.add(glassCup);
  root.add(table);
  // kursi kayu di sisi meja
  const chair = new THREE.Group();
  chair.position.set(3.5, 0, -1.2);
  chair.rotation.y = -0.5;
  const seat = outlined(new THREE.BoxGeometry(0.5, 0.06, 0.5), std(0x7a5a38, 0.9), 1.03);
  seat.position.y = 0.45;
  chair.add(seat);
  const back = outlined(new THREE.BoxGeometry(0.5, 0.6, 0.05), std(0x7a5a38, 0.9), 1.03);
  back.position.set(0, 0.8, -0.23);
  chair.add(back);
  for (const [x, z] of [[-0.2, -0.2], [0.2, -0.2], [-0.2, 0.2], [0.2, 0.2]] as const) {
    const leg = mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.45, 6), std(0x5d4128));
    leg.position.set(x, 0.22, z);
    chair.add(leg);
  }
  root.add(chair);

  // ---- lemari (3,7, 1,5) di dinding timur ----
  const wardrobe = new THREE.Group();
  wardrobe.position.set(3.7, 0, 1.5);
  const bodyW = outlined(new THREE.BoxGeometry(0.6, 2.2, 1.4), std(0x6b4a2f, 0.9), 1.03);
  bodyW.position.y = 1.1;
  wardrobe.add(bodyW);
  for (const z of [-0.35, 0.35]) {
    const door = mesh(new THREE.BoxGeometry(0.04, 1.9, 0.6), std(0x7a5a38, 0.9));
    door.position.set(-0.31, 1.1, z);
    wardrobe.add(door);
    const knob = mesh(new THREE.SphereGeometry(0.035, 8, 6), std(0xd8b060, 0.4));
    knob.position.set(-0.34, 1.1, z + (z > 0 ? -0.22 : 0.22));
    wardrobe.add(knob);
  }
  root.add(wardrobe);

  // ---- rak buku (-0,8, 1,6) di dinding belakang ----
  const shelf = new THREE.Group();
  shelf.position.set(-0.8, 1.6, -3.9);
  const board = mesh(new THREE.BoxGeometry(1.2, 0.05, 0.25), std(0x6b4a2f, 0.9));
  shelf.add(board);
  const bookCols = [0xc0353a, 0x2e6b34, 0xe8a020, 0x3a5a9a, 0x7a3a8a];
  for (let i = 0; i < 5; i++) {
    const book = mesh(new THREE.BoxGeometry(0.16, 0.32 + (i % 2) * 0.06, 0.18), std(bookCols[i], 0.9));
    book.position.set(-0.45 + i * 0.2, 0.19, 0);
    book.rotation.z = i === 4 ? -0.18 : 0;
    shelf.add(book);
  }
  root.add(shelf);

  // ---- pintu di dinding timur (3,95, 3,2) ----
  const door = new THREE.Group();
  door.position.set(3.95, 0, 3.2);
  door.rotation.y = -Math.PI / 2;
  const slab = outlined(new THREE.BoxGeometry(1.0, 2.2, 0.08), std(0x8a6a42, 0.9), 1.03);
  slab.position.y = 1.1;
  door.add(slab);
  for (const y of [0.6, 1.5]) {
    const panel = mesh(new THREE.BoxGeometry(0.7, 0.6, 0.02), std(0x7a5a38, 0.9));
    panel.position.set(0, y, 0.05);
    door.add(panel);
  }
  const knob = mesh(new THREE.SphereGeometry(0.04, 10, 8), std(0xd8b060, 0.4));
  knob.position.set(-0.35, 1.05, 0.08);
  door.add(knob);
  root.add(door);

  // ---- lampu gantung (0,3, 2,5, 1,6): kabel + kap + bohlam + cahaya ----
  // z 1,6 (di antara balok 0,5 dan 3,0) — ronde 1: di z 0,6 lampu
  // menempel balok dan cicak/kaki makro ikut menempel balok.
  const lamp = new THREE.Group();
  lamp.position.set(0.3, 0, 1.6);
  const cord = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.9, 6), basic(0x1a1a1a));
  cord.position.y = 2.95;
  lamp.add(cord);
  const shade = outlined(new THREE.ConeGeometry(0.32, 0.28, 18, 1, true), std(0xc0353a, 0.7), 1.03);
  shade.position.y = 2.48;
  lamp.add(shade);
  const bulb = mesh(new THREE.SphereGeometry(0.09, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffe9a8 }));
  bulb.position.y = 2.38;
  lamp.add(bulb);
  root.add(lamp);
  const lampLight = new THREE.PointLight(0xffb45a, 0.9, 9, 1.4);
  lampLight.position.set(0.3, 2.35, 1.6);
  root.add(lampLight);

  return { root, hemi, sun, amb, lampLight, moon, moonDisc, stars };
}

// ---- jalur langkah pose-to-pose cicak di plafon ----
// Tiap segmen: bergerak di 35% pertama (smoothstep), tahan di 65% sisa.
function stepPath(u: number, pts: [number, number, number][]): [number, number, number] {
  const n = pts.length - 1;
  if (n <= 0) return pts[0];
  const seg = Math.min(n - 1, Math.floor(u * n));
  const local = u * n - seg;
  const k = smooth(local / 0.35);
  const a = pts[seg];
  const b = pts[seg + 1];
  return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x1a2440);
  private agus: RianChar;
  private gilang: RianChar;
  private gecko: THREE.Group;
  private macroFoot: ReturnType<typeof buildMacroFoot>;
  private mosquito: THREE.Group;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);

    this.gecko = buildGecko();
    root.add(this.gecko);

    this.macroFoot = buildMacroFoot();
    // Kaki terkelupas: dimiringkan -0,45 rad (jari ke arah kamera),
    // TIDAK dibalik (ronde 1: rotation.x = PI membuat setae menghadap
    // ke atas dan telapak terbaca sebagai balon). Posisi x 1,1 (di luar
    // garis lampu gantung) dan z 1,6 (di antara balok).
    this.macroFoot.group.rotation.x = -0.45;
    this.macroFoot.group.position.set(1.1, 3.12, 1.6);
    root.add(this.macroFoot.group);

    this.mosquito = buildMosquito();
    this.mosquito.scale.setScalar(1.8); // nyamuk harus terbaca sebagai
    // titik bersayap di dekat lampu (ronde 3: skala 1,0 hampir tak terlihat)
    root.add(this.mosquito);

    this.agus = new RianChar(AGUS_OUTFIT, 7);
    this.gilang = new RianChar(GILANG_OUTFIT, 21);
    root.add(this.agus.group, this.gilang.group);
    void TOTAL;
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "agus": return this.agus;
      case "gilang": return this.gilang;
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
    W.lampLight.intensity = A.lampInt;
    // bulan bergeser ke bawah-kiri tiap babak (terlihat lewat jendela)
    W.moon.position.set(A.moonX, A.moonY, -3.97);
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
    for (const c of [this.agus, this.gilang]) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      c.group.scale.setScalar(spec.key === "gilang" ? 0.62 : (spec.scale ?? 1));
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY; // NO slow sinusoidal bob: poses change fast and hold, feet planted
      c.faceCamera(cam.position);
    }

    // ---- hero prop: CICAK (posisi + mount per adegan) ----
    const G = this.gecko;
    G.visible = true;
    G.rotation.set(0, 0, 0);
    // Jalur plafon z 1,5-1,7 (di antara balok 0,5 dan 3,0) — ronde 1:
    // jalur z 0,6 menempel balok sehingga cicak tertelan balok.
    const CEIL: [number, number, number][] = [[-0.2, 3.34, 1.7], [0.3, 3.34, 1.6], [0.8, 3.34, 1.5]];
    switch (sceneId) {
      case 1: {
        const p = stepPath(u, [[-0.6, 3.34, 1.6], [0.0, 3.34, 1.6], [0.5, 3.34, 1.5], [0.9, 3.34, 1.6]]);
        G.position.set(p[0], p[1], p[2]);
        G.rotation.x = Math.PI; // plafon
        break;
      }
      case 2: {
        const p = stepPath(u, CEIL);
        G.position.set(p[0], p[1], p[2]);
        G.rotation.x = Math.PI;
        break;
      }
      case 3: {
        const p = stepPath(u, [[0.8, 3.34, 1.5], [1.1, 3.34, 1.5], [1.3, 3.34, 1.4]]);
        G.position.set(p[0], p[1], p[2]);
        G.rotation.x = Math.PI;
        break;
      }
      case 4:
        // di dinding belakang, bersih tanpa bekas lem (x -0,2: di antara
        // plakat dan jendela; ronde 1: di -1,5 menabrak plakat yang digeser)
        G.position.set(-0.2, 2.0, -3.92);
        G.rotation.x = Math.PI / 2;
        break;
      case 5: {
        // shot-1 (u<0,55): di kaca jendela; shot-2: di wajan berminyak,
        // miring tergelincir
        if (u < 0.55) {
          G.position.set(1.4, 2.1, -3.92);
          G.rotation.x = Math.PI / 2;
        } else {
          // di wajan berminyak (tepi depan meja): miring tergelincir
          G.position.set(2.15, 0.9, -1.95);
          G.rotation.z = 0.18;
          G.rotation.y = 0.3;
        }
        break;
      }
      case 6: {
        // dikupas dari dinding: badan miring terangkat dari dinding
        // (peel 0 -> 0,3 rad di u 0,3-0,8), kaki depan terangkat
        const peel = smooth((u - 0.3) / 0.5) * 0.3;
        G.position.set(-0.5, 2.8, -3.92 + peel * 0.2);
        G.rotation.x = Math.PI / 2 - peel;
        break;
      }
      case 7: {
        const p = stepPath(u, [[0.1, 3.34, 1.6], [0.3, 3.34, 1.6], [0.5, 3.34, 1.7]]);
        G.position.set(p[0], p[1], p[2]);
        G.rotation.x = Math.PI; // plafon dekat lampu
        break;
      }
      case 8: {
        // shot-1: kaki makro menggantikan cicak kecil (close-up)
        if (shotIdx === 1) {
          G.visible = false;
        } else {
          const p = stepPath(u, [[0.3, 3.34, 1.6], [0.5, 3.34, 1.6]]);
          G.position.set(p[0], p[1], p[2]);
          G.rotation.x = Math.PI;
        }
        break;
      }
      case 9:
        G.visible = false; // hanya kaki makro
        break;
      case 10: {
        const p = stepPath(u, [[0.3, 3.34, 1.6], [0.4, 3.34, 1.55]]);
        G.position.set(p[0], p[1], p[2]);
        G.rotation.x = Math.PI;
        break;
      }
      case 11:
        G.position.set(0.3, 3.34, 1.6);
        G.rotation.x = Math.PI;
        break;
      default:
        G.position.set(0.3, 3.34, 1.6);
        G.rotation.x = Math.PI;
    }

    // ---- kaki MAKRO: hanya S8 shot-2 dan S9 ----
    const MF = this.macroFoot;
    const macroOn = sceneId === 9 || (sceneId === 8 && shotIdx === 1);
    MF.group.visible = macroOn;
    if (macroOn) {
      // attachU: di S8 kaki sudah menempel (mulai 0,55); di S9 menyala
      // satu per satu dari 0; peel mulai u 0,7 (S9 saja).
      const attachU = sceneId === 8 ? 0.55 + u * 0.45 : u;
      const peelU = sceneId === 9 ? clamp01((u - 0.7) / 0.3) : 0;
      let litSum = 0;
      for (const h of MF.hairs) {
        const attach = smooth((attachU * 1.15 - h.phase * 0.12) / 0.12);
        const peelK = smooth((peelU - h.x01) / 0.15);
        const lit = attach * (1 - peelK);
        litSum += lit;
        h.mat.emissiveIntensity = 0.15 + 2.4 * lit;
        h.mesh.scale.set(1, 0.3 + 0.7 * lit, 1);
      }
      const avgLit = litSum / Math.max(1, MF.hairs.length);
      (MF.glow.material as THREE.MeshBasicMaterial).opacity = 0.55 * avgLit * (1 - peelU * 0.6);
    }

    // ---- nyamuk: hanya S10, berdengung mengelilingi lampu ----
    const M = this.mosquito;
    M.visible = sceneId === 10;
    if (sceneId === 10) {
      const a = f * 0.06;
      M.position.set(0.3 + Math.cos(a) * 0.45, 2.5 + Math.sin(f * 0.09) * 0.12, 1.6 + Math.sin(a) * 0.45);
      M.rotation.y = -a;
    }

    void this.lastScene;
    this.lastScene = sceneId;
  }
}
