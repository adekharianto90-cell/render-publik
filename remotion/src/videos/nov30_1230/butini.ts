// Nov30_1230 — los pasar Mbok Darmi rendered with code (Remotion + three.js).
// STYLE (locked, from the Bu Tini reference video + the
// bu-tini-style-storytelling skill; 30 Nov rule: NO Bu Tini, NO warung —
// new characters + new location per video, same formula as @kononkatanyaya):
//   - Characters: flat 2D cutout look, VERY large round head (~half the total
//     height), small body, big black dot eyes with a white highlight, THICK
//     black outline (inverted hull), flat warm colours, faces read through
//     eyebrows + mouth only, mouths CLOSED.
//   - Los pasar: long dark-wood trading table with colourful vegetables
//     (sawi, kangkung, bayam, wortel, cabai merah), woven bamboo baskets,
//     a blue water bucket, banana leaves, a readable "SAYUR MBOK DARMI"
//     signboard + a "DAFTAR HARGA" price board, corrugated zinc roof,
//     warm midday light.
//   - Central mystery prop: a bunch of sawi, fresh (tegak, berembun) vs
//     layu (drooped, pale). No wall clock in this world.
// MODULAR: story.ts picks PropKind + PropState per scene, so one composition
// serves many stories. Seeded PRNG only — never Math.random() unseeded
// (anti-flicker, 28 Nov 2026).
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

// Los signboard: green board, bold white text — readable in wide shots.
// Text is drawn with a canvas texture (deterministic, no random), so it
// stays sharp and identical on every render page.
function plasterTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#d9c9a3";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 16 + rnd() * 55;
      g.fillStyle = `rgba(${150 + rnd() * 40},${120 + rnd() * 30},${85 + rnd() * 20},${0.15 + rnd() * 0.22})`;
      g.beginPath();
      g.ellipse(x, y, r, r * (0.5 + rnd() * 0.7), rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    // faint damp stain near the bottom (los pasar after rain)
    g.fillStyle = "rgba(120,100,70,0.18)";
    g.fillRect(0, h - 60, w, 60);
  });
}

function signTexture(): THREE.CanvasTexture {
  return canvasTex(1280, 192, (g, w, h) => { // 30 Nov: kanvas dilebarkan 1024->1280 supaya teks tidak memenuhi penuh papan
    g.fillStyle = "#1d5c2e";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 10;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.font = "900 88px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("SAYUR MBOK DARMI", w / 2, h / 2 + 4);
  });
}

// Price board (los pasar): "DAFTAR HARGA" + readable vegetable prices.
function ledgerTexture(): THREE.CanvasTexture {
  return canvasTex(512, 384, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#1d5c2e";
    g.lineWidth = 8;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#1d5c2e";
    g.font = "900 58px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.fillText("DAFTAR", w / 2, 84);
    g.fillText("HARGA", w / 2, 152);
    g.fillStyle = "#333333";
    g.font = "700 34px 'DejaVu Sans', sans-serif";
    g.textAlign = "left";
    const items = ["Sawi 5rb", "Kangkung 4rb", "Bayam 4rb", "Wortel 8rb", "Cabai 12rb"];
    items.forEach((n, i) => g.fillText(n, 56, 214 + i * 34));
  });
}

// ---------------------------------------------------------------- characters
// RIANSHORT CHARACTERS (restyle 28 Nov 2026). The Bu Tini cutout builder
// (buildChar / setExpr / POSE_KEYS) is gone: characters are RianChar cards
// drawn by rian/toon.ts bodyFront — the same code that draws Rian
// (see ../nov30_rian/rianChar.ts). Outfits keep each person's identity.
// The world, props, signs, clocks, captions, scripts, titles, durations
// and VO are unchanged.
const DARMI_OUTFIT = { jacket: "#c86a5a", pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: "#c86a5a", skin: "#f5c9a0" }; // Mbok Darmi: kebaya terakota + kerudung (bonnet Rian, emas) + rok panjang
const SINTA_OUTFIT = { jacket: "#f2e8c8", pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: "#f2e8c8", skin: "#ffe2c2" }; // Sinta: pembeli muda, baju krem
const YUNI_OUTFIT = { jacket: "#7a9a4a", pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: "#7a9a4a", skin: "#ecd0b6" }; // Yuni: pedagang sebelah, baju hijau
const SEED: Record<string, number> = { darmi: 3, sinta: 4, yuni: 5 }; // head-shape seeds (1..7 = distinct bean heads)
const KICKS: Kick[] = [[50, 0.9], [60, 0.6]]; // 7-frame impact kicks at the twist / shock beats

// ---------------------------------------------------------------- los pasar
// Layout (units): table top y=1.06, table front z=1.35, back wall z=-2.6,
// characters stand behind the table at z ~ -0.15, buyers in front at z ~ 2.2.
const COUNTER_TOP = 1.06;

function buildLosPasar(): {
  root: THREE.Group;
  bulb: THREE.Mesh;
  bulbLight: THREE.PointLight;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
} {
  const root = new THREE.Group();
  const wood = woodTexture();
  const plaster = plasterTexture();
  const weave = weaveTexture();

  // back wall (warm cream plaster) + low brick base
  const wall = mesh(new THREE.BoxGeometry(11, 5, 0.25), new THREE.MeshStandardMaterial({ map: plaster, roughness: 1 }));
  wall.position.set(0, 2.5, -2.7);
  root.add(wall);
  const wallBase = mesh(new THREE.BoxGeometry(11, 1.0, 0.3), new THREE.MeshStandardMaterial({ map: brickTexture(), roughness: 1 }));
  wallBase.position.set(0, 0.5, -2.66);
  root.add(wallBase);

  // floor: grey stone tiles inside, red-grey brick paving in front of the los
  const floor = mesh(new THREE.PlaneGeometry(11, 5), new THREE.MeshStandardMaterial({ map: tileTexture(), roughness: 1 }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0, 0, -0.1);
  root.add(floor);
  const paving = mesh(new THREE.PlaneGeometry(11, 3.4), new THREE.MeshStandardMaterial({ map: brickTexture(), roughness: 1 }));
  paving.rotation.x = -Math.PI / 2;
  paving.position.set(0, 0.01, 4.1);
  root.add(paving);

  // main trading table: long dark-wood meja dagangan across the lower third
  const table = mesh(new THREE.BoxGeometry(5.4, 1.06, 1.0), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  table.position.set(0, 0.53, 0.85);
  root.add(table);
  const tableTop = mesh(new THREE.BoxGeometry(5.55, 0.07, 1.12), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.85 }));
  tableTop.position.set(0, COUNTER_TOP, 0.85);
  root.add(tableTop);
  // neighbour's table (Yuni, pedagang sebelah) on the right
  const side = mesh(new THREE.BoxGeometry(1.6, 1.06, 1.0), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  side.position.set(3.6, 0.53, 0.85);
  root.add(side);
  const sideTop = mesh(new THREE.BoxGeometry(1.7, 0.07, 1.12), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.85 }));
  sideTop.position.set(3.6, COUNTER_TOP, 0.85);
  root.add(sideTop);

  // bamboo support poles at the front corners of the los
  for (const x of [-2.7, 2.7]) {
    const pole = mesh(new THREE.CylinderGeometry(0.07, 0.08, 4.1, 10), std(0x9a7a4a, 0.95));
    pole.position.set(x, 2.05, 1.3);
    root.add(pole);
  }

  // corrugated zinc roof + wooden beams (top of frame)
  const roof = mesh(new THREE.PlaneGeometry(11, 3.2), new THREE.MeshStandardMaterial({ map: roofTexture(), roughness: 0.9, side: THREE.DoubleSide }));
  roof.rotation.x = Math.PI / 2 - 0.38;
  roof.position.set(0, 4.35, -1.2);
  root.add(roof);
  for (const x of [-3.6, -1.2, 1.2, 3.6]) {
    const beam = mesh(new THREE.BoxGeometry(0.2, 0.2, 3.4), std(0x4a2e18));
    beam.position.set(x, 4.05, -1.1);
    beam.rotation.x = 0.38;
    root.add(beam);
  }

  // Los signboard: "SAYUR MBOK DARMI" hanging under the roof, centred
  // above the characters — visible in wide/medium shots.
  const signFrame = mesh(new THREE.BoxGeometry(2.5, 0.62, 0.06), std(0x4a2e18));
  signFrame.position.set(0, 3.1, -0.6);
  root.add(signFrame);
  const sign = mesh(new THREE.PlaneGeometry(2.4, 0.54), new THREE.MeshStandardMaterial({ map: signTexture(), roughness: 0.85 }));
  sign.position.set(0, 3.1, -0.56);
  root.add(sign);
  for (const x of [-0.95, 0.95]) {
    const cord = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.68, 6), basic(0x222222));
    cord.position.set(x, 3.75, -0.6);
    root.add(cord);
  }

  // hanging bulb (left) + its point light (dim at midday)
  const cord = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.7, 6), basic(0x222222));
  cord.position.set(-2.3, 3.85, -1.4);
  root.add(cord);
  const bulb = mesh(new THREE.SphereGeometry(0.1, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffe9b0 }));
  bulb.position.set(-2.3, 3.45, -1.4);
  root.add(bulb);
  const bulbLight = new THREE.PointLight(0xffdf9a, 2.2, 7, 1.6);
  bulbLight.position.set(-2.3, 3.3, -1.2);
  root.add(bulbLight);

  // ---- vegetables on the main table (banana-leaf mats underneath) ----
  const bananaLeaf = (x: number, z: number, w = 1.2) => {
    const l = mesh(new THREE.PlaneGeometry(w, 0.7), std(0x3a7a2a, 0.95));
    l.rotation.x = -Math.PI / 2;
    l.position.set(x, COUNTER_TOP + 0.045, z);
    root.add(l);
  };
  const leafPile = (x: number, z: number, color: number, n = 5) => {
    for (let i = 0; i < n; i++) {
      const leaf = mesh(new THREE.SphereGeometry(0.16, 12, 8), std(color, 0.9));
      leaf.scale.set(1, 0.35, 1.6);
      leaf.position.set(x + (rnd() - 0.5) * 0.32, COUNTER_TOP + 0.09, z + (rnd() - 0.5) * 0.22);
      leaf.rotation.y = rnd() * Math.PI;
      root.add(leaf);
    }
  };
  const basketMat = new THREE.MeshStandardMaterial({ map: weave, roughness: 1 });
  const basket = (x: number, z: number, r = 0.34) => {
    const b = mesh(new THREE.CylinderGeometry(r, r * 0.85, 0.3, 14), basketMat);
    b.position.set(x, COUNTER_TOP + 0.15, z);
    root.add(b);
  };

  bananaLeaf(-1.5, 0.9);
  leafPile(-1.7, 0.9, 0x3a9a3a, 6); // sawi
  leafPile(-1.05, 0.95, 0x4a8a3a, 5); // kangkung hijau
  bananaLeaf(1.3, 0.9);
  leafPile(1.25, 0.9, 0x2a7a3a, 5); // bayam
  // kangkung bundle: long thin green stalks
  for (let i = 0; i < 6; i++) {
    const stalk = mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.55, 6), std(0x4a9a3a, 0.9));
    stalk.rotation.x = Math.PI / 2;
    stalk.rotation.z = (rnd() - 0.5) * 0.3;
    stalk.position.set(1.7 + (rnd() - 0.5) * 0.1, COUNTER_TOP + 0.08, 0.95 + (rnd() - 0.5) * 0.18);
    root.add(stalk);
  }
  // wortel (orange cones) in a basket
  basket(2.05, 1.0);
  for (let i = 0; i < 5; i++) {
    const w = mesh(new THREE.ConeGeometry(0.07, 0.34, 10), std(0xe8762a, 0.85));
    w.rotation.x = Math.PI / 2 - 0.3;
    w.rotation.z = (rnd() - 0.5) * 0.7;
    w.position.set(2.05 + (rnd() - 0.5) * 0.2, COUNTER_TOP + 0.34, 1.0 + (rnd() - 0.5) * 0.16);
    root.add(w);
  }
  // cabai merah in a basket (left end)
  basket(-2.2, 1.0, 0.3);
  for (let i = 0; i < 8; i++) {
    const ch = mesh(new THREE.SphereGeometry(0.045, 8, 6), std(0xd83020, 0.7));
    ch.scale.set(1, 1, 2.4);
    ch.position.set(-2.32 + (i % 4) * 0.09, COUNTER_TOP + 0.32, 0.94 + Math.floor(i / 4) * 0.12);
    root.add(ch);
  }
  // blue water bucket (ember air) on the table, right end
  const ember = mesh(new THREE.CylinderGeometry(0.26, 0.22, 0.42, 16), std(0x2a6ac8, 0.6));
  ember.position.set(2.45, COUNTER_TOP + 0.21, 0.75);
  const emberWater = mesh(new THREE.CircleGeometry(0.22, 16), basic(0x4a8ab0));
  emberWater.rotation.x = -Math.PI / 2;
  emberWater.position.set(2.45, COUNTER_TOP + 0.42, 0.75);
  root.add(ember, emberWater);
  // a few paler vegetables on Yuni's table (pedagang sebelah)
  leafPile(3.6, 0.9, 0x8a9a6a, 4);
  basket(3.9, 1.05, 0.26);

  // Price board "DAFTAR HARGA": flat on the table, left end, readable.
  const boardSide = std(0x1d5c2e);
  const boardTop = new THREE.MeshStandardMaterial({ map: ledgerTexture(), roughness: 0.9 });
  const board = new THREE.Mesh(
    new THREE.BoxGeometry(0.62, 0.05, 0.45),
    [boardSide, boardSide, boardTop, boardSide, boardSide, boardSide],
  );
  board.position.set(-2.5, COUNTER_TOP + 0.06, 0.55);
  root.add(board);

  // crates of cabbage on the floor, left
  for (const [x, z] of [[-2.4, -1.6], [-1.7, -1.7]] as const) {
    const crate = mesh(new THREE.BoxGeometry(0.7, 0.4, 0.5), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.95 }));
    crate.position.set(x, 0.2, z);
    root.add(crate);
    const cab = mesh(new THREE.SphereGeometry(0.22, 14, 10), std(0x7ab84a, 0.9));
    cab.scale.y = 0.8;
    cab.position.set(x, 0.48, z);
    root.add(cab);
  }

  // lights: warm midday (adjusted per scene by setLight)
  const hemi = new THREE.HemisphereLight(0xfff2d8, 0x6a5a48, 1.15);
  root.add(hemi);
  const sun = new THREE.DirectionalLight(0xffe8c0, 1.25);
  sun.position.set(4, 6, 6);
  root.add(sun);
  root.add(new THREE.AmbientLight(0x8a7a68, 0.45));

  return { root, bulb, bulbLight, hemi, sun };
}

// A hand entering the frame from the top (plug a wire / take the fruit).

// ---------------------------------------------------------------- mystery props
// Every prop is swappable per story (story.ts picks PropKind + PropState).
// apply(state) toggles the sawi bunch between segar (upright, dewy)
// and layu (drooped, pale).
export type PropHandle = {
  group: THREE.Group;
  apply: (state: PropState, digitalTime?: string | null) => void;
};

function buildSawi(): PropHandle {
  const group = new THREE.Group();
  // small woven basket the bunch stands in
  const basket = mesh(new THREE.CylinderGeometry(0.3, 0.24, 0.22, 14), new THREE.MeshStandardMaterial({ map: weaveTexture(), roughness: 1 }));
  basket.position.y = 0.11;
  group.add(basket);
  // three sawi stalks: pale stem + leaves; fresh = leaves upright & bright,
  // layu = leaves drooped & pale (two groups toggled)
  const mkStalk = (x: number, z: number, tilt: number) => {
    const s = new THREE.Group();
    s.position.set(x, 0.2, z);
    s.rotation.z = tilt;
    const stem = mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.3, 10), std(0xe8f0c8, 0.9));
    stem.position.y = 0.15;
    s.add(stem);
    return s;
  };
  const fresh = new THREE.Group();
  const layu = new THREE.Group();
  for (const [x, z, tilt] of [[-0.1, 0, -0.12], [0.08, 0.06, 0.1], [0, -0.08, 0]] as const) {
    const f = mkStalk(x, z, tilt);
    for (let i = 0; i < 3; i++) {
      const leaf = mesh(new THREE.SphereGeometry(0.14, 12, 8), std(0x3a9a3a, 0.9));
      leaf.scale.set(1, 0.3, 1.7);
      const a = (i / 3) * Math.PI * 2;
      leaf.position.set(Math.cos(a) * 0.09, 0.38, Math.sin(a) * 0.09);
      leaf.rotation.x = -0.55; // angled up — tegak
      leaf.rotation.y = -a;
      f.add(leaf);
    }
    fresh.add(f);
    const l = mkStalk(x, z, tilt);
    for (let i = 0; i < 3; i++) {
      const leaf = mesh(new THREE.SphereGeometry(0.13, 12, 8), std(0xa8b878, 0.95));
      leaf.scale.set(1, 0.28, 1.7);
      const a = (i / 3) * Math.PI * 2;
      leaf.position.set(Math.cos(a) * 0.16, 0.3, Math.sin(a) * 0.16);
      leaf.rotation.x = 0.85; // drooped outward — layu
      leaf.rotation.y = -a;
      l.add(leaf);
    }
    layu.add(l);
  }
  layu.visible = false;
  group.add(fresh, layu);
  // water droplets on fresh leaves (segar only)
  const drops = new THREE.Group();
  for (let i = 0; i < 14; i++) {
    const a = rnd() * Math.PI * 2;
    const d = mesh(new THREE.SphereGeometry(0.014 + rnd() * 0.012, 8, 6), basic(0xffffff));
    d.position.set(Math.cos(a) * 0.16, 0.42 + rnd() * 0.14, Math.sin(a) * 0.16);
    drops.add(d);
  }
  group.add(drops);
  const apply = (state: PropState) => {
    fresh.visible = state === "segar";
    layu.visible = state === "layu";
    drops.visible = state === "segar";
  };
  return { group, apply };
}


// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xf2e8d0);
  private darmi: RianChar;
  private sinta: RianChar;
  private yuni: RianChar;
  private props: Record<PropKind, PropHandle>;
  private gayung: THREE.Group;
  private los: ReturnType<typeof buildLosPasar>;
  private camTarget = new THREE.Vector3();
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.los = buildLosPasar();
    root.add(this.los.root);

    // characters (built once, posed per scene) — all kind "ibu" (hijab),
    // different colours per person. darmi: kebaya terakota + kerudung
    // cokelat + rok sarung hijau; sinta: pembeli muda dari kota, kerudung
    // teal, baju krem, tanpa sarung; yuni: pedagang sebelah, kerudung kuning.
    this.darmi = new RianChar(DARMI_OUTFIT, 3);
    this.sinta = new RianChar(SINTA_OUTFIT, 4);
    this.yuni = new RianChar(YUNI_OUTFIT, 5);
    for (const c of [this.darmi, this.sinta, this.yuni]) {
      root.add(c.group);
    }
    // gayung (water dipper) in Mbok Darmi's raised hand while she waters
    // the vegetables (action "siram")
    this.gayung = new THREE.Group();
    const gayungCup = mesh(new THREE.CylinderGeometry(0.09, 0.07, 0.13, 12), std(0x2a6ac8, 0.6));
    gayungCup.position.y = -0.03;
    const gayungHandle = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.24, 6), std(0x8a5a3a, 0.8));
    gayungHandle.rotation.z = 0.7;
    gayungHandle.position.set(0.1, 0.08, 0);
    this.gayung.add(gayungCup, gayungHandle);
    this.gayung.visible = false;
    this.gayung.position.set(0.55, 1.05, 0.15); // at the right hand
    this.darmi.group.add(this.gayung);

    // the one mystery prop of this world: a bunch of sawi (fresh vs layu)
    this.props = {
      sawi: buildSawi(),
    };
    for (const p of Object.values(this.props)) {
      p.group.position.set(0.3, COUNTER_TOP, 0.95);
      p.group.visible = false;
      root.add(p.group);
    }

  }

  private charByKey(key: string): RianChar {
    switch (key) {
      case "darmi": return this.darmi;
      case "sinta": return this.sinta;
      case "yuni": return this.yuni;
      default: return this.darmi;
    }
  }

  private setLight(kind: string) {
    const W = this.los;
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
    for (const c of [this.darmi, this.sinta, this.yuni]) {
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
      if (c === this.darmi) {
        // gayung (water dipper) rides at the right hand; it rises with the
        // watering arm (wave) so it never floats away from the hand.
        const watering = spec.action === "siram";
        this.gayung.visible = watering;
        if (watering) this.gayung.position.y = 1.05 + pose.wave * 0.35;
      }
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
