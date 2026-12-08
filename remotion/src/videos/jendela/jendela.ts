// Jendela Mbah Sastro — mango-style world, built from three.js primitives.
// STYLE (locked, from the user's uploaded mango video + Seruling s03/s06):
//   - Characters: BIG round head (sphere) + dome body (half-sphere), flat colours,
//     soft shading only — NO realistic detail, NO wrinkles.
//   - Face: white round eyes + tiny black dot pupils, tiny nose, small LINE mouth
//     (closed, never opens — no lip-sync; a smile variant only where the script
//     says the character smiles), thin BLACK outline (inverted hull).
//   - The house is the hero prop: plain wooden house with a WINDOW whose two
//     shutters are hinged and swing open (scene 5 opens it slowly, scene 1/6/8/9
//     show it open, scene 3 glows orange at night, scene 4 shows it closed).
//   - Flowers: one pink flower placed on the sill (scene 6), a full sill of
//     flowers (scene 8), a flower ring around the window (scene 9).
//   - Modes: dawn (s1, s5, s6, s8, s9), night (s2, s3, s4, crescent moon +
//     stars + fireflies), warm flashback (s7, golden daylight).
// Movement is REAL and in-code (walk, head turn, nod, peek, window opening,
// placing a flower), posed deterministically from the frame number.
import * as THREE from "three";

export const FPS = 30;
export const SCENE_FRAMES = 300; // 10 s per scene

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };

const std = (color: number, rough = 0.95) =>
  new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0 });
const basic = (color: number) => new THREE.MeshBasicMaterial({ color });

// Inverted-hull outline: a slightly larger black back-sided copy of the mesh.
function outlined(geo: THREE.BufferGeometry, mat: THREE.Material, s = 1.045): THREE.Group {
  const g = new THREE.Group();
  const m = new THREE.Mesh(geo, mat);
  const h = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0x0d0d0d, side: THREE.BackSide }));
  h.scale.setScalar(s);
  g.add(h);
  g.add(m);
  return g;
}
const mesh = (geo: THREE.BufferGeometry, mat: THREE.Material) => new THREE.Mesh(geo, mat);

// ---------------------------------------------------------------- textures
function skyTexture(stops: [number, string][]): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 16;
  c.height = 512;
  const g = c.getContext("2d")!;
  const grad = g.createLinearGradient(0, 0, 0, 512);
  for (const [o, col] of stops) grad.addColorStop(o, col);
  g.fillStyle = grad;
  g.fillRect(0, 0, 16, 512);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function crescentTexture(): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 256;
  const g = c.getContext("2d")!;
  g.clearRect(0, 0, 256, 256);
  const glow = g.createRadialGradient(128, 128, 20, 128, 128, 120);
  glow.addColorStop(0, "rgba(245,240,220,0.55)");
  glow.addColorStop(1, "rgba(245,240,220,0)");
  g.fillStyle = glow;
  g.fillRect(0, 0, 256, 256);
  g.globalCompositeOperation = "source-over";
  g.beginPath();
  g.arc(118, 128, 62, 0, Math.PI * 2);
  g.fillStyle = "#f2ecd8";
  g.fill();
  g.globalCompositeOperation = "destination-out";
  g.beginPath();
  g.arc(150, 112, 56, 0, Math.PI * 2);
  g.fill();
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// ---------------------------------------------------------------- characters
export type CharOpts = {
  scale?: number;
  hair?: "black" | "bowl" | "greyBuns" | "greyCap";
  moustache?: boolean;
  hijab?: number;
};
export type JendelaChar = {
  group: THREE.Group;
  head: THREE.Group;
  armL: THREE.Group;
  armR: THREE.Group;
  legL: THREE.Group;
  legR: THREE.Group;
  mouthLine: THREE.Object3D;
  mouthSmile: THREE.Object3D;
};

const SKIN = 0xc68f5e;
const HAIR_BLACK = 0x1a1512;
const PANTS = 0x2e2620;

function buildChar(shirt: number, opts: CharOpts = {}): JendelaChar {
  const group = new THREE.Group();
  if (opts.scale) group.scale.setScalar(opts.scale);
  const HEAD_R = 0.5;
  const NECK_Y = 0.8;
  const HEAD_CY = 0.22;

  const shadow = mesh(
    new THREE.CircleGeometry(0.55, 24),
    new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.28, depthWrite: false })
  );
  shadow.rotation.x = -Math.PI / 2;
  shadow.position.y = 0.012;
  group.add(shadow);

  const mkLeg = (x: number) => {
    const leg = new THREE.Group();
    leg.position.set(x, 0.3, 0);
    const cyl = mesh(new THREE.CylinderGeometry(0.07, 0.08, 0.34, 10), std(PANTS));
    cyl.position.y = -0.15;
    const foot = mesh(new THREE.SphereGeometry(0.09, 12, 8), std(0x241c15));
    foot.scale.set(1, 0.55, 1.35);
    foot.position.set(0, -0.31, 0.04);
    leg.add(cyl, foot);
    group.add(leg);
    return leg;
  };
  const legL = mkLeg(-0.18);
  const legR = mkLeg(0.18);

  const body = outlined(new THREE.SphereGeometry(0.52, 28, 16, 0, Math.PI * 2, 0, Math.PI / 2), std(shirt), 1.04);
  body.position.y = 0.28;
  group.add(body);

  const head = new THREE.Group();
  head.position.y = NECK_Y;
  group.add(head);
  const skull = outlined(new THREE.SphereGeometry(HEAD_R, 28, 20), std(SKIN), 1.035);
  skull.position.y = HEAD_CY;
  head.add(skull);

  const eyeY = HEAD_CY + 0.06;
  const mkEye = (x: number) => {
    const e = new THREE.Group();
    e.position.set(x, eyeY, 0.4);
    const white = mesh(new THREE.SphereGeometry(0.085, 16, 12), std(0xffffff, 0.6));
    const pupil = mesh(new THREE.SphereGeometry(0.038, 12, 8), basic(0x111111));
    pupil.position.z = 0.075;
    e.add(white, pupil);
    head.add(e);
  };
  mkEye(-0.19);
  mkEye(0.19);
  const nose = mesh(new THREE.SphereGeometry(0.035, 10, 8), std(0xa06a42));
  nose.position.set(0, HEAD_CY - 0.08, 0.48);
  head.add(nose);
  const mouthLine = mesh(new THREE.BoxGeometry(0.13, 0.02, 0.03), basic(0x1a1210));
  mouthLine.position.set(0, HEAD_CY - 0.22, 0.44);
  head.add(mouthLine);
  const mouthSmile = mesh(new THREE.TorusGeometry(0.07, 0.014, 8, 16, Math.PI), basic(0x1a1210));
  mouthSmile.position.set(0, HEAD_CY - 0.2, 0.45);
  mouthSmile.rotation.z = Math.PI;
  mouthSmile.visible = false;
  head.add(mouthSmile);

  if (opts.hijab !== undefined) {
    const gap = 1.6;
    const hj = outlined(
      new THREE.SphereGeometry(0.55, 28, 18, Math.PI / 2 + gap / 2, Math.PI * 2 - gap, 0, 2.1),
      std(opts.hijab, 0.9),
      1.04
    );
    hj.position.set(0, HEAD_CY + 0.02, -0.02);
    head.add(hj);
  } else if (opts.hair === "bowl") {
    // child bowl cut: black cap covering the top of the head, forehead open
    const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 1.35), std(HAIR_BLACK, 0.85));
    hair.position.set(0, HEAD_CY + 0.05, -0.02);
    hair.scale.set(1, 0.95, 1);
    head.add(hair);
  } else if (opts.hair === "greyBuns") {
    // Mbah Sastro: grey hair cap + two side buns
    const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 1.0), std(0x9a9a9a, 0.9));
    hair.position.set(0, HEAD_CY + 0.04, -0.03);
    head.add(hair);
    for (const sx of [-1, 1]) {
      const bun = mesh(new THREE.SphereGeometry(0.13, 12, 10), std(0x9a9a9a, 0.9));
      bun.position.set(sx * 0.48, HEAD_CY + 0.28, -0.05);
      head.add(bun);
    }
  } else if (opts.hair === "greyCap") {
    const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 1.0), std(0x8a8a8a, 0.9));
    hair.position.set(0, HEAD_CY + 0.04, -0.03);
    head.add(hair);
  } else if (opts.hair === "black") {
    const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 1.25), std(HAIR_BLACK, 0.85));
    hair.position.set(0, HEAD_CY + 0.03, -0.04);
    hair.rotation.x = -0.12;
    head.add(hair);
  }
  if (opts.moustache) {
    for (const sx of [-1, 1]) {
      const mo = mesh(new THREE.SphereGeometry(0.06, 10, 8), std(0xf2f0ea, 0.9));
      mo.scale.set(1.7, 0.55, 0.7);
      mo.position.set(sx * 0.075, HEAD_CY - 0.15, 0.46);
      head.add(mo);
    }
  }

  const mkArm = (x: number) => {
    const arm = new THREE.Group();
    arm.position.set(x, 0.68, 0);
    const cyl = mesh(new THREE.CylinderGeometry(0.06, 0.055, 0.5, 10), std(shirt));
    cyl.position.y = -0.25;
    const hand = mesh(new THREE.SphereGeometry(0.075, 12, 8), std(SKIN));
    hand.position.y = -0.52;
    arm.add(cyl, hand);
    group.add(arm);
    return arm;
  };
  const armL = mkArm(-0.44);
  const armR = mkArm(0.44);

  return { group, head, armL, armR, legL, legR, mouthLine, mouthSmile };
}

// ---------------------------------------------------------------- props
function buildFlower(petal: number): THREE.Group {
  // small flat flower: 5 petals + yellow centre (no stem — sits on the sill)
  const g = new THREE.Group();
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2;
    const p = mesh(new THREE.SphereGeometry(0.07, 10, 8), std(petal, 0.85));
    p.scale.set(1, 1, 0.45);
    p.position.set(Math.cos(a) * 0.09, 0, Math.sin(a) * 0.09);
    g.add(p);
  }
  const c = mesh(new THREE.SphereGeometry(0.055, 10, 8), std(0xffd21f, 0.8));
  c.position.y = 0.02;
  g.add(c);
  return g;
}

function buildTree(seed: number): THREE.Group {
  // mango-style ball-cluster tree: trunk + green spheres, flat colours
  const g = new THREE.Group();
  const trunk = outlined(new THREE.CylinderGeometry(0.16, 0.22, 1.6, 10), std(0x5d4128), 1.08);
  trunk.position.y = 0.8;
  g.add(trunk);
  const greens = [0x5a9a52, 0x63995a, 0x4a8a44];
  const blobs: [number, number, number, number][] = [
    [0, 2.1, 0, 0.95], [-0.7, 1.7, 0.1, 0.65], [0.7, 1.75, -0.1, 0.68],
    [0.1, 2.6, 0, 0.6], [-0.3, 2.3, 0.4, 0.55],
  ];
  blobs.forEach(([x, y, z, r], i) => {
    const b = outlined(new THREE.SphereGeometry(r, 18, 14), std(greens[(i + seed) % greens.length], 0.9), 1.04);
    b.position.set(x, y, z);
    g.add(b);
  });
  return g;
}

function buildFence(): THREE.Group {
  const g = new THREE.Group();
  for (let i = 0; i < 11; i++) {
    const x = -2.5 + i * 0.5;
    const slat = outlined(new THREE.BoxGeometry(0.18, 1.05, 0.06), std(0x8a6a42), 1.05);
    slat.position.set(x, 0.55, 0);
    const tip = mesh(new THREE.ConeGeometry(0.13, 0.22, 4), std(0x8a6a42));
    tip.position.set(x, 1.18, 0);
    tip.rotation.y = Math.PI / 4;
    g.add(slat, tip);
  }
  for (const y of [0.35, 0.85]) {
    const rail = mesh(new THREE.BoxGeometry(5.2, 0.1, 0.05), std(0x6b4a2f));
    rail.position.set(0, y, -0.05);
    g.add(rail);
  }
  return g;
}

function buildBench(): THREE.Group {
  const g = new THREE.Group();
  const top = outlined(new THREE.BoxGeometry(1.8, 0.12, 0.5), std(0x8a6a42), 1.03);
  top.position.y = 0.45;
  g.add(top);
  for (const sx of [-0.75, 0.75]) {
    const leg = mesh(new THREE.BoxGeometry(0.14, 0.45, 0.4), std(0x6b4a2f));
    leg.position.set(sx, 0.22, 0);
    g.add(leg);
  }
  return g;
}

function buildLantern(): THREE.Group {
  const g = new THREE.Group();
  const bodyL = mesh(new THREE.CylinderGeometry(0.11, 0.13, 0.26, 12), std(0x3a3a3a, 0.6));
  bodyL.position.y = 0.13;
  const glow = mesh(
    new THREE.SphereGeometry(0.13, 12, 10),
    new THREE.MeshBasicMaterial({ color: 0xffd98a, fog: false })
  );
  glow.position.y = 0.13;
  const cap = mesh(new THREE.ConeGeometry(0.13, 0.1, 12), std(0x2a2a2a, 0.6));
  cap.position.y = 0.31;
  const light = new THREE.PointLight(0xffc86a, 3, 4, 2);
  light.position.y = 0.2;
  g.add(bodyL, glow, cap, light);
  return g;
}

function buildCandy(): THREE.Group {
  // pink wrapped candy (scene 7, in Mbah Sastro's hand)
  const g = new THREE.Group();
  const mid = mesh(new THREE.SphereGeometry(0.09, 12, 10), std(0xf27bb0, 0.7));
  g.add(mid);
  for (const sx of [-1, 1]) {
    const twist = mesh(new THREE.ConeGeometry(0.05, 0.12, 8), std(0xf7a8cc, 0.7));
    twist.rotation.z = sx * Math.PI / 2;
    twist.position.x = sx * 0.13;
    g.add(twist);
  }
  return g;
}

// The house. Origin = centre of the front wall at ground level, so the
// front face is the z=0 plane and the window sits at local (0, 1.6, 0).
type HouseParts = {
  group: THREE.Group;
  shutterL: THREE.Group;
  shutterR: THREE.Group;
  windowGlow: THREE.Mesh;
  sillFlowers: THREE.Group[];
  singleFlower: THREE.Group;
  ringFlowers: THREE.Group[];
};
function buildHouse(): HouseParts {
  const group = new THREE.Group();
  // Shell walls (NOT one solid box): the front wall is built from pieces
  // with a REAL window hole, so Mbah Sastro can stand inside the house in
  // scene 7 and be seen through the window. Round 1 had a solid walls box
  // + a solid dark "opening" panel, which hid him completely.
  const wallMat = std(0x8a6a42);
  const mkWall = (w: number, h: number, d: number, x: number, y: number, z: number) => {
    const m = outlined(new THREE.BoxGeometry(w, h, d), wallMat, 1.02);
    m.position.set(x, y, z);
    group.add(m);
  };
  mkWall(0.15, 2.8, 2.4, -1.725, 1.4, -1.2); // left wall
  mkWall(0.15, 2.8, 2.4, 1.725, 1.4, -1.2); // right wall
  mkWall(3.6, 2.8, 0.15, 0, 1.4, -2.325); // back wall
  // front wall pieces around the window hole (hole: x -0.75..0.75, y 0.94..2.26)
  mkWall(3.6, 0.94, 0.15, 0, 0.47, -0.075); // below window
  mkWall(3.6, 0.54, 0.15, 0, 2.53, -0.075); // above window
  mkWall(1.05, 1.32, 0.15, -1.275, 1.6, -0.075); // left of window
  mkWall(1.05, 1.32, 0.15, 1.275, 1.6, -0.075); // right of window
  // gable roof: triangular prism, ridge along x
  const tri = new THREE.Shape();
  tri.moveTo(-2.1, 0);
  tri.lineTo(2.1, 0);
  tri.lineTo(0, 1.3);
  tri.closePath();
  const roofGeo = new THREE.ExtrudeGeometry(tri, { depth: 2.9, bevelEnabled: false });
  const roof = outlined(roofGeo, std(0x7a4a30), 1.02);
  roof.position.set(0, 2.8, -2.65);
  group.add(roof);
  // door (front-left)
  const door = mesh(new THREE.BoxGeometry(0.7, 1.5, 0.08), std(0x4a3220));
  door.position.set(-1.35, 0.75, 0.02);
  const knob = mesh(new THREE.SphereGeometry(0.05, 10, 8), std(0xd8b25a, 0.6));
  knob.position.set(-1.1, 0.75, 0.08);
  group.add(door, knob);
  // interior backdrop, seen through the open window (warm cream — daylight
  // inside; the night glow plane covers it in scene 3)
  const backdrop = mesh(
    new THREE.BoxGeometry(1.6, 1.4, 0.04),
    new THREE.MeshBasicMaterial({ color: 0xe8d8b8 })
  );
  backdrop.position.set(0, 1.6, -2.2);
  group.add(backdrop);
  // warm glow plane (scene 3 only) — sits just inside the window hole
  const windowGlow = mesh(
    new THREE.BoxGeometry(1.44, 1.26, 0.04),
    new THREE.MeshBasicMaterial({ color: 0xff9a3c })
  );
  windowGlow.position.set(0, 1.6, 0.01);
  windowGlow.visible = false;
  group.add(windowGlow);
  // window frame + sill
  const frameMat = std(0x5d4128);
  for (const [w, h, x, y] of [
    [1.74, 0.12, 0, 2.26],
    [1.74, 0.12, 0, 0.94],
    [0.12, 1.44, -0.81, 1.6],
    [0.12, 1.44, 0.81, 1.6],
  ] as const) {
    const bar = mesh(new THREE.BoxGeometry(w, h, 0.1), frameMat);
    bar.position.set(x, y, 0.06);
    group.add(bar);
  }
  const sill = outlined(new THREE.BoxGeometry(1.9, 0.12, 0.4), std(0x6b4a2f), 1.03);
  sill.position.set(0, 0.88, 0.18);
  group.add(sill);
  // hinged shutters: pivot groups at the outer edges of the opening.
  // rotation.y = 0 closed; open = -1.9 (left) / +1.9 (right).
  const mkShutter = (side: -1 | 1) => {
    const pivot = new THREE.Group();
    pivot.position.set(side * 0.75, 1.6, 0.08);
    const panel = outlined(new THREE.BoxGeometry(0.72, 1.3, 0.06), std(0xe8e4d8, 0.85), 1.03);
    panel.position.x = -side * 0.36;
    pivot.add(panel);
    const bar = mesh(new THREE.BoxGeometry(0.6, 0.08, 0.08), std(0x5d4128));
    bar.position.set(-side * 0.36, 0, 0.05);
    pivot.add(bar);
    group.add(pivot);
    return pivot;
  };
  const shutterL = mkShutter(-1);
  const shutterR = mkShutter(1);
  // sill flowers (scene 8): 12 along the sill + 8 in a second row above,
  // so the flower mass rises above the villagers' heads (round 1: the
  // single low row was completely hidden behind them)
  const petalCols = [0xf27bb0, 0xffd21f, 0x9a7bd8, 0x7ba8e8, 0xff8a5a, 0xf27bb0];
  const sillFlowers: THREE.Group[] = [];
  for (let i = 0; i < 12; i++) {
    const fl = buildFlower(petalCols[i % petalCols.length]);
    fl.position.set(-0.77 + i * 0.14, 1.0, 0.24);
    fl.visible = false;
    group.add(fl);
    sillFlowers.push(fl);
  }
  for (let i = 0; i < 8; i++) {
    const fl = buildFlower(petalCols[(i + 2) % petalCols.length]);
    fl.position.set(-0.56 + i * 0.16, 1.26, 0.22);
    fl.visible = false;
    group.add(fl);
    sillFlowers.push(fl);
  }
  // third row, high enough to peek above the villagers' heads in scene 8
  for (let i = 0; i < 6; i++) {
    const fl = buildFlower(petalCols[(i + 4) % petalCols.length]);
    fl.position.set(-0.45 + i * 0.18, 1.52, 0.2);
    fl.visible = false;
    group.add(fl);
    sillFlowers.push(fl);
  }
  // the single flower the child places (scene 6)
  const singleFlower = buildFlower(0xf27bb0);
  singleFlower.position.set(0.35, 1.0, 0.24);
  singleFlower.visible = false;
  group.add(singleFlower);
  // flower ring around the window (scene 9) — hugs the frame (rx 0.92 /
  // ry 0.82, 16 flowers) and sits in front of the shutters (z 0.32); the
  // scene opens the window only 0.7 so the swung shutters stay clear of
  // the ring (round 2: loose 12-flower ring, flowers lost on the shutters)
  const ringFlowers: THREE.Group[] = [];
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2;
    const fl = buildFlower(petalCols[i % petalCols.length]);
    fl.position.set(Math.cos(a) * 0.92, 1.6 + Math.sin(a) * 0.82, 0.32);
    fl.visible = false;
    group.add(fl);
    ringFlowers.push(fl);
  }
  return { group, shutterL, shutterR, windowGlow, sillFlowers, singleFlower, ringFlowers };
}

// ---------------------------------------------------------------- world
type Mode = "dawn" | "night" | "warm";

export class JendelaWorld {
  root = new THREE.Group();
  background: THREE.Texture;
  fog: THREE.Fog;
  anak: JendelaChar;
  pemuda: JendelaChar;
  tetangga: JendelaChar;
  mbah: JendelaChar;
  warga: JendelaChar[];
  house: HouseParts;
  fence: THREE.Group;
  bench: THREE.Group;
  lantern: THREE.Group;
  candy: THREE.Group;
  handFlower: THREE.Group;
  ground: THREE.Mesh;
  fireflies: THREE.Points;
  fireflyBase: Float32Array;
  private moon: THREE.Mesh;
  private stars: THREE.Points;
  private sun: THREE.Mesh;
  private hemi: THREE.HemisphereLight;
  private moonLight: THREE.DirectionalLight;
  private sunLight: THREE.DirectionalLight;
  private fill: THREE.DirectionalLight;
  private amb: THREE.AmbientLight;
  private camTarget = new THREE.Vector3();
  private mode: Mode = "dawn";
  private nightSky: THREE.Texture;
  private dawnSky: THREE.Texture;
  private warmSky: THREE.Texture;
  private nightFog = new THREE.Fog(0x16305e, 9, 30);
  private dawnFog = new THREE.Fog(0xe8b48a, 9, 30);
  private warmFog = new THREE.Fog(0xf0d8b0, 10, 32);

  constructor() {
    const root = this.root;
    this.nightSky = skyTexture([[0, "#050b20"], [0.45, "#0a1734"], [0.8, "#12294f"], [1, "#16305e"]]);
    this.dawnSky = skyTexture([[0, "#5a6fa8"], [0.35, "#c98a7a"], [0.7, "#f0b48a"], [1, "#f7cfa5"]]);
    this.warmSky = skyTexture([[0, "#6ea8e0"], [0.45, "#a8c8ec"], [0.75, "#ffe8c0"], [1, "#ffdf9a"]]);
    this.background = this.dawnSky;
    this.fog = this.dawnFog;

    this.hemi = new THREE.HemisphereLight(0xffd9b0, 0x3a4a2a, 1.6);
    this.moonLight = new THREE.DirectionalLight(0xcfd8ff, 0.25);
    this.moonLight.position.set(-6, 10, 4);
    this.sunLight = new THREE.DirectionalLight(0xffd9a0, 1.1);
    this.sunLight.position.set(6, 3, 6);
    this.fill = new THREE.DirectionalLight(0xfff0d8, 0.7);
    this.fill.position.set(4, 3, 9);
    this.amb = new THREE.AmbientLight(0x2a3648, 0.4);
    root.add(this.hemi, this.moonLight, this.sunLight, this.fill, this.amb);

    this.ground = mesh(new THREE.CircleGeometry(40, 32), std(0x6a8a4a, 1));
    this.ground.rotation.x = -Math.PI / 2;
    root.add(this.ground);

    // crescent moon (upper-left) + stars + low sun disc
    this.moon = mesh(
      new THREE.PlaneGeometry(2.6, 2.6),
      new THREE.MeshBasicMaterial({ map: crescentTexture(), transparent: true, fog: false, depthWrite: false })
    );
    this.moon.position.set(-3.4, 7.0, -13.5);
    root.add(this.moon);
    const starGeo = new THREE.BufferGeometry();
    const starPos = new Float32Array(120 * 3);
    for (let i = 0; i < 120; i++) {
      starPos[i * 3] = -16 + Math.random() * 32;
      starPos[i * 3 + 1] = 2.5 + Math.random() * 10;
      starPos[i * 3 + 2] = -12 - Math.random() * 3;
    }
    starGeo.setAttribute("position", new THREE.BufferAttribute(starPos, 3));
    this.stars = new THREE.Points(starGeo, new THREE.PointsMaterial({ color: 0xffffff, size: 2.2, sizeAttenuation: false, transparent: true, opacity: 0.85, fog: false }));
    root.add(this.stars);
    this.sun = mesh(
      new THREE.CircleGeometry(1.1, 32),
      new THREE.MeshBasicMaterial({ color: 0xffe9b0, transparent: true, opacity: 0.9, fog: false })
    );
    this.sun.position.set(4.5, 2.2, -13.5);
    root.add(this.sun);

    // fireflies (night only)
    const nF = 24;
    this.fireflyBase = new Float32Array(nF * 3);
    const fp = new Float32Array(nF * 3);
    for (let i = 0; i < nF; i++) {
      this.fireflyBase[i * 3] = -6 + Math.random() * 12;
      this.fireflyBase[i * 3 + 1] = 0.6 + Math.random() * 2.4;
      this.fireflyBase[i * 3 + 2] = -4 + Math.random() * 7;
      fp.set(this.fireflyBase.subarray(i * 3, i * 3 + 3), i * 3);
    }
    const fGeo = new THREE.BufferGeometry();
    fGeo.setAttribute("position", new THREE.BufferAttribute(fp, 3));
    this.fireflies = new THREE.Points(
      fGeo,
      new THREE.PointsMaterial({ color: 0xd8f26a, size: 5, sizeAttenuation: false, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })
    );
    root.add(this.fireflies);

    // initial state = dawn (the constructor's default mode): moon/stars/
    // fireflies hidden, sun visible. setMode("dawn") early-returns on the
    // initial mode, so this must be set here, not in setMode (Perahu lesson).
    this.moon.visible = false;
    this.stars.visible = false;
    this.sun.visible = true;
    this.fireflies.visible = false;

    // trees + bushes (background in every scene)
    const treeSpots: [number, number, number][] = [
      [-4.6, -4.5, 1], [4.6, -4.8, 2], [-5.8, -1.5, 3], [5.8, -2, 4], [3.6, -6.5, 5],
    ];
    for (const [x, z, seed] of treeSpots) {
      const tr = buildTree(seed);
      tr.position.set(x, 0, z);
      root.add(tr);
    }
    for (const [x, z, s] of [[-2.8, -3.2, 0.55], [2.9, -3.4, 0.6], [-3.4, 1.8, 0.5]] as const) {
      const bush = outlined(new THREE.SphereGeometry(s, 16, 12), std(0x4a8a44, 0.9), 1.04);
      bush.position.set(x, s * 0.55, z);
      root.add(bush);
    }

    // the house (repositioned per scene)
    this.house = buildHouse();
    root.add(this.house.group);
    this.fence = buildFence();
    root.add(this.fence);
    this.bench = buildBench();
    root.add(this.bench);
    this.lantern = buildLantern();
    root.add(this.lantern);

    // characters: anak (yellow shirt, bowl cut), pemuda (white shirt),
    // tetangga (blue shirt), Mbah Sastro (grey buns + white moustache,
    // blue shirt — scene 7 flashback ONLY), 3 warga
    this.anak = buildChar(0xe8c832, { scale: 0.72, hair: "bowl" });
    this.pemuda = buildChar(0xf2f2f0, { hair: "black" });
    this.tetangga = buildChar(0x4a90c8, { hair: "black" });
    this.mbah = buildChar(0x4a7ac8, { hair: "greyBuns", moustache: true });
    this.warga = [
      buildChar(0xe07b39, { hijab: 0x2e8b8b }),
      buildChar(0x4a7ac8, { hair: "greyCap" }),
      buildChar(0x4a7a5c, { hijab: 0xe07b39 }),
    ];
    for (const c of [this.anak, this.pemuda, this.tetangga, this.mbah, ...this.warga]) root.add(c.group);

    // candy in Mbah's right hand (scene 7 only) + flower in the child's
    // right hand (scene 6, until it is placed on the sill)
    this.candy = buildCandy();
    this.candy.position.set(0, -0.58, 0.1);
    this.mbah.armR.add(this.candy);
    this.handFlower = buildFlower(0xf27bb0);
    this.handFlower.position.set(0, -0.58, 0.1);
    this.anak.armR.add(this.handFlower);
  }

  private setMode(mode: Mode) {
    if (this.mode === mode) return;
    this.mode = mode;
    const groundMat = this.ground.material as THREE.MeshStandardMaterial;
    if (mode === "night") {
      this.background = this.nightSky;
      this.fog = this.nightFog;
      groundMat.color.setHex(0x14261e);
      this.hemi.color.setHex(0x4a6aa8);
      this.hemi.groundColor.setHex(0x141a14);
      this.hemi.intensity = 1.5;
      this.moonLight.intensity = 1.3;
      this.sunLight.intensity = 0;
      this.fill.intensity = 0.9;
      this.amb.intensity = 0.5;
      this.moon.visible = true;
      this.stars.visible = true;
      this.sun.visible = false;
      this.fireflies.visible = true;
    } else if (mode === "dawn") {
      this.background = this.dawnSky;
      this.fog = this.dawnFog;
      groundMat.color.setHex(0x6a8a4a);
      this.hemi.color.setHex(0xffd9b0);
      this.hemi.groundColor.setHex(0x3a4a2a);
      this.hemi.intensity = 1.6;
      this.moonLight.intensity = 0.25;
      this.sunLight.color.setHex(0xffd9a0);
      this.sunLight.intensity = 1.1;
      this.sunLight.position.set(6, 3, 6);
      this.fill.intensity = 0.7;
      this.amb.intensity = 0.4;
      this.moon.visible = false;
      this.stars.visible = false;
      this.sun.visible = true;
      this.sun.position.set(4.5, 2.2, -13.5);
      (this.sun.material as THREE.MeshBasicMaterial).color.setHex(0xffe9b0);
      this.fireflies.visible = false;
    } else {
      // warm flashback: golden daylight
      this.background = this.warmSky;
      this.fog = this.warmFog;
      groundMat.color.setHex(0x7a9a55);
      this.hemi.color.setHex(0xffe8c0);
      this.hemi.groundColor.setHex(0x4a5a3a);
      this.hemi.intensity = 1.8;
      this.moonLight.intensity = 0.2;
      this.sunLight.color.setHex(0xfff2d0);
      this.sunLight.intensity = 1.5;
      this.sunLight.position.set(5, 9, 6);
      this.fill.intensity = 0.8;
      this.amb.intensity = 0.5;
      this.moon.visible = false;
      this.stars.visible = false;
      this.sun.visible = true;
      this.sun.position.set(6.5, 7.5, -13.5);
      (this.sun.material as THREE.MeshBasicMaterial).color.setHex(0xfff6d0);
      this.fireflies.visible = false;
    }
  }

  private setCam(cam: THREE.PerspectiveCamera, px: number, py: number, pz: number, tx: number, ty: number, tz: number) {
    cam.position.set(px, py, pz);
    this.camTarget.set(tx, ty, tz);
    cam.lookAt(this.camTarget);
  }

  private setWindow(open: number) {
    // open 0 = shutters closed, 1 = swung fully open
    this.house.shutterL.rotation.y = -1.9 * open;
    this.house.shutterR.rotation.y = 1.9 * open;
  }

  private resetChar(c: JendelaChar) {
    c.head.rotation.set(0, 0, 0);
    c.armL.rotation.set(0, 0, 0);
    c.armR.rotation.set(0, 0, 0);
    c.legL.rotation.set(0, 0, 0);
    c.legR.rotation.set(0, 0, 0);
    c.group.position.y = 0;
    c.mouthLine.visible = true;
    c.mouthSmile.visible = false;
  }

  private hideAll() {
    for (const c of [this.anak, this.pemuda, this.tetangga, this.mbah, ...this.warga]) {
      c.group.visible = false;
      this.resetChar(c);
    }
    this.house.group.visible = false;
    this.house.group.scale.setScalar(1); // scenes 3/4/9 scale the house — reset
    this.house.windowGlow.visible = false;
    for (const fl of this.house.sillFlowers) fl.visible = false;
    for (const fl of this.house.ringFlowers) fl.visible = false;
    this.house.singleFlower.visible = false;
    this.fence.visible = false;
    this.bench.visible = false;
    this.lantern.visible = false;
    this.candy.visible = false;
    this.handFlower.visible = false;
    this.setWindow(0);
  }

  private swayFireflies(t: number) {
    const pos = (this.fireflies.geometry.getAttribute("position") as THREE.BufferAttribute).array as Float32Array;
    for (let i = 0; i < pos.length / 3; i++) {
      pos[i * 3] = this.fireflyBase[i * 3] + Math.sin(t * 0.02 + i * 1.7) * 0.5;
      pos[i * 3 + 1] = this.fireflyBase[i * 3 + 1] + Math.sin(t * 0.013 + i * 2.3) * 0.3;
      pos[i * 3 + 2] = this.fireflyBase[i * 3 + 2] + Math.cos(t * 0.017 + i) * 0.4;
    }
    (this.fireflies.geometry.getAttribute("position") as THREE.BufferAttribute).needsUpdate = true;
  }

  private walkPose(c: JendelaChar, t: number, speed = 0.35) {
    const ph = t * speed;
    c.legL.rotation.x = Math.sin(ph) * 0.5;
    c.legR.rotation.x = -Math.sin(ph) * 0.5;
    c.group.position.y = Math.abs(Math.sin(ph)) * 0.05;
    c.armL.rotation.x = -Math.sin(ph) * 0.3;
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f % SCENE_FRAMES; // local frame 0..299
    const u = t / SCENE_FRAMES;
    this.hideAll();
    this.swayFireflies(f);

    if (sceneId === 1) {
      // s01: the house in the morning, window open, nobody home — slow dolly
      this.setMode("dawn");
      this.house.group.visible = true;
      this.house.group.position.set(0, 0, -2.0);
      this.setWindow(1);
      this.setCam(cam, lerp(-0.4, 0.4, smooth(u)), 2.1, lerp(9.0, 8.4, smooth(u)), 0, 1.6, -1);
    } else if (sceneId === 2) {
      // s02: two villagers whispering face to face at night, leaning in
      this.setMode("night");
      const w0 = this.warga[0];
      const w1 = this.warga[1];
      w0.group.visible = true;
      w1.group.visible = true;
      w0.group.position.set(lerp(-0.7, -0.55, smooth(u)), 0, 0.3);
      w0.group.rotation.y = 1.15; // faces +x, toward w1 (Perahu lesson)
      w1.group.position.set(lerp(0.7, 0.55, smooth(u)), 0, 0.3);
      w1.group.rotation.y = -1.15; // faces -x, toward w0
      w0.head.rotation.z = -0.08;
      w1.head.rotation.z = 0.08;
      w0.head.rotation.x = 0.06 + Math.sin(t * 0.11 + 1) * 0.05; // small nod while whispering
      w1.head.rotation.x = 0.08 + Math.sin(t * 0.12) * 0.06; // listening nod
      w0.head.rotation.y = 0.15;
      w1.head.rotation.y = -0.15;
      w0.armL.rotation.x = -0.5;
      w0.armR.rotation.x = -0.5;
      w1.armL.rotation.x = -0.5;
      w1.armR.rotation.x = -0.5;
      this.setCam(cam, 0, 1.5, lerp(7.2, 6.8, smooth(u)), 0, 1.25, 0);
    } else if (sceneId === 3) {
      // s03: a neighbour keeps watch all night on a bench; the house window
      // glows orange behind him; he nods sleepily and glances at the house
      this.setMode("night");
      this.house.group.visible = true;
      this.house.group.position.set(1.2, 0, -4.0);
      this.house.group.scale.setScalar(0.8);
      this.setWindow(1);
      this.house.windowGlow.visible = true;
      this.bench.visible = true;
      this.bench.position.set(-0.2, 0, 0.8);
      this.lantern.visible = true;
      this.lantern.position.set(0.55, 0.51, 0.8);
      const T = this.tetangga;
      T.group.visible = true;
      T.group.position.set(-0.2, 0.26, 0.8); // sitting on the bench (round 1: 0.17 sank him into it)
      T.group.rotation.y = 0.5;
      T.legL.rotation.x = -1.45;
      T.legR.rotation.x = -1.45;
      // wide, slow head scan toward the house + sleepy nod (movement check:
      // the first version's turn was too small to read between stills)
      T.head.rotation.y = lerp(-0.1, 0.6, 0.5 + 0.5 * Math.sin(t * 0.045));
      T.head.rotation.x = 0.1 + Math.sin(t * 0.09) * 0.08;
      T.armL.rotation.x = -0.3;
      T.armR.rotation.x = -0.3;
      this.setCam(cam, 0, 1.5, lerp(6.2, 5.8, smooth(u)), 0.2, 1.1, 0);
    } else if (sceneId === 4) {
      // s04: a young man hides behind the fence at night, watching the
      // (closed, dark) window — he leans and scans, holding his breath
      this.setMode("night");
      this.house.group.visible = true;
      this.house.group.position.set(-1.0, 0, -4.5);
      this.house.group.scale.setScalar(0.85);
      this.setWindow(0);
      this.fence.visible = true;
      this.fence.position.set(0, 0, 2.0);
      const P = this.pemuda;
      P.group.visible = true;
      P.group.position.set(lerp(-0.15, 0.15, smooth(u)), 0, 0.9);
      P.group.rotation.y = 0.15;
      P.head.rotation.y = lerp(-0.25, 0.3, 0.5 + 0.5 * Math.sin(t * 0.04));
      P.head.rotation.x = 0.05;
      P.armL.rotation.x = -0.9; // hands gripping the fence top
      P.armR.rotation.x = -0.9;
      this.setCam(cam, 0, 1.7, lerp(6.2, 5.8, smooth(u)), 0, 1.35, 0.8);
    } else if (sceneId === 5) {
      // s05: just before dawn, small steps in the yard — the child walks in
      // and the window slowly creaks open by itself
      this.setMode("dawn");
      this.house.group.visible = true;
      this.house.group.position.set(1.0, 0, -2.4);
      this.setWindow(smooth((u - 0.35) / 0.5)); // opens earlier now (round 1: still shut at mid-scene)
      const A = this.anak;
      A.group.visible = true;
      A.group.position.set(lerp(-1.4, 0.1, smooth(u)), 0, lerp(1.3, 0.9, smooth(u)));
      A.group.rotation.y = 0.9; // facing the house/window
      this.walkPose(A, t, 0.45);
      A.head.rotation.y = lerp(0, 0.4, smooth((u - 0.6) / 0.4)); // turns to the window
      this.setCam(cam, 0.1, 1.6, lerp(7.2, 6.8, smooth(u)), -0.1, 1.3, -0.6);
    } else if (sceneId === 6) {
      // s06: the child opens the window and carefully places one pink
      // flower on the sill — the reveal scene
      this.setMode("dawn");
      this.house.group.visible = true;
      this.house.group.position.set(0.2, 0, -1.6);
      this.setWindow(1);
      const A = this.anak;
      A.group.visible = true;
      A.group.position.set(-0.5, 0, 0.1);
      A.group.rotation.y = 1.0; // facing the window
      A.head.rotation.x = -0.1; // looking up at the sill
      // right arm reaches up to the sill, then lowers after placing
      const reach = smooth(u / 0.5) * (1 - smooth((u - 0.7) / 0.25));
      A.armR.rotation.x = lerp(-0.4, -1.6, reach);
      this.handFlower.visible = u < 0.55;
      this.house.singleFlower.visible = u >= 0.55;
      this.setCam(cam, 0, 1.6, lerp(5.6, 5.2, smooth(u)), -0.2, 1.4, -1.2);
    } else if (sceneId === 7) {
      // s07: FLASHBACK (warm light) — Mbah Sastro inside the window hands
      // a pink candy to the child outside; both smile, mouths closed
      this.setMode("warm");
      this.house.group.visible = true;
      this.house.group.position.set(0, 0, -1.8);
      this.setWindow(1);
      const M = this.mbah;
      M.group.visible = true;
      // leans out of the window toward the child over the scene (movement
      // check: the first version's tiny head sway did not read between stills)
      M.group.position.set(-0.2, 0.5, lerp(-2.35, -2.1, smooth(u)));
      M.group.rotation.y = 0.2;
      M.mouthLine.visible = false;
      M.mouthSmile.visible = true;
      M.armR.rotation.x = lerp(-1.2, -1.6, smooth(u)); // reaches the candy out
      M.armR.rotation.z = -0.2;
      M.head.rotation.z = 0.06 + Math.sin(t * 0.06) * 0.03; // warm sway
      M.head.rotation.x = 0.02 + Math.sin(t * 0.12) * 0.06; // gentle nod
      this.candy.visible = true;
      const A = this.anak;
      A.group.visible = true;
      A.group.position.set(0.55, 0, 0.5);
      A.group.rotation.y = -0.9; // facing the window
      A.mouthLine.visible = false;
      A.mouthSmile.visible = true;
      A.armR.rotation.x = lerp(-0.6, -1.4, smooth(u)); // reaches up for the candy
      A.head.rotation.x = -0.08;
      this.setCam(cam, 0.1, 1.6, lerp(4.8, 4.4, smooth(u)), 0.1, 1.35, -1.4);
    } else if (sceneId === 8) {
      // s08: the whole village lays flowers — the sill fills up one by one
      this.setMode("dawn");
      this.house.group.visible = true;
      this.house.group.position.set(0, 0, -2.6);
      this.setWindow(1);
      this.house.sillFlowers.forEach((fl, i) => {
        fl.visible = u > i / 26;
      });
      this.warga.forEach((w, i) => {
        w.group.visible = true;
        w.group.position.set(-1.1 + i * 1.1, 0, 0.6); // closer to the house plane so the flower rows peek above their heads
        w.group.rotation.y = 0;
        w.head.rotation.x = 0.05 + Math.sin(t * 0.08 + i * 1.5) * 0.04;
        if (i === 1) w.armR.rotation.x = lerp(-0.3, -1.6, smooth(u)); // raises a flower
      });
      this.setCam(cam, 0, 1.9, lerp(9.4, 9.0, smooth(u)), 0, 1.55, -1.0);
    } else {
      // s09: the child smiles — Mbah Sastro still watches over the village.
      // The window wears its flower ring; warm morning light.
      this.setMode("dawn");
      this.house.group.visible = true;
      this.house.group.position.set(1.4, 0, -3.0);
      this.house.group.scale.setScalar(0.95);
      this.setWindow(0.7); // half-open: the swung shutters stay clear of the flower ring
      for (const fl of this.house.ringFlowers) fl.visible = true;
      const A = this.anak;
      A.group.visible = true;
      A.group.position.set(-0.7, 0, 0.9);
      A.group.rotation.y = 0.35;
      A.mouthLine.visible = false;
      A.mouthSmile.visible = true;
      A.head.rotation.z = 0.05;
      A.head.rotation.x = 0.03 + Math.sin(t * 0.09) * 0.05; // gentle nod
      // arm rises over the scene into a small wave (movement check: the
      // first version's fast sinusoid returned to the same pose at both ends)
      A.armR.rotation.x = lerp(-0.4, -1.4, smooth(u / 0.5)) + Math.sin(t * 0.3) * 0.1 * smooth((u - 0.5) / 0.3);
      this.setCam(cam, 0, 1.7, lerp(7.8, 7.4, smooth(u)), 0.3, 1.3, -0.9);
    }
  }
}
