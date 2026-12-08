// Perahu Pak Darto — mango-style world, built from three.js primitives.
// Adapted from Ayam's ayam.ts / Seruling's mango.ts (same locked style):
//   - Characters: BIG round head (sphere) + dome body (half-sphere), flat colours,
//     soft shading only — NO realistic detail, NO wrinkles.
//   - Face: white round eyes + tiny black dot pupils, tiny nose, small LINE mouth
//     (closed, never opens — no lip-sync), thin BLACK outline (inverted hull).
//   - Pak Darto is an ADULT fisherman (grey hair + white moustache + conical
//     straw hat, teal shirt) — NOT a child. His grandson Raka is a young man
//     in a white t-shirt; the fishermen are moustached adults in hats.
//   - Setting: a wooden dock over the water, a wooden rowboat, stilt houses,
//     palms. Modes: dawn (s1, s2, s6, s7), night (s3, s5), dusk (s4),
//     storm (s8), day (s9). The ground IS the water (blue plane); the dock
//     planks sit on top of it at y=0.
//   - Movement is REAL and in-code (walk + bob, head turn, nod, peek, point,
//     bucket pour, rowing reach, wave bob), posed deterministically per frame.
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
export type CharKind = "darto" | "raka" | "nelayan" | "anak" | "ibu";
export type HatKind = "caping" | "cap" | "bucket";
export type PerahuChar = {
  group: THREE.Group;
  head: THREE.Group;
  armL: THREE.Group;
  armR: THREE.Group;
  legL: THREE.Group;
  legR: THREE.Group;
  mouthLine: THREE.Object3D;
  mouthSmile: THREE.Object3D;
  lantern: THREE.Group | null;
  tears: THREE.Group | null;
  shadow: THREE.Mesh;
};

const SKIN = 0xc68f5e;
const HAIR_BLACK = 0x1a1512;
const HAIR_GREY = 0xb8b4ac;
const PANTS = 0x2e2620;
const STRAW = 0xd8c078;

function buildChar(
  kind: CharKind,
  shirt: number,
  opts: { hat?: HatKind; hatColor?: number; hijab?: number; scale?: number } = {}
): PerahuChar {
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

  // eyes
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

  // moustache (adult fishermen; white for Pak Darto, dark for the others)
  const moColor = kind === "darto" ? 0xf2f0ea : 0x4a3220;
  if (kind === "darto" || kind === "nelayan") {
    for (const sx of [-1, 1]) {
      const mo = mesh(new THREE.SphereGeometry(0.06, 10, 8), std(moColor, 0.9));
      mo.scale.set(1.7, 0.55, 0.7);
      mo.position.set(sx * 0.075, HEAD_CY - 0.15, 0.46);
      head.add(mo);
    }
  }

  if (kind === "darto") {
    // grey hair cap + two side buns (like the simple video's Pak Darto)
    const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 1.1), std(HAIR_GREY, 0.9));
    hair.position.set(0, HEAD_CY + 0.03, -0.04);
    hair.rotation.x = -0.12;
    head.add(hair);
    for (const sx of [-1, 1]) {
      const bun = mesh(new THREE.SphereGeometry(0.17, 14, 10), std(HAIR_GREY, 0.9));
      bun.position.set(sx * 0.48, HEAD_CY + 0.28, -0.05);
      head.add(bun);
    }
  } else if (kind === "raka" || kind === "anak") {
    // short black hair cap (top + back, forehead left open)
    const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 1.25), std(HAIR_BLACK, 0.85));
    hair.position.set(0, HEAD_CY + 0.03, -0.04);
    hair.rotation.x = -0.12;
    head.add(hair);
  } else if (opts.hijab !== undefined) {
    // hijab: sphere shell covering top/back/sides, front wedge left open.
    const gap = 1.6;
    const hj = outlined(
      new THREE.SphereGeometry(0.55, 28, 18, Math.PI / 2 + gap / 2, Math.PI * 2 - gap, 0, 2.1),
      std(opts.hijab, 0.9),
      1.04
    );
    hj.position.set(0, HEAD_CY + 0.02, -0.02);
    head.add(hj);
  }

  // hats (worn by the fishermen; Pak Darto's caping sits over his grey hair)
  const hatColor = opts.hatColor ?? STRAW;
  if (opts.hat === "caping") {
    // conical straw hat
    const cone = outlined(new THREE.ConeGeometry(0.64, 0.34, 22), std(hatColor, 0.9), 1.03);
    cone.position.set(0, HEAD_CY + 0.48, 0);
    head.add(cone);
    const knob = mesh(new THREE.SphereGeometry(0.05, 10, 8), std(0xb89a58, 0.9));
    knob.position.set(0, HEAD_CY + 0.66, 0);
    head.add(knob);
  } else if (opts.hat === "cap") {
    // flat cap + small front brim
    const capTop = mesh(new THREE.CylinderGeometry(0.4, 0.42, 0.12, 18), std(hatColor, 0.9));
    capTop.position.set(0, HEAD_CY + 0.48, 0);
    head.add(capTop);
    const brim = mesh(new THREE.BoxGeometry(0.34, 0.03, 0.2), std(hatColor, 0.9));
    brim.position.set(0, HEAD_CY + 0.44, 0.48);
    head.add(brim);
  } else if (opts.hat === "bucket") {
    // bucket hat: crown + wide brim disc
    const crown = mesh(new THREE.CylinderGeometry(0.34, 0.4, 0.16, 18), std(hatColor, 0.9));
    crown.position.set(0, HEAD_CY + 0.48, 0);
    head.add(crown);
    const brim = mesh(new THREE.CylinderGeometry(0.48, 0.48, 0.03, 20), std(hatColor, 0.9));
    brim.position.set(0, HEAD_CY + 0.4, 0);
    head.add(brim);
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

  // tears (Pak Darto, scene 9 only): two small blue drops at the cheeks
  let tears: THREE.Group | null = null;
  if (kind === "darto") {
    tears = new THREE.Group();
    for (const sx of [-1, 1]) {
      const drop = mesh(new THREE.SphereGeometry(0.045, 10, 8), basic(0x7ac8e8));
      drop.scale.set(1, 1.5, 0.6);
      drop.position.set(sx * 0.2, HEAD_CY - 0.02, 0.44);
      tears.add(drop);
    }
    tears.visible = false;
    head.add(tears);
  }

  let lantern: THREE.Group | null = null;
  if (kind === "darto") {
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
    lantern.visible = false;
    armR.add(lantern);
  }

  if (opts.scale) group.scale.setScalar(opts.scale);
  return { group, head, armL, armR, legL, legR, mouthLine, mouthSmile, lantern, tears, shadow };
}

// ---------------------------------------------------------------- props
export type Fish = { group: THREE.Group };

function buildFish(color: number): Fish {
  const group = new THREE.Group();
  // oval body
  const body = outlined(new THREE.SphereGeometry(0.16, 18, 12), std(color, 0.8), 1.06);
  body.scale.set(1.5, 0.7, 0.5);
  group.add(body);
  // tail: flattened triangle-ish cone
  const tail = mesh(new THREE.ConeGeometry(0.09, 0.16, 4), std(color, 0.8));
  tail.rotation.z = -Math.PI / 2;
  tail.scale.set(1, 1, 0.35);
  tail.position.set(-0.3, 0, 0);
  group.add(tail);
  // dot eye
  const eye = mesh(new THREE.SphereGeometry(0.022, 8, 6), basic(0x111111));
  eye.position.set(0.16, 0.04, 0.07);
  group.add(eye);
  return { group };
}

const FISH_COLORS = [0xe8912a, 0xf2a541, 0x8ab8c8, 0xd8d8d8, 0xe8d24a];

function buildBoat(withFish: number): { group: THREE.Group; fish: THREE.Group[]; bob: THREE.Group } {
  // wooden rowboat: bottom-half ellipsoid hull + rim + deck + benches.
  // The fish sit on the deck so a "full boat" reads from the dock.
  const group = new THREE.Group();
  const bob = new THREE.Group();
  group.add(bob);
  const hull = outlined(
    new THREE.SphereGeometry(1, 26, 14, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2),
    std(0x8a6a48, 0.9),
    1.03
  );
  hull.scale.set(1.5, 0.55, 0.62);
  hull.position.y = 0.55;
  bob.add(hull);
  // rim around the top edge
  const rim = mesh(new THREE.TorusGeometry(1, 0.055, 10, 30), std(0x6a4a30, 0.9));
  rim.rotation.x = Math.PI / 2;
  rim.scale.set(1.5, 0.62, 1);
  rim.position.y = 0.55;
  bob.add(rim);
  // deck (inner floor, darker wood)
  const deck = mesh(new THREE.CircleGeometry(0.98, 26), std(0x5d4128, 0.95));
  deck.rotation.x = -Math.PI / 2;
  deck.scale.set(1.45, 0.6, 1);
  deck.position.y = 0.42;
  bob.add(deck);
  // two benches across the boat
  for (const bx of [-0.6, 0.6]) {
    const bench = mesh(new THREE.BoxGeometry(0.16, 0.05, 1.1), std(0x7a5a38, 0.9));
    bench.position.set(bx, 0.5, 0);
    bob.add(bench);
  }
  // stem posts at bow and stern
  for (const sx of [-1, 1]) {
    const post = mesh(new THREE.BoxGeometry(0.09, 0.3, 0.09), std(0x6a4a30, 0.9));
    post.position.set(sx * 1.48, 0.62, 0);
    post.rotation.z = -sx * 0.25;
    bob.add(post);
  }
  // an oar resting across the boat
  const oar = new THREE.Group();
  const shaft = mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.7, 8), std(0x9a7a52, 0.9));
  shaft.rotation.z = Math.PI / 2;
  const blade = mesh(new THREE.BoxGeometry(0.4, 0.02, 0.16), std(0x8a6a48, 0.9));
  blade.position.x = -0.95;
  oar.add(shaft, blade);
  oar.position.set(0, 0.58, 0.35);
  oar.rotation.y = 0.35;
  bob.add(oar);

  // fish pile on the deck
  const fish: THREE.Group[] = [];
  for (let i = 0; i < withFish; i++) {
    const f = buildFish(FISH_COLORS[i % FISH_COLORS.length]);
    const a = (i / Math.max(1, withFish)) * Math.PI * 2;
    f.group.position.set(Math.cos(a) * 0.55 + (i % 2 ? 0.25 : -0.25), 0.52, Math.sin(a) * 0.28);
    f.group.rotation.y = a + 0.6;
    f.group.rotation.z = (i % 3 - 1) * 0.15;
    bob.add(f.group);
    fish.push(f.group);
  }
  return { group, fish, bob };
}

function buildDock(): THREE.Group {
  // wooden dock platform: planks along z, posts into the water, one side rail.
  const g = new THREE.Group();
  const plankMatA = std(0x8a6a48, 0.95);
  const plankMatB = std(0x7d5f3e, 0.95);
  for (let i = 0; i < 10; i++) {
    const p = mesh(new THREE.BoxGeometry(2.4, 0.09, 0.72), i % 2 ? plankMatA : plankMatB);
    p.position.set(0, 0, -3.24 + i * 0.72);
    g.add(p);
  }
  // support posts (go down into the water)
  for (const [x, z] of [[-1.05, -3.2], [1.05, -3.2], [-1.05, 0], [1.05, 0], [-1.05, 3.2], [1.05, 3.2]] as const) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.1, 1.0, 10), std(0x6a4a30, 0.95));
    post.position.set(x, -0.45, z);
    g.add(post);
  }
  // side rail on the left edge (x = -1.15)
  for (const z of [-3.0, -1.0, 1.0, 3.0]) {
    const rp = mesh(new THREE.BoxGeometry(0.1, 0.85, 0.1), std(0x7a5a38, 0.95));
    rp.position.set(-1.15, 0.42, z);
    g.add(rp);
  }
  for (const y of [0.45, 0.8]) {
    const rail = mesh(new THREE.BoxGeometry(0.08, 0.08, 6.4), std(0x8a6a48, 0.95));
    rail.position.set(-1.15, y, 0);
    g.add(rail);
  }
  return g;
}

function buildStiltHouse(): THREE.Group {
  // small kampung house on stilts (background, across the water)
  const g = new THREE.Group();
  for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as const) {
    const leg = mesh(new THREE.CylinderGeometry(0.09, 0.1, 1.2, 8), std(0x5d4128, 0.95));
    leg.position.set(sx * 0.8, 0.6, sz * 0.65);
    g.add(leg);
  }
  const walls = outlined(new THREE.BoxGeometry(1.9, 1.5, 1.6), std(0x9a7a52, 0.95), 1.03);
  walls.position.y = 1.95;
  const roof = outlined(new THREE.ConeGeometry(1.7, 0.9, 4), std(0x4a3230, 0.95), 1.03);
  roof.position.y = 3.15;
  roof.rotation.y = Math.PI / 4;
  const door = mesh(new THREE.BoxGeometry(0.5, 0.9, 0.06), std(0x241a12));
  door.position.set(-0.3, 1.65, 0.82);
  const win = mesh(new THREE.BoxGeometry(0.45, 0.45, 0.06), basic(0x0d1b3d));
  win.position.set(0.45, 2.15, 0.82);
  g.add(walls, roof, door, win);
  return g;
}

function buildPalm(): THREE.Group {
  // mango-style palm: curved trunk + big flat green leaves
  const g = new THREE.Group();
  const trunk = outlined(new THREE.CylinderGeometry(0.12, 0.18, 2.6, 10), std(0x5d4128, 0.95), 1.06);
  trunk.position.y = 1.3;
  trunk.rotation.z = 0.08;
  g.add(trunk);
  const greens = [0x4a8a44, 0x5a9a52, 0x63995a];
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    const leafG = new THREE.Group();
    leafG.position.set(0.2, 2.6, 0);
    leafG.rotation.y = a;
    const leaf = outlined(new THREE.SphereGeometry(1, 18, 10), std(greens[i % 3], 0.9), 1.05);
    leaf.scale.set(0.35, 1.25, 0.06);
    leaf.position.y = 0.9;
    const inner = new THREE.Group();
    inner.rotation.x = 0.9;
    inner.add(leaf);
    leafG.add(inner);
    g.add(leafG);
  }
  return g;
}

function buildNetPile(): THREE.Group {
  // tumpukan jaring: khaki mound + rope rings + crossed cords
  const g = new THREE.Group();
  const mound = outlined(new THREE.SphereGeometry(0.7, 18, 12), std(0xcbb98a, 0.95), 1.04);
  mound.scale.set(1, 0.55, 1);
  mound.position.y = 0.35;
  g.add(mound);
  for (let i = 0; i < 3; i++) {
    const ring = mesh(new THREE.TorusGeometry(0.45 - i * 0.1, 0.035, 8, 20), std(0xa8905a, 0.95));
    ring.rotation.x = Math.PI / 2;
    ring.rotation.y = i * 0.5;
    ring.position.y = 0.55 + i * 0.12;
    ring.scale.set(1, 1, 0.6);
    g.add(ring);
  }
  for (let i = 0; i < 4; i++) {
    const cord = mesh(new THREE.CylinderGeometry(0.02, 0.02, 1.1, 6), std(0xb89a58, 0.95));
    cord.rotation.z = Math.PI / 2;
    cord.rotation.y = i * 0.8;
    cord.position.y = 0.5;
    g.add(cord);
  }
  return g;
}

function buildBucket(color: number): THREE.Group {
  const g = new THREE.Group();
  const bodyB = outlined(new THREE.CylinderGeometry(0.24, 0.19, 0.34, 16), std(color, 0.9), 1.04);
  bodyB.position.y = 0.17;
  g.add(bodyB);
  const handle = mesh(new THREE.TorusGeometry(0.22, 0.02, 8, 16, Math.PI), std(0x3a2a18, 0.9));
  handle.position.y = 0.34;
  g.add(handle);
  return g;
}

function buildBasket(): THREE.Group {
  // woven basket with fish poking out
  const g = new THREE.Group();
  const bodyB = outlined(new THREE.CylinderGeometry(0.32, 0.24, 0.3, 16), std(0xa8824a, 0.9), 1.04);
  bodyB.position.y = 0.15;
  g.add(bodyB);
  for (let i = 0; i < 3; i++) {
    const f = buildFish(FISH_COLORS[(i + 2) % FISH_COLORS.length]);
    f.group.position.set(-0.12 + i * 0.12, 0.34, 0);
    f.group.rotation.y = 0.4 * i;
    f.group.rotation.z = -0.4;
    g.add(f.group);
  }
  return g;
}

function buildWave(): THREE.Group {
  // big storm wave crest: blue half-sphere with a white foam cap
  const g = new THREE.Group();
  const crest = outlined(new THREE.SphereGeometry(0.9, 18, 12), std(0x3a6a8a, 0.9), 1.03);
  crest.scale.set(1.1, 0.6, 0.8);
  crest.position.y = 0.2;
  const foam = mesh(new THREE.SphereGeometry(0.85, 16, 10), std(0xd8e8f0, 0.9));
  foam.scale.set(1.0, 0.28, 0.75);
  foam.position.y = 0.6;
  g.add(crest, foam);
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

type Mode = "night" | "dawn" | "day" | "dusk" | "storm";

// ---------------------------------------------------------------- world
export class PerahuWorld {
  root = new THREE.Group();
  background: THREE.Texture;
  fog: THREE.Fog;
  darto: PerahuChar;
  raka: PerahuChar;
  nelayan: PerahuChar[];
  anak: PerahuChar;
  ibu: PerahuChar;
  boat: { group: THREE.Group; fish: THREE.Group[]; bob: THREE.Group };
  boatEmpty: { group: THREE.Group; fish: THREE.Group[]; bob: THREE.Group };
  dock: THREE.Group;
  houses: THREE.Group[];
  palms: THREE.Group[];
  netPile: THREE.Group;
  buckets: THREE.Group[];
  baskets: THREE.Group[];
  waves: THREE.Group[];
  moon: THREE.Mesh;
  stars: THREE.Points;
  sun: THREE.Mesh;
  fireflies: THREE.Points;
  fireflyBase: Float32Array;
  water: THREE.Mesh;
  private hemi: THREE.HemisphereLight;
  private moonLight: THREE.DirectionalLight;
  private sunLight: THREE.DirectionalLight;
  private fill: THREE.DirectionalLight;
  private amb: THREE.AmbientLight;
  private camTarget = new THREE.Vector3();
  private mode: Mode = "dawn";

  private nightSky: THREE.Texture;
  private dawnSky: THREE.Texture;
  private daySky: THREE.Texture;
  private duskSky: THREE.Texture;
  private stormSky: THREE.Texture;
  private nightFog = new THREE.Fog(0x16305e, 9, 30);
  private dawnFog = new THREE.Fog(0xe8b48a, 9, 30);
  private dayFog = new THREE.Fog(0xbcd8ee, 10, 32);
  private duskFog = new THREE.Fog(0x9a6a72, 9, 30);
  private stormFog = new THREE.Fog(0x2a3a50, 8, 28);

  constructor() {
    const root = this.root;
    this.nightSky = skyTexture([[0, "#050b20"], [0.45, "#0a1734"], [0.8, "#12294f"], [1, "#16305e"]]);
    this.dawnSky = skyTexture([[0, "#5a6fa8"], [0.35, "#c98a7a"], [0.7, "#f0b48a"], [1, "#f7cfa5"]]);
    this.daySky = skyTexture([[0, "#6ea8e0"], [0.5, "#a8c8ec"], [1, "#dceefb"]]);
    this.duskSky = skyTexture([[0, "#2a1a4a"], [0.4, "#7a4a6a"], [0.75, "#d87a5a"], [1, "#f0a06a"]]);
    this.stormSky = skyTexture([[0, "#101828"], [0.5, "#24344e"], [1, "#3a4a62"]]);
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

    // water (the ground IS the water; dock planks sit at y=0 above it)
    this.water = mesh(new THREE.CircleGeometry(40, 32), std(0x8fa8b8, 1));
    this.water.rotation.x = -Math.PI / 2;
    this.water.position.y = -0.28;
    root.add(this.water);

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
    // initial mode, so this must be set here, not in setMode.
    this.moon.visible = false;
    this.stars.visible = false;
    this.sun.visible = true;
    this.fireflies.visible = false;

    // set dressing
    this.dock = buildDock();
    this.dock.position.set(-0.8, 0, 0);
    root.add(this.dock);
    this.houses = [buildStiltHouse(), buildStiltHouse(), buildStiltHouse()];
    root.add(...this.houses);
    this.palms = [buildPalm(), buildPalm(), buildPalm()];
    root.add(...this.palms);
    this.netPile = buildNetPile();
    this.netPile.scale.setScalar(0.8);
    root.add(this.netPile);
    this.buckets = [buildBucket(0x8a6a48), buildBucket(0x4a6a7a), buildBucket(0x7a5a3a)];
    root.add(...this.buckets);
    this.baskets = [buildBasket(), buildBasket(), buildBasket()];
    root.add(...this.baskets);
    this.waves = [buildWave(), buildWave(), buildWave(), buildWave(), buildWave()];
    root.add(...this.waves);

    // two boats: one full of fish (s1, s2, s6, s7) and one empty (s3, s5).
    // Scaled 0.85 so the 3-unit hull fits the narrow 9:16 frame.
    this.boat = buildBoat(9);
    this.boat.group.scale.setScalar(0.85);
    root.add(this.boat.group);
    this.boatEmpty = buildBoat(0);
    this.boatEmpty.group.scale.setScalar(0.85);
    root.add(this.boatEmpty.group);

    // characters: Pak Darto (teal shirt, caping), Raka (white shirt, young),
    // 5 fishermen (moustache + hats), 1 child, 1 mother (purple hijab)
    this.darto = buildChar("darto", 0x4a8a8a, { hat: "caping" });
    this.raka = buildChar("raka", 0xf2f2f0, { scale: 0.85 });
    this.nelayan = [
      buildChar("nelayan", 0x3f5a7a, { hat: "cap", hatColor: 0x5a5a5a }),
      buildChar("nelayan", 0x7a5a3a, { hat: "caping" }),
      buildChar("nelayan", 0x4a7a5c, { hat: "bucket", hatColor: 0x5a6a3a }),
      buildChar("nelayan", 0xe07b39, { hat: "cap", hatColor: 0x6a4a30 }),
      buildChar("nelayan", 0x3a5a8a, { hat: "bucket", hatColor: 0x2c3a5a }),
    ];
    this.anak = buildChar("anak", 0x5a9a52, { scale: 0.72 });
    this.ibu = buildChar("ibu", 0x7a5a9a, { hijab: 0x7a5a9a });
    for (const c of [this.darto, this.raka, ...this.nelayan, this.anak, this.ibu]) root.add(c.group);
  }

  private setMode(mode: Mode) {
    if (this.mode === mode) return;
    this.mode = mode;
    const waterMat = this.water.material as THREE.MeshStandardMaterial;
    if (mode === "night") {
      this.background = this.nightSky;
      this.fog = this.nightFog;
      waterMat.color.setHex(0x0e2238);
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
      waterMat.color.setHex(0x8fa8b8);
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
    } else if (mode === "day") {
      this.background = this.daySky;
      this.fog = this.dayFog;
      waterMat.color.setHex(0x6fa8c8);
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
    } else if (mode === "dusk") {
      this.background = this.duskSky;
      this.fog = this.duskFog;
      waterMat.color.setHex(0x5a6a80);
      this.hemi.color.setHex(0xc98a7a);
      this.hemi.groundColor.setHex(0x2a2030);
      this.hemi.intensity = 1.5;
      this.moonLight.intensity = 0.4;
      this.sunLight.color.setHex(0xffb070);
      this.sunLight.intensity = 0.7;
      this.sunLight.position.set(-5, 2.5, -6);
      this.fill.intensity = 0.6;
      this.amb.intensity = 0.45;
      this.moon.visible = false;
      this.stars.visible = true;
      this.sun.visible = true;
      this.sun.position.set(-4.5, 1.6, -13.5);
      (this.sun.material as THREE.MeshBasicMaterial).color.setHex(0xffc080);
      this.fireflies.visible = true;
    } else {
      // storm: dark grey-blue, no moon/stars/sun, waves visible
      this.background = this.stormSky;
      this.fog = this.stormFog;
      waterMat.color.setHex(0x2a4258);
      this.hemi.color.setHex(0x6a7a90);
      this.hemi.groundColor.setHex(0x1a2230);
      this.hemi.intensity = 1.2;
      this.moonLight.intensity = 0.5;
      this.sunLight.intensity = 0;
      this.fill.intensity = 0.5;
      this.amb.intensity = 0.5;
      this.moon.visible = false;
      this.stars.visible = false;
      this.sun.visible = false;
      this.fireflies.visible = false;
    }
  }

  private setCam(cam: THREE.PerspectiveCamera, px: number, py: number, pz: number, tx: number, ty: number, tz: number) {
    cam.position.set(px, py, pz);
    this.camTarget.set(tx, ty, tz);
    cam.lookAt(this.camTarget);
  }

  private hideAll() {
    this.darto.group.visible = false;
    this.raka.group.visible = false;
    for (const n of this.nelayan) n.group.visible = false;
    this.anak.group.visible = false;
    this.ibu.group.visible = false;
    this.boat.group.visible = false;
    this.boatEmpty.group.visible = false;
    for (const h of this.houses) h.visible = false;
    for (const p of this.palms) p.visible = false;
    this.netPile.visible = false;
    for (const b of this.buckets) b.visible = false;
    for (const b of this.baskets) b.visible = false;
    for (const wv of this.waves) wv.visible = false;
    // reset mouths + tears + lantern (a scene that smiles/cries must not leak)
    for (const c of [this.darto, this.raka, ...this.nelayan, this.anak, this.ibu]) {
      c.mouthLine.visible = true;
      c.mouthSmile.visible = false;
      if (c.tears) c.tears.visible = false;
      if (c.lantern) c.lantern.visible = false;
    }
  }

  private walkPose(c: PerahuChar, t: number, speed = 0.35) {
    const ph = t * speed;
    c.legL.rotation.x = Math.sin(ph) * 0.5;
    c.legR.rotation.x = -Math.sin(ph) * 0.5;
    c.group.position.y = Math.abs(Math.sin(ph)) * 0.05;
    c.armL.rotation.x = -Math.sin(ph) * 0.3;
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

  private bobBoat(b: { bob: THREE.Group }, t: number, amp = 0.03) {
    b.bob.rotation.z = Math.sin(t * 0.08) * amp;
    b.bob.rotation.x = Math.sin(t * 0.06 + 1) * amp * 0.6;
    b.bob.position.y = Math.sin(t * 0.09) * 0.03;
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f % SCENE_FRAMES; // local frame 0..299
    const u = t / SCENE_FRAMES;
    this.hideAll();
    // the storm scene (s8) is out at sea — no dock; every other scene is on it
    this.dock.visible = sceneId !== 8;
    this.swayFireflies(f);
    const D = this.darto;
    const R = this.raka;

    if (sceneId === 1) {
      // s01: perahu penuh ikan saat subuh — Pak Darto di dermaga menatap perahu
      this.setMode("dawn");
      this.houses[0].visible = true;
      this.houses[0].position.set(-4.5, -0.3, -6.5);
      this.houses[1].visible = true;
      this.houses[1].position.set(3.5, -0.3, -7.5);
      this.palms[0].visible = true;
      this.palms[0].position.set(-4.2, -0.2, -3.5);
      this.palms[1].visible = true;
      this.palms[1].position.set(4.6, -0.2, -4.5);
      this.boat.group.visible = true;
      this.boat.group.position.set(0.7, -0.15, -1.2);
      this.boat.group.rotation.y = 0.3;
      this.bobBoat(this.boat, t);
      D.group.visible = true;
      D.group.position.set(-0.7, 0.05, 0.7);
      D.group.rotation.y = 1.15; // facing the boat (+x)
      D.head.rotation.y = lerp(-0.2, 0.25, smooth(u)); // turns to look at the boat
      D.head.rotation.x = 0.08 + Math.sin(t * 0.06) * 0.04; // slow puzzled nod
      D.armL.rotation.x = -0.2;
      D.armR.rotation.x = -0.2;
      this.setCam(cam, 0, 2.0, lerp(9.2, 8.7, smooth(u)), 0.1, 1.1, -0.2);
    } else if (sceneId === 2) {
      // s02: dermaga pagi — perahu penuh ikan, rumah panggung, dua warga heran
      this.setMode("dawn");
      this.houses[0].visible = true;
      this.houses[0].position.set(-5.5, -0.3, -6.5);
      this.houses[1].visible = true;
      this.houses[1].position.set(-1.5, -0.3, -7.5);
      this.houses[2].visible = true;
      this.houses[2].position.set(3.0, -0.3, -7.0);
      this.palms[0].visible = true;
      this.palms[0].position.set(-4.8, -0.2, -3.0);
      this.palms[2].visible = true;
      this.palms[2].position.set(5.2, -0.2, -3.5);
      this.boat.group.visible = true;
      this.boat.group.position.set(0.8, -0.15, -0.9);
      this.boat.group.rotation.y = 0.2;
      this.bobBoat(this.boat, t);
      // two villagers on the dock, one pointing at the boat (the pointer
      // stands in front so his arm is not hidden behind the other — round 2)
      const w0 = this.nelayan[0];
      const w1 = this.nelayan[1];
      w0.group.visible = true;
      w0.group.position.set(-0.2, 0.05, 1.1);
      w0.group.rotation.y = 1.2; // facing the boat (+x)
      w0.head.rotation.y = 0.25;
      // point with the LEFT arm: with rotation.y=1.2 the right arm is on the
      // far side of the body and the gesture is invisible (round 3)
      w0.armL.rotation.x = lerp(-0.3, -1.3, smooth(u)); // points at the boat
      w0.armL.rotation.z = 0.3;
      w1.group.visible = true;
      w1.group.position.set(-0.95, 0.05, 0.9);
      w1.group.rotation.y = 1.0;
      w1.head.rotation.x = 0.12 + Math.sin(t * 0.1) * 0.08; // nods in wonder
      w1.head.rotation.y = lerp(0, 0.3, smooth(u)); // turns to look at the boat with the pointer
      w1.armL.rotation.x = -0.5;
      this.setCam(cam, 0, 2.2, lerp(9.4, 8.9, smooth(u)), 0, 1.2, -0.3);
    } else if (sceneId === 3) {
      // s03: Pak Darto berjaga malam — duduk di dermaga, lentera, perahu KOSONG
      this.setMode("night");
      this.houses[0].visible = true;
      this.houses[0].position.set(-5.0, -0.3, -7.0);
      this.palms[0].visible = true;
      this.palms[0].position.set(-4.5, -0.2, -3.5);
      this.boatEmpty.group.visible = true;
      this.boatEmpty.group.position.set(0.7, -0.15, -1.0);
      this.boatEmpty.group.rotation.y = 0.2;
      this.bobBoat(this.boatEmpty, t, 0.02); // boat rocks gently, nothing else
      D.group.visible = true;
      D.group.position.set(-0.6, 0.05, 0.7);
      D.group.rotation.y = 1.0; // facing the (empty) boat
      D.head.rotation.x = lerp(0.12, 0.32, smooth(u)) + Math.sin(t * 0.05) * 0.03; // slowly falls asleep on watch
      D.head.rotation.y = Math.sin(t * 0.03) * 0.08;
      D.armL.rotation.x = -0.4;
      D.armR.rotation.x = -0.55; // lantern hand forward
      if (D.lantern) {
        D.lantern.visible = true;
        const gl = D.lantern.children[4] as THREE.PointLight;
        gl.intensity = 5 + Math.sin(t * 0.15) * 0.8; // lantern flicker
      }
      this.setCam(cam, 0, 1.6, lerp(8.8, 8.3, smooth(u)), 0.1, 1.1, -0.2);
    } else if (sceneId === 4) {
      // s04: lima nelayan berbisik saat senja — merapat, satu mengangguk
      this.setMode("dusk");
      this.houses[0].visible = true;
      this.houses[0].position.set(-5.5, -0.3, -6.5);
      this.houses[1].visible = true;
      this.houses[1].position.set(3.5, -0.3, -7.5);
      const xs = [-1.2, -0.6, 0, 0.6, 1.2];
      this.nelayan.forEach((n, i) => {
        n.group.visible = true;
        n.group.position.set(lerp(xs[i], xs[i] * 0.55, smooth(u)), 0.05, 0.3);
        n.group.rotation.y = i < 2 ? 0.3 : i > 2 ? -0.3 : 0;
        n.head.rotation.x = 0.1 + Math.sin(t * 0.12 + i * 2.1) * 0.06; // all five nod while whispering
        n.head.rotation.y = (i < 2 ? 0.3 : i > 2 ? -0.3 : 0) + Math.sin(t * 0.07 + i * 1.3) * 0.08;
        n.armL.rotation.x = -0.5;
        n.armR.rotation.x = -0.5;
      });
      this.setCam(cam, 0, 1.8, lerp(10.2, 9.6, smooth(u)), 0, 1.2, 0);
    } else if (sceneId === 5) {
      // s05: Raka bersembunyi di balik tumpukan jaring (malam), mengintip
      this.setMode("night");
      this.houses[0].visible = true;
      this.houses[0].position.set(-5.0, -0.3, -7.0);
      this.boatEmpty.group.visible = true;
      this.boatEmpty.group.position.set(0.8, -0.15, -1.2);
      this.boatEmpty.group.rotation.y = 0.2;
      this.bobBoat(this.boatEmpty, t, 0.02);
      this.netPile.visible = true;
      this.netPile.position.set(-1.9, 0.05, 0.2);
      R.group.visible = true;
      R.group.position.set(lerp(-1.5, -1.0, smooth(u)), 0.05, 0.6);
      R.group.rotation.y = 0.9; // peeking toward the dock/boat (+x)
      R.head.rotation.y = lerp(0.7, 0.1, smooth(u)); // peeks out from behind the net pile
      R.head.rotation.x = 0.05;
      R.armL.rotation.x = -0.9; // hands gripping the net pile
      R.armR.rotation.x = -0.9;
      this.setCam(cam, -0.2, 1.5, 7.4, -0.7, 1.0, 0.2);
    } else if (sceneId === 6) {
      // s06: dua nelayan berjalan di dermaga membawa ember (subuh), Raka mengintip
      this.setMode("dawn");
      this.houses[0].visible = true;
      this.houses[0].position.set(-5.0, -0.3, -6.5);
      this.houses[1].visible = true;
      this.houses[1].position.set(3.5, -0.3, -7.5);
      this.boat.group.visible = true;
      this.boat.group.position.set(0.8, -0.15, -1.4);
      this.boat.group.rotation.y = 0.2;
      this.bobBoat(this.boat, t);
      this.netPile.visible = true;
      this.netPile.position.set(1.35, 0.05, 1.2);
      // two fishermen walk toward the boat, buckets in hand
      const n0 = this.nelayan[0];
      const n1 = this.nelayan[2];
      const wx = lerp(-1.3, 0.4, smooth(u));
      n0.group.visible = true;
      n0.group.position.set(wx - 0.55, 0.05, 0.9);
      n0.group.rotation.y = 1.4; // walking toward +x
      this.walkPose(n0, t, 0.28);
      n0.armL.rotation.x = -0.5; // bucket hand (camera side)
      n1.group.visible = true;
      n1.group.position.set(wx + 0.55, 0.05, 1.1);
      n1.group.rotation.y = 1.4;
      this.walkPose(n1, t + 15, 0.28);
      n1.armL.rotation.x = -0.5;
      // buckets hang at the walkers' camera side, or the bodies hide them
      this.buckets[0].visible = true;
      this.buckets[0].position.set(wx - 0.55 - 0.1, 0.05, 1.25);
      this.buckets[1].visible = true;
      this.buckets[1].position.set(wx + 0.55 - 0.1, 0.05, 1.45);
      // Raka peeking from behind the net pile at the right edge
      R.group.visible = true;
      R.group.position.set(1.35, 0.05, 1.55);
      R.group.rotation.y = -1.0; // watching the walkers coming from -x
      R.head.rotation.y = lerp(-0.6, -0.1, smooth(u));
      R.head.rotation.x = 0.08;
      R.armL.rotation.x = -0.9;
      R.armR.rotation.x = -0.9;
      this.setCam(cam, lerp(-0.4, 0.3, smooth(u)), 1.7, 8.8, 0, 1.1, 0.3);
    } else if (sceneId === 7) {
      // s07: tiga nelayan menuang ikan dari ember ke perahu (subuh)
      this.setMode("dawn");
      this.houses[0].visible = true;
      this.houses[0].position.set(-5.0, -0.3, -6.5);
      this.palms[0].visible = true;
      this.palms[0].position.set(-4.5, -0.2, -3.5);
      this.boat.group.visible = true;
      this.boat.group.position.set(1.0, -0.15, 0.1);
      this.boat.group.rotation.y = 0.3;
      this.bobBoat(this.boat, t);
      // fish appear in the boat one by one as the buckets pour
      this.boat.fish.forEach((fg, i) => {
        const s = smooth((u - i * 0.07) / 0.25);
        fg.scale.setScalar(Math.max(0.001, s));
      });
      // three fishermen at the dock edge, buckets tilted toward the boat.
      // They stand LEFT of the boat now (round 2 hid the boat behind them).
      const spots: [number, number, number][] = [[-1.1, 0.7, -0.6], [-0.4, 0.6, -0.8], [0.3, 0.5, -1.0]];
      spots.forEach(([x, z, tilt], i) => {
        const n = this.nelayan[i];
        n.group.visible = true;
        n.group.position.set(x, 0.05, z);
        n.group.rotation.y = 1.1; // facing the boat (+x)
        n.head.rotation.x = 0.18; // looking down into the boat
        n.armR.rotation.x = lerp(-0.4, -1.5, smooth(u)); // arm lifts the bucket
        n.armR.rotation.z = -0.3;
        const b = this.buckets[i];
        b.visible = true;
        b.position.set(x + 0.6, 0.5 + 0.15 * smooth(u), z - 0.05);
        b.rotation.z = lerp(0, tilt, smooth(u)); // bucket tips over toward the boat
      });
      // Raka watches from the right, eyes wide
      R.group.visible = true;
      R.group.position.set(1.35, 0.05, 1.3);
      R.group.rotation.y = -1.2; // watching the fishermen at -x
      R.head.rotation.y = lerp(-0.5, -0.1, smooth(u)); // turns his head, eyes wide at the pouring
      R.head.rotation.x = 0.05 + Math.sin(t * 0.07) * 0.05;
      R.armL.rotation.x = -0.2 + Math.sin(t * 0.08) * 0.06;
      R.armR.rotation.x = -0.2 + Math.sin(t * 0.08 + 1) * 0.06;
      this.setCam(cam, 0.1, 1.9, lerp(9.6, 9.1, smooth(u)), 0.2, 1.0, 0.1);
    } else if (sceneId === 8) {
      // s08: kilas balik badai — Pak Darto di perahu menarik dua nelayan dari ombak
      this.setMode("storm");
      this.boatEmpty.group.visible = true;
      this.boatEmpty.group.position.set(0, 0.1, 0);
      this.boatEmpty.group.rotation.y = 0.3;
      this.boatEmpty.group.rotation.z = Math.sin(t * 0.12) * 0.08; // boat rocks in the storm
      this.bobBoat(this.boatEmpty, t, 0.08);
      // storm waves around the boat — only at the sides and behind, never
      // between the camera and the boat (a wave there filled round 1's frame)
      const waveSpots: [number, number, number][] = [[-2.5, -0.6, 0.5], [2.5, -0.8, 1.0], [-2.1, 0.5, 0.3], [2.2, 0.3, 0.8], [0, -2.4, 0.6]];
      waveSpots.forEach(([x, z, ph], i) => {
        const wv = this.waves[i];
        wv.visible = true;
        wv.scale.setScalar(0.7); // round 2: full-size waves hid the fishermen
        wv.position.set(x, -0.35 + Math.sin(t * 0.12 + ph * 3) * 0.12, z);
        wv.rotation.y = i * 1.3;
      });
      // Pak Darto in the boat, reaching down to the men in the water
      D.group.visible = true;
      D.group.position.set(0, 0.55, 0);
      D.group.rotation.y = 0.5;
      D.head.rotation.x = 0.22; // looking down at the men
      D.armR.rotation.x = lerp(-0.6, -1.7, smooth(u)); // reaches out and down
      D.armR.rotation.z = -0.2;
      D.armL.rotation.x = -0.9; // gripping the boat edge
      // two fishermen in the water, heads + one arm above the waves
      const n0 = this.nelayan[0];
      const n1 = this.nelayan[1];
      n0.group.visible = true;
      n0.group.position.set(-1.05, -0.55 + Math.sin(t * 0.12) * 0.08, 0.65);
      n0.group.rotation.y = 0.4;
      n0.head.rotation.x = -0.15;
      n0.armR.rotation.x = lerp(-0.5, -2.6, smooth(u)); // arm reaches up to Darto
      n1.group.visible = true;
      n1.group.position.set(1.05, -0.55 + Math.sin(t * 0.12 + 1) * 0.08, 0.7);
      n1.group.rotation.y = -0.4;
      n1.head.rotation.x = -0.15;
      n1.armL.rotation.x = lerp(-0.5, -2.6, smooth(u));
      this.setCam(cam, 0, 2.1, lerp(9.8, 9.2, smooth(u)), 0, 0.7, 0);
    } else {
      // s09: pagi damai — Pak Darto menangis bahagia, dipeluk anak, keranjang ikan
      this.setMode("day");
      this.houses[0].visible = true;
      this.houses[0].position.set(-5.5, -0.3, -6.5);
      this.houses[1].visible = true;
      this.houses[1].position.set(3.5, -0.3, -7.5);
      this.palms[0].visible = true;
      this.palms[0].position.set(-4.8, -0.2, -3.0);
      this.palms[2].visible = true;
      this.palms[2].position.set(5.0, -0.2, -3.5);
      this.boat.group.visible = true;
      this.boat.group.position.set(1.2, -0.15, -1.4);
      this.boat.group.rotation.y = 0.2;
      this.bobBoat(this.boat, t);
      // baskets of fish on the dock
      this.baskets[0].visible = true;
      this.baskets[0].position.set(-1.35, 0.05, -0.5);
      this.baskets[1].visible = true;
      this.baskets[1].position.set(1.35, 0.05, -0.4);
      this.baskets[2].visible = true;
      this.baskets[2].position.set(1.5, 0.05, 0.9);
      // Pak Darto centre, tears of joy, arms open
      D.group.visible = true;
      D.group.position.set(0, 0.05, 0.3);
      D.group.rotation.y = 0.1;
      D.head.rotation.x = 0.05 + Math.sin(t * 0.06) * 0.06; // happy nod, tears of joy
      D.head.rotation.z = 0.06 + Math.sin(t * 0.05) * 0.03;
      D.mouthLine.visible = false;
      D.mouthSmile.visible = true;
      if (D.tears) D.tears.visible = true;
      D.armL.rotation.x = lerp(-0.2, -1.25, smooth(u)); // opens his arms wide
      D.armL.rotation.z = lerp(0.1, 0.7, smooth(u));
      D.armR.rotation.x = lerp(-0.2, -1.25, smooth(u));
      D.armR.rotation.z = lerp(-0.1, -0.7, smooth(u));
      // the child hugs him from his side (not dead-centre in front of him,
      // or he hides Darto's face from the camera — round 1 flaw)
      this.anak.group.visible = true;
      this.anak.group.position.set(0.55, 0.05, 0.8);
      this.anak.group.rotation.y = 2.4; // facing Darto
      this.anak.head.rotation.x = -0.1 + Math.sin(t * 0.08) * 0.08; // squeezes the hug
      this.anak.mouthLine.visible = false;
      this.anak.mouthSmile.visible = true;
      this.anak.armL.rotation.x = -1.4 + Math.sin(t * 0.1) * 0.08;
      this.anak.armR.rotation.x = -1.4 + Math.sin(t * 0.1 + 1) * 0.08;
      // Raka on the left, smiling
      R.group.visible = true;
      R.group.position.set(-0.95, 0.05, 0.5);
      R.group.rotation.y = 0.5;
      R.head.rotation.y = 0.3 + Math.sin(t * 0.05) * 0.12; // looks at his grandfather, nodding
      R.head.rotation.x = 0.05 + Math.sin(t * 0.07) * 0.05;
      R.mouthLine.visible = false;
      R.mouthSmile.visible = true;
      R.armL.rotation.x = lerp(-0.2, -0.6, smooth(u)); // raises a hand in a small wave
      R.armL.rotation.z = -0.3 + Math.sin(t * 0.12) * 0.15;
      // the mother on the right with a basket
      this.ibu.group.visible = true;
      this.ibu.group.position.set(0.95, 0.05, 0.5);
      this.ibu.group.rotation.y = -0.2; // nearly facing camera: a bigger turn
      // lets the hijab edge cross her face (round 3)
      this.ibu.head.rotation.y = -0.1 + Math.sin(t * 0.05) * 0.1; // nods, smiling at Darto
      this.ibu.head.rotation.x = 0.05 + Math.sin(t * 0.07) * 0.05;
      this.ibu.mouthLine.visible = false;
      this.ibu.mouthSmile.visible = true;
      this.ibu.armL.rotation.x = -0.5 + Math.sin(t * 0.08) * 0.08; // basket hand bobs
      this.setCam(cam, 0, 1.7, lerp(8.8, 8.3, smooth(u)), 0, 1.15, 0.2);
    }
  }
}
