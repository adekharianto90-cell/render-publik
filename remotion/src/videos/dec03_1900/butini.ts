// Dec03_1900 — Pantai Desa, pohon kelapa miring ke laut.
// DUA DUNIA dalam satu scene graph (offset sumbu x): pantai desa (x=0,
// S1-S8, S10-S11) dan pantai lain (x=48, S9 montase).
// STYLE (panduan-gaya-ributapasih.md):
//   - Karakter manusia: flat 2D cutout RianChar (kepala bulat SANGAT besar,
//     badan kecil, mata titik, outline hitam TEBAL, warna flat hangat,
//     mulut TERTUTUP (tanpa lip-sync).
//   - Lingkungan lebih realistis bertekstur: pasir bergradasi + basah di
//     garis air, laut bergradasi + kilau matahari + garis arus, kulit kayu
//     kelapa, perahu nelayan, jaring, papan nama desa.
//   - Seeded PRNG mulberry32 (seed 20261203) — JANGAN pakai Math.random()
//     tanpa seed di mana pun (anti-kedip, terbukti 28 Nov 2026).
//   - Gerakan pose-to-pose tegas dan cepat, tahan di pose akhir —
//     HINDARI sway/drift sinus lambat (aturan pengguna 28 Nov 2026).
//     (Pengecualian: kelapa yang mengapung MAY bobot pelan 0,015 m,
//     garis arus + buih ombak bergerak — itu air/objek mengapung,
//     bukan karakter.)
// PROP UTAMA: KELAPA HERO — satu buah kelapa yang dipindah per adegan
// (di pasir -> di mahkota pohon -> JATUH ke laut + splash -> mengapung
// hanyut -> terbawa arus di senja). Pohon kelapa MIRING ke laut dengan
// derajat bervariasi (12-68 derajat, P4 68 derajat hampir rebah di atas
// air) dan tetap berbuah (tandan kelapa di tiap mahkota).
import * as THREE from "three";
import { STORY, FPS, SCENE_STARTS, SCENE_FRAMES, TOTAL } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";
import { type Outfit } from "../rian/toon";

export const BUTINI_FPS = FPS;
export const BUTINI_SCENE_FRAMES = SCENE_FRAMES;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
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

// Pasir pantai: krem hangat + bintik gelap/terang + butiran.
function sandTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#d8c49a";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 12 + rnd() * 42;
      g.fillStyle = `rgba(${190 + rnd() * 40},${160 + rnd() * 30},${110 + rnd() * 25},${0.18 + rnd() * 0.22})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 1200; i++) {
      g.fillStyle = `rgba(${120 + rnd() * 80},${95 + rnd() * 60},${60 + rnd() * 40},${0.25 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 2, 1 + rnd() * 2);
    }
    // kerang kecil: titik putih/merah muda
    for (let i = 0; i < 26; i++) {
      g.fillStyle = `rgba(${235 + rnd() * 20},${220 + rnd() * 20},${205 + rnd() * 20},0.9)`;
      g.beginPath();
      g.ellipse(rnd() * w, rnd() * h, 2 + rnd() * 3, 1.5 + rnd() * 2, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
  });
}

// Kulit kayu kelapa: cokelat + garis-garis cincin batang.
function barkTexture(): THREE.CanvasTexture {
  return canvasTex(256, 512, (g, w, h) => {
    g.fillStyle = "#7a5c38";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 26) {
      g.fillStyle = "rgba(50,34,16,0.55)";
      g.fillRect(0, y, w, 6);
      g.fillStyle = "rgba(150,115,75,0.5)";
      g.fillRect(0, y + 6, w, 3);
    }
    for (let i = 0; i < 70; i++) {
      g.fillStyle = `rgba(40,26,12,${0.15 + rnd() * 0.25})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 6 + rnd() * 14);
    }
  });
}

// Laut: gradasi biru-hijau (terang di garis pantai, dalam di cakrawala)
// + garis-garis arus tipis + kilau.
function seaTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    const grad = g.createLinearGradient(0, h, 0, 0);
    grad.addColorStop(0, "#7fc8d8"); // dekat pantai: dangkal, terang
    grad.addColorStop(0.45, "#3a8ab0");
    grad.addColorStop(1, "#1e5a8a"); // cakrawala: dalam
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 34; i++) {
      g.strokeStyle = `rgba(255,255,255,${0.10 + rnd() * 0.18})`;
      g.lineWidth = 1 + rnd() * 2;
      const y = rnd() * h;
      g.beginPath();
      g.moveTo(rnd() * w * 0.4, y);
      g.lineTo(w * 0.5 + rnd() * w * 0.5, y + (rnd() - 0.5) * 8);
      g.stroke();
    }
    for (let i = 0; i < 50; i++) {
      g.fillStyle = `rgba(10,50,80,${0.08 + rnd() * 0.12})`;
      g.beginPath();
      g.ellipse(rnd() * w, rnd() * h, 8 + rnd() * 26, 3 + rnd() * 6, 0, 0, Math.PI * 2);
      g.fill();
    }
  });
}

// Sabut kelapa: cokelat berserat + 3 mata gelap (ciri khas kelapa).
function huskTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#8a6a42";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 90; i++) {
      g.strokeStyle = `rgba(${60 + rnd() * 40},${40 + rnd() * 30},${20 + rnd() * 20},${0.3 + rnd() * 0.4})`;
      g.lineWidth = 1 + rnd() * 2;
      const x = rnd() * w;
      g.beginPath();
      g.moveTo(x, 0);
      g.lineTo(x + (rnd() - 0.5) * 30, h);
      g.stroke();
    }
    for (let i = 0; i < 3; i++) {
      const x = w * (0.3 + i * 0.2);
      const y = h * 0.32;
      g.fillStyle = "rgba(30,20,10,0.9)";
      g.beginPath();
      g.ellipse(x, y, 9, 11, 0, 0, Math.PI * 2);
      g.fill();
    }
  });
}

// Jaring nelayan: kisi-kisi tali cokelat di atas transparan.
function netTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.strokeStyle = "rgba(90,65,35,0.95)";
    g.lineWidth = 3;
    for (let x = 0; x <= w; x += 32) {
      g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke();
      g.beginPath(); g.moveTo(0, x); g.lineTo(w, x); g.stroke();
    }
    g.strokeStyle = "rgba(60,42,20,0.9)";
    g.lineWidth = 2;
    for (let i = -8; i < 16; i++) {
      g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32 + h, h); g.stroke();
    }
  });
}

// Papan nama desa DIHAPUS (ronde 7): papan 3,14 m tidak muat di wide
// 9:16 (setengah-FOV horizontal ~11,6 deg) tanpa menabrak kepala
// Darma/Dito — di (-3,3, -2,0) terbaca "...AI D..." terpotong
// (still f180 r7). Papan setengah terpotong lebih buruk daripada tidak
// ada: pantai sudah teridentifikasi oleh kelapa miring + perahu +
// jaring + laut. Fungsi buildSign + villageSignTexture ikut dihapus
// supaya tidak ada kode mati.

// ---------------------------------------------------------------- characters
// PAK DARMA (45 th, nelayan): baju biru, celana cokelat, topi anyam, kumis
// tipis gelap, badan agak tambun (stout).
// DITO (11 th): kaos kuning-oranye, celana biru, rambut hitam — skala 0,72.
const DARMA_OUTFIT: Outfit = { jacket: "#3a7ab8", pants: "#5a4a3a", boots: "#4a3426", hat: "cap", cap: "#8a6a42", moustache: "#2a2018", build: "stout" };
const DITO_OUTFIT: Outfit = { jacket: "#e8a020", pants: "#3b5b9a", boots: "#f4f1ea", hat: "hair", hair: "#1a1512" };
const SEED: Record<string, number> = { darma: 5, dito: 13 };
// Kick 7 frame di momen twist (awal S5, 39,86 dtk, kata MENGEJAR CAHAYA)
// dan di momen spektakuler (awal S8, 71,02 dtk, kelapa di ombak senja).
const KICKS: Kick[] = [[39.86, 0.6], [71.02, 0.6]];

// ---------------------------------------------------------------- props
// Pelepah kelapa MENYIRIP (bukan kerucut duri): tulang tengah melengkung
// (naik lalu terkulai di ujung) + anak daun di kedua sisi. Satu geometri
// tergabung per pelepah (vertex colors: tulang kuning-hijau, anak daun
// hijau) supaya jumlah mesh tetap wajar: 1 mesh per pelepah, bukan
// ratusan mesh kecil. Geometri lokal: tulang sepanjang +Z, anak daun
// menyamping ±X; pivot memiringkan pelepah ke atas-luar.
function buildFrondGeometry(len: number, green: number): THREE.BufferGeometry {
  const pos: number[] = [];
  const col: number[] = [];
  const cLeaf = new THREE.Color(green);
  const cRib = new THREE.Color(0x8a9a3a);
  const pushTri = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, cc: THREE.Color) => {
    pos.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z);
    col.push(cc.r, cc.g, cc.b, cc.r, cc.g, cc.b, cc.r, cc.g, cc.b);
  };
  // tulang: 12 segmen; naik melengkung (puncak ~0,27*len di tengah),
  // terkulai di ujung (ujung ~0,08*len DI BAWAH pangkal).
  const N = 12;
  const spine: THREE.Vector3[] = [];
  for (let i = 0; i <= N; i++) {
    const s = i / N;
    spine.push(new THREE.Vector3(0, len * (0.42 * Math.sin(s * Math.PI * 0.7) - 0.42 * s * s), len * s));
  }
  // tulang sebagai kotak-kotak tipis mengikuti tangen tulang
  // (urutan sudut: 0:(-,-,-) 1:(-,-,+) 2:(-,+,-) 3:(-,+,+) 4:(+,-,-)
  // 5:(+,-,+) 6:(+,+,-) 7:(+,+,+)).
  const boxIdx: [number, number, number][] = [
    [0, 1, 3], [0, 3, 2], [4, 7, 5], [4, 6, 7],
    [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6],
    [1, 7, 3], [1, 5, 7], [0, 2, 6], [0, 6, 4],
  ];
  for (let i = 0; i < N; i++) {
    const a = spine[i];
    const b = spine[i + 1];
    const mid = a.clone().add(b).multiplyScalar(0.5);
    const dir = b.clone().sub(a).normalize();
    const segLen = a.distanceTo(b) + 0.04;
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), dir);
    const m = new THREE.Matrix4().compose(mid, q, new THREE.Vector3(1, 1, 1));
    const hx = 0.024, hy = 0.018, hz = segLen / 2;
    const cs: THREE.Vector3[] = [];
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1]) {
      cs.push(new THREE.Vector3(sx * hx, sy * hy, sz * hz).applyMatrix4(m));
    }
    for (const [i0, i1, i2] of boxIdx) pushTri(cs[i0], cs[i1], cs[i2], cRib);
  }
  // anak daun: pasangan di kedua sisi tulang, 21 stasiun (s 0,125..0,958)
  // supaya pelepah padat menyirip (bukan duri bersela); terpanjang di
  // tengah pelepah (~0,32*len), mengecil ke ujung dan pangkal.
  const spineAt = (s: number) => {
    const f = Math.min(Math.max(s, 0), 1) * N;
    const i0 = Math.min(Math.floor(f), N - 1);
    const k = f - i0;
    return spine[i0].clone().lerp(spine[i0 + 1], k);
  };
  const spineTan = (s: number) => {
    const e = 0.02;
    return spineAt(Math.min(1, s + e)).sub(spineAt(Math.max(0, s - e))).normalize();
  };
  for (let j = 3; j <= 23; j++) {
    const s = j / 24;
    const S = spineAt(s);
    const T = spineTan(s);
    const ll = len * 0.32 * Math.sin(Math.PI * ((s - 0.05) / 0.95));
    if (ll < 0.05) continue;
    for (const side of [-1, 1] as const) {
      // arah anak daun: menyamping, sedikit ke arah ujung, terkulai ke bawah
      const D = new THREE.Vector3(side * 0.8, -0.25, 0).addScaledVector(T, 0.35).normalize();
      const W = new THREE.Vector3().crossVectors(T, D).normalize().multiplyScalar(0.075 * ll);
      const v0 = S.clone();
      const v2 = S.clone().addScaledVector(D, ll);
      const v1 = S.clone().addScaledVector(D, 0.45 * ll).addScaledVector(T, 0.08 * ll).add(W);
      const v3 = S.clone().addScaledVector(D, 0.45 * ll).addScaledVector(T, 0.08 * ll).sub(W);
      pushTri(v0, v1, v2, cLeaf);
      pushTri(v0, v2, v3, cLeaf);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  geo.computeVertexNormals();
  return geo;
}

// Pohon kelapa MIRING ke laut: batang melengkung halus seperti busur
// (Bézier kubik — BUKAN pow(t,1.7) yang membelok tajam di ujung atas),
// mahkota pelepah menyirip + tandan kelapa di ujung. leanDeg = sudut
// miring dari vertikal; leanDir = arah miring di bidang horizontal
// [dx, dz] — HARUS ada komponen ±x yang besar, karena miring lurus ke
// laut (-z, menjauhi kamera selatan) terpotong foreshortening dan terbaca
// sebagai batang TEGAK dari kamera (bukti: still f180/f1200 ronde 1 —
// semua batang tampak vertikal). Dengan komponen diagonal, batang miring
// terbaca jelas dari selatan sambil mahkota tetap jatuh ke arah laut.
function buildPalm(leanDeg: number, height: number, seed: number, leanDir: [number, number] = [0, -1]): THREE.Group {
  const g = new THREE.Group();
  const lean = (leanDeg * Math.PI) / 180;
  const dl = Math.hypot(leanDir[0], leanDir[1]) || 1;
  const dx = leanDir[0] / dl;
  const dz = leanDir[1] / dl;
  // Batang melengkung HALUS seperti busur (Bézier kubik): tangen vertikal
  // di pangkal, tangen setengah sudut miring di ujung — lengkungan merata
  // di sepanjang batang. Kode lama memakai pow(t,1.7) sehingga belokan
  // terkonsentrasi di ujung atas: ujung menunjuk ke samping dan mahkota
  // duduk di ujung tertekuk, terbaca seperti batang PATAH (bukti: f35
  // final). Ujung kurva TETAP di (H sin θ, H cos θ) seperti sebelumnya —
  // posisi mahkota, kelapa hero S5, cipratan, dan semua framing kamera
  // tidak berubah.
  const H = height;
  const sinL = Math.sin(lean);
  const cosL = Math.cos(lean);
  const top = new THREE.Vector3(H * sinL * dx, H * cosL, H * sinL * dz);
  const tipDir = new THREE.Vector3(Math.sin(lean / 2) * dx, Math.cos(lean / 2), Math.sin(lean / 2) * dz);
  const curve = new THREE.CubicBezierCurve3(
    new THREE.Vector3(0, -0.1, 0), // pangkal terkubur di pasir
    new THREE.Vector3(0, H / 3, 0), // tangen vertikal di pangkal
    top.clone().addScaledVector(tipDir, -H / 3),
    top,
  );
  const trunkMat = new THREE.MeshStandardMaterial({ map: barkTexture(), roughness: 1 });
  // outline batang: tabung hitam sedikit lebih besar (BUKAN outlined()
  // berskala 1,05 dari pangkal — skala dari origin menggeser ujung
  // ~0,27 m dan menonjol sebagai duri hitam di atas mahkota, bukti:
  // zoom f380 r1; rim-nya juga makin tebal ke arah ujung).
  const trunkOutline = mesh(
    new THREE.TubeGeometry(curve, 16, 0.2, 8),
    new THREE.MeshBasicMaterial({ color: 0x111111, side: THREE.BackSide }),
  );
  const trunk = mesh(new THREE.TubeGeometry(curve, 16, 0.17, 8), trunkMat);
  g.add(trunkOutline);
  g.add(trunk);
  // penutup ujung batang: bola sabut di pangkal mahkota (menutup ujung
  // tabung yang terbuka + alas mahkota tempat pelepah dan tandan menempel).
  const cap = outlined(new THREE.SphereGeometry(0.21, 12, 10), trunkMat, 1.05);
  cap.position.copy(top);
  g.add(cap);
  // Pangkal: gundukan pasir rendah (bukan silinder cokelat gelap — yang
  // lama terbaca sebagai POT tempat batang ditancapkan, bukti: f60
  // final). Dua gundukan tumpang-tindih supaya tidak terbaca elips
  // sempurna; batang mulai di y=-0,1 (terkubur) sehingga pohon tampak
  // tumbuh dari pasir.
  const moundR = 0.5 + H * 0.06;
  const moundH = 0.16 + H * 0.01;
  const moundMat = std(0xcdb488, 1);
  const mound = mesh(new THREE.SphereGeometry(1, 16, 12), moundMat);
  mound.scale.set(moundR, moundH, moundR);
  mound.position.y = 0.02;
  g.add(mound);
  const mound2 = mesh(new THREE.SphereGeometry(1, 16, 12), moundMat);
  mound2.scale.set(moundR * 0.62, moundH * 0.7, moundR * 0.62);
  mound2.position.set(0.35, 0.02, 0.25);
  g.add(mound2);

  // mahkota di ujung kurva
  const crown = new THREE.Group();
  crown.position.copy(top);
  const greens = [0x2f7a2f, 0x3a8a35, 0x27632b, 0x4a9a3a];
  // 11 pelepah menyirip per mahkota, tersusun radial; panjang pelepah
  // ikut tinggi pohon (pohon muda 1,6 m tidak berpelepah 2,6 m).
  const fronds = 11;
  const frondLen = Math.min(2.6, Math.max(1.0, height * 0.4));
  const hash01 = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  for (let i = 0; i < fronds; i++) {
    const a = (i / fronds) * Math.PI * 2 + seed * 0.35;
    const pivot = new THREE.Group();
    pivot.rotation.y = a;
    const len = frondLen * (0.9 + 0.2 * hash01(seed * 17 + i * 3.7));
    const frond = outlined(
      buildFrondGeometry(len, greens[(i + seed) % greens.length]),
      new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, side: THREE.DoubleSide }),
      1.02,
    );
    // pelepah menjulur ke atas-luar lalu terkulai (tulang melengkung);
    // sudut tegak bervariasi supaya mahkota penuh, bukan satu lapisan
    // datar; pelepah paling tegak dibatasi 66° supaya tidak menjulang
    // seperti antena
    frond.rotation.x = -(0.3 + (i % 4) * 0.22 + 0.2 * hash01(seed * 31 + i * 7.3));
    pivot.add(frond);
    crown.add(pivot);
  }
  // tandan kelapa: 4 buah cokelat di bawah mahkota (pohon tetap berbuah)
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2 + 0.5;
    const nut = outlined(
      new THREE.SphereGeometry(0.16, 12, 10),
      new THREE.MeshStandardMaterial({ map: huskTexture(), roughness: 1 }),
      1.05,
    );
    nut.position.set(Math.cos(a) * 0.28, -0.3 - (i % 2) * 0.12, Math.sin(a) * 0.28);
    crown.add(nut);
  }
  g.add(crown);
  return g;
}

// Perahu nelayan di pasir: lambung kayu + haluan + tiang + layar tergulung
// + cadik bambu (outrigger).
function buildBoat(): THREE.Group {
  const g = new THREE.Group();
  const wood = std(0x7a5a38, 0.9);
  const hull = outlined(new THREE.BoxGeometry(3.0, 0.5, 1.0), wood, 1.03);
  hull.position.y = 0.45;
  g.add(hull);
  // haluan meruncing
  const bow = outlined(new THREE.ConeGeometry(0.5, 1.1, 4), wood, 1.03);
  bow.rotation.z = -Math.PI / 2;
  bow.rotation.y = Math.PI / 4;
  bow.scale.set(1, 1, 0.5);
  bow.position.set(1.95, 0.45, 0);
  g.add(bow);
  // bibir lambung
  const rim = mesh(new THREE.BoxGeometry(3.0, 0.08, 1.06), std(0x5d4128));
  rim.position.y = 0.72;
  g.add(rim);
  // tiang layar + layar tergulung
  const mast = mesh(new THREE.CylinderGeometry(0.06, 0.08, 3.2, 8), std(0x5d4128));
  mast.position.set(-0.3, 2.2, 0);
  g.add(mast);
  const sail = mesh(new THREE.CylinderGeometry(0.14, 0.14, 2.2, 10), std(0xf2e8c8, 0.95));
  sail.rotation.z = Math.PI / 2;
  sail.position.set(-0.3, 1.5, 0);
  g.add(sail);
  // cadik: dua batang bambu + pelampung
  for (const z of [-1.3, 1.3]) {
    const pole = mesh(new THREE.CylinderGeometry(0.04, 0.04, 2.6, 6), std(0xb8a888, 0.9));
    pole.rotation.x = Math.PI / 2;
    pole.position.set(0.3, 0.55, z / 2);
    g.add(pole);
    const float = mesh(new THREE.CylinderGeometry(0.09, 0.09, 1.6, 8), std(0x8a6a42, 0.9));
    float.rotation.z = Math.PI / 2;
    float.position.set(0.3, 0.35, z);
    g.add(float);
  }
  return g;
}

// Jaring di rangka kayu + pelampung warna-warni.
function buildNet(): THREE.Group {
  const g = new THREE.Group();
  for (const x of [-1.1, 1.1]) {
    const post = mesh(new THREE.CylinderGeometry(0.07, 0.09, 1.9, 8), std(0x5d4128));
    post.position.set(x, 0.95, 0);
    g.add(post);
  }
  const bar = mesh(new THREE.CylinderGeometry(0.05, 0.05, 2.4, 8), std(0x5d4128));
  bar.rotation.z = Math.PI / 2;
  bar.position.set(0, 1.85, 0);
  g.add(bar);
  const netTex = netTexture();
  const net = mesh(
    new THREE.PlaneGeometry(2.2, 1.5),
    new THREE.MeshStandardMaterial({ map: netTex, transparent: true, side: THREE.DoubleSide, roughness: 0.9 }),
  );
  net.position.set(0, 1.05, 0.02);
  g.add(net);
  // pelampung di tepi atas jaring
  const cols = [0xc0353a, 0x2e6b34, 0xe8a020];
  for (let i = 0; i < 3; i++) {
    const f = mesh(new THREE.SphereGeometry(0.09, 10, 8), std(cols[i], 0.7));
    f.position.set(-0.7 + i * 0.7, 1.82, 0.1);
    g.add(f);
  }
  return g;
}

// (buildSign dihapus bersama papan nama — lihat catatan di atas.)

// Kelapa hero: sabut cokelat berserat + 3 mata gelap, outline hitam.
function buildCoconut(): THREE.Group {
  const g = new THREE.Group();
  const nut = outlined(
    new THREE.SphereGeometry(0.32, 22, 16),
    new THREE.MeshStandardMaterial({ map: huskTexture(), roughness: 1 }),
    1.04,
  );
  nut.scale.set(1.15, 0.95, 1.0);
  g.add(nut);
  return g;
}

// Dua kelapa muda hijau + sedotan bambu + satu belahan (daging putih).
function buildYoungCoconuts(): THREE.Group {
  const g = new THREE.Group();
  for (const [x, z] of [[-0.35, 0], [0.35, 0.12]] as const) {
    const nut = outlined(new THREE.SphereGeometry(0.24, 18, 14), std(0x5a8a3a, 0.9), 1.04);
    nut.scale.set(1, 0.95, 1);
    nut.position.set(x, 0.22, z);
    g.add(nut);
    const straw = mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.5, 6), std(0xd8c89a, 0.7));
    straw.position.set(x + 0.05, 0.55, z);
    straw.rotation.z = -0.25;
    g.add(straw);
  }
  // belahan kelapa muda: tempurung + daging putih
  const half = outlined(new THREE.SphereGeometry(0.24, 18, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), std(0x4a7a32, 0.9), 1.04);
  half.position.set(0, 0.02, 0.55);
  g.add(half);
  const flesh = mesh(new THREE.CircleGeometry(0.2, 18), std(0xf8f4ea, 0.6));
  flesh.rotation.x = -Math.PI / 2;
  flesh.position.set(0, 0.1, 0.55);
  g.add(flesh);
  return g;
}

// Tunas kelapa baru di pantai lain: kelapa terdampar + tunas hijau muda.
function buildSprout(): THREE.Group {
  const g = new THREE.Group();
  // kelapa terdampar setengah terkubur pasir
  const nut = outlined(
    new THREE.SphereGeometry(0.3, 18, 14),
    new THREE.MeshStandardMaterial({ map: huskTexture(), roughness: 1 }),
    1.04,
  );
  nut.scale.set(1.1, 0.8, 1.0);
  nut.position.set(0, 0.1, 0);
  nut.rotation.z = 0.4;
  g.add(nut);
  // tunas: 4 daun muda tegak
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2 + 0.4;
    const leaf = mesh(new THREE.ConeGeometry(0.09, 0.85, 5), std(i % 2 ? 0x5a9a3a : 0x6ab04a, 0.9));
    leaf.scale.set(1, 1, 0.25);
    leaf.position.set(Math.cos(a) * 0.12, 0.55, Math.sin(a) * 0.12);
    leaf.rotation.z = Math.cos(a) * 0.35;
    leaf.rotation.x = -Math.sin(a) * 0.35;
    g.add(leaf);
  }
  return g;
}

// Pulau jauh di cakrawala: bukit hijau gelap + 2 pohon siluet.
function buildIsland(): THREE.Group {
  const g = new THREE.Group();
  const hill = mesh(new THREE.ConeGeometry(3.2, 1.8, 16), std(0x2e5a3a, 1));
  hill.position.y = 0.7;
  g.add(hill);
  for (const [x, s] of [[-1.2, 0.9], [1.0, 1.1]] as const) {
    const tree = mesh(new THREE.SphereGeometry(0.5 * s, 10, 8), std(0x24502e, 1));
    tree.scale.set(1.4, 0.6, 1); // kanopi pipih, bukan bola (bola terbaca
    tree.position.set(x, 1.7, 0); // seperti buah mengapung — f2500 r4)
    g.add(tree);
  }
  return g;
}

// ---------------------------------------------------------------- dunia
// Layout (absolut): pasir y=0; LAUT di utara (z < 0), pasir + karakter di
// selatan (z > 0); kamera selalu dari selatan menghadap utara ke laut +
// matahari senja. Pohon kelapa MIRING ke laut (-z).
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
  sunDiscColor: number; sunDiscY: number; cloudColor: number; glitter: number;
};
const LIGHTS: Record<string, LightParams> = {
  sore: { bg: 0xffd9a0, hemi: 0xffe8c0, hemiGround: 0x8a7a52, hemiInt: 1.5, sun: 0xffd9a0, sunInt: 1.5, amb: 0xffd9b0, ambInt: 0.55, sunDiscColor: 0xffc23a, sunDiscY: 5.5, cloudColor: 0xfff2e0, glitter: 0.18 },
  senja: { bg: 0xff9a5a, hemi: 0xffc890, hemiGround: 0x5a4a30, hemiInt: 1.4, sun: 0xff8a3a, sunInt: 1.5, amb: 0xffb080, ambInt: 0.5, sunDiscColor: 0xff7a2a, sunDiscY: 3.2, cloudColor: 0xffb080, glitter: 0.3 },
  malam: { bg: 0x2e3d5c, hemi: 0x8a9ac0, hemiGround: 0x3a3a4a, hemiInt: 1.1, sun: 0xff9a50, sunInt: 1.2, amb: 0x6a7a9a, ambInt: 0.6, sunDiscColor: 0xff6a2a, sunDiscY: 2.0, cloudColor: 0x5a6a8a, glitter: 0.18 },
};

function buildZoneGround(cx: number): THREE.Group {
  const g = new THREE.Group();
  const tex = sandTexture();
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  const ground = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(cx, 0, 0);
  g.add(ground);
  // pasir basah gelap di garis air (z -0,2..0,8)
  const wet = mesh(new THREE.PlaneGeometry(34, 1.0), std(0xb89a6a, 1));
  wet.rotation.x = -Math.PI / 2;
  wet.position.set(cx, 0.015, 0.3);
  g.add(wet);
  return g;
}

function buildZoneSea(cx: number): { sea: THREE.Group; streaks: THREE.Mesh[]; streakBase: number[]; foam: THREE.Mesh; glitter: THREE.Mesh } {
  const g = new THREE.Group();
  const sea = mesh(
    new THREE.PlaneGeometry(34, 16),
    new THREE.MeshStandardMaterial({ map: seaTexture(), roughness: 0.3, metalness: 0.05 }),
  );
  sea.rotation.x = -Math.PI / 2;
  sea.position.set(cx, 0.03, -8);
  g.add(sea);
  // buih ombak di garis pantai
  const foam = mesh(
    new THREE.PlaneGeometry(34, 0.7),
    new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.5, depthWrite: false }),
  );
  foam.rotation.x = -Math.PI / 2;
  foam.position.set(cx, 0.05, 0.1);
  g.add(foam);
  // garis arus yang hanyut (deterministik)
  const streaks: THREE.Mesh[] = [];
  const streakBase: number[] = [];
  for (let i = 0; i < 5; i++) {
    const s = mesh(new THREE.PlaneGeometry(2.4 + i * 0.5, 0.09), basic(0xe8f4f8));
    (s.material as THREE.MeshBasicMaterial).transparent = true;
    (s.material as THREE.MeshBasicMaterial).opacity = 0.55;
    s.rotation.x = -Math.PI / 2;
    s.position.set(cx - 12 + i * 6, 0.06, -3 - i * 1.8);
    g.add(s);
    streaks.push(s);
    streakBase.push(s.position.x);
  }
  // jalur kilau matahari di atas air (dari cakrawala ke pantai) —
  // DIPERLEBAR (3,2 -> 9 m) dan digeser ke x +2,5 supaya jalur hanyut
  // kelapa (x 3,5 -> -1,5) berada di atas kilau, bukan di luar (bukti:
  // f2400 ronde 1 — kelapa kecil di kanan, di luar trapesium kilau).
  const glitter = mesh(
    new THREE.PlaneGeometry(9.0, 13),
    new THREE.MeshBasicMaterial({ color: 0xffd9a0, transparent: true, opacity: 0.18, depthWrite: false }),
  );
  glitter.rotation.x = -Math.PI / 2;
  glitter.position.set(cx + 2.5, 0.055, -6.5);
  g.add(glitter);
  return { sea: g, streaks, streakBase, foam, glitter };
}

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  sunDisc: THREE.Mesh;
  sunGlow: THREE.Mesh;
  clouds: THREE.Mesh[];
  streaks: THREE.Mesh[];
  streakBase: number[];
  foams: THREE.Mesh[];
  glitters: THREE.Mesh[];
  splash: THREE.Mesh[];
  rays: THREE.Group;
  windLines: THREE.Mesh[];
  young: THREE.Group;
  sprout: THREE.Group;
} {
  const root = new THREE.Group();

  const hemi = new THREE.HemisphereLight(0xffe8c0, 0x8a7a52, 1.5);
  const sun = new THREE.DirectionalLight(0xffd9a0, 1.5);
  sun.position.set(0, 6, 6);
  const amb = new THREE.AmbientLight(0xffd9b0, 0.55);
  root.add(hemi, sun, amb);

  // matahari senja + halo (posisi y diatur per light, x per zona)
  const sunDisc = mesh(
    new THREE.CircleGeometry(1.3, 32),
    new THREE.MeshBasicMaterial({ color: 0xffe9b0, transparent: true, opacity: 0.95, fog: false }),
  );
  sunDisc.position.set(0, 5.5, -14.5);
  root.add(sunDisc);
  const sunGlow = mesh(
    new THREE.CircleGeometry(2.8, 32),
    new THREE.MeshBasicMaterial({ color: 0xffd9a0, transparent: true, opacity: 0.22, fog: false, depthWrite: false }),
  );
  sunGlow.position.set(0, 5.5, -14.6);
  root.add(sunGlow);

  const streaks: THREE.Mesh[] = [];
  const streakBase: number[] = [];
  const foams: THREE.Mesh[] = [];
  const glitters: THREE.Mesh[] = [];
  const clouds: THREE.Mesh[] = [];

  // ---- ZONA PANTAI DESA (x=0) ----
  root.add(buildZoneGround(0));
  const sea0 = buildZoneSea(0);
  root.add(sea0.sea);
  streaks.push(...sea0.streaks);
  streakBase.push(...sea0.streakBase);
  foams.push(sea0.foam);
  glitters.push(sea0.glitter);

  // deretan kelapa miring ke laut (derajat bervariasi; P4 68 derajat
  // hampir rebah di atas air; semuanya tetap berbuah). Arah miring
  // DIAGONAL (laut + menyamping) supaya terbaca dari kamera selatan.
  // Mahkota P4 berakhir di (-4,8, 2,6, -4,8); mahkota P5 (tempat kelapa
  // jatuh) di (3,5, 5,4, -2,1).
  const palms: [number, number, number, number, [number, number]][] = [
    [-7.5, 0.8, 12, 6.5, [-0.5, -0.87]], [-5.0, 0.4, 22, 6.0, [-0.7, -0.71]],
    [-2.8, 0.9, 38, 6.8, [-0.6, -0.8]], [-1.2, 0.6, 68, 7.0, [-0.55, -0.83]],
    [1.8, 0.5, 30, 6.2, [0.55, -0.83]], [4.2, 0.9, 48, 6.5, [0.65, -0.76]],
    [6.8, 0.4, 58, 7.2, [0.75, -0.66]], [9.5, -0.5, 15, 5.5, [0.4, -0.9]],
    [-10.0, 0.2, 18, 6.0, [-0.5, -0.87]],
  ];
  palms.forEach(([x, z, lean, h, dir], i) => {
    const p = buildPalm(lean, h, i + 1, dir);
    p.position.set(x, 0, z);
    root.add(p);
  });
  // kelapa jatuh berserakan di pasir (tekstur + cerita: pohon berbuah)
  for (let i = 0; i < 6; i++) {
    const nut = outlined(
      new THREE.SphereGeometry(0.15 + rnd() * 0.05, 12, 10),
      new THREE.MeshStandardMaterial({ map: huskTexture(), roughness: 1 }),
      1.05,
    );
    nut.scale.set(1.15, 0.9, 1.0);
    nut.position.set(-8 + rnd() * 16, 0.12, 1.2 + rnd() * 2.6);
    nut.rotation.y = rnd() * 3;
    root.add(nut);
  }
  // perahu nelayan di pasir (kiri) + satu perahu di laut JAUH BARAT
  // (-8,5, -7,5): perahu lama di (6,5, -6,5) tepat di garis pandang
  // adegan 7-8 (timur) dan mendominasi frame (bukti: f2280/f2500 r2 —
  // perahu jadi subjek utama, bukan kelapa).
  const boat = buildBoat();
  boat.position.set(-6.0, 0, 3.8);
  boat.rotation.y = 0.45;
  root.add(boat);
  const boat2 = buildBoat();
  boat2.scale.setScalar(0.8);
  boat2.position.set(-8.5, -0.05, -7.5);
  boat2.rotation.y = -0.7;
  root.add(boat2);
  // jaring di rangka kayu — di SISI BARAT (-8,5, 4,5) dekat perahu
  // (sudut nelayan): di timur (4,6, 4,4) rangkanya 1,9 m dari kamera
  // adegan 7 dan memenuhi sepertiga kanan frame (still f2120 r5).
  const net = buildNet();
  net.position.set(-8.5, 0, 4.5);
  net.rotation.y = 0.35;
  root.add(net);
  // (papan nama dihapus ronde 7 — lihat catatan di atas.)
  // kayu apung + rumput laut di garis air
  const drift = mesh(new THREE.CylinderGeometry(0.09, 0.12, 2.2, 8), std(0x6b4a2f));
  drift.rotation.z = Math.PI / 2;
  drift.rotation.y = 0.5;
  drift.position.set(-3.4, 0.1, 0.9);
  root.add(drift);
  // rumput laut di garis air: gumpalan tidak beraturan (2 bola
  // tumpang-tindih), bukan cakram sempurna — cakram tunggal terbaca
  // seperti piringan hijau buatan (bukti: f2120/f2400 ronde 1).
  for (const [x, z] of [[-4.2, 0.7], [6.8, 0.6], [8.8, 0.9]] as const) {
    for (const [ox, oz, r] of [[0, 0, 0.26], [0.22, 0.1, 0.18]] as const) {
      const weed = mesh(new THREE.SphereGeometry(r, 10, 8), std(0x24502e, 1));
      weed.scale.set(1.4, 0.45, 1);
      weed.position.set(x + ox, 0.08, z + oz);
      root.add(weed);
    }
  }
  // gundukan pasir (S3: Darma menunjuk pasir) — TIGA gundukan rendah
  // tumpang-tindih supaya tidak terbaca sebagai elips sempurna / pancake
  // (bukti: f700/f2830 ronde 1 — elips tunggal mendominasi frame).
  for (const [x, z, sx, sy, sz] of [
    [-1.5, 2.4, 1.1, 0.22, 0.8], [-0.9, 2.6, 0.9, 0.18, 0.7], [-1.2, 2.1, 0.8, 0.16, 0.6],
  ] as const) {
    const mound = mesh(new THREE.SphereGeometry(0.55, 16, 12), std(0xc8b088, 1));
    mound.scale.set(sx, sy, sz);
    mound.position.set(x, 0.02, z);
    root.add(mound);
  }
  for (let i = 0; i < 5; i++) {
    for (const s of [-1, 1]) {
      const fp = mesh(new THREE.CircleGeometry(0.09, 10), std(0xa8885a, 1));
      fp.rotation.x = -Math.PI / 2;
      fp.scale.set(1, 1.7, 1);
      fp.position.set(-2.6 + i * 0.35 + s * 0.14, 0.02, 3.4 + (i % 2) * 0.12);
      root.add(fp);
    }
  }
  // pulau jauh di cakrawala (kiri)
  const island = buildIsland();
  island.position.set(-9, 0, -14.5);
  island.scale.setScalar(1.2);
  root.add(island);
  // awan senja
  for (const [x, y, z, s] of [[-6, 8.0, -13, 1.6], [5, 8.8, -13, 2.0], [0, 7.6, -14, 1.3]] as const) {
    const cl = mesh(
      new THREE.SphereGeometry(1, 14, 10),
      new THREE.MeshBasicMaterial({ color: 0xfff2e0, transparent: true, opacity: 0.85, fog: false }),
    );
    cl.scale.set(s, s * 0.32, 0.8);
    cl.position.set(x, y, z);
    root.add(cl);
    clouds.push(cl);
  }
  // burung camar: 3 bentuk V di langit
  for (const [x, y, z] of [[-3, 7.2, -10], [-1.5, 7.8, -11], [2.5, 7.0, -10.5]] as const) {
    const bird = new THREE.Group();
    for (const s of [-1, 1]) {
      const wing = mesh(new THREE.BoxGeometry(0.35, 0.03, 0.05), basic(0x2a2a2a));
      wing.position.x = s * 0.17;
      wing.rotation.z = s * 0.5;
      bird.add(wing);
    }
    bird.position.set(x, y, z);
    root.add(bird);
  }
  // cipratan (S6): dua cincin di titik kelapa jatuh (3.5, -2.3) —
  // di bawah mahkota P5 yang baru (3,5, 5,4, -2,1).
  const splash: THREE.Mesh[] = [];
  for (let i = 0; i < 2; i++) {
    const ring = mesh(
      new THREE.RingGeometry(0.2 + i * 0.07, 0.27 + i * 0.07, 24),
      new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.7, side: THREE.DoubleSide, depthWrite: false }),
    );
    ring.rotation.x = -Math.PI / 2;
    ring.position.set(3.5, 0.06, -2.3);
    ring.visible = false;
    root.add(ring);
    splash.push(ring);
  }
  // sinar keemasan fototropisme (S5): 3 poros dari matahari ke pohon —
  // opacity 0,10 + lebar 0,5: di 0,22/0,8 terbaca sebagai balok raksasa
  // (bukti: f1650 r2 — tiga trapesium pucat mendominasi langit).
  const rays = new THREE.Group();
  for (const [x, rot, len] of [[-1.6, 0.5, 7.5], [0.2, 0.15, 8.5], [1.8, -0.35, 7.0]] as const) {
    const ray = mesh(
      new THREE.PlaneGeometry(0.5, len),
      new THREE.MeshBasicMaterial({ color: 0xffd9a0, transparent: true, opacity: 0.1, side: THREE.DoubleSide, depthWrite: false }),
    );
    ray.position.set(x, 3.4, -5.0);
    ray.rotation.z = rot;
    rays.add(ray);
  }
  rays.visible = false;
  root.add(rays);
  // garis angin (S4): 4 garis putih bergerak searah — DIPINDAH ke atas
  // LAUT (y 1,4-2,6, z -3,2..-4,4) supaya kontras dengan air gelap;
  // di langit pucat nyaris tak terlihat (bukti: f1050 ronde 1).
  const windLines: THREE.Mesh[] = [];
  for (let i = 0; i < 4; i++) {
    const w = mesh(
      new THREE.PlaneGeometry(2.4, 0.07),
      new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.7, side: THREE.DoubleSide, depthWrite: false }),
    );
    w.position.set(-8 + i * 4, 1.4 + i * 0.4, -3.2 - i * 0.4);
    w.visible = false;
    root.add(w);
    windLines.push(w);
  }

  // ---- ZONA PANTAI LAIN (x=48, S9 montase) ----
  root.add(buildZoneGround(48));
  const sea48 = buildZoneSea(48);
  root.add(sea48.sea);
  streaks.push(...sea48.streaks);
  streakBase.push(...sea48.streakBase);
  foams.push(sea48.foam);
  glitters.push(sea48.glitter);
  // dua kelapa di pantai lain + satu pohon muda (tunas besar)
  const p48a = buildPalm(25, 6.0, 31, [-0.6, -0.8]);
  p48a.position.set(44.5, 0, 0.6);
  root.add(p48a);
  const p48b = buildPalm(40, 5.2, 32, [0.6, -0.8]);
  p48b.position.set(52.0, 0, -0.4);
  root.add(p48b);
  const young48 = buildPalm(8, 1.6, 33, [0.3, -0.95]);
  young48.position.set(50.5, 0, 1.2);
  root.add(young48);
  // kelapa jatuh berserakan di pantai lain (latar S9 tidak kosong)
  for (let i = 0; i < 3; i++) {
    const nut = outlined(
      new THREE.SphereGeometry(0.15, 12, 10),
      new THREE.MeshStandardMaterial({ map: huskTexture(), roughness: 1 }),
      1.05,
    );
    nut.scale.set(1.15, 0.9, 1.0);
    nut.position.set(45.5 + i * 2.2, 0.12, 2.2 + (i % 2) * 0.8);
    nut.rotation.y = rnd() * 3;
    root.add(nut);
  }
  const island48 = buildIsland();
  island48.position.set(54, 0, -14.5);
  root.add(island48);
  for (const [x, y, z, s] of [[43, 8.2, -13, 1.5], [53, 8.8, -13, 1.8]] as const) {
    const cl = mesh(
      new THREE.SphereGeometry(1, 14, 10),
      new THREE.MeshBasicMaterial({ color: 0xffb080, transparent: true, opacity: 0.85, fog: false }),
    );
    cl.scale.set(s, s * 0.32, 0.8);
    cl.position.set(x, y, z);
    root.add(cl);
    clouds.push(cl);
  }

  // kelapa muda hijau + sedotan (S10) di bawah pohon paling miring
  const young = buildYoungCoconuts();
  young.position.set(-1.0, 0, 2.4);
  root.add(young);
  // tunas baru (S9) di pantai lain
  const sprout = buildSprout();
  sprout.position.set(48.5, 0, 1.5);
  root.add(sprout);

  return {
    root, hemi, sun, amb, sunDisc, sunGlow, clouds, streaks, streakBase,
    foams, glitters, splash, rays, windLines, young, sprout,
  };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xffd9a0);
  private darma: RianChar;
  private dito: RianChar;
  private coconut: THREE.Group;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;
  private tmpV = new THREE.Vector3();

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);

    this.coconut = buildCoconut();
    root.add(this.coconut);

    this.darma = new RianChar(DARMA_OUTFIT, 5);
    this.dito = new RianChar(DITO_OUTFIT, 13);
    root.add(this.darma.group, this.dito.group);
    void TOTAL;
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "darma": return this.darma;
      case "dito": return this.dito;
      default: return null;
    }
  }

  private setLight(kind: string, zoneX: number) {
    const W = this.dunia;
    const A = LIGHTS[kind] ?? LIGHTS.sore;
    this.background.set(A.bg);
    W.hemi.color.set(A.hemi);
    W.hemi.groundColor.set(A.hemiGround);
    W.hemi.intensity = A.hemiInt;
    W.sun.color.set(A.sun);
    W.sun.intensity = A.sunInt;
    W.amb.color.set(A.amb);
    W.amb.intensity = A.ambInt;
    (W.sunDisc.material as THREE.MeshBasicMaterial).color.set(A.sunDiscColor);
    (W.sunGlow.material as THREE.MeshBasicMaterial).color.set(A.sunDiscColor);
    W.sunDisc.position.set(zoneX, A.sunDiscY, -14.5);
    W.sunGlow.position.set(zoneX, A.sunDiscY, -14.6);
    for (const c of W.clouds) (c.material as THREE.MeshBasicMaterial).color.set(A.cloudColor);
    for (const gl of W.glitters) (gl.material as THREE.MeshBasicMaterial).opacity = A.glitter;
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    // Adegan bervariasi: t = frame lokal dari SCENE_STARTS, bukan f % 300.
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    const zoneX = sceneId === 9 ? 48 : 0;
    this.setLight(scene.light, zoneX);

    // garis arus laut hanyut mengikuti arus (deterministik dari frame)
    this.dunia.streaks.forEach((s, i) => {
      const base = this.dunia.streakBase[i];
      const zone = base > 40 ? 48 : 0;
      s.position.x = zone + (((base - zone + f * 0.015) % 34) + 34) % 34 - 17;
    });
    // buih ombak berdenyut pelan di garis pantai (air, bukan karakter)
    this.dunia.foams.forEach((fo, i) => {
      (fo.material as THREE.MeshBasicMaterial).opacity = 0.4 + 0.18 * Math.sin(f * 0.02 + i * 1.9);
    });

    // Rian camera: long shots (~7 s), one mid-scene reframe at 55%
    // (glide if small, cut if big), slow exponential push-in, 7-frame
    // kicks at the twist + spectacular. See ../nov30_rian/rianCam.ts.
    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // driveCam DULU, baru karakter: RianChar.faceCamera() memakai
    // cam.position — kalau driveCam belakangan, faceCamera memakai posisi
    // kamera frame SEBELUMNYA. Di render video itu hanya lag 1 frame,
    // tapi di renderStill tiap still adalah halaman baru (kamera masih di
    // posisi default (0,0,5)) sehingga manusia menghadap BARAT dan tampak
    // seperti garis tipis dari kamera selatan (bukti: ranger jadi sliver
    // di f1700/f1850 ronde 6-7).
    driveCam(cam, plan, t, f, KICKS);

    // sembunyikan semua karakter, tampilkan yang ada di adegan ini
    for (const c of [this.darma, this.dito]) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      // Dito anak kecil: skala grup 0,72 (kepala y = 1,44 x 0,72).
      c.group.scale.setScalar(spec.key === "dito" ? 0.72 : (spec.scale ?? 1));
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY; // NO slow sinusoidal bob (user, 28 Nov 2026): poses change fast and hold, feet planted
      c.faceCamera(cam.position);
    }

    // ---- hero prop: KELAPA (posisi per adegan) ----
    const P = this.coconut;
    P.visible = true;
    P.scale.setScalar(1);
    const bob = Math.sin(f * 0.08) * 0.015; // bobot pelan kelapa mengapung
    switch (sceneId) {
      case 1: case 2: case 4:
        P.position.set(1.0, 0.16, 2.4); // di pasir dekat Dito
        break;
      case 3: P.position.set(0.3, 0.16, 2.2); break; // dekat gundukan pasir
      case 5: P.position.set(3.5, 5.1, -2.1); break; // di mahkota P5 (akan jatuh)
      case 6: {
        // jatuh dari mahkota P5 (y 5,1) ke air (y 0,12): jatuh dipercepat
        // (kuadrat) di 45% pertama, lalu mengapung di ombak.
        const k = clamp01(u / 0.45);
        const y = 5.1 - 4.98 * k * k;
        P.position.set(3.5, Math.max(0.12, y) + (k >= 1 ? bob : 0), -2.1 - 0.2 * k);
        break;
      }
      case 7: // hanyut mengikuti arus KE BARAT (ke arah matahari):
        // x 3,5 -> 1,0, z -2,3 -> -3,2 — jalur lama ke timur (x 6,2-9,2)
        // menabrak rumpun P6/P7: batangnya memenuhi frame adegan 8
        // (bukti: f2400 r3 — batang P7 diagonal 40% frame).
        P.position.set(3.5 - u * 2.5, 0.12 + bob, -2.3 - u * 0.9);
        break;
      case 8: // SPEKTAKULER: arus membawanya pergi: x 1,0 -> -1,5
        P.position.set(1.0 - u * 2.5, 0.12 + bob, -3.2 - u * 0.8);
        break;
      case 9: case 10: case 11: P.visible = false; break; // S9 tunas, S10 kelapa muda
      default: P.position.set(1.0, 0.16, 2.4);
    }

    // ---- props per adegan ----
    const D = this.dunia;
    D.young.visible = sceneId === 10;
    D.sprout.visible = sceneId === 9;
    D.rays.visible = sceneId === 5;
    // garis angin (S4): bergerak searah dari laut ke darat, melintas frame
    D.windLines.forEach((w, i) => {
      w.visible = sceneId === 4;
      if (sceneId === 4) {
        w.position.x = -9 + (((f * 0.06 + i * 4.5) % 20) + 20) % 20;
      }
    });
    // cipratan (S6): cincin membesar lalu hilang setelah kelapa mendarat
    const splashOn = sceneId === 6 && u >= 0.4 && u < 0.85;
    D.splash.forEach((r, i) => {
      r.visible = splashOn;
      if (splashOn) {
        const k = (u - 0.4) / 0.45;
        r.scale.setScalar(1 + k * 1.8 + i * 0.3);
        (r.material as THREE.MeshBasicMaterial).opacity = 0.7 * (1 - k);
      }
    });

    void this.lastScene;
    this.lastScene = sceneId;
  }
}
