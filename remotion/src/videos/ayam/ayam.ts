// Ayam Pak Somad — mango-style world, built from three.js primitives.
// Adapted from Seruling's mango.ts (same locked style, different story):
//   - Characters: BIG round head (sphere) + dome body (half-sphere), flat colours,
//     soft shading only — NO bean-head cards, NO realistic detail, NO wrinkles.
//   - Face: white round eyes + tiny black dot pupils, tiny nose, small LINE mouth
//     (closed, never opens — no lip-sync), thin BLACK outline (inverted hull).
//   - Night: dark-blue sky + crescent moon + stars. Dawn: soft pink-orange
//     horizon. Day: bright soft blue. Background softened by fog (blur feel).
//   - The coop is the SIMPLE v2 one: plain wooden box house + pyramid roof +
//     door outline. NO wire mesh, NO padlock, NO bars, NO ramp (v1 flaws).
//   - Movement is REAL and in-code (walk, tiptoe, nod, peek, peck, point,
//     hand-on-shoulder, wave), posed deterministically from the frame number.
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

// ---------------------------------------------------------------- characters
export type CharKind = "somad" | "dimas" | "anak" | "warga";
export type AyamChar = {
  group: THREE.Group;
  head: THREE.Group;
  armL: THREE.Group;
  armR: THREE.Group;
  legL: THREE.Group;
  legR: THREE.Group;
  mouthLine: THREE.Object3D;
  mouthSmile: THREE.Object3D;
  lantern: THREE.Group | null;
  shadow: THREE.Mesh;
};

const SKIN = 0xc68f5e;
const HAIR_BLACK = 0x1a1512;
const HAIR_GREY = 0xb8b4ac;
const PANTS = 0x2e2620;

function buildChar(kind: CharKind, shirt: number, hijab?: number, child = false): AyamChar {
  const group = new THREE.Group();
  const HEAD_R = 0.5;
  const NECK_Y = 0.8; // head-group pivot (neck)
  const HEAD_CY = 0.22; // head sphere centre above the pivot

  // fake soft contact shadow (no shadow maps in software rendering)
  const shadow = mesh(
    new THREE.CircleGeometry(0.55, 24),
    new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.28, depthWrite: false })
  );
  shadow.rotation.x = -Math.PI / 2;
  shadow.position.y = 0.012;
  group.add(shadow);

  // legs (short, dark) — pivot at hip y=0.30
  const legColor = kind === "anak" ? 0x6a4a30 : PANTS; // anak: brown shorts
  const mkLeg = (x: number) => {
    const leg = new THREE.Group();
    leg.position.set(x, 0.3, 0);
    const cyl = mesh(new THREE.CylinderGeometry(0.07, 0.08, 0.34, 10), std(legColor));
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

  // body: dome (half sphere), shirt colour
  const body = outlined(new THREE.SphereGeometry(0.52, 28, 16, 0, Math.PI * 2, 0, Math.PI / 2), std(shirt), 1.04);
  body.position.y = 0.28;
  group.add(body);

  // head group (pivot at neck so nod/turn rotate around the neck)
  const head = new THREE.Group();
  head.position.y = NECK_Y;
  group.add(head);
  const skull = outlined(new THREE.SphereGeometry(HEAD_R, 28, 20), std(SKIN), 1.035);
  skull.position.y = HEAD_CY;
  head.add(skull);

  // eyes (OPEN for everyone — Pak Somad is NOT the blind kakek)
  const eyeY = HEAD_CY + 0.06;
  const eyeZ = 0.4;
  const mkEye = (x: number) => {
    const e = new THREE.Group();
    e.position.set(x, eyeY, eyeZ);
    const white = mesh(new THREE.SphereGeometry(0.085, 16, 12), std(0xffffff, 0.6));
    const pupil = mesh(new THREE.SphereGeometry(0.038, 12, 8), basic(0x111111));
    pupil.position.z = 0.075;
    e.add(white, pupil);
    head.add(e);
    return e;
  };
  mkEye(-0.19);
  mkEye(0.19);
  // nose
  const nose = mesh(new THREE.SphereGeometry(0.035, 10, 8), std(0xa06a42));
  nose.position.set(0, HEAD_CY - 0.08, 0.48);
  head.add(nose);
  // mouth: closed line (default) + smile variant (hidden unless a scene asks)
  const mouthLine = mesh(new THREE.BoxGeometry(0.13, 0.02, 0.03), basic(0x1a1210));
  mouthLine.position.set(0, HEAD_CY - 0.22, 0.44);
  head.add(mouthLine);
  const mouthSmile = mesh(new THREE.TorusGeometry(0.07, 0.014, 8, 16, Math.PI), basic(0x1a1210));
  mouthSmile.position.set(0, HEAD_CY - 0.2, 0.45);
  mouthSmile.rotation.z = Math.PI; // lower half = smile curve
  mouthSmile.visible = false;
  head.add(mouthSmile);

  if (kind === "somad") {
    // grey hair cap + two side buns + thin white moustache (NOT blind: open eyes)
    const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 1.1), std(HAIR_GREY, 0.9));
    hair.position.set(0, HEAD_CY + 0.03, -0.04);
    hair.rotation.x = -0.12;
    head.add(hair);
    for (const sx of [-1, 1]) {
      const bun = mesh(new THREE.SphereGeometry(0.17, 14, 10), std(HAIR_GREY, 0.9));
      bun.position.set(sx * 0.48, HEAD_CY + 0.28, -0.05);
      head.add(bun);
    }
    for (const sx of [-1, 1]) {
      const mo = mesh(new THREE.SphereGeometry(0.06, 10, 8), std(0xf2f0ea, 0.9));
      mo.scale.set(1.7, 0.55, 0.7);
      mo.position.set(sx * 0.075, HEAD_CY - 0.15, 0.46);
      head.add(mo);
    }
  } else if (kind === "dimas" || kind === "anak") {
    // short black hair cap (top + back, forehead left open)
    const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 1.25), std(HAIR_BLACK, 0.85));
    hair.position.set(0, HEAD_CY + 0.03, -0.04);
    hair.rotation.x = -0.12;
    head.add(hair);
  } else if (hijab !== undefined) {
    // hijab: sphere shell covering top/back/sides, front wedge left open.
    // In three.js sphere params, +z (the face direction) is phi = PI/2.
    const gap = 1.6;
    const hj = outlined(
      new THREE.SphereGeometry(0.55, 28, 18, Math.PI / 2 + gap / 2, Math.PI * 2 - gap, 0, 2.1),
      std(hijab, 0.9),
      1.04
    );
    hj.position.set(0, HEAD_CY + 0.02, -0.02);
    head.add(hj);
  }

  // arms — pivot at shoulder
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

  let lantern: THREE.Group | null = null;
  if (kind === "somad") {
    // oil lantern in the right hand: warm glowing core + dark frame
    lantern = new THREE.Group();
    lantern.position.set(0, -0.58, 0.08);
    const cap = mesh(new THREE.ConeGeometry(0.09, 0.09, 12), std(0x3a3230, 0.6));
    cap.position.y = 0.16;
    const glass = mesh(
      new THREE.CylinderGeometry(0.07, 0.08, 0.16, 12),
      new THREE.MeshBasicMaterial({ color: 0xffe9a0, transparent: true, opacity: 0.95, fog: false })
    );
    glass.position.y = 0.05;
    const base = mesh(new THREE.CylinderGeometry(0.09, 0.1, 0.04, 12), std(0x3a3230, 0.6));
    base.position.y = -0.05;
    const ring = mesh(new THREE.TorusGeometry(0.05, 0.012, 8, 16), std(0x3a3230, 0.6));
    ring.position.y = 0.22;
    const glow = new THREE.PointLight(0xffc86a, 5, 5, 2);
    glow.position.y = 0.05;
    lantern.add(cap, glass, base, ring, glow);
    armR.add(lantern);
  }

  if (child) group.scale.setScalar(0.72); // Dimas / anak kecil: smaller proportions
  return { group, head, armL, armR, legL, legR, mouthLine, mouthSmile, lantern, shadow };
}

// ---------------------------------------------------------------- chickens & small props
export type Chicken = { group: THREE.Group; head: THREE.Group; shadow: THREE.Mesh };

function buildChicken(): Chicken {
  const group = new THREE.Group();
  const shadow = mesh(
    new THREE.CircleGeometry(0.22, 20),
    new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.25, depthWrite: false })
  );
  shadow.rotation.x = -Math.PI / 2;
  shadow.position.y = 0.012;
  group.add(shadow);
  // body: white oval
  const body = outlined(new THREE.SphereGeometry(0.22, 20, 14), std(0xf6f4ef, 0.85), 1.06);
  body.scale.set(1, 0.85, 1.25);
  body.position.y = 0.24;
  group.add(body);
  // wing: flat bump on the side
  const wing = mesh(new THREE.SphereGeometry(0.11, 12, 8), std(0xece8e0, 0.9));
  wing.scale.set(0.35, 1, 1.5);
  wing.position.set(0.2, 0.24, 0);
  group.add(wing);
  // tail: small upturned tuft
  for (let i = 0; i < 3; i++) {
    const t = mesh(new THREE.SphereGeometry(0.06, 10, 8), std(0xf6f4ef, 0.85));
    t.scale.set(0.5, 1.4, 1);
    t.position.set(-0.03 + (i - 1) * 0.05, 0.38, -0.26);
    t.rotation.x = -0.5;
    group.add(t);
  }
  // head group (pivot at neck for the peck)
  const head = new THREE.Group();
  head.position.set(0, 0.38, 0.22);
  const skull = outlined(new THREE.SphereGeometry(0.13, 18, 12), std(0xf6f4ef, 0.85), 1.06);
  head.add(skull);
  // beak: tiny orange cone
  const beak = mesh(new THREE.ConeGeometry(0.035, 0.09, 10), std(0xe8912a, 0.8));
  beak.rotation.x = Math.PI / 2;
  beak.position.set(0, -0.01, 0.16);
  head.add(beak);
  // comb: three tiny red bumps
  for (let i = 0; i < 3; i++) {
    const c = mesh(new THREE.SphereGeometry(0.025, 8, 6), std(0xd84a3a, 0.8));
    c.position.set((i - 1) * 0.04, 0.13, 0.02);
    head.add(c);
  }
  // dot eyes (both sides)
  for (const sx of [-1, 1]) {
    const e = mesh(new THREE.SphereGeometry(0.018, 8, 6), basic(0x111111));
    e.position.set(sx * 0.1, 0.04, 0.08);
    head.add(e);
  }
  group.add(head);
  // legs: two tiny orange sticks
  for (const sx of [-1, 1]) {
    const leg = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.1, 6), std(0xe8912a, 0.8));
    leg.position.set(sx * 0.07, 0.05, 0);
    group.add(leg);
  }
  return { group, head, shadow };
}

function buildFeather(): THREE.Group {
  // white feather lying on the grass: flattened oval + thin shaft
  const g = new THREE.Group();
  const vane = outlined(new THREE.SphereGeometry(0.16, 18, 12), std(0xf8f8f4, 0.9), 1.05);
  vane.scale.set(0.55, 1.5, 0.12);
  g.add(vane);
  const shaft = mesh(new THREE.CylinderGeometry(0.015, 0.02, 0.55, 8), std(0xe8e4da, 0.9));
  shaft.position.y = -0.05;
  g.add(shaft);
  g.rotation.x = -Math.PI / 2 + 0.35; // lying almost flat, tip slightly up
  g.rotation.z = 0.5;
  return g;
}

function buildFlower(): THREE.Group {
  // small yellow flower lying on the grass: 5 flat petals + centre
  const g = new THREE.Group();
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2;
    const p = mesh(new THREE.SphereGeometry(0.09, 12, 8), std(0xf7d774, 0.85));
    p.scale.set(1, 0.4, 1);
    p.position.set(Math.cos(a) * 0.11, 0, Math.sin(a) * 0.11);
    g.add(p);
  }
  const c = mesh(new THREE.SphereGeometry(0.07, 12, 8), std(0xe8a83a, 0.85));
  c.position.y = 0.03;
  g.add(c);
  return g;
}

function buildEgg(): THREE.Group {
  const g = new THREE.Group();
  const e = outlined(new THREE.SphereGeometry(0.09, 16, 12), std(0xf5ead0, 0.85), 1.06);
  e.scale.set(1, 1.3, 1);
  e.position.y = 0.11;
  g.add(e);
  return g;
}

// PLAIN v2 coop: wooden box house + pyramid roof + door outline.
// NO wire mesh, NO padlock, NO bars, NO ramp.
function buildCoop(): THREE.Group {
  const g = new THREE.Group();
  const walls = outlined(new THREE.BoxGeometry(2.4, 1.7, 2.0), std(0x9a7a52), 1.02);
  walls.position.y = 0.85;
  const roof = outlined(new THREE.ConeGeometry(2.0, 1.0, 4), std(0x6a4a30), 1.02);
  roof.position.y = 2.2;
  roof.rotation.y = Math.PI / 4;
  // door: thin darker slab on the front face + tiny knob
  const door = mesh(new THREE.BoxGeometry(0.75, 1.1, 0.06), std(0x5d4128));
  door.position.set(0, 0.55, 1.02);
  const knob = mesh(new THREE.SphereGeometry(0.045, 10, 8), std(0x3a2a18));
  knob.position.set(0.24, 0.55, 1.07);
  // small step at the door
  const step = mesh(new THREE.BoxGeometry(0.9, 0.08, 0.35), std(0x7a5a38));
  step.position.set(0, 0.04, 1.15);
  g.add(walls, roof, door, knob, step);
  return g;
}

function buildBigTree(): { group: THREE.Group; canopy: THREE.Group } {
  // mango-style ball-cluster tree: trunk + green spheres canopy + bush at base
  const g = new THREE.Group();
  const trunk = outlined(new THREE.CylinderGeometry(0.22, 0.3, 2.6, 10), std(0x5d4128), 1.06);
  trunk.position.y = 1.3;
  g.add(trunk);
  const canopy = new THREE.Group();
  const spots: [number, number, number, number][] = [
    [0, 3.1, 0, 0.85], [0.7, 2.9, 0.3, 0.7], [-0.7, 2.9, 0.2, 0.7],
    [0.3, 3.5, -0.4, 0.65], [-0.4, 3.4, -0.3, 0.65], [0.9, 2.5, -0.5, 0.6],
    [-0.9, 2.6, -0.4, 0.6], [0, 2.8, 0.7, 0.65], [0.5, 3.2, 0.6, 0.6],
    [-0.5, 3.1, 0.6, 0.6], [0, 3.7, 0, 0.6], [1.1, 2.9, 0.1, 0.55],
    [-1.1, 2.8, 0.3, 0.55],
  ];
  const greens = [0x4a8a44, 0x5a9a52, 0x63995a];
  spots.forEach(([x, y, z, r], i) => {
    const s = outlined(new THREE.SphereGeometry(r, 18, 12), std(greens[i % 3], 0.9), 1.04);
    s.position.set(x, y, z);
    canopy.add(s);
  });
  g.add(canopy);
  // bush cluster at the base (where Dimas hides)
  for (let i = 0; i < 7; i++) {
    const a = (i / 7) * Math.PI * 2;
    const b = outlined(new THREE.SphereGeometry(0.45, 14, 10), std(greens[(i + 1) % 3], 0.9), 1.04);
    b.position.set(Math.cos(a) * 0.75, 0.35, Math.sin(a) * 0.75);
    g.add(b);
  }
  return { group: g, canopy };
}

function buildFence(): THREE.Group {
  const g = new THREE.Group();
  for (let i = 0; i < 5; i++) {
    const post = mesh(new THREE.BoxGeometry(0.14, 1.0, 0.14), std(0x7a5a38));
    post.position.set(i * 0.9, 0.5, 0);
    g.add(post);
  }
  for (const y of [0.35, 0.75]) {
    const rail = mesh(new THREE.BoxGeometry(3.7, 0.1, 0.08), std(0x8a6a48));
    rail.position.set(1.8, y, 0);
    g.add(rail);
  }
  return g;
}

function buildStool(): THREE.Group {
  const g = new THREE.Group();
  const seat = mesh(new THREE.BoxGeometry(0.75, 0.09, 0.75), std(0x6a4a30));
  seat.position.y = 0.42;
  g.add(seat);
  for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as const) {
    const leg = mesh(new THREE.BoxGeometry(0.09, 0.42, 0.09), std(0x5d4128));
    leg.position.set(sx * 0.3, 0.21, sz * 0.3);
    g.add(leg);
  }
  return g;
}

function smallHouse(): THREE.Group {
  const g = new THREE.Group();
  const walls = outlined(new THREE.BoxGeometry(1.9, 1.5, 1.6), std(0x6b4a2f), 1.03);
  walls.position.y = 0.75;
  const roof = outlined(new THREE.ConeGeometry(1.7, 0.9, 4), std(0x4a3230), 1.03);
  roof.position.y = 1.95;
  roof.rotation.y = Math.PI / 4;
  const door = mesh(new THREE.BoxGeometry(0.5, 0.9, 0.06), std(0x241a12));
  door.position.set(-0.3, 0.45, 0.82);
  const win = mesh(new THREE.BoxGeometry(0.45, 0.45, 0.06), basic(0x0d1b3d));
  win.position.set(0.45, 0.95, 0.82);
  g.add(walls, roof, door, win);
  return g;
}

// ---------------------------------------------------------------- skies
function skyTexture(stops: [number, string][]): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 16;
  c.height = 512;
  const g = c.getContext("2d")!;
  const grad = g.createLinearGradient(0, 0, 0, 512);
  for (const [p, col] of stops) grad.addColorStop(p, col);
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

type Mode = "night" | "dawn" | "day";

// ---------------------------------------------------------------- world
export class AyamWorld {
  root = new THREE.Group();
  background: THREE.Texture;
  fog: THREE.Fog;
  somad: AyamChar;
  dimas: AyamChar;
  anak: AyamChar;
  warga: AyamChar[];
  chickens: Chicken[];
  coop: THREE.Group;
  tree: THREE.Group;
  treeCanopy: THREE.Group;
  house: THREE.Group;
  fence: THREE.Group;
  stool: THREE.Group;
  feather: THREE.Group;
  flower: THREE.Group;
  flower2: THREE.Group;
  egg: THREE.Group;
  heldChicken: Chicken;
  moon: THREE.Mesh;
  stars: THREE.Points;
  sun: THREE.Mesh;
  fireflies: THREE.Points;
  fireflyBase: Float32Array;
  ground: THREE.Mesh;
  private hemi: THREE.HemisphereLight;
  private moonLight: THREE.DirectionalLight;
  private sunLight: THREE.DirectionalLight;
  private fill: THREE.DirectionalLight;
  private amb: THREE.AmbientLight;
  private camTarget = new THREE.Vector3();
  private mode: Mode = "night";

  private nightSky: THREE.Texture;
  private dawnSky: THREE.Texture;
  private daySky: THREE.Texture;
  private nightFog = new THREE.Fog(0x16305e, 9, 30);
  private dawnFog = new THREE.Fog(0xe8b48a, 9, 30);
  private dayFog = new THREE.Fog(0xbcd8ee, 10, 32);

  constructor() {
    const root = this.root;
    this.nightSky = skyTexture([[0, "#050b20"], [0.45, "#0a1734"], [0.8, "#12294f"], [1, "#16305e"]]);
    this.dawnSky = skyTexture([[0, "#5a6fa8"], [0.35, "#c98a7a"], [0.7, "#f0b48a"], [1, "#f7cfa5"]]);
    this.daySky = skyTexture([[0, "#6ea8e0"], [0.5, "#a8c8ec"], [1, "#dceefb"]]);
    this.background = this.nightSky;
    this.fog = this.nightFog;

    this.hemi = new THREE.HemisphereLight(0x4a6aa8, 0x141a14, 1.5);
    this.moonLight = new THREE.DirectionalLight(0xcfd8ff, 1.3);
    this.moonLight.position.set(-6, 10, 4);
    this.sunLight = new THREE.DirectionalLight(0xffd9a0, 0);
    this.sunLight.position.set(6, 3, 6);
    this.fill = new THREE.DirectionalLight(0xfff0d8, 0.9);
    this.fill.position.set(4, 3, 9);
    this.amb = new THREE.AmbientLight(0x2a3648, 0.5);
    root.add(this.hemi, this.moonLight, this.sunLight, this.fill, this.amb);

    // ground
    this.ground = mesh(new THREE.CircleGeometry(40, 32), std(0x0c1a14, 1));
    this.ground.rotation.x = -Math.PI / 2;
    root.add(this.ground);

    // crescent moon (upper-left) + stars + low sun disc (dawn/day)
    this.moon = mesh(
      new THREE.PlaneGeometry(2.6, 2.6),
      new THREE.MeshBasicMaterial({ map: crescentTexture(), transparent: true, fog: false, depthWrite: false })
    );
    this.moon.position.set(-2.4, 6.2, -13.5);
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
    this.sun.visible = false;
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

    // set dressing
    this.coop = buildCoop();
    root.add(this.coop);
    const tree = buildBigTree();
    this.tree = tree.group;
    this.treeCanopy = tree.canopy;
    root.add(this.tree);
    this.house = smallHouse();
    root.add(this.house);
    this.fence = buildFence();
    root.add(this.fence);
    this.stool = buildStool();
    root.add(this.stool);
    this.feather = buildFeather();
    root.add(this.feather);
    this.flower = buildFlower();
    root.add(this.flower);
    this.flower2 = buildFlower();
    root.add(this.flower2);
    this.egg = buildEgg();
    root.add(this.egg);

    // characters: Pak Somad (batik cokelat, sarung gelap), Dimas (anak, kaos putih),
    // anak kecil (anak, baju abu-cokelat), 3 warga
    this.somad = buildChar("somad", 0x8a5a3b);
    this.dimas = buildChar("dimas", 0xf2f2f0, undefined, true);
    this.anak = buildChar("anak", 0x7a6a58, undefined, true);
    this.warga = [
      buildChar("warga", 0x4a7a5c, 0x2e8b8b),
      buildChar("warga", 0x7a5a3a, 0xe07b39),
      buildChar("warga", 0x3f5a7a, 0x2c4a7c),
    ];
    for (const c of [this.somad, this.dimas, this.anak, ...this.warga]) root.add(c.group);

    // chickens: 5 pecking + 1 held (scene 9)
    this.chickens = [buildChicken(), buildChicken(), buildChicken(), buildChicken(), buildChicken()];
    for (const ch of this.chickens) root.add(ch.group);
    this.heldChicken = buildChicken();
    root.add(this.heldChicken.group);
  }

  private setMode(mode: Mode) {
    if (this.mode === mode) return;
    this.mode = mode;
    const groundMat = this.ground.material as THREE.MeshStandardMaterial;
    if (mode === "night") {
      this.background = this.nightSky;
      this.fog = this.nightFog;
      groundMat.color.setHex(0x0c1a14);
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
      groundMat.color.setHex(0x5a7a44);
      this.hemi.color.setHex(0xffd9b0);
      this.hemi.groundColor.setHex(0x3a4a2a);
      this.hemi.intensity = 1.6;
      this.moonLight.intensity = 0.25;
      this.sunLight.color.setHex(0xffd9a0);
      this.sunLight.intensity = 1.1;
      this.fill.intensity = 0.7;
      this.amb.intensity = 0.4;
      this.moon.visible = false;
      this.stars.visible = false;
      this.sun.visible = true;
      (this.sun.material as THREE.MeshBasicMaterial).color.setHex(0xffe9b0);
      this.fireflies.visible = false;
    } else {
      this.background = this.daySky;
      this.fog = this.dayFog;
      groundMat.color.setHex(0x6a8a4a);
      this.hemi.color.setHex(0xbfd9ff);
      this.hemi.groundColor.setHex(0x4a5a3a);
      this.hemi.intensity = 1.7;
      this.moonLight.intensity = 0.2;
      this.sunLight.color.setHex(0xfff2d0);
      this.sunLight.intensity = 1.4;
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

  private hideAll() {
    this.somad.group.visible = false;
    this.dimas.group.visible = false;
    this.anak.group.visible = false;
    for (const w of this.warga) w.group.visible = false;
    for (const ch of this.chickens) ch.group.visible = false;
    this.heldChicken.group.visible = false;
    this.coop.visible = false;
    this.tree.visible = false;
    this.house.visible = false;
    this.fence.visible = false;
    this.stool.visible = false;
    this.feather.visible = false;
    this.flower.visible = false;
    this.flower2.visible = false;
    this.egg.visible = false;
    // reset mouths (a scene that smiles must not leak into the next)
    for (const c of [this.somad, this.dimas, this.anak, ...this.warga]) {
      c.mouthLine.visible = true;
      c.mouthSmile.visible = false;
    }
    // the lantern is only carried in scene 2 (night guard); it must not
    // show up in daylight scenes
    if (this.somad.lantern) this.somad.lantern.visible = false;
  }

  private walkPose(c: AyamChar, t: number, speed = 0.35) {
    const ph = t * speed;
    c.legL.rotation.x = Math.sin(ph) * 0.5;
    c.legR.rotation.x = -Math.sin(ph) * 0.5;
    c.group.position.y = Math.abs(Math.sin(ph)) * 0.05;
    c.armL.rotation.x = -Math.sin(ph) * 0.3;
  }

  private peck(ch: Chicken, t: number, phase: number) {
    // head bobs down to peck, pauses, lifts — periodic, deterministic
    const s = Math.sin(t * 0.22 + phase);
    const peck = Math.max(0, s) * Math.max(0, s);
    ch.head.rotation.x = 0.1 + peck * 0.55;
    ch.head.position.y = 0.38 - peck * 0.06;
  }

  private swayFireflies(f: number) {
    const pos = (this.fireflies.geometry.getAttribute("position") as THREE.BufferAttribute).array as Float32Array;
    for (let i = 0; i < pos.length / 3; i++) {
      pos[i * 3] = this.fireflyBase[i * 3] + Math.sin(f * 0.02 + i * 1.7) * 0.5;
      pos[i * 3 + 1] = this.fireflyBase[i * 3 + 1] + Math.sin(f * 0.013 + i * 2.3) * 0.3;
      pos[i * 3 + 2] = this.fireflyBase[i * 3 + 2] + Math.cos(f * 0.017 + i) * 0.4;
    }
    (this.fireflies.geometry.getAttribute("position") as THREE.BufferAttribute).needsUpdate = true;
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f % SCENE_FRAMES; // local frame 0..299
    const u = t / SCENE_FRAMES;
    this.hideAll();
    this.swayFireflies(f);
    const S = this.somad;
    const D = this.dimas;
    const A = this.anak;

    if (sceneId === 1) {
      // s01: kandang saat subuh — Pak Somad di kiri menatap kandang, ayam mematuk
      this.setMode("dawn");
      this.coop.visible = true;
      this.coop.position.set(1.6, 0, -1.5);
      this.coop.rotation.y = -0.3;
      this.house.visible = true;
      this.house.position.set(-5.5, 0, -7.5);
      this.house.scale.setScalar(1.4);
      this.fence.visible = true;
      this.fence.position.set(0.2, 0, -3.6);
      S.group.visible = true;
      S.group.position.set(-1.0, 0, 0.6);
      S.group.rotation.y = 0.85; // facing the coop
      S.head.rotation.y = lerp(-0.2, 0.25, smooth(u)); // turns to look at the coop
      S.head.rotation.x = 0.08 + Math.sin(t * 0.06) * 0.04; // slow concerned nod
      S.armL.rotation.x = -0.2;
      S.armR.rotation.x = -0.2;
      const spots: [number, number, number][] = [[0.2, 0.5, 0.4], [0.9, 0.9, -0.2], [1.15, 0.6, 0.3]];
      spots.forEach(([x, z, ph], i) => {
        const ch = this.chickens[i];
        ch.group.visible = true;
        ch.group.position.set(x, 0, z);
        ch.group.rotation.y = 0.6 + i * 0.8;
        this.peck(ch, t, ph);
      });
      this.setCam(cam, -0.2, 1.9, lerp(8.4, 7.7, smooth(u)), -0.2, 1.2, -0.5);
    } else if (sceneId === 2) {
      // s02: Pak Somad berjaga malam — duduk di bangku, lentera, mengantuk
      this.setMode("night");
      this.coop.visible = true;
      this.coop.position.set(1.2, 0, -1.4);
      this.coop.rotation.y = -0.35;
      this.house.visible = true;
      this.house.position.set(-5.5, 0, -7.5);
      this.house.scale.setScalar(1.4);
      this.stool.visible = true;
      this.stool.position.set(-0.4, 0, 0.3);
      S.group.visible = true;
      S.group.position.set(-0.4, 0.14, 0.3); // sitting: body bottom on the stool seat
      S.group.rotation.y = 0.55;
      S.legL.rotation.x = -1.35; // thighs forward
      S.legR.rotation.x = -1.35;
      S.head.rotation.x = lerp(0.08, 0.3, smooth(u)) + Math.sin(t * 0.05) * 0.03; // slowly falls asleep
      S.head.rotation.y = Math.sin(t * 0.03) * 0.08;
      S.armL.rotation.x = -0.4;
      S.armR.rotation.x = -0.55; // lantern hand forward
      if (S.lantern) {
        S.lantern.visible = true;
        const gl = (S.lantern.children[4] as THREE.PointLight);
        gl.intensity = 5 + Math.sin(t * 0.15) * 0.8; // lantern flicker
      }
      // two chickens resting by the coop door — slow sleepy head-bob, not statues
      this.chickens[0].group.visible = true;
      this.chickens[0].group.position.set(0.5, 0, 0.0);
      this.chickens[0].group.rotation.y = 2.4;
      this.peck(this.chickens[0], t * 0.25, 0.3);
      this.chickens[1].group.visible = true;
      this.chickens[1].group.position.set(1.3, 0, -0.2);
      this.chickens[1].group.rotation.y = -0.6;
      this.peck(this.chickens[1], t * 0.25, 2.1);
      this.setCam(cam, 0, 1.5, lerp(6.8, 6.3, smooth(u)), 0.2, 1.2, -0.3);
    } else if (sceneId === 3) {
      // s03: close-up bulu ayam + bunga kecil di depan pintu kandang (subuh)
      this.setMode("dawn");
      this.coop.visible = true;
      this.coop.position.set(0, 0, -6.5);
      this.coop.rotation.y = 0;
      this.feather.visible = true;
      this.feather.position.set(-0.22, 0.06, 0.6);
      this.feather.scale.setScalar(1.2);
      this.feather.rotation.z = 0.5 + Math.sin(t * 0.04) * 0.04; // feather sways gently
      this.flower.visible = true;
      this.flower.position.set(0.22, 0.06, 0.7);
      this.flower.scale.setScalar(1.3);
      this.setCam(cam, lerp(-0.2, 0.2, smooth(u)), 0.9, 3.2, 0, 0.1, 0.6);
    } else if (sceneId === 4) {
      // s04: tiga warga berbisik — merapat, satu mengangguk
      this.setMode("night");
      const xs = [-0.95, 0, 0.95];
      this.warga.forEach((w, i) => {
        w.group.visible = true;
        w.group.position.set(lerp(xs[i], xs[i] * 0.55, smooth(u)), 0, 0.2);
        w.group.rotation.y = i === 0 ? 0.35 : i === 2 ? -0.35 : 0;
        w.head.rotation.x = 0.1 + Math.sin(t * 0.12 + i * 2.1) * 0.06; // all three nod while whispering
        w.head.rotation.y = (i === 0 ? 0.3 : i === 2 ? -0.3 : 0) + Math.sin(t * 0.07 + i * 1.3) * 0.08;
        w.armL.rotation.x = -0.5;
        w.armR.rotation.x = -0.5;
      });
      this.setCam(cam, 0, 1.6, lerp(7.6, 7.0, smooth(u)), 0, 1.3, 0);
    } else if (sceneId === 5) {
      // s05: Dimas bersembunyi di balik pohon besar, mengintip kandang
      this.setMode("night");
      this.tree.visible = true;
      this.tree.position.set(-2.4, 0, -1.0);
      this.coop.visible = true;
      this.coop.position.set(0.9, 0, -3.8);
      this.coop.rotation.y = -0.4;
      this.house.visible = true;
      this.house.position.set(-5.5, 0, -7.5);
      this.house.scale.setScalar(1.4);
      D.group.visible = true;
      D.group.position.set(lerp(-1.9, -1.1, smooth(u)), 0, 0.7);
      D.group.rotation.y = 0.35;
      D.head.rotation.y = lerp(0.7, 0.1, smooth(u)); // peeks out from behind the tree
      D.head.rotation.x = 0.05;
      D.armL.rotation.x = -0.9; // hands gripping the trunk side
      D.armR.rotation.x = -0.9;
      this.setCam(cam, -0.2, 1.3, 6.0, -0.9, 1.0, 0.3);
    } else if (sceneId === 6) {
      // s06: anak kecil mendekat jinjit ke arah kandang (subuh berkabut)
      this.setMode("dawn");
      this.coop.visible = true;
      this.coop.position.set(1.2, 0, -1.8);
      this.coop.rotation.y = -0.35;
      this.fence.visible = true;
      this.fence.position.set(-0.6, 0, -3.4);
      A.group.visible = true;
      A.group.position.set(lerp(-1.9, -0.1, smooth(u)), 0, lerp(1.3, 0.3, smooth(u)));
      A.group.rotation.y = 0.9; // facing the coop
      this.walkPose(A, t, 0.22); // slow tiptoe steps
      A.head.rotation.y = lerp(-0.15, 0.2, smooth(u));
      A.head.rotation.x = 0.06;
      A.armL.rotation.x = -0.35;
      A.armR.rotation.x = -0.35;
      const cx = lerp(-1.9, -0.1, smooth(u));
      this.setCam(cam, lerp(-1.0, 0.5, smooth(u)), 1.6, 7.0, cx + 0.7, 1.1, -0.5);
    } else if (sceneId === 7) {
      // s07: anak mengambil telur di depan pintu kandang, meletakkan bunga
      this.setMode("dawn");
      this.coop.visible = true;
      this.coop.position.set(0.9, 0, -1.6);
      this.coop.rotation.y = -0.25;
      this.egg.visible = true;
      this.egg.position.set(0.95, 0, 0.35);
      this.flower.visible = true;
      this.flower.position.set(1.3, 0.06, 0.1);
      this.flower.scale.setScalar(0.2 + 0.8 * smooth(u)); // flower appears as he leaves it
      A.group.visible = true;
      A.group.position.set(0.5, 0, 0.3);
      A.group.rotation.y = 0.5;
      A.head.rotation.x = 0.22; // looking down at the egg
      A.armR.rotation.x = lerp(-0.3, -1.25, smooth(u)); // reaches down for the egg
      A.armL.rotation.x = lerp(-0.3, -0.9, smooth(u));
      A.legL.rotation.x = -0.5; // crouched a little
      A.legR.rotation.x = 0.35;
      A.group.position.y = -0.08;
      this.setCam(cam, 0.5, 1.5, lerp(5.0, 4.6, smooth(u)), 0.8, 0.7, -0.5);
    } else if (sceneId === 8) {
      // s08: Pak Somad menangkap anak itu — tangan di bahu, tidak marah (pagi)
      this.setMode("day");
      this.coop.visible = true;
      this.coop.position.set(1.9, 0, -2.2);
      this.coop.rotation.y = -0.35;
      this.fence.visible = true;
      this.fence.position.set(-1.2, 0, -3.2);
      S.group.visible = true;
      S.group.position.set(-0.55, 0, 0.2);
      S.group.rotation.y = 0.45;
      S.armR.rotation.x = -0.9 + Math.sin(t * 0.1) * 0.08; // hand pats the child's shoulder
      S.armR.rotation.z = -0.45;
      S.armL.rotation.x = -0.2;
      S.head.rotation.y = lerp(0.35, 0.15, smooth(u)) + Math.sin(t * 0.05) * 0.03; // turns to the child, gentle nod
      S.head.rotation.x = 0.05 + Math.sin(t * 0.06) * 0.05;
      A.group.visible = true;
      A.group.position.set(0.6, 0, 0.35);
      A.group.rotation.y = -0.35;
      A.head.rotation.x = lerp(0.28, 0.05, smooth(u)); // looks down, then up at Pak Somad
      A.head.rotation.y = lerp(0, -0.3, smooth(u));
      A.armL.rotation.x = -0.15;
      A.armR.rotation.x = -0.15;
      this.setCam(cam, 0, 1.5, lerp(6.2, 5.7, smooth(u)), 0.1, 1.15, 0);
    } else if (sceneId === 9) {
      // s09: Pak Somad memberi seekor ayam — anak tersenyum (pagi)
      this.setMode("day");
      this.coop.visible = true;
      this.coop.position.set(2.3, 0, -2.6);
      this.coop.rotation.y = -0.4;
      S.group.visible = true;
      S.group.position.set(-0.75, 0, 0.2);
      S.group.rotation.y = 0.5;
      S.armL.rotation.x = -1.1 + Math.sin(t * 0.08) * 0.06; // arms bob gently as he holds the chicken out
      S.armR.rotation.x = -1.1 + Math.sin(t * 0.08 + 1) * 0.06;
      S.head.rotation.y = 0.3 + Math.sin(t * 0.05) * 0.15; // happy nod toward the child
      S.head.rotation.x = 0.05 + Math.sin(t * 0.07) * 0.06;
      S.mouthLine.visible = false;
      S.mouthSmile.visible = true;
      A.group.visible = true;
      A.group.position.set(0.85, 0, 0.3);
      A.group.rotation.y = -0.5;
      A.armL.rotation.x = -1.1 + Math.sin(t * 0.08 + 0.5) * 0.06; // reaching to receive, hands bob with excitement
      A.armR.rotation.x = -1.1 + Math.sin(t * 0.08 + 1.5) * 0.06;
      A.head.rotation.y = -0.25 + Math.sin(t * 0.05) * 0.15; // excited nod
      A.head.rotation.x = 0.05 + Math.sin(t * 0.07) * 0.05;
      A.mouthLine.visible = false;
      A.mouthSmile.visible = true;
      this.heldChicken.group.visible = true;
      this.heldChicken.group.position.set(-0.08, 0.55, 0.75);
      this.heldChicken.group.rotation.y = 0.6;
      this.peck(this.heldChicken, t, 0.5); // the held chicken looks around / pecks at the air
      this.setCam(cam, 0, 1.5, lerp(6.0, 5.5, smooth(u)), 0.1, 1.15, 0.2);
    } else {
      // s10: pagi damai — kandang ramai, ayam mematuk, bunga di depan pintu
      this.setMode("day");
      this.coop.visible = true;
      this.coop.position.set(0.5, 0, -2.0);
      this.coop.rotation.y = -0.2;
      this.house.visible = true;
      this.house.position.set(-5.5, 0, -7.5);
      this.house.scale.setScalar(1.4);
      this.flower.visible = true;
      this.flower.position.set(0.5, 0.06, -0.55); // flower still at the door
      const spots: [number, number, number][] = [[-0.6, 0.4, 0.3], [0.9, 0.9, 1.1], [1.8, 0.7, 2.2], [-1.4, -0.3, 3.0]];
      spots.forEach(([x, z, ph], i) => {
        const ch = this.chickens[i];
        ch.group.visible = true;
        ch.group.position.set(x, 0, z);
        ch.group.rotation.y = 0.4 + i * 0.9;
        this.peck(ch, t, ph);
      });
      // Pak Somad + anak kecil in the background, the child waves
      S.group.visible = true;
      S.group.position.set(-2.2, 0, -3.6);
      S.group.rotation.y = 0.7;
      S.head.rotation.y = 0.2 + Math.sin(t * 0.05) * 0.12; // watches the chickens, turns his head
      S.head.rotation.x = 0.05 + Math.sin(t * 0.06) * 0.04;
      A.group.visible = true;
      A.group.position.set(-1.5, 0, -3.4);
      A.group.rotation.y = 0.6;
      A.armR.rotation.z = -2.2 + Math.sin(t * 0.15) * 0.25; // waving
      A.armR.rotation.x = -0.4;
      this.setCam(cam, lerp(-0.6, 0.6, smooth(u)), 2.4, 11.5, 0.2, 1.6, -2);
    }
  }
}
