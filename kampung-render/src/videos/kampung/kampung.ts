// Dunia Kampung scenery: black asphalt road, houses with porches facing the
// road, warung with a fused sign board, musholla with dome, gapura gate,
// electric poles with whole sagging cables, street lamps, coconut palms
// (crowns sway), yellow sawah with rounded grassy pematang + genangan +
// swaying rice, irrigation channel with truly flowing water, arched bridge
// over a clear blue river, hills and a far volcano. Built with the same
// Batch / house / prop machinery as build.ts; dynamic handles (palm crowns,
// lamp bulbs, sway/flow time uniforms) are returned for world.ts to pose.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { Batch, Strand, boxGeo, quad, tri, lam, V, Kit } from "./build";
import { prepVeg, instanceVeg, place, WIND_U } from "./veg";
import { twoTone } from "./shade";
import { ctex, rng, rep, roofHD, stoneHD, grassHD, facadeHD, beam } from "./paint";
import { D0, ROAD_HALF, RIVER, BRIDGE, deckYAt, WARUNG, MUSHOLLA, WELL, SAWAH, CHANNEL, GAPURA_Z } from "./story";
import { NOINK } from "./ink";

export type KampungDyn = {
  bulbs: THREE.Mesh[];
  swayU: { value: number };
  flowU: { value: number };
  genanganTex: THREE.Texture;
  /** practical-light / volumetric / mist / wet-road / particle states per light preset */
  setLight: (light: "day" | "golden" | "night") => void;
};

// ---------------- painted textures ----------------
const asphaltTex = () => {
  const t = ctex("asphaltK", 512, 512, (g, r) => {
    g.fillStyle = "#484854"; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 5200; i++) {
      const v = 34 + r() * 46;
      g.fillStyle = `rgb(${v},${v},${v + 5})`;
      g.fillRect(r() * 512, r() * 512, 2, 2);
    }
    for (let i = 0; i < 14; i++) { // worn patches
      g.fillStyle = `rgba(70,70,78,${0.05 + r() * 0.08})`;
      g.beginPath(); g.ellipse(r() * 512, r() * 512, 40 + r() * 90, 20 + r() * 50, r() * 3, 0, 7); g.fill();
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
};
/** sign board texture: text sized to sit INSIDE the board with margin (panel-text paten) */
const signTex = (key: string, title: string, sub: string, bg: string, fg: string, accent: string) =>
  ctex(key, 1024, 256, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, 1024, 256);
    g.strokeStyle = accent; g.lineWidth = 10; g.strokeRect(18, 18, 988, 220);
    g.strokeStyle = "rgba(40,25,20,0.55)"; g.lineWidth = 3; g.strokeRect(34, 34, 956, 188);
    g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle";
    let size = 104;
    g.font = `900 ${size}px Arial, sans-serif`;
    while (g.measureText(title).width > 900 && size > 30) { size -= 6; g.font = `900 ${size}px Arial, sans-serif`; }
    g.fillText(title, 512, sub ? 102 : 128);
    if (sub) { g.font = "700 44px Arial, sans-serif"; g.fillStyle = accent; g.fillText(sub, 512, 192); }
  });
const signMesh = (tex: THREE.Texture, w: number, h: number) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h),
    new THREE.MeshBasicMaterial({ map: tex, color: 0xf2f2f2 }));
  m.castShadow = false; m.receiveShadow = false;
  return m;
};

/** rice tuft: yellow-green stalks with grain heads */
const riceTex = (key: string, base: string, tip: string) => ctex(key, 256, 256, (g, r) => {
  g.clearRect(0, 0, 256, 256);
  for (let i = 0; i < 34; i++) {
    const x0 = 30 + r() * 196, bend = (r() - 0.5) * 90, top = 18 + r() * 60;
    g.strokeStyle = base; g.lineWidth = 4.5; g.lineCap = "round";
    g.beginPath(); g.moveTo(x0, 256);
    g.quadraticCurveTo(x0 + bend * 0.3, 150, x0 + bend, top + 34); g.stroke();
    g.strokeStyle = tip; g.lineWidth = 3.4;
    for (let k = 0; k < 6; k++) {
      const u = k / 5, gx = x0 + bend * (0.72 + 0.28 * u), gy = top + 34 - u * 30;
      g.beginPath(); g.moveTo(gx, gy); g.lineTo(gx + (k % 2 ? 13 : -13), gy + 15); g.stroke();
    }
  }
});
/** genangan (paddy water): soft ripple rings on sky-blue */
const genanganTexMake = () => {
  const t = ctex("genanganK", 512, 512, (g, r) => {
    g.fillStyle = "#8fc8e4"; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 26; i++) {
      g.fillStyle = `rgba(190,228,245,${0.1 + r() * 0.16})`;
      g.beginPath(); g.ellipse(r() * 512, r() * 512, 60 + r() * 130, 16 + r() * 30, 0, 0, 7); g.fill();
    }
    g.strokeStyle = "rgba(235,250,255,0.55)"; g.lineWidth = 2.4;
    for (let i = 0; i < 60; i++) {
      const x = r() * 512, y = r() * 512, rad = 6 + r() * 20;
      g.beginPath(); g.ellipse(x, y, rad, rad * 0.32, 0, 0, 7); g.stroke();
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
};
/** warung open shopfront: counter, shelves with jars and boxes, hanging snack sachets */
const warungFrontTex = () => ctex("warungFrontK", 1024, 640, (g, r) => {
  g.fillStyle = "#f3e3c2"; g.fillRect(0, 0, 1024, 640);
  g.fillStyle = "#4a3423"; g.fillRect(90, 70, 844, 400);            // dark interior opening
  g.fillStyle = "#6b4a2e"; g.fillRect(90, 70, 844, 26);
  const jarCols = ["#e2453c", "#f2b63c", "#3f9e5f", "#3f7fc2", "#e8e2d2", "#c25a7a", "#7b5ac9", "#f08a2c"];
  for (let shelf = 0; shelf < 3; shelf++) {
    const y = 168 + shelf * 104;
    g.fillStyle = "#8a6238"; g.fillRect(120, y + 62, 784, 14);        // shelf plank
    let x = 138;
    while (x < 850) {
      const w = 34 + r() * 44, h = 40 + r() * 22;
      g.fillStyle = jarCols[Math.floor(r() * jarCols.length)];
      g.fillRect(x, y + 62 - h, w, h);
      g.fillStyle = "rgba(255,255,255,0.5)"; g.fillRect(x + 4, y + 62 - h + 5, 7, h - 12);
      g.strokeStyle = "rgba(40,25,18,0.7)"; g.lineWidth = 3; g.strokeRect(x, y + 62 - h, w, h);
      x += w + 10 + r() * 16;
    }
  }
  for (let i = 0; i < 9; i++) {                                        // hanging sachets (rentengan)
    const x = 150 + i * 88;
    g.strokeStyle = "rgba(60,40,25,0.8)"; g.lineWidth = 3;
    g.beginPath(); g.moveTo(x, 96); g.lineTo(x, 150); g.stroke();
    for (let k = 0; k < 3; k++) {
      g.fillStyle = jarCols[(i + k * 3) % jarCols.length];
      g.fillRect(x - 17, 150 + k * 40, 34, 36);
      g.strokeStyle = "rgba(40,25,18,0.6)"; g.strokeRect(x - 17, 150 + k * 40, 34, 36);
    }
  }
  g.fillStyle = "#a8724a"; g.fillRect(60, 470, 904, 40);               // counter top
  g.fillStyle = "#7a5230"; g.fillRect(60, 510, 904, 130);              // counter front
  g.fillStyle = "rgba(0,0,0,0.18)";
  for (let x = 120; x < 960; x += 90) g.fillRect(x, 510, 5, 130);
  g.fillStyle = "#f7f1e1"; g.strokeStyle = "rgba(40,25,18,0.8)"; g.lineWidth = 4;
  g.beginPath(); g.arc(250, 452, 34, 0, 7); g.fill(); g.stroke();      // big jar on the counter
  g.fillStyle = "#c2452e"; g.fillRect(222, 408, 56, 16);
  g.fillStyle = "#3f7fc2"; g.fillRect(690, 420, 90, 50);               // crate of bottles
  g.strokeRect(690, 420, 90, 50);
  for (let i = 0; i < 4; i++) { g.fillStyle = "#bfe3f2"; g.fillRect(700 + i * 20, 396, 12, 30); }
});
/** musholla front: arched door + arched windows on cream-green wall */
const mushollaFrontTex = () => ctex("mushollaFrontK", 1024, 640, (g) => {
  g.fillStyle = "#eef0dc"; g.fillRect(0, 0, 1024, 640);
  g.fillStyle = "#2f8a5a"; g.fillRect(0, 0, 1024, 54); g.fillRect(0, 586, 1024, 54);
  const arch = (cx: number, w: number, top: number, bot: number, fill: string) => {
    g.fillStyle = fill; g.strokeStyle = "#1f5c3d"; g.lineWidth = 8;
    g.beginPath(); g.moveTo(cx - w / 2, bot); g.lineTo(cx - w / 2, top + w / 2);
    g.arc(cx, top + w / 2, w / 2, Math.PI, 0); g.lineTo(cx + w / 2, bot); g.closePath(); g.fill(); g.stroke();
  };
  arch(512, 190, 150, 586, "#5a3d24");                                 // door
  g.fillStyle = "#7a5230"; g.fillRect(512 - 6, 300, 12, 286);
  g.fillStyle = "#e8c45a"; g.beginPath(); g.arc(478, 450, 11, 0, 7); g.arc(546, 450, 11, 0, 7); g.fill();
  for (const cx of [196, 828]) {
    arch(cx, 150, 170, 500, "#274b63");
    g.fillStyle = "rgba(170,215,245,0.4)"; g.fillRect(cx - 52, 260, 26, 220);
    g.strokeStyle = "#e8e2c8"; g.lineWidth = 6;
    g.beginPath(); g.moveTo(cx, 190); g.lineTo(cx, 500); g.moveTo(cx - 75, 340); g.lineTo(cx + 75, 340); g.stroke();
  }
  g.fillStyle = "#2f8a5a";
  for (let x = 40; x < 1024; x += 80) { g.beginPath(); g.arc(x, 27, 13, 0, 7); g.fillStyle = "#e8c45a"; g.fill(); g.fillStyle = "#2f8a5a"; }
});
const awningTex = () => {
  const t = ctex("awningK", 512, 256, (g) => {
    for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#f3ead2" : "#c2452e"; g.fillRect(i * 64, 0, 64, 256); }
    g.fillStyle = "rgba(90,40,20,0.16)"; g.fillRect(0, 216, 512, 40);
  });
  t.wrapS = THREE.RepeatWrapping;
  return t;
};


// ---------------- small builders ----------------
const M4 = (x: number, y: number, z: number, yaw = 0) => new THREE.Matrix4().makeRotationY(yaw).setPosition(x, y, z);
const beamBetween = (a: THREE.Vector3, b: THREE.Vector3, th: number) => {
  const g = new THREE.BoxGeometry(th, a.distanceTo(b), th);
  return g.applyMatrix4(new THREE.Matrix4().compose(
    a.clone().add(b).multiplyScalar(0.5),
    new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize()), V(1, 1, 1)));
};
const woodM = () => lam("kampWood", () => ({ map: beam() }));
const darkWoodM = () => lam("kampDarkWood", () => ({ color: "#6e4b33" }));
const concreteM = () => lam("kampConcrete", () => ({ color: "#b9b4aa" }));
const stoneM = () => lam("kampStone", () => ({ map: stoneHD("kampStoneHD") }));

/** low yard fence along a line, with a gate gap; posts + two rails, painted wood.
 *  Ronde 3: rails lowered (0.32/0.58) so they never slice across a running kid's body. */
const fence = (b: Batch, x0: number, z0: number, x1: number, z1: number, gateAt = -1) => {
  const len = Math.hypot(x1 - x0, z1 - z0), n = Math.max(2, Math.round(len / 1.4));
  const m = lam("fenceK", () => ({ color: "#a8724a" }));
  for (let i = 0; i <= n; i++) {
    const u = i / n, x = x0 + (x1 - x0) * u, z = z0 + (z1 - z0) * u;
    if (gateAt >= 0 && Math.abs(u - gateAt) < 0.09) continue;
    b.add(boxGeo(V(x - 0.05, D0, z - 0.05), V(x + 0.05, D0 + 0.72, z + 0.05)), m);
  }
  for (const y of [D0 + 0.32, D0 + 0.58]) {
    if (gateAt >= 0) {
      b.add(beamBetween(V(x0, y, z0), V(x0 + (x1 - x0) * (gateAt - 0.09), y, z0 + (z1 - z0) * (gateAt - 0.09)), 0.06), m);
      b.add(beamBetween(V(x0 + (x1 - x0) * (gateAt + 0.09), y, z0 + (z1 - z0) * (gateAt + 0.09)), V(x1, y, z1), 0.06), m);
    } else b.add(beamBetween(V(x0, y, z0), V(x1, y, z1), 0.06), m);
  }
};

/** porch (teras) in front of a house facade: slab, two posts, sloped tile roof.
 *  (fx, fz) = facade centre, dir = outward normal (unit, axis-aligned), w = porch width */
const porch = (b: Batch, fx: number, fz: number, dir: [number, number], w: number, roofCol: string) => {
  const [dx, dz] = dir, px = -dz, pz = dx, depth = 1.7, h = 2.55;
  const cx = fx + dx * depth / 2, cz = fz + dz * depth / 2;
  const yaw = Math.atan2(dx, dz);
  b.add(boxGeo(V(-w / 2, 0, -depth / 2), V(w / 2, 0.18, depth / 2), 2), concreteM(), M4(cx, D0, cz, yaw));
  for (const s of [-1, 1]) {
    const x = fx + dx * (depth - 0.15) + px * s * (w / 2 - 0.25), z = fz + dz * (depth - 0.15) + pz * s * (w / 2 - 0.25);
    b.add(new THREE.CylinderGeometry(0.07, 0.08, h, 8).translate(0, h / 2, 0), darkWoodM(), M4(x, D0 + 0.18, z));
  }
  const roof = quad(V(-w / 2 - 0.25, h + 0.42, -depth / 2 - 0.1), V(w / 2 + 0.25, h + 0.42, -depth / 2 - 0.1),
    V(w / 2 + 0.25, h, depth / 2 + 0.3), V(-w / 2 - 0.25, h, depth / 2 + 0.3), (w + 0.5) / 3, 0.8);
  b.add(roof, lam("porchRoof" + roofCol, () => ({ map: roofHD(roofCol), side: THREE.DoubleSide })), M4(cx, D0 + 0.18, cz, yaw));
};


/** electric pole: whole concrete pole, crossarm, insulators; cables added between poles */
const pole = (b: Batch, x: number, z: number) => {
  b.add(new THREE.CylinderGeometry(0.09, 0.13, 7.6, 9).translate(0, 3.8, 0), concreteM(), M4(x, D0, z));
  b.add(boxGeo(V(x - 0.85, D0 + 7.05, z - 0.06), V(x + 0.85, D0 + 7.2, z + 0.06)), darkWoodM());
  for (const dx of [-0.7, 0, 0.7])
    b.add(new THREE.CylinderGeometry(0.05, 0.07, 0.16, 8).translate(0, 0.08, 0), lam("insulK", () => ({ color: "#3a4a55" })), M4(x + dx, D0 + 7.2, z));
};
/** sagging cable strand between two points (static, set once) */
const cable = (root: THREE.Object3D, a: THREE.Vector3, c: THREE.Vector3, sag: number) => {
  const pts: THREE.Vector3[] = [];
  for (let i = 0; i <= 20; i++) {
    const u = i / 20;
    pts.push(V(a.x + (c.x - a.x) * u, a.y + (c.y - a.y) * u - sag * 4 * u * (1 - u), a.z + (c.z - a.z) * u));
  }
  const s = new Strand(21, 0.035, 0.035, lam("cableK", () => ({ color: "#26262c" })), 1, false);
  s.set(pts);
  root.add(s.mesh);
};

/** soft radial glow sprite texture (practical lights / headlight pool) */
export const glowTex = () => ctex("glowK", 128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 2, 64, 64, 64);
  gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.35, "rgba(255,255,255,0.45)");
  gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});
const lampFx: { glow: THREE.SpriteMaterial; cone: THREE.MeshBasicMaterial }[] = [];

/** street lamp: pole + arm over the road + bulb (emissive at golden, handled in world) */
const lamp = (root: THREE.Object3D, b: Batch, dyn: KampungDyn, x: number, z: number, dir: number) => {
  const m = lam("lampPoleK", () => ({ color: "#2f5a44" }));
  b.add(new THREE.CylinderGeometry(0.06, 0.09, 4.6, 8).translate(0, 2.3, 0), m, M4(x, D0, z));
  b.add(beamBetween(V(x, D0 + 4.55, z), V(x + dir * 1.15, D0 + 4.85, z), 0.07), m);
  b.add(boxGeo(V(x + dir * 1.15 - 0.22, D0 + 4.78, z - 0.14), V(x + dir * 1.15 + 0.22, D0 + 4.92, z + 0.14)), m);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.13, 12, 9),
    new THREE.MeshBasicMaterial({ color: new THREE.Color(0.85, 0.82, 0.72) }));
  bulb.position.set(x + dir * 1.15, D0 + 4.72, z);
  root.add(bulb);
  dyn.bulbs.push(bulb);
  // practical light glow + volumetric cone (emissive bloom + volumetric paten, golden hour)
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: new THREE.Color(1.6, 1.05, 0.5),
    transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }));
  glow.position.copy(bulb.position); glow.scale.setScalar(2.6); glow.layers.set(NOINK);
  root.add(glow);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(1.9, 4.7, 20, 1, true),
    new THREE.MeshBasicMaterial({ color: "#ffb066", transparent: true, opacity: 0, depthWrite: false,
      side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false }));
  cone.position.set(x + dir * 1.15, D0 + 2.35, z); cone.layers.set(NOINK); cone.renderOrder = 3;
  root.add(cone);
  lampFx.push({ glow: glow.material as THREE.SpriteMaterial, cone: cone.material as THREE.MeshBasicMaterial });
};


// ---------------- kampung houses ----------------
const HOUSE_STYLES = [
  { wall: "#f3e3c2", trim: "#8a5a3a", door: "#5a7a4a", roof: "#d96a42", curtain: "#e87ab0" },
  { wall: "#f6d9c8", trim: "#7a4a34", door: "#8c4a2e", roof: "#c25038", curtain: "#f2f0e4" },
  { wall: "#dcead2", trim: "#4a6a4a", door: "#2f6a5a", roof: "#d96a42", curtain: "#f2b63c" },
  { wall: "#f2e8dc", trim: "#6e5a44", door: "#3f6fb5", roof: "#a85a44", curtain: "#c25a7a" },
  { wall: "#f6e8b8", trim: "#8a6a34", door: "#a85a3a", roof: "#d96a42", curtain: "#5a8fc2" },
  { wall: "#d8e6f2", trim: "#4a5a7a", door: "#2e5aa8", roof: "#7d8aa5", curtain: "#f7f1e1" },
  { wall: "#f2d8e0", trim: "#8a4a5e", door: "#8c2f4e", roof: "#c25038", curtain: "#3f9e5f" },
  { wall: "#eef0dc", trim: "#5a6a4a", door: "#6e4b33", roof: "#9a6a4a", curtain: "#e8c45a" },
];
const facadeTexK = (si: number) => {
  const st = HOUSE_STYLES[si % HOUSE_STYLES.length];
  return ctex("facadeK" + si, 1024, 640, (g, r) => {
    g.fillStyle = st.wall; g.fillRect(0, 0, 1024, 640);
    for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(120,90,60,${r() * 0.05})`; g.fillRect(r() * 1024, r() * 640, 5, 5); }
    g.fillStyle = "#9a958c"; g.fillRect(0, 576, 1024, 64);                       // plinth
    g.fillStyle = st.trim; g.fillRect(0, 0, 1024, 26);                           // top trim band
    for (let x = 60; x < 980; x += 72) { g.fillStyle = "rgba(70,50,35,0.5)"; g.fillRect(x, 44, 34, 22); } // vent blocks
    const win = (cx: number) => {
      g.fillStyle = st.trim; g.fillRect(cx - 96, 176, 192, 252);
      g.fillStyle = "#7fb6d4"; g.fillRect(cx - 82, 190, 164, 224);
      g.fillStyle = "rgba(230,246,255,0.55)"; g.beginPath();
      g.moveTo(cx - 82, 414); g.lineTo(cx + 6, 190); g.lineTo(cx + 48, 190); g.lineTo(cx - 40, 414); g.fill();
      g.fillStyle = st.curtain; g.fillRect(cx - 82, 190, 164, 62);               // curtain
      g.fillStyle = "rgba(0,0,0,0.14)"; for (let x = cx - 70; x < cx + 82; x += 24) g.fillRect(x, 190, 7, 62);
      g.strokeStyle = st.trim; g.lineWidth = 9;
      g.beginPath(); g.moveTo(cx, 190); g.lineTo(cx, 414); g.moveTo(cx - 82, 302); g.lineTo(cx + 82, 302); g.stroke();
      g.fillStyle = st.trim; g.fillRect(cx - 104, 428, 208, 16);                 // sill
    };
    win(212); win(812);
    g.fillStyle = st.trim; g.fillRect(436, 196, 152, 380);                       // door frame
    g.fillStyle = st.door; g.fillRect(450, 210, 124, 366);
    g.strokeStyle = "rgba(30,20,14,0.55)"; g.lineWidth = 5;
    g.strokeRect(466, 232, 92, 128); g.strokeRect(466, 388, 92, 150);            // door panels
    g.fillStyle = "#e8c45a"; g.beginPath(); g.arc(548, 402, 10, 0, 7); g.fill(); // knob
    g.fillStyle = "#f7f1e1"; g.fillRect(606, 236, 52, 40);                       // house-number plate
    g.fillStyle = "#8c2f22"; g.font = "900 30px Arial"; g.textAlign = "center"; g.fillText(String(si + 3), 632, 268);
  });
};
const sideTexK = (si: number) => {
  const st = HOUSE_STYLES[si % HOUSE_STYLES.length];
  return ctex("sideK" + si, 768, 640, (g, r) => {
    g.fillStyle = st.wall; g.fillRect(0, 0, 768, 640);
    for (let i = 0; i < 600; i++) { g.fillStyle = `rgba(120,90,60,${r() * 0.05})`; g.fillRect(r() * 768, r() * 640, 5, 5); }
    g.fillStyle = "#9a958c"; g.fillRect(0, 576, 768, 64);
    g.fillStyle = st.trim; g.fillRect(0, 0, 768, 26); g.fillRect(288, 196, 192, 232);
    g.fillStyle = "#7fb6d4"; g.fillRect(302, 210, 164, 204);
    g.fillStyle = st.curtain; g.fillRect(302, 210, 164, 54);
    g.strokeStyle = st.trim; g.lineWidth = 9;
    g.beginPath(); g.moveTo(384, 210); g.lineTo(384, 414); g.stroke();
  });
};
/** kampung house: painted facade (door + curtained windows + vents), tile gable roof
 *  with deep overhang, NO chimney. Front = local +z, yaw turns it to the road. */
const kampungHouse = (b: Batch, x: number, z: number, yaw: number, w: number, d: number, h: number, si: number) => {
  const st = HOUSE_STYLES[si % HOUSE_STYLES.length];
  const m = M4(x, D0, z, yaw);
  const front = lam("facadeK" + si, () => ({ map: facadeTexK(si) }));
  const side = lam("sideK" + si, () => ({ map: sideTexK(si) }));
  const back = lam("houseBackK" + si, () => ({ color: st.wall }));
  b.add(boxGeo(V(-w / 2 - 0.15, 0, -d / 2 - 0.15), V(w / 2 + 0.15, 0.32, d / 2 + 0.15), 2), concreteM(), m); // foundation
  b.add(quad(V(-w / 2, 0.3, d / 2), V(w / 2, 0.3, d / 2), V(w / 2, h, d / 2), V(-w / 2, h, d / 2)), front, m);
  b.add(quad(V(w / 2, 0.3, -d / 2), V(-w / 2, 0.3, -d / 2), V(-w / 2, h, -d / 2), V(w / 2, h, -d / 2)), back, m);
  b.add(quad(V(-w / 2, 0.3, -d / 2), V(-w / 2, 0.3, d / 2), V(-w / 2, h, d / 2), V(-w / 2, h, -d / 2)), side, m);
  b.add(quad(V(w / 2, 0.3, d / 2), V(w / 2, 0.3, -d / 2), V(w / 2, h, -d / 2), V(w / 2, h, d / 2)), side, m);
  const rh = 1.55 + (si % 3) * 0.28, o = 0.6;
  const rm = lam("houseRoofK" + st.roof, () => ({ map: roofHD(st.roof), side: THREE.DoubleSide }));
  b.add(tri(V(-w / 2, h, -d / 2), V(-w / 2, h, d / 2), V(-w / 2, h + rh, 0)), back, m);
  b.add(tri(V(w / 2, h, d / 2), V(w / 2, h, -d / 2), V(w / 2, h + rh, 0)), back, m);
  b.add(quad(V(-w / 2 - o, h - 0.25, d / 2 + o), V(w / 2 + o, h - 0.25, d / 2 + o), V(w / 2 + o, h + rh, 0), V(-w / 2 - o, h + rh, 0), (w + 2 * o) / 3.2, 1.1), rm, m);
  b.add(quad(V(w / 2 + o, h - 0.25, -d / 2 - o), V(-w / 2 - o, h - 0.25, -d / 2 - o), V(-w / 2 - o, h + rh, 0), V(w / 2 + o, h + rh, 0), (w + 2 * o) / 3.2, 1.1), rm, m);
  b.add(boxGeo(V(-w / 2 - o, h + rh - 0.07, -0.14), V(w / 2 + o, h + rh + 0.07, 0.14)), lam("ridgeK", () => ({ color: "#8a4a3a" })), m);
};

/** condensation droplets on glass (bonus visual paten) */
const dewTex = () => ctex("dewK", 256, 192, (g, r) => {
  g.clearRect(0, 0, 256, 192);
  g.fillStyle = "rgba(210,235,250,0.16)"; g.fillRect(0, 0, 256, 192);
  for (let i = 0; i < 420; i++) {
    const x = r() * 256, y = r() * 192, rad = 0.8 + r() * 2.6;
    g.fillStyle = `rgba(235,250,255,${0.25 + r() * 0.5})`;
    g.beginPath(); g.arc(x, y, rad, 0, 7); g.fill();
  }
  for (let i = 0; i < 26; i++) { // drip trails
    const x = r() * 256, y = r() * 120;
    g.strokeStyle = "rgba(235,250,255,0.4)"; g.lineWidth = 1.6;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 4, y + 22 + r() * 40); g.stroke();
  }
});

// ---------------- the village ----------------
export const buildKampung = (root: THREE.Object3D, kit: Kit): KampungDyn => {
  const dyn: KampungDyn = { bulbs: [], swayU: WIND_U, flowU: { value: 0 }, genanganTex: genanganTexMake(), setLight: () => {} };
  const b = new Batch();
  const r = rng(20270102);
  // rumput Sei Rotan (linear 0.12,0.40,0.06) di atas tekstur grassHD: hijau segar cerah, bukan lime/pucat
  const grassM = lam("grassKampung", () => ({ map: grassHD(), bumpMap: grassHD(), bumpScale: 0.6, color: "#86b364" }));
  const dirtM = lam("dirtK", () => ({ color: "#9a7a52" }));

  // ---- ground: grass north + south of the river, sandy bed, sloped banks ----
  const groundQuad = (x0: number, x1: number, z0: number, z1: number, y: number, u: number, v: number) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute([x0, y, z1, x1, y, z1, x1, y, z0, x0, y, z1, x1, y, z0, x0, y, z0], 3));
    g.setAttribute("normal", new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, u, 0, u, v, 0, 0, u, v, 0, v], 2));
    return g;
  };
  b.add(groundQuad(-320, 320, RIVER.z1, 240, D0, 160, 70), grassM);
  b.add(groundQuad(-320, 320, -240, RIVER.z0, D0, 160, 46), grassM);
  b.add(groundQuad(-320, 320, RIVER.z0 - 6, RIVER.z1 + 6, D0 - 3.4, 80, 7), lam("riverBedK", () => ({ color: "#c9b183" })));
  for (const s of [-1, 1]) { // banks: grass slope from ground down to the water edge
    const zTop = s < 0 ? RIVER.z0 : RIVER.z1, zBot = s < 0 ? RIVER.z0 + 3.4 : RIVER.z1 - 3.4;
    b.add(quad(V(-320, D0 - 2.5, zBot), V(320, D0 - 2.5, zBot), V(320, D0, zTop), V(-320, D0, zTop), 160, 2), grassM);
  }
  // rocks along the banks
  const rockM = lam("rockK", () => ({ color: "#9a958c" }));
  for (let i = 0; i < 46; i++) {
    const x = (r() - 0.5) * 190, s = r() < 0.5 ? -1 : 1;
    if (Math.abs(x) < 6) continue;
    const z = (s < 0 ? RIVER.z0 + 2.2 + r() * 1.6 : RIVER.z1 - 2.2 - r() * 1.6);
    const rad = 0.3 + r() * 0.65;
    b.add(new THREE.SphereGeometry(rad, 9, 7), rockM,
      new THREE.Matrix4().compose(V(x, D0 - 2.5 + rad * 0.4, z), new THREE.Quaternion(), V(1, 0.72, 1)));
  }

  // ---- road: black asphalt, white edge lines, centre dashes, dirt shoulders ----
  const roadM = lam("asphaltK", () => ({ map: rep(asphaltTex(), 1.6, 46), bumpMap: rep(asphaltTex(), 1.6, 46), bumpScale: 0.35 }));
  for (const [z0, z1] of [[RIVER.z1, 110], [-110, RIVER.z0]] as const) {
    b.add(groundQuad(-ROAD_HALF, ROAD_HALF, z0, z1, D0 + 0.03, 1, (z1 - z0) / 4), roadM);
    for (const s of [-1, 1]) {
      b.add(groundQuad(s * ROAD_HALF, s * (ROAD_HALF + 0.85), z0, z1, D0 + 0.015, 0.4, (z1 - z0) / 4), dirtM);
      b.add(boxGeo(V(s * (ROAD_HALF - 0.22), D0 + 0.035, z0), V(s * (ROAD_HALF - 0.08), D0 + 0.05, z1)), lam("roadLineK", () => ({ color: "#f2f0e4" })));
    }
    for (let z = z0 + 2; z < z1 - 2; z += 6)
      b.add(boxGeo(V(-0.09, D0 + 0.035, z), V(0.09, D0 + 0.05, z + 2.6)), lam("roadDashK", () => ({ color: "#f2d06b" })));
  }

  // ---- arched bridge over the river (deck follows deckYAt, rails both sides) ----
  {
    const seg = 22;
    for (let i = 0; i < seg; i++) {
      const z0 = BRIDGE.z0 + ((BRIDGE.z1 - BRIDGE.z0) * i) / seg, z1 = BRIDGE.z0 + ((BRIDGE.z1 - BRIDGE.z0) * (i + 1)) / seg;
      const y0 = deckYAt(z0), y1 = deckYAt(z1), zm = (z0 + z1) / 2, ym = (y0 + y1) / 2;
      const pitch = Math.atan2(y1 - y0, z1 - z0), len = Math.hypot(z1 - z0, y1 - y0) + 0.06;
      const m = new THREE.Matrix4().makeRotationX(-pitch).setPosition(0, ym, zm);
      b.add(boxGeo(V(-3.3, -0.34, -len / 2), V(3.3, 0, len / 2), 2), stoneM(), m);                       // deck slab
      b.add(boxGeo(V(-ROAD_HALF, 0, -len / 2), V(ROAD_HALF, 0.045, len / 2)), roadM, m);                 // asphalt on top
      for (const s of [-1, 1])
        b.add(boxGeo(V(s * (ROAD_HALF - 0.22), 0.045, -len / 2), V(s * (ROAD_HALF - 0.08), 0.06, len / 2)), lam("roadLineK", () => ({ color: "#f2f0e4" })), m);
    }
    for (const s of [-1, 1]) { // abutments + wing walls
      const zc = s < 0 ? BRIDGE.z0 + 0.8 : BRIDGE.z1 - 0.8;
      b.add(boxGeo(V(-4.1, D0 - 3.2, zc - 1.1), V(4.1, D0 + 0.1, zc + 1.1), 2), stoneM());
    }
    const railM = lam("bridgeRailK", () => ({ color: "#c2452e" }));
    for (const s of [-1, 1]) {
      for (let i = 0; i <= 10; i++) {
        const z = BRIDGE.z0 + ((BRIDGE.z1 - BRIDGE.z0) * i) / 10;
        b.add(boxGeo(V(s * 3.12 - 0.07, deckYAt(z), z - 0.07), V(s * 3.12 + 0.07, deckYAt(z) + 1.02, z + 0.07)), railM);
      }
      for (const h of [1.02, 0.58]) {
        const pts: THREE.Vector3[] = [];
        for (let i = 0; i <= 24; i++) {
          const z = BRIDGE.z0 + ((BRIDGE.z1 - BRIDGE.z0) * i) / 24;
          pts.push(V(s * 3.12, deckYAt(z) + h, z));
        }
        const st = new Strand(25, 0.09, 0.09, railM, 1);
        st.set(pts);
        root.add(st.mesh);
      }
    }
  }

  // ---- houses both sides, facades facing the road, porches + fences + yards ----
  type HouseSpec = { x: number; z: number; side: number; w: number; d: number; h: number; si: number; roof: string };
  const houses: HouseSpec[] = [
    { x: -9.5, z: -22, side: -1, w: 8, d: 8, h: 5.6, si: 0, roof: "#e06848" },
    { x: -9.5, z: -12, side: -1, w: 7, d: 8, h: 4.8, si: 1, roof: "#c25038" },
    { x: -9.5, z: -2, side: -1, w: 9, d: 8, h: 6.4, si: 3, roof: "#d96a42" },
    { x: -9.5, z: 8, side: -1, w: 7, d: 8, h: 4.8, si: 4, roof: "#e06848" },
    { x: -9.5, z: 18, side: -1, w: 8, d: 8, h: 5.6, si: 6, roof: "#d96a42" },
    { x: -9.5, z: 44, side: -1, w: 8, d: 8, h: 5.6, si: 2, roof: "#7d8aa5" },
    { x: -9.5, z: 54, side: -1, w: 7, d: 8, h: 4.8, si: 5, roof: "#8a6aa8" },
    { x: -9.5, z: 64, side: -1, w: 9, d: 8, h: 6.4, si: 7, roof: "#7d8aa5" },
    { x: 9.5, z: -22, side: 1, w: 8, d: 8, h: 5.6, si: 4, roof: "#e06848" },
    { x: 9.5, z: -12, side: 1, w: 7, d: 8, h: 4.8, si: 0, roof: "#e06848" },
    { x: 9.5, z: 44, side: 1, w: 8, d: 8, h: 5.6, si: 1, roof: "#c25038" },
    { x: 9.5, z: 54, side: 1, w: 7, d: 8, h: 4.8, si: 6, roof: "#d96a42" },
    { x: 9.5, z: 64, side: 1, w: 8, d: 8, h: 5.6, si: 3, roof: "#d96a42" },
    // second row behind, offset, for depth
    { x: -21, z: -16, side: -1, w: 8, d: 8, h: 5.6, si: 5, roof: "#8a6aa8" },
    { x: -21, z: 2, side: -1, w: 7, d: 8, h: 4.8, si: 2, roof: "#7d8aa5" },
    { x: -21, z: 20, side: -1, w: 8, d: 8, h: 6.4, si: 0, roof: "#e06848" },
    { x: -21, z: 50, side: -1, w: 8, d: 8, h: 5.6, si: 4, roof: "#e06848" },
    { x: 21, z: 50, side: 1, w: 8, d: 8, h: 5.6, si: 6, roof: "#d96a42" },
    { x: 21, z: 62, side: 1, w: 7, d: 8, h: 4.8, si: 1, roof: "#c25038" },
  ];
  for (const hs of houses) {
    const yaw = hs.side < 0 ? Math.PI / 2 : -Math.PI / 2; // front (+z local) toward the road
    kampungHouse(b, hs.x, hs.z, yaw, hs.w, hs.d, 3.3 + (hs.h - 4.8) * 0.45, hs.si);
    const fx = hs.x - hs.side * (hs.d / 2);               // facade plane x
    porch(b, fx, hs.z, [-hs.side, 0], Math.min(hs.w - 1, 6), hs.roof);
    if (Math.abs(hs.x) < 12) {                            // front-yard fence with gate, only first row
      const fxx = hs.x - hs.side * (hs.d / 2 + 2.6);
      fence(b, fxx, hs.z - hs.w / 2 - 0.6, fxx, hs.z + hs.w / 2 + 0.6, 0.5);
      // dirt path gate -> porch
      b.add(groundQuad(Math.min(fxx, fx), Math.max(fxx, fx), hs.z - 0.55, hs.z + 0.55, D0 + 0.02, 1, 0.4), dirtM);
    }
  }
  // satellite dishes on a few roofs
  for (const [x, y, z] of [[-9.5, D0 + 6.4, -2], [-9.5, D0 + 5.9, 18]] as const) {
    b.add(new THREE.CylinderGeometry(0.03, 0.03, 0.9, 6).translate(0, 0.45, 0), concreteM(), M4(x, y - 0.6, z));
    const dish = new THREE.SphereGeometry(0.55, 14, 8, 0, Math.PI * 2, 0, 0.9);
    b.add(dish, lam("dishK", () => ({ color: "#d8d5cc", side: THREE.DoubleSide })),
      new THREE.Matrix4().compose(V(x, y + 0.35, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(2.2, 0.6, 0)), V(1, 1, 1)));
  }
  // jemuran (clotheslines) in two yards: poles, line, coloured cloth
  for (const [x, z, yaw] of [[-7.2, 13.5, 0.4], [7.4, 49.5, -0.3]] as const) {
    const dx = Math.cos(yaw) * 2.2, dz = Math.sin(yaw) * 2.2;
    for (const s of [-1, 1]) b.add(new THREE.CylinderGeometry(0.04, 0.05, 1.9, 7).translate(0, 0.95, 0), darkWoodM(), M4(x + s * dx, D0, z + s * dz));
    cable(root, V(x - dx, D0 + 1.85, z - dz), V(x + dx, D0 + 1.85, z + dz), 0.14);
    const clothCols = ["#e2453c", "#f2f0e4", "#3f7fc2", "#f2b63c", "#3f9e5f"];
    for (let i = 0; i < 5; i++) {
      const u = 0.14 + i * 0.18, cx = x + (2 * u - 1) * dx, cz = z + (2 * u - 1) * dz;
      const cy = D0 + 1.85 - 0.14 * 4 * u * (1 - u);
      b.add(quad(V(-0.34, 0, 0), V(0.34, 0, 0), V(0.34, -0.72, 0.05), V(-0.34, -0.72, 0.05)),
        lam("clothK" + clothCols[i], () => ({ color: clothCols[i], side: THREE.DoubleSide })), M4(cx, cy, cz, -yaw + Math.PI / 2));
    }
  }

  // ---- warung: open shopfront, striped awning, sign board, stools, crates, gentong ----
  {
    const [wx, , wz] = WARUNG, w = 6.4, d = 5, h = 3.3;
    const front = lam("warungFrontK", () => ({ map: warungFrontTex() }));
    const wall = lam("warungWallK", () => ({ color: "#f0dfba" }));
    const m = M4(wx, D0, wz, -Math.PI / 2); // local +z (front) -> -x (road)
    b.add(quad(V(-w / 2, 0, d / 2), V(w / 2, 0, d / 2), V(w / 2, h, d / 2), V(-w / 2, h, d / 2)), front, m);
    b.add(quad(V(w / 2, 0, -d / 2), V(-w / 2, 0, -d / 2), V(-w / 2, h, -d / 2), V(w / 2, h, -d / 2)), wall, m);
    b.add(quad(V(-w / 2, 0, -d / 2), V(-w / 2, 0, d / 2), V(-w / 2, h, d / 2), V(-w / 2, h, -d / 2)), wall, m);
    b.add(quad(V(w / 2, 0, d / 2), V(w / 2, 0, -d / 2), V(w / 2, h, -d / 2), V(w / 2, h, d / 2)), wall, m);
    const rh = 1.5, o = 0.4, rm = lam("warungRoofK", () => ({ map: roofHD("#c25038"), side: THREE.DoubleSide }));
    b.add(tri(V(-w / 2, h, -d / 2), V(-w / 2, h, d / 2), V(-w / 2, h + rh, 0)), wall, m);
    b.add(tri(V(w / 2, h, d / 2), V(w / 2, h, -d / 2), V(w / 2, h + rh, 0)), wall, m);
    b.add(quad(V(-w / 2 - o, h - 0.2, d / 2 + o), V(w / 2 + o, h - 0.2, d / 2 + o), V(w / 2 + o, h + rh, 0), V(-w / 2 - o, h + rh, 0), 2, 0.8), rm, m);
    b.add(quad(V(w / 2 + o, h - 0.2, -d / 2 - o), V(-w / 2 - o, h - 0.2, -d / 2 - o), V(-w / 2 - o, h + rh, 0), V(w / 2 + o, h + rh, 0), 2, 0.8), rm, m);
    // terrace slab + awning on posts over the counter
    b.add(boxGeo(V(4.1, D0, wz - 3.6), V(5.75, D0 + 0.16, wz + 3.6), 2), concreteM());
    const awn = quad(V(-3.5, 2.95, 0), V(3.5, 2.95, 0), V(3.5, 2.45, 1.9), V(-3.5, 2.45, 1.9), 3, 0.8);
    b.add(awn, lam("awningK", () => ({ map: awningTex(), side: THREE.DoubleSide })), M4(5.7, D0, wz, -Math.PI / 2));
    for (const s of [-1, 1])
      b.add(new THREE.CylinderGeometry(0.05, 0.06, 2.45, 8).translate(0, 1.22, 0), darkWoodM(), M4(3.95, D0 + 0.16, wz + s * 3.3));
    // sign board above the awning, text fused inside the board
    const sign = signMesh(signTex("signWarungK", "WARUNG BU SRI", "KOPI - NASI - JAJANAN", "#f7ecd2", "#8c2f22", "#2f8a5a"), 4.6, 1.15);
    sign.position.set(5.55, D0 + 3.85, wz); sign.rotation.y = -Math.PI / 2;
    root.add(sign);
    b.add(boxGeo(V(5.58, D0 + 3.24, wz - 2.36), V(5.7, D0 + 4.46, wz + 2.36)), darkWoodM());
    // stools, bench, crates, gentong (water jar)
    for (const [sx, sz] of [[4.5, wz - 1.6], [4.5, wz + 0.2], [4.5, wz + 1.9]] as const) {
      b.add(new THREE.CylinderGeometry(0.21, 0.19, 0.08, 12).translate(0, 0.44, 0), woodM(), M4(sx, D0 + 0.16, sz));
      b.add(new THREE.CylinderGeometry(0.05, 0.07, 0.44, 8).translate(0, 0.22, 0), darkWoodM(), M4(sx, D0 + 0.16, sz));
    }
    b.add(boxGeo(V(4.35, D0 + 0.16, wz + 2.7), V(4.75, D0 + 0.55, wz + 3.5)), woodM());
    for (const [cx, cz, cy] of [[5.1, wz - 3.1, 0], [5.1, wz - 3.1, 0.52], [4.45, wz - 3.15, 0]] as const)
      b.add(boxGeo(V(cx - 0.26, D0 + 0.16 + cy, cz - 0.26), V(cx + 0.26, D0 + 0.68 + cy, cz + 0.26), 1), woodM());
    const gentong = new THREE.SphereGeometry(0.42, 14, 11);
    b.add(gentong, lam("gentongK", () => ({ color: "#a85a3a" })),
      new THREE.Matrix4().compose(V(4.7, D0 + 0.52, wz - 2.2), new THREE.Quaternion(), V(1, 1.12, 1)));
    b.add(new THREE.CylinderGeometry(0.2, 0.26, 0.16, 12).translate(0, 0.08, 0), lam("gentongK", () => ({ color: "#a85a3a" })), M4(4.7, D0 + 0.92, wz - 2.2));
    // hanging bulb under the awning (emissive at golden)
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.065, 10, 8),
      new THREE.MeshBasicMaterial({ color: new THREE.Color(0.92, 0.85, 0.66) }));
    bulb.position.set(4.9, D0 + 2.5, wz);
    root.add(bulb);
    dyn.bulbs.push(bulb);
    const wGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: new THREE.Color(1.7, 1.1, 0.55),
      transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }));
    wGlow.position.copy(bulb.position); wGlow.scale.setScalar(3.2); wGlow.layers.set(NOINK);
    root.add(wGlow);
    lampFx.push({ glow: wGlow.material as THREE.SpriteMaterial, cone: null as unknown as THREE.MeshBasicMaterial });
    // condensation paten: embun pagi di kaca etalase warung (droplet noise, tipis)
    const dew = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.5),
      new THREE.MeshBasicMaterial({ map: dewTex(), transparent: true, opacity: 0.26, depthWrite: false }));
    dew.position.set(5.62, D0 + 1.85, wz - 1.7); dew.rotation.y = -Math.PI / 2; dew.layers.set(NOINK);
    root.add(dew);
  }

  // ---- musholla: dome + crescent + minaret, fence, sign, well in the yard ----
  {
    const [mx, , mz] = MUSHOLLA, w = 8, d = 7, h = 4.1;
    const front = lam("mushollaFrontK", () => ({ map: mushollaFrontTex() }));
    const wall = lam("mushollaWallK", () => ({ color: "#eef0dc" }));
    const trim = lam("mushollaTrimK", () => ({ color: "#2f8a5a" }));
    const m = M4(mx, D0, mz, Math.PI / 2); // front -> +x (road)
    b.add(quad(V(-w / 2, 0, d / 2), V(w / 2, 0, d / 2), V(w / 2, h, d / 2), V(-w / 2, h, d / 2)), front, m);
    b.add(quad(V(w / 2, 0, -d / 2), V(-w / 2, 0, -d / 2), V(-w / 2, h, -d / 2), V(w / 2, h, -d / 2)), wall, m);
    b.add(quad(V(-w / 2, 0, -d / 2), V(-w / 2, 0, d / 2), V(-w / 2, h, d / 2), V(-w / 2, h, -d / 2)), wall, m);
    b.add(quad(V(w / 2, 0, d / 2), V(w / 2, 0, -d / 2), V(w / 2, h, -d / 2), V(w / 2, h, d / 2)), wall, m);
    const roof = new THREE.ConeGeometry(5.6, 2.6, 4); roof.rotateY(Math.PI / 4);
    b.add(roof, lam("mushollaRoofK", () => ({ map: roofHD("#2f7a5c"), side: THREE.DoubleSide })),
      new THREE.Matrix4().compose(V(mx, D0 + h + 1.25, mz), new THREE.Quaternion(), V(1, 1, 0.88)));
    const dome = new THREE.SphereGeometry(1.55, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2);
    b.add(dome, lam("domeK", () => ({ color: "#35a06b" })), M4(mx, D0 + h + 2.2, mz));
    b.add(new THREE.CylinderGeometry(0.05, 0.05, 0.9, 8).translate(0, 0.45, 0), lam("goldK", () => ({ color: "#e8c45a" })), M4(mx, D0 + h + 3.55, mz));
    const crescent = new THREE.TorusGeometry(0.34, 0.09, 8, 20, Math.PI * 1.45);
    b.add(crescent, lam("goldK", () => ({ color: "#e8c45a" })),
      new THREE.Matrix4().compose(V(mx, D0 + h + 4.75, mz), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0.5, Math.PI * 0.78)), V(1, 1, 1)));
    // minaret
    const tx = mx + 2.6, tz = mz - 4.6;
    b.add(boxGeo(V(tx - 0.75, D0, tz - 0.75), V(tx + 0.75, D0 + 8.6, tz + 0.75), 3), wall);
    b.add(boxGeo(V(tx - 0.95, D0 + 6.9, tz - 0.95), V(tx + 0.95, D0 + 7.25, tz + 0.95)), trim);
    const mDome = new THREE.SphereGeometry(0.95, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2);
    b.add(mDome, lam("domeK", () => ({ color: "#35a06b" })), M4(tx, D0 + 8.6, tz));
    b.add(new THREE.CylinderGeometry(0.04, 0.04, 0.7, 8).translate(0, 0.35, 0), lam("goldK", () => ({ color: "#e8c45a" })), M4(tx, D0 + 9.4, tz));
    // yard fence + gate + sign + well (sumur); ronde 3 fence pushed west for
    // clear separation from the tracking-shot run line
    fence(b, -6.2, mz - 5.4, -6.2, mz + 5.4, 0.5);
    const sign = signMesh(signTex("signMushollaK", "MUSHOLLA", "AL-IKHLAS", "#eef0dc", "#1f5c3d", "#c2452e"), 2.6, 0.65);
    sign.position.set(-6.05, D0 + 2.15, mz - 2.6); sign.rotation.y = Math.PI / 2;
    root.add(sign);
    for (const s of [-1, 1]) b.add(boxGeo(V(-6.22, D0, mz - 2.6 + s * 1.25 - 0.06), V(-6.1, D0 + 2.1, mz - 2.6 + s * 1.25 + 0.06)), darkWoodM());
    const ring = new THREE.CylinderGeometry(0.85, 0.92, 0.95, 16, 1, true);
    b.add(ring, stoneM(), M4(WELL[0], D0 + 0.47, WELL[2]));
    const wwater = new THREE.CircleGeometry(0.76, 16); wwater.rotateX(-Math.PI / 2);
    b.add(wwater, lam("wellWaterK", () => ({ color: "#14425e" })), M4(WELL[0], D0 + 0.68, WELL[2]));
    for (const s of [-1, 1]) b.add(boxGeo(V(WELL[0] + s * 0.72 - 0.06, D0 + 0.9, WELL[2] - 0.06), V(WELL[0] + s * 0.72 + 0.06, D0 + 2.3, WELL[2] + 0.06)), woodM());
    b.add(beamBetween(V(WELL[0] - 0.72, D0 + 2.3, WELL[2]), V(WELL[0] + 0.72, D0 + 2.3, WELL[2]), 0.12), woodM());
    const wRoof = new THREE.ConeGeometry(1.25, 0.7, 4); wRoof.rotateY(Math.PI / 4);
    b.add(wRoof, lam("wellRoofK", () => ({ color: "#8a4a3a" })), M4(WELL[0], D0 + 2.65, WELL[2]));
    const hb = new THREE.CylinderGeometry(0.2, 0.16, 0.28, 12);
    b.add(hb, lam("bucketK", () => ({ color: "#7a5230" })), M4(WELL[0], D0 + 1.65, WELL[2]));
  }

  // ---- gapura (village gate) over the road ----
  {
    const pillarM = lam("gapuraK", () => ({ color: "#e8dcc0" })), trim = lam("gapuraTrimK", () => ({ color: "#c2452e" }));
    for (const s of [-1, 1]) {
      b.add(boxGeo(V(s * 4.35 - 0.45, D0, GAPURA_Z - 0.45), V(s * 4.35 + 0.45, D0 + 5.6, GAPURA_Z + 0.45), 2), pillarM);
      b.add(boxGeo(V(s * 4.35 - 0.6, D0 + 5.6, GAPURA_Z - 0.6), V(s * 4.35 + 0.6, D0 + 5.95, GAPURA_Z + 0.6)), trim);
      const cap = new THREE.ConeGeometry(0.85, 1.0, 4); cap.rotateY(Math.PI / 4);
      b.add(cap, trim, M4(s * 4.35, D0 + 6.45, GAPURA_Z));
    }
    b.add(boxGeo(V(-4.9, D0 + 4.9, GAPURA_Z - 0.28), V(4.9, D0 + 6.15, GAPURA_Z + 0.28), 2), pillarM);
    const sign = signMesh(signTex("signGapuraK", "SELAMAT DATANG", "DI KAMPUNG SEI ROTAN", "#f7ecd2", "#8c2f22", "#2f8a5a"), 7.6, 1.05);
    sign.position.set(0, D0 + 5.52, GAPURA_Z - 0.31); sign.rotation.y = Math.PI;
    root.add(sign);
  }

  // ---- electric poles + whole sagging cables; street lamps ----
  const poleZ = [-34, -16, 2, 20, 38, 56, 74];
  for (const z of poleZ) pole(b, 4.6, z);
  for (let i = 0; i + 1 < poleZ.length; i++)
    for (const dx of [-0.7, 0, 0.7])
      cable(root, V(4.6 + dx, D0 + 7.36, poleZ[i]), V(4.6 + dx, D0 + 7.36, poleZ[i + 1]), 0.85);
  for (const z of [-26, -8, 10, 28, 46, 64]) lamp(root, b, dyn, -4.4, z, 1);

  // ---- sawah: plots with rounded grassy pematang, genangan, swaying rice ----
  {
    const cols = 4, rows = 3;
    const pw = (SAWAH.x1 - SAWAH.x0) / cols, pd = (SAWAH.z1 - SAWAH.z0) / rows;
    const bundM = lam("bundK", () => ({ map: rep(grassHD(), 6, 1), bumpMap: rep(grassHD(), 6, 1), bumpScale: 0.5, color: "#8fbc68" }));
    const soilM = lam("sawahSoilK", () => ({ color: "#7a5c3e" }));
    b.add(groundQuad(SAWAH.x0 - 1.2, SAWAH.x1 + 1.2, SAWAH.z0 - 1.2, SAWAH.z1 + 1.2, D0 + 0.01, 20, 11), soilM);
    const genM = lam("genanganK", () => ({ map: dyn.genanganTex }));
    const tuftSpots: { x: number; z: number; s: number; rot: number; ripe: number }[] = [];
    for (let c = 0; c < cols; c++) for (let rr = 0; rr < rows; rr++) {
      const x0 = SAWAH.x0 + c * pw, z0 = SAWAH.z0 + rr * pd;
      const ripe = (c + rr * 2) % 3; // 0 green, 1 turning, 2 golden — varied maturity
      const gtex = dyn.genanganTex;
      const gp = groundQuad(x0 + 0.35, x0 + pw - 0.35, z0 + 0.35, z0 + pd - 0.35, D0 + 0.12, 3, 2);
      b.add(gp, genM);
      void gtex;
      for (let x = x0 + 0.8; x < x0 + pw - 0.6; x += 0.66)
        for (let z = z0 + 0.8; z < z0 + pd - 0.6; z += 0.66)
          tuftSpots.push({ x: x + (r() - 0.5) * 0.22, z: z + (r() - 0.5) * 0.22, s: 0.85 + r() * 0.4, rot: r() * 3.14, ripe });
    }
    // pematang: rounded grassy bunds (squashed cylinders) on every plot edge + corner spheres
    const bund = (x0: number, z0: number, x1: number, z1: number) => {
      const len = Math.hypot(x1 - x0, z1 - z0);
      const g = new THREE.CylinderGeometry(0.34, 0.4, len, 9, 1);
      const m = new THREE.Matrix4().compose(
        V((x0 + x1) / 2, D0 + 0.16, (z0 + z1) / 2),
        new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), V(x1 - x0, 0, z1 - z0).normalize()),
        V(1, 1, 0.72));
      b.add(g, bundM, m);
    };
    for (let c = 0; c <= cols; c++) bund(SAWAH.x0 + c * pw, SAWAH.z0 - 0.4, SAWAH.x0 + c * pw, SAWAH.z1 + 0.4);
    for (let rr = 0; rr <= rows; rr++) bund(SAWAH.x0 - 0.4, SAWAH.z0 + rr * pd, SAWAH.x1 + 0.4, SAWAH.z0 + rr * pd);
    // rice tufts: one InstancedMesh, vertex-shader sway (padi bergoyang)
    const tuftGeo = (() => {
      const p1 = new THREE.PlaneGeometry(0.85, 1.08); p1.translate(0, 0.54, 0);
      const p2 = p1.clone(); p2.rotateY(Math.PI / 2);
      return mergeGeometries([p1.toNonIndexed(), p2.toNonIndexed()], false);
    })();
    const riceMats = [
      lam("riceGreenK", () => ({ map: riceTex("riceGreenK", "#4da843", "#b8dd5e"), alphaTest: 0.42, side: THREE.DoubleSide, color: "#eaf2d8", emissive: "#2a4a22" })),
      lam("riceTurnK", () => ({ map: riceTex("riceTurnK", "#9fbe3e", "#f6e082"), alphaTest: 0.42, side: THREE.DoubleSide, color: "#f7f0d0", emissive: "#4a4218" })),
      lam("riceGoldK", () => ({ map: riceTex("riceGoldK", "#e0ae2e", "#ffdf6b"), alphaTest: 0.42, side: THREE.DoubleSide, color: "#fdf6da", emissive: "#5a4714" })),
    ];
    for (let ripe = 0; ripe < 3; ripe++) {
      const spots = tuftSpots.filter((s) => s.ripe === ripe);
      const mat = riceMats[ripe].clone() as THREE.MeshLambertMaterial;
      mat.onBeforeCompile = (sh) => {
        sh.uniforms.uSway = dyn.swayU;
        sh.vertexShader = "uniform float uSway;\n" + sh.vertexShader.replace(
          "#include <begin_vertex>",
          `#include <begin_vertex>
           #ifdef USE_INSTANCING
             vec4 iwp = instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0);
             float swayPh = uSway * 1.7 + iwp.x * 0.35 + iwp.z * 0.22;
             transformed.x += sin(swayPh) * 0.055 * pow(clamp(position.y / 0.92, 0.0, 1.0), 1.5);
             transformed.z += cos(swayPh * 0.83) * 0.035 * pow(clamp(position.y / 0.92, 0.0, 1.0), 1.5);
           #endif`);
      };
      mat.customProgramCacheKey = () => "riceSway";
      const inst = new THREE.InstancedMesh(tuftGeo, mat, spots.length);
      const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = V(0, 1, 0);
      spots.forEach((s, i) => {
        q.setFromAxisAngle(up, s.rot);
        inst.setMatrixAt(i, m4.compose(V(s.x, D0 + 0.05, s.z), q, V(s.s, s.s, s.s)));
      });
      inst.castShadow = false; inst.receiveShadow = true; inst.frustumCulled = false; inst.layers.set(NOINK);
      root.add(inst);
    }
    // saung (field hut) at the sawah corner: posts, platform, thatch roof
    const sx = SAWAH.x0 + pw * 2 + 0.4, sz = SAWAH.z0 + pd - 0.4;
    for (const [dx, dz] of [[-0.9, -0.9], [0.9, -0.9], [-0.9, 0.9], [0.9, 0.9]] as const)
      b.add(new THREE.CylinderGeometry(0.06, 0.07, 2.1, 7).translate(0, 1.05, 0), darkWoodM(), M4(sx + dx, D0, sz + dz));
    b.add(boxGeo(V(sx - 1.15, D0 + 1.05, sz - 1.15), V(sx + 1.15, D0 + 1.18, sz + 1.15), 2), woodM());
    const thatch = new THREE.ConeGeometry(2.0, 1.1, 4); thatch.rotateY(Math.PI / 4);
    b.add(thatch, lam("thatchK", () => ({ color: "#c9a85c" })), M4(sx, D0 + 2.65, sz));
    // scarecrow (orang-orangan sawah) — ronde 3 digeser masuk frame shot 3
    const scx = 26.5, scz = 8.5;
    b.add(new THREE.CylinderGeometry(0.045, 0.055, 2.0, 7).translate(0, 1.0, 0), darkWoodM(), M4(scx, D0, scz));
    b.add(beamBetween(V(scx - 0.75, D0 + 1.62, scz), V(scx + 0.75, D0 + 1.62, scz), 0.06), darkWoodM());
    b.add(boxGeo(V(scx - 0.34, D0 + 0.95, scz - 0.1), V(scx + 0.34, D0 + 1.72, scz + 0.1)), lam("scareShirtK", () => ({ color: "#c2452e" })));
    b.add(new THREE.SphereGeometry(0.24, 12, 9), lam("scareHeadK", () => ({ color: "#e8d9a8" })), M4(scx, D0 + 1.95, scz));
    const hat = new THREE.ConeGeometry(0.52, 0.3, 14);
    b.add(hat, lam("thatchK", () => ({ color: "#c9a85c" })), M4(scx, D0 + 2.18, scz));
  }

  // ---- irrigation channel: grass banks + truly flowing water + footbridges ----
  {
    const cx = (CHANNEL.x0 + CHANNEL.x1) / 2;
    b.add(boxGeo(V(CHANNEL.x0 - 0.5, D0 - 0.55, CHANNEL.z0), V(CHANNEL.x1 + 0.5, D0 - 0.42, CHANNEL.z1)), dirtM);
    for (const s of [-1, 1]) {
      const bx = cx + s * 0.85;
      const g = new THREE.CylinderGeometry(0.34, 0.42, CHANNEL.z1 - CHANNEL.z0, 9, 1);
      const m = new THREE.Matrix4().compose(V(bx, D0 + 0.1, (CHANNEL.z0 + CHANNEL.z1) / 2),
        new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), V(0, 0, 1)), V(1, 1, 0.72));
      b.add(g, lam("bundK", () => ({ map: rep(grassHD(), 6, 1), bumpMap: rep(grassHD(), 6, 1), bumpScale: 0.5, color: "#8fbc68" })), m);
    }
    const flowMat = new THREE.ShaderMaterial({
      uniforms: { uTime: dyn.flowU },
      vertexShader: `varying vec3 vWP; void main(){ vec4 wp = modelMatrix * vec4(position, 1.0); vWP = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp; }`,
      fragmentShader: `uniform float uTime; varying vec3 vWP;
        void main(){
          float z = vWP.z, x = vWP.x;
          float band = sin(z * 2.6 + uTime * 3.2 + sin(x * 9.0) * 0.7) * 0.5 + 0.5;
          float band2 = sin(z * 5.3 + uTime * 4.6 + x * 14.0) * 0.5 + 0.5;
          vec3 deep = vec3(0.10, 0.42, 0.58), crest = vec3(0.62, 0.90, 0.96);
          vec3 c = mix(deep, crest, band * 0.45 + band2 * band2 * 0.4);
          float edge = smoothstep(0.62, 0.2, abs(x - ${(cx).toFixed(2)}));
          c = mix(vec3(0.16, 0.38, 0.44), c, edge);
          gl_FragColor = vec4(c, 1.0);
        }`,
    });
    const flow = new THREE.Mesh(groundQuad(CHANNEL.x0, CHANNEL.x1, CHANNEL.z0, CHANNEL.z1, D0 - 0.18, 1, 1), flowMat);
    flow.receiveShadow = true;
    root.add(flow);
    for (const fz of [12, -2, 24]) { // plank footbridges over the channel
      for (let i = 0; i < 4; i++)
        b.add(boxGeo(V(CHANNEL.x0 - 0.7, D0 + 0.28, fz - 0.66 + i * 0.36), V(CHANNEL.x1 + 0.7, D0 + 0.36, fz - 0.34 + i * 0.36), 1), woodM());
      for (const s of [-1, 1]) b.add(beamBetween(V(CHANNEL.x0 - 0.6, D0 + 0.85, fz + s * 0.72), V(CHANNEL.x1 + 0.6, D0 + 0.85, fz + s * 0.72), 0.06), darkWoodM());
    }
  }

  // ---- foreground sawah ronde 3: saluran dekat beriak mengalir + petak padi dekat +
  // pematang diagonal berbunga, mengisi foreground shot 3 (dulu bidang hijau terblur) ----
  {
    const r3 = rng(777001);
    const bundM3 = lam("bundK", () => ({ map: rep(grassHD(), 6, 1), bumpMap: rep(grassHD(), 6, 1), bumpScale: 0.5, color: "#8fbc68" }));
    const bund3 = (x0: number, z0: number, x1: number, z1: number, rad = 0.34) => {
      const len = Math.hypot(x1 - x0, z1 - z0);
      const g = new THREE.CylinderGeometry(rad, rad * 1.18, len, 9, 1);
      const m = new THREE.Matrix4().compose(
        V((x0 + x1) / 2, D0 + 0.16, (z0 + z1) / 2),
        new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), V(x1 - x0, 0, z1 - z0).normalize()),
        V(1, 1, 0.72));
      b.add(g, bundM3, m);
    };
    // saluran dekat (parit) mengalir ke barat menuju saluran utama: air beriak sungguhan
    const dz = -11.8;
    b.add(boxGeo(V(8.8, D0 - 0.55, dz - 0.85), V(26.2, D0 - 0.4, dz + 0.85)), dirtM);
    bund3(8.8, dz - 0.85, 26.2, dz - 0.85, 0.3);
    bund3(8.8, dz + 0.85, 26.2, dz + 0.85, 0.3);
    const ditchMat = new THREE.ShaderMaterial({
      uniforms: { uTime: dyn.flowU },
      vertexShader: `varying vec3 vWP; void main(){ vec4 wp = modelMatrix * vec4(position, 1.0); vWP = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp; }`,
      fragmentShader: `uniform float uTime; varying vec3 vWP;
        void main(){
          float x = vWP.x, z = vWP.z;
          float band = sin(x * 2.9 + uTime * 3.4 + sin(z * 11.0) * 0.7) * 0.5 + 0.5;
          float band2 = sin(x * 5.8 + uTime * 4.9 + z * 16.0) * 0.5 + 0.5;
          vec3 deep = vec3(0.10, 0.44, 0.60), crest = vec3(0.66, 0.92, 0.97);
          vec3 c = mix(deep, crest, band * 0.5 + band2 * band2 * 0.42);
          float edge = smoothstep(0.58, 0.18, abs(z - (${dz.toFixed(2)})));
          c = mix(vec3(0.16, 0.40, 0.46), c, edge);
          gl_FragColor = vec4(c, 1.0);
        }`,
    });
    const ditch = new THREE.Mesh(groundQuad(8.8, 26.2, dz - 0.58, dz + 0.58, D0 - 0.16, 1, 1), ditchMat);
    ditch.receiveShadow = true;
    root.add(ditch);
    // jembatan papan kecil menyeberangi parit di foreground
    for (let i = 0; i < 4; i++)
      b.add(boxGeo(V(12.9 + i * 0.36, D0 + 0.3, dz - 1.15), V(13.22 + i * 0.36, D0 + 0.38, dz + 1.15), 1), woodM());
    // petak padi dekat: genangan + rumpun padi emas bergoyang di antara parit dan sawah
    b.add(groundQuad(10.4, 25.2, -10.3, -6.7, D0 + 0.1, 3, 1.2), lam("genanganK", () => ({ map: dyn.genanganTex })));
    const tuftGeo3 = (() => {
      const p1 = new THREE.PlaneGeometry(0.9, 1.14); p1.translate(0, 0.57, 0);
      const p2 = p1.clone(); p2.rotateY(Math.PI / 2);
      return mergeGeometries([p1.toNonIndexed(), p2.toNonIndexed()], false);
    })();
    const riceM3 = new THREE.MeshLambertMaterial({ map: riceTex("riceGoldK", "#e0ae2e", "#ffdf6b"),
      alphaTest: 0.42, side: THREE.DoubleSide, color: "#fdf6da", emissive: "#5a4714" });
    riceM3.onBeforeCompile = (sh) => {
      sh.uniforms.uSway = dyn.swayU;
      sh.vertexShader = "uniform float uSway;\n" + sh.vertexShader.replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>
         #ifdef USE_INSTANCING
           vec4 iwp = instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0);
           float swayPh = uSway * 1.7 + iwp.x * 0.35 + iwp.z * 0.22;
           transformed.x += sin(swayPh) * 0.055 * pow(clamp(position.y / 0.92, 0.0, 1.0), 1.5);
           transformed.z += cos(swayPh * 0.83) * 0.035 * pow(clamp(position.y / 0.92, 0.0, 1.0), 1.5);
         #endif`);
    };
    riceM3.customProgramCacheKey = () => "riceSway";
    const riceSpots: { x: number; z: number; s: number; rot: number }[] = [];
    for (let x = 11; x < 24.8; x += 0.62)
      for (let z = -9.9; z < -7.1; z += 0.62) {
        // kosongkan jalur pematang diagonal supaya bund terbaca melintasi petak
        const bundZ = -6.9 - 3.3 * ((x - 10) / 15);
        if (Math.abs(z - bundZ) < 0.55) continue;
        if (Math.hypot(x - 17.5, z + 8.55) < 0.9) continue; // ruang anak di pematang
        riceSpots.push({ x: x + (r3() - 0.5) * 0.2, z: z + (r3() - 0.5) * 0.2, s: 0.8 + r3() * 0.32, rot: r3() * 3.14 });
      }
    const riceI3 = new THREE.InstancedMesh(tuftGeo3, riceM3, riceSpots.length);
    {
      const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = V(0, 1, 0);
      riceSpots.forEach((s, i) => {
        q.setFromAxisAngle(up, s.rot);
        riceI3.setMatrixAt(i, m4.compose(V(s.x, D0 + 0.04, s.z), q, V(s.s, s.s, s.s)));
      });
    }
    riceI3.receiveShadow = true; riceI3.frustumCulled = false; riceI3.layers.set(NOINK);
    root.add(riceI3);
    // pematang diagonal dekat kamera + bunga aksen di atasnya (Blossom Ink Lines)
    bund3(10, -6.9, 25, -10.2, 0.37);
    bund3(10.4, -10.3, 25.2, -10.3, 0.32);
    const fCols = ["#e2453c", "#f2b63c", "#e87ab0", "#f7f1e1", "#c25a7a", "#f08a2c"];
    const fSpots: { x: number; y: number; z: number; c: string }[] = [];
    for (let i = 0; i < 34; i++) {
      const u = r3(), x = 10.4 + u * 14.2, z = -6.9 - 3.3 * ((x - 10) / 15) + (r3() - 0.5) * 0.3;
      fSpots.push({ x, y: D0 + 0.36, z, c: fCols[i % fCols.length] });
    }
    for (let i = 0; i < 18; i++) // bunga di tepi parit
      fSpots.push({ x: 9.6 + r3() * 15.6, y: D0 + 0.3, z: dz + 0.85 + (r3() - 0.5) * 0.25, c: fCols[(i + 3) % fCols.length] });
    for (let i = 0; i < 44; i++) // bunga tebing utara foreground shot jembatan
      fSpots.push({ x: -11.5 + r3() * 6.5, y: D0, z: -35 + r3() * 8.5, c: fCols[(i + 1) % fCols.length] });
    const stemI3 = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.018, 0.022, 0.46, 5).translate(0, 0.23, 0),
      lam("flowerStemK", () => ({ color: "#3f8a3c" })), fSpots.length);
    const headI3 = new THREE.InstancedMesh(new THREE.SphereGeometry(0.095, 9, 7),
      new THREE.MeshLambertMaterial({ color: "#ffffff" }), fSpots.length);
    {
      const m4 = new THREE.Matrix4(), col = new THREE.Color();
      fSpots.forEach((s, i) => {
        stemI3.setMatrixAt(i, m4.makeTranslation(s.x, s.y, s.z));
        headI3.setMatrixAt(i, m4.compose(V(s.x, s.y + 0.5, s.z), new THREE.Quaternion(), V(1, 0.82, 1)));
        headI3.setColorAt(i, col.set(s.c));
      });
    }
    stemI3.frustumCulled = headI3.frustumCulled = false;
    root.add(stemI3, headI3);
  }

  // ---- tumbuhan TreeGen + Sei Rotan (perintah pengguna ronde 2) ----
  // TreeGen GLB asli: kelapa kartun (flat/toon + LOD), mangga, sukun, pisang.
  // Sei Rotan GLB asli: pisang desa tetap. Bangun ulang setia Sei Rotan:
  // semak berbunga, rumpun bambu (bambu_nyata.py), rumput fur, tutupan bukit.
  const veg = (name: string) => kit["veg:" + name];
  const contactSpots: { x: number; z: number; s: number }[] = [];
  if (veg("kelapa") && veg("kelapa-lod")) {
    prepVeg(veg("kelapa"), { swayAmp: 0.16, swayRef: 11, lift: 0.45, leafBoost: [0.34, 0.54, 0.34] }); // ronde 5: daun hijau jenuh, tidak pucat mint tanpa outline
    prepVeg(veg("kelapa-lod"), { swayAmp: 0.16, swayRef: 11, lift: 0.45, leafBoost: [0.34, 0.54, 0.34] });
    const palmSpots: [number, number, number][] = [
      [-6.8, -18, 8.5], [6.9, -26, 9.5], [-7.0, 4, 8], [6.9, 45.5, 9], [-7.4, 48, 8.5], [7.0, 58, 9.5],
      [12, -34, 10], [-13, -36, 9], [16, 30, 8.5], [34, 29.5, 9.5], [52, -9.5, 10], [68, 29, 9],
      [-16, 36, 8], [13.5, 68, 9], [-14, 70, 8.5], [24, -36.5, 9],
    ];
    const hero: THREE.Matrix4[] = [], lod: THREE.Matrix4[] = [];
    palmSpots.forEach(([x, z, h], i) => {
      const sc = h / 12.36, lean = (0.02 + r() * 0.045) * (x < 0 ? 1 : -1);
      (i % 4 === 0 ? hero : lod).push(place(x, D0 - 0.05, z, sc, r() * 6.28, lean));
      contactSpots.push({ x, z, s: 1.6 * sc + 0.7 });
    });
    instanceVeg(root, veg("kelapa"), hero);
    instanceVeg(root, veg("kelapa-lod"), lod);
  }
  // pohon latar rindang TreeGen (pengganti lolipop mint): mangga + sukun LOD, hero dekat kamera
  const treeSpots: { x: number; z: number; s: number; kind: number }[] = [];
  for (let i = 0; i < 130; i++) {
    const x = (r() - 0.5) * 320, z = -36 + r() * 200;
    if (Math.abs(x) < 16.5 || (x > SAWAH.x0 - 4 && x < SAWAH.x1 + 5 && z > SAWAH.z0 - 4 && z < SAWAH.z1 + 4)) continue;
    if (z > RIVER.z0 - 5 && z < RIVER.z1 + 5) continue;
    if (x > 4 && x < 46 && z > -50 && z < -6) continue; // koridor shot sawah
    treeSpots.push({ x, z, s: 0.52 + r() * 0.34, kind: i % 3 });
  }
  const treeKinds = ["mangga-lod", "mangga2-lod", "sukun-lod"];
  treeKinds.forEach((kind, k) => {
    if (!veg(kind)) return;
    // ronde 3: daun mangga/sukun diterangkan seimbang kelapa (warna cerah paten)
    prepVeg(veg(kind), { swayAmp: 0.07, swayRef: 8, lift: 0.6, leafBoost: [1.5, 1.85, 1.2] }); // ronde 5: tanpa outline boost+lift lama membuat daun pucat mint
    instanceVeg(root, veg(kind),
      treeSpots.filter((t) => t.kind === k).map((t) => place(t.x, D0 - 0.05, t.z, t.s, r() * 6.28)));
  });
  treeSpots.forEach((t) => contactSpots.push({ x: t.x, z: t.z, s: 3.4 * t.s }));
  if (veg("mangga-hero")) {
    prepVeg(veg("mangga-hero"), { swayAmp: 0.07, swayRef: 8, lift: 0.6, leafBoost: [1.5, 1.85, 1.2] });
    const heroSpots: [number, number, number][] = [[-17, 40, 0.8], [18, -33, 0.75], [-18, -30, 0.85], [15, 63, 0.7]];
    instanceVeg(root, veg("mangga-hero"), heroSpots.map(([x, z, s]) => place(x, D0 - 0.05, z, s, r() * 6.28)));
    heroSpots.forEach(([x, z, s]) => contactSpots.push({ x, z, s: 3.4 * s }));
  }
  // pisang: Sei Rotan GLB asli (hero dekat rumah/sungai) + TreeGen (variasi latar)
  if (veg("pisang-seirotan")) {
    prepVeg(veg("pisang-seirotan"), { swayAmp: 0.05, swayRef: 4.5, lift: 0.55, leafBoost: [0.85, 1.05, 0.8] });
    const spots: [number, number, number][] = [[-6.6, 24, 0.95], [6.8, 18, 0.9], [-7.2, -8, 1.0], [13, -37.5, 0.95], [-15, 58, 0.9]];
    instanceVeg(root, veg("pisang-seirotan"), spots.map(([x, z, s]) => place(x, D0 - 0.03, z, s, r() * 6.28)));
    spots.forEach(([x, z]) => contactSpots.push({ x, z, s: 1.7 }));
  }
  if (veg("pisang-treegen-lod")) {
    prepVeg(veg("pisang-treegen-lod"), { swayAmp: 0.05, swayRef: 4, lift: 0.55, tint: new THREE.Color(0.30, 1.05, 0.28) });
    const spots: [number, number, number][] = [[7.0, -16, 0.95], [-6.9, 62, 0.9], [20, 31, 0.9], [-20, -38, 1.0]];
    instanceVeg(root, veg("pisang-treegen-lod"), spots.map(([x, z, s]) => place(x, D0 - 0.03, z, s, r() * 6.28)));
    spots.forEach(([x, z]) => contactSpots.push({ x, z, s: 1.6 }));
  }
  // semak Sei Rotan (bangun ulang): gumpalan daun hijau segar + bunga blossom di atasnya
  {
    const bushSpots: { x: number; z: number; s: number }[] = [];
    for (let i = 0; i < 46; i++) {
      const side = r() < 0.5 ? -1 : 1, x = side * (5.5 + r() * 1.3), z = -32 + r() * 108;
      if (Math.abs(z - 32) < 5.2 && side > 0) continue; // depan warung bersih
      if (side > 0 && z > CHANNEL.z0 && z < CHANNEL.z1 && x > CHANNEL.x0 - 0.8) continue;
      bushSpots.push({ x, z, s: 0.75 + r() * 0.55 });
    }
    const blobGeo = new THREE.IcosahedronGeometry(0.62, 1);
    const pos = blobGeo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) { // displacement paten: permukaan semak tidak mulus bola
      const n = 1 + 0.16 * Math.sin(pos.getX(i) * 9.1) * Math.cos(pos.getY(i) * 7.3 + pos.getZ(i) * 5.7);
      pos.setXYZ(i, pos.getX(i) * n, pos.getY(i) * n * 0.78, pos.getZ(i) * n);
    }
    blobGeo.computeVertexNormals();
    const bushM = twoTone(new THREE.MeshLambertMaterial({ color: "#ffffff" }), 0.8);
    const bushI = new THREE.InstancedMesh(blobGeo, bushM, bushSpots.length * 3);
    const blossomI = new THREE.InstancedMesh(new THREE.SphereGeometry(0.07, 8, 6),
      new THREE.MeshLambertMaterial({ color: "#ffffff" }), bushSpots.length * 7);
    const m4 = new THREE.Matrix4(), col = new THREE.Color();
    const greens = ["#3f9e3c", "#54b84a", "#2f8a3e", "#67c455"];
    const blossomCols = ["#f28bb4", "#ffffff", "#e2453c", "#f2b63c"];
    let bi = 0, fi = 0;
    for (const bs of bushSpots) {
      for (let k = 0; k < 3; k++) {
        const ox = (r() - 0.5) * 0.7 * bs.s, oz = (r() - 0.5) * 0.7 * bs.s, sc = bs.s * (0.75 + r() * 0.45);
        bushI.setMatrixAt(bi, m4.compose(V(bs.x + ox, D0 + 0.34 * sc, bs.z + oz),
          new THREE.Quaternion().setFromEuler(new THREE.Euler(0, r() * 6.28, 0)), V(sc, sc, sc)));
        bushI.setColorAt(bi, col.set(greens[Math.floor(r() * greens.length)]));
        bi++;
      }
      for (let k = 0; k < 7; k++) {
        const a = r() * 6.28, rad = r() * 0.55 * bs.s;
        blossomI.setMatrixAt(fi, m4.makeTranslation(bs.x + Math.cos(a) * rad, D0 + (0.62 + r() * 0.3) * bs.s, bs.z + Math.sin(a) * rad));
        blossomI.setColorAt(fi, col.set(blossomCols[Math.floor(r() * blossomCols.length)]));
        fi++;
      }
      contactSpots.push({ x: bs.x, z: bs.z, s: 0.95 * bs.s });
    }
    bushI.castShadow = true; bushI.receiveShadow = true;
    bushI.frustumCulled = blossomI.frustumCulled = false;
    root.add(bushI, blossomI);
  }
  // rumpun bambu Sei Rotan (bangun ulang setia bambu_nyata.py: ruas hijau, buku krem, daun runcing)
  {
    const clumps: [number, number][] = [[-9, -38.5], [11, -38], [-8.5, 21], [72, 14], [-6.4, 70], [6.6, -33]];
    const culms: { x: number; z: number; h: number; lean: number; yaw: number }[] = [];
    for (const [cx, cz] of clumps)
      for (let i = 0; i < 11; i++)
        culms.push({ x: cx + (r() - 0.5) * 1.7, z: cz + (r() - 0.5) * 1.7, h: 3.6 + r() * 2.2, lean: (r() - 0.5) * 0.14, yaw: r() * 6.28 });
    const culmTex = ctex("bambuK", 64, 256, (g) => {
      g.fillStyle = "#7fae3e"; g.fillRect(0, 0, 64, 256);           // ruas muda Sei Rotan
      g.fillStyle = "rgba(160,170,70,0.55)"; g.fillRect(0, 0, 64, 60); // ruas tua kekuningan
      g.fillStyle = "#d8cf9e"; g.fillRect(0, 118, 64, 10); g.fillRect(0, 246, 64, 10); // buku krem
      g.fillStyle = "rgba(255,255,240,0.35)"; g.fillRect(10, 0, 9, 256);
    });
    culmTex.wrapS = culmTex.wrapT = THREE.RepeatWrapping;
    const culmM = twoTone(new THREE.MeshLambertMaterial({ map: culmTex }), 0.85);
    const culmI = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.038, 0.05, 1, 7).translate(0, 0.5, 0), culmM, culms.length);
    const leafTex = ctex("bambuDaunK", 256, 128, (g, rr) => {
      g.clearRect(0, 0, 256, 128);
      for (let i = 0; i < 30; i++) {
        const x = 10 + rr() * 220, y = 14 + rr() * 100, len = 34 + rr() * 46, a = (rr() - 0.5) * 1.5;
        g.strokeStyle = rr() < 0.5 ? "#3f9e2e" : "#57b83e"; g.lineWidth = 5; g.lineCap = "round";
        g.beginPath(); g.moveTo(x, y);
        g.quadraticCurveTo(x + Math.cos(a) * len * 0.6, y + Math.sin(a) * len * 0.6 + 7, x + Math.cos(a) * len, y + Math.sin(a) * len + 16);
        g.stroke();
      }
    });
    const leafM = twoTone(new THREE.MeshLambertMaterial({ map: leafTex, alphaTest: 0.42, side: THREE.DoubleSide, color: "#e4f2d2" }), 0.85);
    const leafGeo = (() => {
      const p1 = new THREE.PlaneGeometry(1.7, 0.85); p1.translate(0, 0.3, 0);
      const p2 = p1.clone(); p2.rotateY(Math.PI / 2);
      return mergeGeometries([p1.toNonIndexed(), p2.toNonIndexed()], false);
    })();
    const leafI = new THREE.InstancedMesh(leafGeo, leafM, culms.length * 2);
    const m4 = new THREE.Matrix4();
    culms.forEach((c, i) => {
      const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(c.lean, c.yaw, c.lean * 0.6, "YXZ"));
      culmI.setMatrixAt(i, m4.compose(V(c.x, D0 - 0.03, c.z), q, V(1, c.h, 1)));
      for (let k = 0; k < 2; k++) {
        const u = 0.68 + k * 0.3;
        leafI.setMatrixAt(i * 2 + k, m4.compose(
          V(c.x + Math.sin(c.lean) * c.h * u, D0 + c.h * u, c.z),
          new THREE.Quaternion().setFromEuler(new THREE.Euler(0, c.yaw + k * 1.7, 0)), V(1, 1, 1)));
      }
    });
    culmI.castShadow = true; leafI.castShadow = true;
    culmI.frustumCulled = leafI.frustumCulled = false;
    root.add(culmI, leafI);
    clumps.forEach(([x, z]) => contactSpots.push({ x, z, s: 1.5 }));
  }
  // rumput fur paten: rumpun rumput alpha bergoyang di tepi jalan + halaman (fur shader adaptation)
  {
    const tuftTex = ctex("rumputFurK", 128, 128, (g, rr) => {
      g.clearRect(0, 0, 128, 128);
      for (let i = 0; i < 52; i++) {
        const x = 12 + rr() * 104, bend = (rr() - 0.5) * 44, top = 8 + rr() * 44;
        g.strokeStyle = ["#4da843", "#67c455", "#3f9e3c", "#86cc5e"][Math.floor(rr() * 4)];
        g.lineWidth = 3.4; g.lineCap = "round";
        g.beginPath(); g.moveTo(x, 128);
        g.quadraticCurveTo(x + bend * 0.3, 78, x + bend, top); g.stroke();
      }
    });
    const tuftM = twoTone(new THREE.MeshLambertMaterial({ map: tuftTex, alphaTest: 0.4, side: THREE.DoubleSide, color: "#cfe8b8" }), 0.9);
    const prev = tuftM.onBeforeCompile;
    tuftM.onBeforeCompile = (sh, renderer) => {
      prev?.(sh, renderer);
      sh.uniforms.uWind = WIND_U;
      sh.vertexShader = "uniform float uWind;\n" + sh.vertexShader.replace("#include <begin_vertex>",
        `#include <begin_vertex>
         #ifdef USE_INSTANCING
           float ph2 = instanceMatrix[3][0] * 0.8 + instanceMatrix[3][2] * 1.1;
           transformed.x += sin(uWind * 1.9 + ph2) * 0.045 * pow(clamp(position.y / 0.5, 0.0, 1.0), 2.0);
         #endif`);
    };
    tuftM.customProgramCacheKey = () => "rumputFur";
    const tuftGeo = (() => {
      const p1 = new THREE.PlaneGeometry(0.62, 0.5); p1.translate(0, 0.25, 0);
      const p2 = p1.clone(); p2.rotateY(Math.PI / 2);
      return mergeGeometries([p1.toNonIndexed(), p2.toNonIndexed()], false);
    })();
    const spots: { x: number; z: number; s: number }[] = [];
    for (let i = 0; i < 340; i++) { // foreground shot sawah + tepi saluran (frame ramai)
      const x = 3.8 + r() * 15, z = -34 + r() * 30;
      if (x > CHANNEL.x0 - 0.7 && x < CHANNEL.x1 + 0.7) continue;
      spots.push({ x, z, s: 0.55 + r() * 0.7 });
    }
    for (let i = 0; i < 520; i++) {
      const side = r() < 0.5 ? -1 : 1, x = side * (4.15 + r() * 3.4), z = -36 + r() * 116;
      if (side > 0 && z > CHANNEL.z0 && z < CHANNEL.z1 && x > CHANNEL.x0 - 0.7) continue;
      if (side > 0 && Math.abs(z - 32) < 4) continue;
      spots.push({ x, z, s: 0.42 + r() * 0.5 });
    }
    const tuftI = new THREE.InstancedMesh(tuftGeo, tuftM, spots.length);
    const m4 = new THREE.Matrix4();
    spots.forEach((sp, i) => tuftI.setMatrixAt(i, m4.compose(V(sp.x, D0, sp.z),
      new THREE.Quaternion().setFromEuler(new THREE.Euler(0, r() * 3.14, 0)), V(sp.s, sp.s, sp.s))));
    tuftI.receiveShadow = true; tuftI.frustumCulled = false; tuftI.layers.set(NOINK);
    root.add(tuftI);
  }
  // contact shadow paten: cakram bayangan lembut di kaki pohon/semak (AO adaptation)
  {
    const discI = new THREE.InstancedMesh(new THREE.CircleGeometry(1, 20).rotateX(-Math.PI / 2),
      new THREE.MeshBasicMaterial({ map: glowTex(), color: "#1d3319", transparent: true, opacity: 0.34, depthWrite: false }),
      contactSpots.length);
    const m4 = new THREE.Matrix4();
    contactSpots.forEach((c, i) => discI.setMatrixAt(i, m4.compose(V(c.x, D0 + 0.045, c.z),
      new THREE.Quaternion(), V(c.s, 1, c.s))));
    discI.renderOrder = 0.5; discI.frustumCulled = false; discI.layers.set(NOINK);
    root.add(discI);
  }
  // flowers: instanced stems + coloured heads in yards, verges and on bunds
  {
    const spots: { x: number; y: number; z: number; c: string }[] = [];
    const cols = ["#e2453c", "#f2b63c", "#e87ab0", "#f7f1e1", "#c25a7a", "#f08a2c"];
    for (let i = 0; i < 260; i++) {
      const side = r() < 0.5 ? -1 : 1;
      const x = side * (4.3 + r() * 2.6), z = -34 + r() * 112;
      if (side > 0 && z > CHANNEL.z0 && z < CHANNEL.z1 && x > CHANNEL.x0 - 0.6) continue;
      if (side > 0 && Math.abs(z - 32) < 4.2) continue;
      spots.push({ x, y: D0, z, c: cols[i % cols.length] });
    }
    for (let i = 0; i < 90; i++) { // on the sawah bunds
      const c = Math.floor(r() * 5), x = SAWAH.x0 + c * ((SAWAH.x1 - SAWAH.x0) / 4) + (r() - 0.5) * 0.4;
      spots.push({ x, y: D0 + 0.34, z: SAWAH.z0 + r() * (SAWAH.z1 - SAWAH.z0), c: cols[(i + 2) % cols.length] });
    }
    const stemI = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.016, 0.02, 0.42, 5).translate(0, 0.21, 0),
      lam("flowerStemK", () => ({ color: "#3f8a3c" })), spots.length);
    const headI = new THREE.InstancedMesh(new THREE.SphereGeometry(0.085, 9, 7),
      new THREE.MeshLambertMaterial({ color: "#ffffff" }), spots.length);
    const m4 = new THREE.Matrix4(), col = new THREE.Color();
    spots.forEach((s, i) => {
      stemI.setMatrixAt(i, m4.makeTranslation(s.x, s.y, s.z));
      headI.setMatrixAt(i, m4.compose(V(s.x, s.y + 0.46, s.z), new THREE.Quaternion(), V(1, 0.82, 1)));
      headI.setColorAt(i, col.set(s.c));
    });
    stemI.frustumCulled = headI.frustumCulled = false;
    root.add(stemI, headI);
  }

  // ---- hills + far volcano: tutupan pohon TreeGen/Sei Rotan, bukan kubah polos ----
  const hill = new THREE.SphereGeometry(1, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2);
  const hm = [lam("hillA", () => ({ color: "#2a6b40", fog: false })), lam("hillB", () => ({ color: "#256138", fog: false })), lam("hillC", () => ({ color: "#30754a", fog: false }))];
  const hillDefs = [[-185, 165, 135, 32, 95], [25, 235, 190, 38, 115], [245, 95, 135, 30, 100], [-245, -45, 145, 29, 110],
    [225, -195, 165, 34, 105], [-145, -215, 175, 31, 110]] as const;
  hillDefs.forEach(([x, z, sx, sy, sz], i) =>
    b.add(hill, hm[i % 3], new THREE.Matrix4().compose(V(x, D0 - 2, z), new THREE.Quaternion(), V(sx, sy, sz))));
  const volcano = new THREE.ConeGeometry(95, 88, 36, 1);
  b.add(volcano, lam("volcanoK", () => ({ color: "#265e3c", fog: false })), M4(160, D0 + 42, 255));
  const vCap = new THREE.ConeGeometry(27, 25, 36, 1);
  b.add(vCap, lam("volcanoCapK", () => ({ color: "#9db8a8", fog: false })), M4(160, D0 + 73, 255));
  {
    // kanopi instanced di permukaan bukit + lereng bawah gunung (warna Sei Rotan/TreeGen).
    // Ronde 3: variasi ukuran/rotasi/nada jauh lebih acak + dua varian geometri gumpalan
    // + pohon individual (mangga/sukun/kelapa LOD) di lereng bawah supaya tidak pola berulang.
    const r3 = rng(555013);
    const canopy: { x: number; y: number; z: number; s: number; v: number }[] = [];
    for (const [hx, hz, sx, sy, sz] of hillDefs)
      for (let i = 0; i < 430; i++) {
        const a = r3() * Math.PI * 2, u = Math.sqrt(r3()) * 0.94;
        const x = hx + Math.cos(a) * u * sx, z = hz + Math.sin(a) * u * sz;
        const y = D0 - 2 + sy * Math.sqrt(Math.max(0, 1 - u * u));
        // gumpalan besar jarang + kecil rapat, ukuran tidak seragam
        const s = r3() < 0.16 ? 4.6 + r3() * 3.4 : 1.7 + r3() * 2.9;
        canopy.push({ x, y: y - 0.4 - s * 0.12, z, s, v: r3() < 0.5 ? 0 : 1 });
      }
    for (let i = 0; i < 430; i++) { // lereng gunung di bawah cap
      const a = r3() * Math.PI * 2, u = 0.34 + r3() * 0.62;
      const rad = 95 * u, y = D0 + 42 + 44 - 88 * u;
      const s = r3() < 0.16 ? 4.2 + r3() * 3.0 : 1.6 + r3() * 2.6;
      canopy.push({ x: 160 + Math.cos(a) * rad, y: y - 0.5 - s * 0.12, z: 255 + Math.sin(a) * rad, s, v: r3() < 0.5 ? 0 : 1 });
    }
    const blobGeoOf = (seedA: number, seedB: number) => {
      const g = new THREE.IcosahedronGeometry(1, 1);
      const bp = g.attributes.position as THREE.BufferAttribute;
      for (let i = 0; i < bp.count; i++) {
        const n = 1 + 0.22 * Math.sin(bp.getX(i) * seedA + bp.getZ(i) * seedB) * Math.cos(bp.getY(i) * (seedA * 0.7));
        bp.setXYZ(i, bp.getX(i) * n, bp.getY(i) * n * 0.88, bp.getZ(i) * n);
      }
      g.computeVertexNormals();
      return g;
    };
    const canM = twoTone(new THREE.MeshLambertMaterial({ color: "#ffffff", fog: false }), 0.55);
    const greens = ["#1d5c30", "#256b36", "#2a7a3e", "#1a5229", "#35854a", "#3f9e4a", "#2f8a52", "#57a83e"];
    for (const v of [0, 1]) {
      const list = canopy.filter((c) => c.v === v);
      const canI = new THREE.InstancedMesh(blobGeoOf(v ? 9.7 : 6.3, v ? 3.1 : 4.1), canM, list.length);
      const m4 = new THREE.Matrix4(), col = new THREE.Color();
      list.forEach((c, i) => {
        // skala non-seragam + miring acak: siluet tiap gumpalan beda
        canI.setMatrixAt(i, m4.compose(V(c.x, c.y, c.z),
          new THREE.Quaternion().setFromEuler(new THREE.Euler((r3() - 0.5) * 0.55, r3() * 6.28, (r3() - 0.5) * 0.55)),
          V(c.s * (0.75 + r3() * 0.7), c.s * (0.5 + r3() * 0.5), c.s * (0.75 + r3() * 0.7))));
        canI.setColorAt(i, col.set(greens[Math.floor(r3() * greens.length)]));
      });
      canI.frustumCulled = false; canI.layers.set(NOINK); // kanopi jauh tanpa ink pancake
      root.add(canI);
    }
    // pohon individual TreeGen di lereng bawah bukit + kaki gunung (skala besar, terbaca pohon)
    const slopeSpots: Record<string, THREE.Matrix4[]> = { "mangga-lod": [], "mangga2-lod": [], "sukun-lod": [], "kelapa-lod": [] };
    const slopeKinds = Object.keys(slopeSpots);
    for (const [hx, hz, sx, sy, sz] of hillDefs)
      for (let i = 0; i < 26; i++) {
        const a = r3() * Math.PI * 2, u = 0.85 + r3() * 0.13;
        const x = hx + Math.cos(a) * u * sx, z = hz + Math.sin(a) * u * sz;
        const y = D0 - 2 + sy * Math.sqrt(Math.max(0, 1 - u * u));
        const kind = slopeKinds[Math.floor(r3() * slopeKinds.length)];
        const s = kind === "kelapa-lod" ? 0.7 + r3() * 0.45 : 1.0 + r3() * 0.65;
        slopeSpots[kind].push(place(x, y - 1.2, z, s, r3() * 6.28));
      }
    for (let i = 0; i < 30; i++) { // kaki gunung
      const a = r3() * Math.PI * 2, u = 0.86 + r3() * 0.12;
      const rad = 95 * u, y = D0 + 42 + 44 - 88 * u;
      const kind = slopeKinds[Math.floor(r3() * slopeKinds.length)];
      const s = kind === "kelapa-lod" ? 0.7 + r3() * 0.45 : 1.0 + r3() * 0.65;
      slopeSpots[kind].push(place(160 + Math.cos(a) * rad, y - 1.2, 255 + Math.sin(a) * rad, s, r3() * 6.28));
    }
    for (const kind of slopeKinds)
      if (veg(kind)) instanceVeg(root, veg(kind), slopeSpots[kind], { shadow: false });
  }

  // perahu kampung moored at the north bank (ronde 3: lambung memanjang ujung
  // runcing terangkat, kayu cerah berlis, bangku + dayung terbaca, tali tambat)
  {
    const boatM = new THREE.Matrix4().compose(V(-13, RIVER.waterY + 0.32, -42.5),
      new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0.5, 0)), V(1, 1, 1));
    const hullGeo = new THREE.SphereGeometry(1, 28, 14, 0, Math.PI * 2, Math.PI * 0.42, Math.PI * 0.58);
    const hp = hullGeo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < hp.count; i++) {
      const x = hp.getX(i), y = hp.getY(i), z = hp.getZ(i), ax = Math.abs(x);
      hp.setXYZ(i, x * 2.5, (y + 0.22 * ax ** 3) * 0.8, z * (1 - 0.55 * ax ** 2.2) * 0.62);
    }
    hullGeo.computeVertexNormals();
    b.add(hullGeo, lam("perahuK", () => ({ color: "#b07a42", side: THREE.DoubleSide })), boatM);
    // lis perahu: tabung mengikuti bibir lambung (teal) + garis cat merah di bawahnya
    const rimCurve = (phi: number, grow: number) => {
      const pts: THREE.Vector3[] = [], rr = Math.sin(phi), yy = Math.cos(phi);
      for (let i = 0; i < 36; i++) {
        const th = (i / 36) * Math.PI * 2, cx = rr * Math.cos(th), ax = Math.abs(cx);
        pts.push(V(cx * 2.5 * grow, (yy + 0.22 * ax ** 3) * 0.8, rr * Math.sin(th) * (1 - 0.55 * ax ** 2.2) * 0.62 * grow));
      }
      return new THREE.CatmullRomCurve3(pts, true);
    };
    b.add(new THREE.TubeGeometry(rimCurve(Math.PI * 0.42, 1.01), 72, 0.06, 7, true),
      lam("perahuLisK", () => ({ color: "#1f7a6e" })), boatM);
    b.add(new THREE.TubeGeometry(rimCurve(Math.PI * 0.56, 1.015), 72, 0.042, 7, true),
      lam("perahuCatK", () => ({ color: "#c2452e" })), boatM);
    // lantai + dua bangku kayu cerah
    b.add(boxGeo(V(-1.7, -0.34, -0.3), V(1.7, -0.26, 0.3)), darkWoodM(), boatM);
    for (const bx of [-0.95, 0.85])
      b.add(boxGeo(V(bx - 0.16, 0.02, -0.42), V(bx + 0.16, 0.12, 0.42), 1), woodM(), boatM);
    // dayung rebah melintang bangku belakang
    b.add(beamBetween(V(-1.5, 0.34, 0.34), V(-0.5, 0.04, -0.16), 0.055), woodM(), boatM);
    b.add(boxGeo(V(-0.62, -0.16, -0.3), V(-0.38, 0.1, -0.06), 1), lam("perahuLisK", () => ({ color: "#1f7a6e" })), boatM);
    // tiang tambat di tebing + tali ke haluan
    b.add(new THREE.CylinderGeometry(0.07, 0.09, 1.7, 8).translate(0, 0.85, 0), darkWoodM(), M4(-11.4, D0 - 2.4, -41.6));
    cable(root, V(-11.4, D0 - 0.85, -41.6), V(-10.88, RIVER.waterY + 0.95, -43.66), 0.16);
  }

  // ---- particle system paten: daun jatuh (siang) + kunang-kunang (senja) ----
  const fxU = { value: 0 };
  const makePoints = (n: number, area: [number, number, number, number], y0: number, y1: number,
    color: string, size: number, fall: number) => {
    const geo = new THREE.BufferGeometry();
    const pos = new Float32Array(n * 3), seed = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      pos[i * 3] = area[0] + r() * (area[1] - area[0]);
      pos[i * 3 + 1] = y0 + r() * (y1 - y0);
      pos[i * 3 + 2] = area[2] + r() * (area[3] - area[2]);
      seed[i] = r() * 100;
    }
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    geo.setAttribute("aSeed", new THREE.BufferAttribute(seed, 1));
    const mat = new THREE.ShaderMaterial({
      uniforms: { uTime: fxU, uCol: { value: new THREE.Color(color) }, uSize: { value: size },
        uFall: { value: fall }, uAlpha: { value: 1 }, uY0: { value: y0 }, uY1: { value: y1 } },
      transparent: true, depthWrite: false,
      vertexShader: `attribute float aSeed; uniform float uTime, uSize, uFall, uY0, uY1; varying float vTw;
        void main(){
          vec3 p = position;
          float span = uY1 - uY0;
          p.y = uY0 + mod(p.y - uY0 - uTime * uFall * (0.6 + fract(aSeed * 0.37) * 0.7), span);
          p.x += sin(uTime * 0.9 + aSeed) * 0.9;
          p.z += cos(uTime * 0.7 + aSeed * 1.7) * 0.9;
          vTw = 0.55 + 0.45 * sin(uTime * (2.0 + fract(aSeed * 0.61) * 3.0) + aSeed * 3.1);
          vec4 mv = modelViewMatrix * vec4(p, 1.0);
          gl_PointSize = uSize * (120.0 / max(1.0, -mv.z));
          gl_Position = projectionMatrix * mv;
        }`,
      fragmentShader: `uniform vec3 uCol; uniform float uAlpha; varying float vTw;
        void main(){
          float d = length(gl_PointCoord - 0.5);
          float a = smoothstep(0.5, 0.12, d) * uAlpha * vTw;
          if (a < 0.01) discard;
          gl_FragColor = vec4(uCol, a);
        }`,
    });
    const pts = new THREE.Points(geo, mat);
    pts.frustumCulled = false; pts.layers.set(NOINK); pts.renderOrder = 4;
    root.add(pts);
    return mat;
  };
  const leavesM = makePoints(130, [-16, 30, -36, 74], D0 + 0.4, D0 + 7.5, "#a8d86a", 5.5, 0.55);
  const fireflyM = makePoints(90, [-14, 16, -30, 66], D0 + 0.5, D0 + 3.2, "#ffe98a", 6.5, 0.05);
  // ---- volumetric fog paten: kabut tipis di atas sawah + sungai ----
  const mistMats: THREE.MeshBasicMaterial[] = [];
  for (const [mx, mz, w, d, y] of [[38, 10, 62, 34, D0 + 1.5], [0, -48, 130, 20, D0 + 0.6], [24, -16, 70, 26, D0 + 2.4]] as const) {
    const mm = new THREE.MeshBasicMaterial({ map: glowTex(), color: "#eaf4ff", transparent: true, opacity: 0.1, depthWrite: false });
    const mist = new THREE.Mesh(new THREE.PlaneGeometry(w, d), mm);
    mist.rotation.x = -Math.PI / 2; mist.position.set(mx, y, mz);
    mist.renderOrder = 2; mist.layers.set(NOINK);
    root.add(mist);
    mistMats.push(mm);
  }
  // ---- planar reflection paten (adaptasi): aspal basah mengkilap dekat warung,
  // memantulkan cahaya lampu sebagai kilau lembut menyebar (bukan petak kaku) ----
  const wetM = new THREE.MeshBasicMaterial({ map: glowTex(), color: "#8fb8d8", transparent: true, opacity: 0.1,
    depthWrite: false, blending: THREE.AdditiveBlending });
  const wet = new THREE.Mesh(new THREE.PlaneGeometry(6.2, 26), wetM);
  wet.rotation.x = -Math.PI / 2; wet.position.set(0, D0 + 0.055, 30);
  wet.renderOrder = 0.6; wet.layers.set(NOINK);
  root.add(wet);
  const wetDark = new THREE.Mesh(new THREE.PlaneGeometry(6.3, 26),
    new THREE.MeshBasicMaterial({ map: glowTex(), color: "#101216", transparent: true, opacity: 0.16, depthWrite: false }));
  wetDark.rotation.x = -Math.PI / 2; wetDark.position.set(0, D0 + 0.05, 30);
  wetDark.renderOrder = 0.55; wetDark.layers.set(NOINK);
  root.add(wetDark);

  dyn.setLight = (light) => {
    const golden = light === "golden", night = light === "night";
    for (const fx of lampFx) {
      fx.glow.opacity = golden ? 0.85 : night ? 1 : 0;
      if (fx.cone) fx.cone.opacity = golden ? 0.13 : night ? 0.18 : 0;
    }
    mistMats.forEach((m) => { m.opacity = golden ? 0.16 : night ? 0.12 : 0.08; });
    wetM.opacity = golden ? 0.3 : night ? 0.34 : 0.1;
    leavesM.uniforms.uAlpha.value = golden ? 0.55 : night ? 0.15 : 0.9;
    fireflyM.uniforms.uAlpha.value = golden ? 1 : night ? 1 : 0;
    fxU.value = WIND_U.value;
  };

  b.build(root);
  return dyn;
};
