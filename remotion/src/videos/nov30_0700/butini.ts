// Nov30_0700 — bengkel tambal ban Pak Dedi rendered with code (Remotion + three.js).
// STYLE (locked, dari video referensi Bu Tini + skill bu-tini-style-storytelling):
//   - Characters: flat 2D cutout look, VERY large round head (~half the total
//     height), small body, big black dot eyes with a white highlight, THICK
//     black outline (inverted hull), flat warm colours, faces read through
//     eyebrows + mouth only, mouths CLOSED.
//   - Bengkel: dinding plester abu-abu, lantai beton + jalan aspal di depan,
//     meja kerja kayu dengan perkakas, tumpukan ban bekas, kompresor merah,
//     atap seng + balok kayu, bohlam gantung, papan nama "TAMBAL BAN PAK DEDI".
//   - Central mystery prop: bak air biru + ban motor — gelembung udara naik
//     dari satu titik (lubang sebesar ujung jarum) vs air tenang sesudah ditambal.
// MODULAR: story.ts picks PropKind + PropState per scene. Dunia ini hanya
// punya 1 prop (bakAir) dan 2 karakter (dedi, rian). Tanpa jam dinding.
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

function plasterTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#b8b0a0";
    g.fillRect(0, 0, w, h);
    // stained / weathered plaster patches (grey-beige, like a roadside workshop)
    for (let i = 0; i < 30; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 18 + rnd() * 60;
      g.fillStyle = `rgba(${120 + rnd() * 40},${105 + rnd() * 30},${85 + rnd() * 20},${0.15 + rnd() * 0.22})`;
      g.beginPath();
      g.ellipse(x, y, r, r * (0.5 + rnd() * 0.7), rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 200; i++) {
      g.fillStyle = `rgba(90,80,70,${0.08 + rnd() * 0.12})`;
      g.beginPath();
      g.arc(rnd() * w, rnd() * h, 1 + rnd() * 2.5, 0, Math.PI * 2);
      g.fill();
    }
  });
}

function concreteTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#8f8c86";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 500; i++) {
      g.fillStyle = `rgba(${60 + rnd() * 60},${60 + rnd() * 55},${55 + rnd() * 50},${0.1 + rnd() * 0.2})`;
      g.beginPath();
      g.arc(rnd() * w, rnd() * h, 1 + rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    // expansion-joint lines
    g.strokeStyle = "rgba(60,58,54,0.5)";
    g.lineWidth = 3;
    for (let i = 0; i <= 4; i++) {
      g.beginPath();
      g.moveTo(0, (i * h) / 4);
      g.lineTo(w, (i * h) / 4);
      g.stroke();
      g.beginPath();
      g.moveTo((i * w) / 4, 0);
      g.lineTo((i * w) / 4, h);
      g.stroke();
    }
  });
}

function asphaltTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#3c3c40";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 700; i++) {
      g.fillStyle = `rgba(${20 + rnd() * 60},${20 + rnd() * 55},${25 + rnd() * 55},${0.15 + rnd() * 0.25})`;
      g.beginPath();
      g.arc(rnd() * w, rnd() * h, 0.8 + rnd() * 2.2, 0, Math.PI * 2);
      g.fill();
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

// Workshop signboard: green board, bold white text — readable in wide
// shots. Text is drawn with a canvas texture (deterministic, no random),
// so it stays sharp and identical on every render page.
function signTexture(): THREE.CanvasTexture {
  return canvasTex(1280, 192, (g, w, h) => {
    g.fillStyle = "#1d5c2e";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 10;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.font = "900 88px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("TAMBAL BAN PAK DEDI", w / 2, h / 2 + 4);
  });
}

// Ledger book cover (user, 28 Nov 2026): "DAFTAR NAMA" + readable names.

// ---------------------------------------------------------------- characters
// RIANSHORT CHARACTERS (restyle 28 Nov 2026). The Bu Tini cutout builder
// (buildChar / setExpr / POSE_KEYS) is gone: characters are RianChar cards
// drawn by rian/toon.ts bodyFront — the same code that draws Rian
// (see ../nov30_rian/rianChar.ts). Outfits keep each person's identity.
// The world, props, signs, clocks, captions, scripts, titles, durations
// and VO are unchanged.
const DEDI_OUTFIT = { ...ELDER, jacket: "#39404d" }; // tukang tambal ban: rambut + kumis putih, jaket mekanik gelap
const RIAN_OUTFIT = { ...RIAN }; // pelanggan muda: kaos putih, rambut hitam pendek
const SEED: Record<string, number> = { dedi: 1, rian: 2 }; // head-shape seeds (1..7 = distinct bean heads)
const KICKS: Kick[] = [[50, 0.6], [60, 0.9]]; // 7-frame impact kicks at the twist / shock beats

// ---------------------------------------------------------------- bengkel
// Layout (units): back wall z=-2.6, workbench left at z ~ -1.9, tyre stacks
// at x ~ +/-2.5, compressor right at (2.3, -2.0), bak air (prop) at
// (0.3, 0, 0.95). Characters stand behind the tub at z ~ -0.15, the
// customer in front at z ~ 2.2.

function buildBengkel(): {
  root: THREE.Group;
  bulb: THREE.Mesh;
  bulbLight: THREE.PointLight;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
} {
  const root = new THREE.Group();
  const wood = woodTexture();
  const plaster = plasterTexture();

  // back wall (grey-beige plaster, stained)
  const wall = mesh(new THREE.BoxGeometry(11, 5, 0.25), new THREE.MeshStandardMaterial({ map: plaster, roughness: 1 }));
  wall.position.set(0, 2.5, -2.7);
  root.add(wall);

  // floor: grey concrete inside, asphalt road in front of the workshop
  const floor = mesh(new THREE.PlaneGeometry(11, 5), new THREE.MeshStandardMaterial({ map: concreteTexture(), roughness: 1 }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0, 0, -0.1);
  root.add(floor);
  const road = mesh(new THREE.PlaneGeometry(11, 3.4), new THREE.MeshStandardMaterial({ map: asphaltTexture(), roughness: 1 }));
  road.rotation.x = -Math.PI / 2;
  road.position.set(0, 0.01, 4.1);
  root.add(road);
  // kerb between workshop floor and road
  const kerb = mesh(new THREE.BoxGeometry(11, 0.12, 0.18), std(0x9a9a92));
  kerb.position.set(0, 0.06, 2.42);
  root.add(kerb);
  // dashed white centre line on the road
  for (let x = -5; x <= 5; x += 1.4) {
    const dash = mesh(new THREE.BoxGeometry(0.7, 0.01, 0.09), basic(0xf2f2ea));
    dash.position.set(x, 0.02, 4.1);
    root.add(dash);
  }
  // oil stains on the concrete (seeded — identical on every render page)
  for (const [x, z, r] of [[-1.6, 0.4, 0.5], [1.4, -0.6, 0.4], [-0.4, -1.5, 0.35]] as const) {
    const stain = mesh(
      new THREE.CircleGeometry(r, 20),
      new THREE.MeshBasicMaterial({ color: 0x2a2a26, transparent: true, opacity: 0.35, depthWrite: false })
    );
    stain.rotation.x = -Math.PI / 2;
    stain.position.set(x, 0.015, z);
    root.add(stain);
  }

  // workbench (left, against the back wall) with tools + rag basket
  const benchTop = mesh(new THREE.BoxGeometry(2.4, 0.12, 0.9), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  benchTop.position.set(-2.7, 0.92, -1.9);
  root.add(benchTop);
  for (const [x, z] of [[-3.7, -2.2], [-1.7, -2.2], [-3.7, -1.6], [-1.7, -1.6]] as const) {
    const leg = mesh(new THREE.BoxGeometry(0.1, 0.92, 0.1), std(0x4a2e18));
    leg.position.set(x, 0.46, z);
    root.add(leg);
  }
  // tools on the bench: wrench, hammer, tyre lever
  const wrench = mesh(new THREE.BoxGeometry(0.5, 0.03, 0.08), std(0x8a8d90, 0.45));
  wrench.position.set(-3.0, 1.0, -1.8);
  wrench.rotation.y = 0.4;
  const hammer = mesh(new THREE.BoxGeometry(0.08, 0.06, 0.3), std(0x6a4a2e, 0.9));
  hammer.position.set(-2.4, 1.0, -2.0);
  hammer.rotation.y = -0.5;
  const lever = mesh(new THREE.BoxGeometry(0.45, 0.02, 0.05), std(0x5a5d60, 0.45));
  lever.position.set(-2.7, 1.0, -1.65);
  lever.rotation.y = 0.9;
  root.add(wrench, hammer, lever);
  // basket of rags on the bench
  const weave = weaveTexture();
  const ragBasket = mesh(new THREE.CylinderGeometry(0.3, 0.24, 0.28, 14), new THREE.MeshStandardMaterial({ map: weave, roughness: 1 }));
  ragBasket.position.set(-3.4, 1.12, -1.9);
  root.add(ragBasket);
  const rag = mesh(
    new THREE.PlaneGeometry(0.4, 0.3),
    new THREE.MeshStandardMaterial({ map: checkerTexture("#3a7ac8", "#f2f2e8"), roughness: 1, side: THREE.DoubleSide })
  );
  rag.position.set(-3.4, 1.28, -1.9);
  rag.rotation.x = -Math.PI / 2 + 0.2;
  root.add(rag);

  // stacks of used tyres (left + right of the tub)
  const tyreMat = std(0x1a1a1c, 0.9);
  const stack = (x: number, z: number, n: number) => {
    for (let i = 0; i < n; i++) {
      const t = mesh(new THREE.TorusGeometry(0.42, 0.13, 12, 24), tyreMat);
      t.rotation.x = Math.PI / 2;
      t.position.set(x, 0.14 + i * 0.27, z);
      root.add(t);
    }
  };
  stack(-2.4, -0.5, 4);
  stack(2.6, -0.7, 3);
  // one tyre leaning against the back wall
  const lean = mesh(new THREE.TorusGeometry(0.42, 0.13, 12, 24), tyreMat);
  lean.position.set(1.7, 0.55, -2.5);
  lean.rotation.x = -0.18;
  root.add(lean);

  // red air compressor (right, against the back wall) + hose
  const tank = mesh(new THREE.CylinderGeometry(0.35, 0.35, 1.1, 18), std(0xc03028, 0.55));
  tank.rotation.z = Math.PI / 2;
  tank.position.set(2.3, 0.45, -2.0);
  root.add(tank);
  const motor = mesh(new THREE.BoxGeometry(0.5, 0.3, 0.4), std(0x2a2d30, 0.6));
  motor.position.set(2.3, 0.92, -2.0);
  root.add(motor);
  const handle = mesh(new THREE.TorusGeometry(0.18, 0.03, 8, 16, Math.PI), std(0x2a2d30, 0.6));
  handle.position.set(2.3, 1.05, -2.0);
  root.add(handle);
  for (const x of [1.85, 2.75]) {
    const wheel = mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.06, 14), std(0x1a1a1c, 0.9));
    wheel.rotation.x = Math.PI / 2;
    wheel.position.set(x, 0.12, -1.75);
    root.add(wheel);
  }
  const hoseCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(2.0, 0.5, -1.7),
    new THREE.Vector3(1.6, 0.15, -1.2),
    new THREE.Vector3(1.2, 0.05, -0.6),
    new THREE.Vector3(1.0, 0.05, 0.1),
  ]);
  const hose = mesh(new THREE.TubeGeometry(hoseCurve, 20, 0.03, 6), std(0x222222, 0.7));
  root.add(hose);

  // corrugated metal canopy + wooden beams (top of frame)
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

  // Signboard: "TAMBAL BAN PAK DEDI" hanging under the canopy, centred
  // above the tub — readable in wide/medium shots (user rule: papan nama
  // wajib terbaca). 28 Nov 2026: papan diperkecil 3,2 -> 2,9 m — di wide,
  // visible width di akhir push-in hanya ~3,0 m sehingga teks 3,2 m selalu
  // terpotong tepi kiri/kanan (10 frame contact sheet). 2,9 m muat dengan
  // margin di semua wide (akhir push-in ~3,2-3,4 m).
  const signFrame = mesh(new THREE.BoxGeometry(3.0, 0.52, 0.06), std(0x4a2e18));
  signFrame.position.set(0, 3.1, -0.6);
  root.add(signFrame);
  const sign = mesh(new THREE.PlaneGeometry(2.9, 0.44), new THREE.MeshStandardMaterial({ map: signTexture(), roughness: 0.85 }));
  sign.position.set(0, 3.1, -0.56);
  root.add(sign);
  for (const x of [-1.35, 1.35]) {
    const cord = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.68, 6), basic(0x222222));
    cord.position.set(x, 3.75, -0.6);
    root.add(cord);
  }

  // washing line with checkered rags on the back wall (right section)
  const line = mesh(new THREE.CylinderGeometry(0.015, 0.015, 2.0, 6), basic(0x2a6a3a));
  line.rotation.z = Math.PI / 2;
  line.position.set(4.3, 3.6, -2.5);
  root.add(line);
  const clothCols: [string, string][] = [["#3a9a4a", "#f2f2e8"], ["#3a7ac8", "#f2f2e8"], ["#d8762a", "#f2f2e8"]];
  clothCols.forEach(([c1, c2], i) => {
    const cloth = mesh(new THREE.PlaneGeometry(0.45, 0.5), new THREE.MeshStandardMaterial({ map: checkerTexture(c1, c2), roughness: 1, side: THREE.DoubleSide }));
    cloth.position.set(3.6 + i * 0.7, 3.35, -2.5);
    root.add(cloth);
  });

  // hanging bulb (left) + its point light
  const cord = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.7, 6), basic(0x222222));
  cord.position.set(-2.3, 3.85, -1.4);
  root.add(cord);
  const bulb = mesh(new THREE.SphereGeometry(0.1, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffe9b0 }));
  bulb.position.set(-2.3, 3.45, -1.4);
  root.add(bulb);
  const bulbLight = new THREE.PointLight(0xffdf9a, 2.2, 7, 1.6);
  bulbLight.position.set(-2.3, 3.3, -1.2);
  root.add(bulbLight);

  // spare inner tube + hand pump leaning by the tub
  const tube = mesh(new THREE.TorusGeometry(0.3, 0.07, 10, 20), std(0x2a2a2c, 0.9));
  tube.position.set(-1.3, 0.32, -0.9);
  tube.rotation.y = 0.5;
  root.add(tube);
  const pump = mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.6, 10), std(0x8a8d90, 0.5));
  pump.position.set(-1.1, 0.3, -1.3);
  pump.rotation.z = 0.3;
  root.add(pump);

  // lights: warm morning daylight (adjusted per scene by setLight)
  const hemi = new THREE.HemisphereLight(0xfff2d8, 0x6a5a48, 1.15);
  root.add(hemi);
  const sun = new THREE.DirectionalLight(0xffe8c0, 1.25);
  sun.position.set(4, 6, 6);
  root.add(sun);
  root.add(new THREE.AmbientLight(0x8a7a68, 0.45));

  return { root, bulb, bulbLight, hemi, sun };
}


// ---------------------------------------------------------------- mystery prop
// One prop for this story: bakAir (bak + ban motor). story.ts picks
// PropKind + PropState per scene. apply(state) toggles the leak visuals:
// "gelembung" shows rising bubbles, "tenang" shows the chalk mark + patch.
export type PropHandle = {
  group: THREE.Group;
  apply: (state: PropState, digitalTime?: string | null) => void;
  bubbles?: THREE.Group;
};

function buildBakAir(): PropHandle {
  const group = new THREE.Group();
  // big blue plastic tub (open top), standing on the floor
  const tubMat = std(0x2a6ac8, 0.7);
  const tub = mesh(new THREE.CylinderGeometry(0.62, 0.5, 0.85, 24, 1, true), tubMat);
  tub.position.y = 0.425;
  group.add(tub);
  const tubBottom = mesh(new THREE.CircleGeometry(0.5, 24), tubMat);
  tubBottom.rotation.x = -Math.PI / 2;
  tubBottom.position.y = 0.02;
  group.add(tubBottom);
  const rim = mesh(new THREE.TorusGeometry(0.62, 0.035, 10, 28), std(0x1d4e8a, 0.6));
  rim.rotation.x = Math.PI / 2;
  rim.position.y = 0.85;
  group.add(rim);
  // water surface
  const water = mesh(
    new THREE.CircleGeometry(0.58, 24),
    new THREE.MeshStandardMaterial({ color: 0x4a9ac8, transparent: true, opacity: 0.85, roughness: 0.15 })
  );
  water.rotation.x = -Math.PI / 2;
  water.position.y = 0.78;
  group.add(water);
  // motorbike tyre half-submerged, leaning, top sticking out of the water
  const tyreG = new THREE.Group();
  tyreG.position.set(0, 0.72, 0);
  tyreG.rotation.x = 0.35;
  tyreG.rotation.y = 0.15;
  const tyre = mesh(new THREE.TorusGeometry(0.42, 0.13, 14, 28), std(0x1a1a1c, 0.9));
  tyreG.add(tyre);
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const block = mesh(new THREE.BoxGeometry(0.14, 0.05, 0.16), std(0x2e2e30, 0.95));
    block.position.set(Math.cos(a) * 0.55, Math.sin(a) * 0.55, 0);
    block.rotation.z = a + Math.PI / 2;
    tyreG.add(block);
  }
  group.add(tyreG);
  // bubbles: small white-blue spheres rising from ONE point on the tyre
  // (the pinhole leak) — visible only in "gelembung" state, animated in update()
  const bubbles = new THREE.Group();
  for (let i = 0; i < 16; i++) {
    const b = mesh(new THREE.SphereGeometry(0.028 + rnd() * 0.02, 8, 6), basic(0xffffff));
    b.position.set(0.3, 0.55, 0.18);
    bubbles.add(b);
  }
  bubbles.visible = false;
  group.add(bubbles);
  // chalk mark (white cross) + dark rubber patch at the leak point —
  // visible only in "tenang" state (after the tyre is patched)
  const chalkMark = new THREE.Group();
  const c1 = mesh(new THREE.BoxGeometry(0.14, 0.025, 0.01), basic(0xffffff));
  const c2 = mesh(new THREE.BoxGeometry(0.025, 0.14, 0.01), basic(0xffffff));
  chalkMark.add(c1, c2);
  chalkMark.position.set(0.3, 1.06, 0.22);
  chalkMark.visible = false;
  group.add(chalkMark);
  const patch = mesh(new THREE.BoxGeometry(0.2, 0.15, 0.02), std(0x3a3a3c, 0.9));
  patch.position.set(0.3, 0.92, 0.20);
  patch.visible = false;
  group.add(patch);
  // chalk stick resting on the tub rim
  const chalk = mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.14, 8), basic(0xffffff));
  chalk.rotation.z = Math.PI / 2;
  chalk.position.set(-0.55, 0.87, 0.2);
  group.add(chalk);

  const apply = (state: PropState) => {
    const leak = state === "gelembung";
    bubbles.visible = leak;
    chalkMark.visible = !leak;
    patch.visible = !leak;
  };
  return { group, apply, bubbles };
}



// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xf2e8d0);
  private dedi: RianChar;
  private rian: RianChar;
  private props: Record<PropKind, PropHandle>;
  private bengkel: ReturnType<typeof buildBengkel>;
  private camTarget = new THREE.Vector3();
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.bengkel = buildBengkel();
    root.add(this.bengkel.root);

    // characters (built once, posed per scene): dedi = tukang tambal ban
    // (kind slamet: rambut putih + kumis, baju mekanik gelap + celemek),
    // rian = pelanggan muda (kind fajar: kaos putih).
    this.dedi = new RianChar(DEDI_OUTFIT, 1);
    this.rian = new RianChar(RIAN_OUTFIT, 2);
    for (const c of [this.dedi, this.rian]) {
      root.add(c.group);
    }

    // the one mystery prop: bak air + ban motor (stands on the floor)
    this.props = {
      bakAir: buildBakAir(),
    };
    for (const p of Object.values(this.props)) {
      p.group.position.set(0.3, 0, 0.95);
      p.group.visible = false;
      root.add(p.group);
    }

  }

  private charByKey(key: string): RianChar {
    switch (key) {
      case "dedi": return this.dedi;
      case "rian": return this.rian;
      default: return this.dedi;
    }
  }

  private setLight(kind: string) {
    const W = this.bengkel;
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
    for (const c of [this.dedi, this.rian]) {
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
    // bubbles rise only while the leak is showing (state "gelembung"):
    // each bubble cycles 0.55 -> 0.78 (water surface) over ~53 frames,
    // staggered by index — deterministic from the global frame, no random.
    const bak = this.props.bakAir;
    if (bak.group.visible && scene.propState === "gelembung" && bak.bubbles) {
      bak.bubbles.children.forEach((b, i) => {
        const cyc = ((f * 0.75 + i * 13) % 40) / 40;
        b.position.y = 0.55 + cyc * 0.42;
        b.position.x = 0.3 + Math.sin(f * 0.05 + i * 1.7) * 0.05;
        b.scale.setScalar(0.7 + cyc * 0.6);
      });
    }

    driveCam(cam, plan, t, f, KICKS);
    void this.lastScene;
    this.lastScene = sceneId;
  }
}
