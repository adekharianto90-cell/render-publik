// The whole place as one three.js scene: sky, clouds, stars + moon at night, the village yard
// (house, bale, bamboo fences, palms, round trees, dirt path, seedling beds, hero bucket),
// the chili garden and the cast (no diagram board). update(id, f, camera) poses everything
// for shot `id` at frame f (pure function of id + f).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { staticFile } from "remotion";
import { V, lam, buildKebun, KebunParts, Kit, Ray, kitClone, RIPPLE } from "./build";
import { ctex, grassHD, cloudHD } from "./paint";
import { Pen } from "./toon";
import { LIGHTS, LOOK, LightPreset } from "./lights";
import { TONE, CHAR, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stage } from "./cast";
import { FPS, SHOTS, camAt, V3, FOREGROUND, ShotDef, B, clamp01, smooth, lightAt, BUND_Y, HERO_FRUIT, CUT_AT, BASKET_AT } from "./story";

// ---------------- assets ----------------
const KENNEY = ["tree_oak", "tree_default", "tree_detailed", "tree_fat", "tree-high-round", "tree", "plant_bushLarge", "plant_bushDetailed",
  "plant_bush", "hedge", "flower_redA", "flower_yellowA", "flower_purpleA", "grass_large", "grass", "lantern", "cart", "stall-red",
  "stall-green", "stall-bench", "banner-red", "banner-green", "windmill", "canoe"];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const loader = new GLTFLoader();
    kitP = Promise.all(KENNEY.map((n) => loader.loadAsync(staticFile(`bridge/kenney/${n}.glb`)).then((g) => [n, g.scene] as const).catch(() => [n, null] as const)))
      .then((list) => Object.fromEntries(list.filter((e) => e[1]).map(([n, s]) => [n, s!])) as Kit);
  }
  return kitP;
};

/** sun disc (solid, soft rim) and the flat golden halo (lighting.md 6 / depth.md 6.4: r50 13-26 % of the frame width) */
const discTex = () => ctex("sunDisc", 128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 58, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});
const haloTex = () => ctex("sunHalo", 256, 256, (g) => {
  const im = g.createImageData(256, 256);
  for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) {
    const u = Math.hypot(x - 127.5, y - 127.5) / 128;
    const a = (0.55 * Math.exp(-((u / 0.25) ** 2)) + 0.35 * Math.exp(-((u / 0.6) ** 2))) * (1 - Math.min(1, Math.max(0, (u - 0.8) / 0.2)));
    const i = (y * 256 + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = 255; im.data[i + 3] = Math.round(255 * Math.min(1, a));
  }
  g.putImageData(im, 0, 0);
});

/** every lens position of the film looking at its subject: centre, sides and top of frame (houses there are left out) */
const sightLines = (): Ray[] => {
  const out: Ray[] = [];
  for (const s of SHOTS) for (let f = s.a - 8; f < s.b + 8; f += 2) {
    const c = camAt(s.id, Math.max(0, f)), o = V(...c.pos), look = V(...c.look);
    const fw = look.clone().sub(o), len = fw.length();
    fw.normalize();
    const rt = fw.clone().cross(V(0, 1, 0)).normalize(), up = rt.clone().cross(fw);
    const ty = Math.tan((c.fov * Math.PI) / 360), tx = ty * (9 / 16);
    for (const [sx, sy] of [[0, 0], [-0.6, 0], [0.6, 0], [0, 0.6], [0, -0.4]])
      out.push({ o, d: fw.clone().addScaledVector(rt, sx * tx).addScaledVector(up, sy * ty), len, core: sx === 0 && sy === 0 });
  }
  return out;
};

type Mats = Record<string, THREE.Material>;

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight; private fill: THREE.DirectionalLight;
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private fog = new THREE.Fog("#bccbec", 25, 420);
  private sunDisc: THREE.Sprite; private sunHalo: THREE.Sprite;
  private moon: THREE.Sprite;
  private stars: THREE.Points;
  private sunCache = new Map<number, THREE.Vector3>();
  private cloudMaps: Record<"day" | "golden" | "night" | "rain", THREE.Texture[]>;
  private fgs: { o: THREE.Object3D; a: number; b: number }[] = [];
  private clouds: THREE.Mesh[] = [];
  private kebun: KebunParts;
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();


  // ---- bumbu-bumbu kehidupan (user 12 Des 17:17): falling spinning leaves, birds crossing,
  // butterflies, kitchen smoke, water sparkle, dragonflies, hen + chicks on the bund,
  // wind-swayed grass tufts, fireflies at night. Kept at edges/background so word-triggered
  // close-ups stay clean. Pure function of t.
  private bumbu = new THREE.Group();
  private bLeaves: THREE.Mesh[] = [];
  private bBirds: THREE.Group[] = [];
  private bFlies: THREE.Group[] = [];   // butterflies
  private bSmoke: THREE.Sprite[] = [];
  private bTufts: THREE.Mesh[] = [];
  private bFireflies!: THREE.Points;
  private buildBumbu() {
    const G = this.bumbu;
    const mat = (c: string, extra: object = {}) => new THREE.MeshLambertMaterial({ color: c, ...extra });
    let seed = 31; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    // falling spinning leaves near palms / bund edges
    const leafGeo = new THREE.PlaneGeometry(0.16, 0.22);
    for (let i = 0; i < 16; i++) {
      const m = new THREE.Mesh(leafGeo, mat(i % 3 ? "#7fae3f" : "#c9a13b", { side: THREE.DoubleSide }));
      m.userData = { x: (i % 2 ? 1 : -1) * (7.6 + rnd() * 2.6), z: -7 + rnd() * 10, ph: rnd(), sp: 0.5 + rnd() * 0.5 };
      this.bLeaves.push(m); G.add(m);
    }
    // birds crossing the sky (flapping V wings)
    for (let i = 0; i < 5; i++) {
      const b = new THREE.Group();
      const wm = mat("#33415e", { side: THREE.DoubleSide });
      for (const sd of [-1, 1]) {
        const w = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 0.26), wm);
        w.position.x = sd * 0.42; w.name = sd < 0 ? "wl" : "wr"; b.add(w);
      }
      const body = new THREE.Mesh(new THREE.SphereGeometry(0.13, 8, 6), wm);
      body.scale.set(1, 0.8, 2.2); b.add(body);
      b.userData = { y: 11 + i * 1.6, z: -24 - i * 3, sp: 2.6 + i * 0.35, ph: i * 13 };
      this.bBirds.push(b); G.add(b);
    }
    // butterflies over the flower patches
    for (let i = 0; i < 4; i++) {
      const b = new THREE.Group();
      const wm = mat(["#f2a03d", "#e86aa8", "#7fb2e8", "#f6d34a"][i], { side: THREE.DoubleSide });
      for (const sd of [-1, 1]) {
        const w = new THREE.Mesh(new THREE.CircleGeometry(0.11, 8), wm);
        w.position.x = sd * 0.1; w.name = sd < 0 ? "wl" : "wr"; b.add(w);
      }
      b.userData = { cx: (i % 2 ? 5.4 : -5.2) + (rnd() - 0.5), cz: 5.6 + rnd() * 0.8, ph: rnd() * 9 };
      this.bFlies.push(b); G.add(b);
    }
    // kitchen smoke puffs from the backdrop house
    for (let i = 0; i < 10; i++) {
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: discTex(), color: 0xe8e4da, transparent: true, opacity: 0.16, depthWrite: false }));
      sp.userData = { ph: i / 10 };
      this.bSmoke.push(sp); G.add(sp);
    }
    // wind-swayed grass tufts along bund edges
    const tuftGeo = new THREE.ConeGeometry(0.04, 0.32, 5); tuftGeo.translate(0, 0.16, 0); // thin blades, not cones
    for (let i = 0; i < 26; i++) {
      const m = new THREE.Mesh(tuftGeo, mat(i % 3 ? "#5da244" : "#74b855"));
      const side = i % 3;
      m.position.set(side === 0 ? -8 + rnd() * 16 : side === 1 ? -0.35 + rnd() * 0.7 : (rnd() < 0.5 ? -8.05 : 8.05),
        BUND_Y, side === 0 ? 6.05 : -8 + rnd() * 13.5);
      m.userData = { ph: rnd() * 9 };
      this.bTufts.push(m); G.add(m);
    }
    // fireflies for the night segment
    {
      const N = 26, pos = new Float32Array(N * 3);
      for (let i = 0; i < N; i++) {
        pos[i * 3] = -7.5 + rnd() * 11; pos[i * 3 + 1] = 0.5 + rnd() * 1.6; pos[i * 3 + 2] = 1.5 + rnd() * 5;
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      this.bFireflies = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffe98a, size: 0.22, map: discTex(), transparent: true, opacity: 0.9, depthWrite: false }));
      G.add(this.bFireflies);
    }
    this.root.add(G);
  }
  private updateBumbu(t: number, isNight: boolean, isRain = false) {
    for (const m of this.bLeaves) {
      const u = m.userData, cyc = (t * 0.14 * u.sp + u.ph) % 1;
      m.position.set(u.x + Math.sin(t * 1.7 + u.ph * 9) * 0.7, 4.6 - cyc * 4.4, u.z + Math.cos(t * 1.3 + u.ph * 7) * 0.5);
      m.rotation.set(t * 2.4 * u.sp + u.ph * 9, t * 3.1 * u.sp, t * 1.9);
      m.visible = cyc < 0.97;
    }
    for (const b of this.bBirds) {
      const u = b.userData, x = ((t * u.sp + u.ph) % 64) - 32;
      b.position.set(x, u.y + Math.sin(t * 1.4 + u.ph) * 0.5, u.z);
      b.rotation.y = Math.PI / 2;
      const flap = Math.sin(t * 9 + u.ph) * 0.75;
      const wl = b.getObjectByName("wl"), wr = b.getObjectByName("wr");
      if (wl) wl.rotation.z = flap; if (wr) wr.rotation.z = -flap;
      b.visible = !isNight && !isRain;
    }
    for (const b of this.bFlies) {
      const u = b.userData;
      b.position.set(u.cx + Math.sin(t * 1.6 + u.ph) * 0.9, 0.85 + Math.sin(t * 3.4 + u.ph) * 0.28, u.cz + Math.cos(t * 1.3 + u.ph) * 0.55);
      b.rotation.y = Math.cos(t * 1.6 + u.ph) * 0.9;
      const flap = Math.sin(t * 16 + u.ph) * 0.95;
      const wl = b.getObjectByName("wl"), wr = b.getObjectByName("wr");
      if (wl) wl.rotation.y = flap; if (wr) wr.rotation.y = -flap;
      b.visible = !isNight && !isRain;
    }
    for (const sp of this.bSmoke) {
      const cyc = (t * 0.11 + sp.userData.ph) % 1;
      sp.position.set(4.6 + cyc * 2.6 + Math.sin(t * 0.8 + sp.userData.ph * 9) * 0.3, 5.2 + cyc * 4.2, -15.2);
      const sc = 0.9 + cyc * 2.6; sp.scale.set(sc, sc, 1);
      sp.visible = !isNight && !isRain;
      (sp.material as THREE.SpriteMaterial).opacity = 0.17 * (1 - cyc) * Math.min(1, cyc * 6);
    }
    for (const m of this.bTufts) {
      m.rotation.z = Math.sin(t * 3.4 + m.userData.ph + m.position.x * 0.35) * 0.22;
      m.rotation.x = Math.cos(t * 2.8 + m.userData.ph) * 0.1;
    }
    this.bFireflies.visible = isNight;
    if (isNight) {
      (this.bFireflies.material as THREE.PointsMaterial).opacity = 0.55 + 0.45 * Math.abs(Math.sin(t * 3.4));
      this.bFireflies.position.set(Math.sin(t * 1.8) * 0.9, Math.sin(t * 2.6) * 0.35, Math.cos(t * 1.4) * 0.7);
    }
  }

  constructor(kit: Kit) {
    const R = this.root, M: Mats = {};
    // ---- sky + light ----
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() },
        c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el));
          c = mix(c, c2, smoothstep(e.x, e.y, el));
          c = mix(c, c3, smoothstep(e.y, e.z, el));
          c = mix(c, c4, smoothstep(e.z, e.w, el));
          gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 24), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK);
    R.add(this.sky);
    this.sunDisc = new THREE.Sprite(new THREE.SpriteMaterial({ map: discTex(), color: new THREE.Color(6.0, 4.4, 2.4), fog: false, depthWrite: false }));
    this.sunHalo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex(), color: new THREE.Color(1, 1, 1), fog: false, depthWrite: false, depthTest: true,
      transparent: true, blending: THREE.AdditiveBlending }));
    this.sunDisc.renderOrder = -0.5; this.sunHalo.renderOrder = 5;
    for (const m of [this.sunDisc, this.sunHalo]) { m.frustumCulled = false; m.layers.set(NOINK); R.add(m); }
    // moon for the night shot (pale disc, high up-left)
    this.moon = new THREE.Sprite(new THREE.SpriteMaterial({ map: discTex(), color: new THREE.Color(1.6, 1.7, 2.0), fog: false, depthWrite: false }));
    this.moon.renderOrder = -0.5; this.moon.frustumCulled = false; this.moon.layers.set(NOINK); R.add(this.moon);
    // stars for the night shot (fixed dome of points, re-centred on the camera each frame)
    {
      const N = 160, pos = new Float32Array(N * 3);
      let seed = 7;
      const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
      for (let i = 0; i < N; i++) {
        const a = rnd() * Math.PI * 2, e = 0.12 + rnd() * 1.25, r = 900;
        pos[i * 3] = Math.cos(a) * Math.cos(e) * r;
        pos[i * 3 + 1] = Math.sin(e) * r;
        pos[i * 3 + 2] = Math.sin(a) * Math.cos(e) * r;
      }
      const sg = new THREE.BufferGeometry();
      sg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      this.stars = new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xffffff, size: 3, sizeAttenuation: false, transparent: true, opacity: 0.95, fog: false }));
      this.stars.layers.set(NOINK); this.stars.frustumCulled = false;
      R.add(this.stars);
    }
    this.hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 1.1);
    this.sun = new THREE.DirectionalLight("#fff0d6", 2.6);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(4096, 4096);
    this.fill = new THREE.DirectionalLight("#9fb8ff", 0.35);
    R.add(this.hemi, this.sun, this.sun.target, this.fill, this.fill.target);
    this.cloudMaps = {
      day: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.day.cloud)),
      golden: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.golden.cloud)),
      night: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.night.cloud)),
      rain: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.rain.cloud)),
    };
    for (let i = 0; i < 14; i++) {
      const a = (i / 14) * Math.PI * 2 + 0.3, d = 560 + (i % 3) * 70;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.cloudMaps.day[i % 4], color: new THREE.Color(1.1, 1.1, 1.1), transparent: true, depthWrite: false, fog: false }));
      const w = 130 + (i % 4) * 30;
      m.position.set(Math.cos(a) * d, 85 + (i % 4) * 42, Math.sin(a) * d); m.scale.set(w, w / 2, 1);
      m.userData = { a, d, y: 85 + (i % 4) * 42, sp: 0.009 + (i % 4) * 0.002 }; // awan jalan (gerbang gerak)
      m.layers.set(NOINK);
      this.clouds.push(m); R.add(m);
    }

    // ---- ground: bright textured grass, 400 x 400 m ----
    M.grass = lam("grassHD", () => ({ map: grassHD() }));
    const ground = new THREE.BufferGeometry();
    const G = 200;
    ground.setAttribute("position", new THREE.Float32BufferAttribute([-G, 0, G, G, 0, G, G, 0, -G, -G, 0, G, G, 0, -G, -G, 0, -G], 3));
    ground.setAttribute("normal", new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], 3));
    ground.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 140, 0, 140, 140, 0, 0, 140, 140, 0, 140], 2));
    const gm = new THREE.Mesh(ground, M.grass);
    gm.receiveShadow = true;
    R.add(gm);

    // ---- village yard (static batch) + hero bucket ----
    this.kebun = buildKebun(R, kit, sightLines());
    this.buildBumbu();

    // the CAM agent's near framing objects: built once, never passed through the sight-line filter, toggled per frame
    for (const fg of FOREGROUND) {
      const o = kitClone(kit, fg.kit, fg.s ?? 1);
      if (!o) continue;
      o.position.set(...fg.pos); o.rotation.y = fg.yaw ?? 0; o.visible = false;
      this.fgs.push({ o, a: fg.a, b: fg.b }); R.add(o);
    }
  }

  /** camera-relative sun, frozen per shot: the shot's mean view direction turned by az toward screen right, lifted by el */
  private shotSun(id: number, s: ShotDef, L: LightPreset) {
    let v = this.sunCache.get(id);
    if (v) return v;
    let fx = 0, fz = 0;
    for (let f = s.a; f < s.b; f += 3) {
      const c = camAt(id, f), x = c.look[0] - c.pos[0], z = c.look[2] - c.pos[2], n = Math.hypot(x, z) || 1;
      fx += x / n; fz += z / n;
    }
    const n = Math.hypot(fx, fz) || 1; fx /= n; fz /= n;
    const ss = s as ShotDef & { sunAz?: number; sunEl?: number };
    const az = THREE.MathUtils.degToRad(ss.sunAz ?? L.az), el = THREE.MathUtils.degToRad(ss.sunEl ?? L.el);
    const hx = fx * Math.cos(az) - fz * Math.sin(az), hz = fz * Math.cos(az) + fx * Math.sin(az); // screen right = (-fz, fx)
    v = new THREE.Vector3(hx * Math.cos(el), Math.sin(el), hz * Math.cos(el)).normalize();
    this.sunCache.set(id, v);
    return v;
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, s = SHOTS[id - 1], light = lightAt(id, f), L = LIGHTS[light];
    // ---- camera ----
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.2; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK); // sky, clouds, stars and sun sprites live on the no-ink layer but are still rendered
    // ---- light rig: camera-relative sun frozen per shot, two-tone uniforms, shadow fit ----
    const K = LOOK[light], sunDir = this.shotSun(id, s, L);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    const Rr = THREE.MathUtils.clamp(dist * 1.15 + 7, 12, 95);
    this.sun.position.copy(focus).addScaledVector(sunDir, 220); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera;
    sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 480; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    this.fill.intensity = 0; // not used by the two-tone shading
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...LOOK[light].bounce); TONE.uSat.value = LOOK[light].sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    // ---- sky, fog (colour = horizon colour, linear fogNear -> fogFar), sun disc + halo, clouds, stars, moon ----
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((deg) => THREE.MathUtils.degToRad(deg));
    su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    this.stars.position.copy(cam.position);
    untone(L.fog, this.fog.color); this.fog.near = L.fogNear; this.fog.far = L.fogFar;
    scene.fog = this.fog; scene.background = null;
    const showSun = light === "golden";
    this.sunDisc.visible = this.sunHalo.visible = showSun;
    if (showSun) {
      this.sunDisc.position.copy(cam.position).addScaledVector(sunDir, 900);
      this.sunDisc.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(1.7)));
      this.sunHalo.position.copy(this.sunDisc.position); this.sunHalo.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(24)));
      (this.sunHalo.material as THREE.SpriteMaterial).color.set(L.sunDisc).multiplyScalar(1.3);
    }
    const isNight = light === "night";
    this.stars.visible = isNight;
    this.moon.visible = isNight;
    if (isNight) {
      this.moon.position.set(cam.position.x - 260, cam.position.y + 320, cam.position.z - 620);
      this.moon.scale.setScalar(70);
    }
    for (let i = 0; i < this.clouds.length; i++) {
      const m = this.clouds[i], mat = m.material as THREE.MeshBasicMaterial;
      const cu = m.userData, ca = cu.a + t * cu.sp;
      m.position.set(Math.cos(ca) * cu.d, cu.y, Math.sin(ca) * cu.d);
      m.lookAt(cam.position.x, m.position.y, cam.position.z);
      mat.map = this.cloudMaps[light][i % 4];
      m.visible = !isNight; // night sky stays clean + starry
    }
    this.updateBumbu(t, isNight, light === "rain");
    // ---- properti belimbing: botol bergoyang (outline ikut, geometri bergerak),
    // lalat masuk lubang botol, semprotan, hujan, bau, tetesan, panen ----
    const kb = this.kebun;
    const swayAmp = 0.09 * (t >= B.lalat && t < B.air ? 0.35 : 1); // angin reda saat lalat masuk
    kb.bottleT.rotation.z = Math.sin(t * 1.9) * swayAmp;
    kb.bottleT.rotation.x = Math.sin(t * 1.45 + 1.2) * swayAmp * 0.55;
    kb.bottleG.visible = t >= B.tiru + 1.6; // botol Giman baru digantung setelah ia meniru
    kb.bottleG.rotation.z = Math.sin(t * 1.8 + 2.4) * 0.085;
    kb.bottleG.rotation.x = Math.sin(t * 1.35 + 0.6) * 0.045;
    kb.fullFlies.visible = t >= B.compare; // seminggu kemudian botol penuh lalat
    kb.fallenExtra.visible = t >= B.compare;
    const flapFly = (g: THREE.Group, sp: number) => {
      const wl = g.getObjectByName("wl"), wr = g.getObjectByName("wr");
      const f = Math.sin(t * sp) * 0.85;
      if (wl) wl.rotation.z = f; if (wr) wr.rotation.z = -f;
    };
    // lalat hero: datang dari kebun sebelah -> masuk lubang -> berputar -> jatuh ke air
    {
      const g = kb.heroFly;
      const hole = V(-1.275, 1.95, 2.77), inside = V(-1.35, 1.86, 2.6), water = V(-1.3, 1.71, 2.62);
      if (t < B.lalat) {
        // melayang jauh di kebun sebelah (kecil di latar)
        g.position.set(4.6 + Math.sin(t * 1.7) * 0.8, 2.5 + Math.sin(t * 3.1) * 0.25, -1.5 + Math.cos(t * 1.3) * 0.7);
        g.rotation.y = Math.cos(t * 1.7) * 1.2;
      } else if (t < B.lalatMasuk) {
        const u = smooth((t - B.lalat) / (B.lalatMasuk - B.lalat));
        const from = V(1.7, 2.65, 4.6);
        const p = from.lerp(hole, u);
        const spiral = (1 - u) * 0.55;
        p.x += Math.sin(t * 7) * spiral * 0.5;
        p.y += Math.sin(t * 9) * spiral * 0.35 + (1 - u) * 0.2;
        p.z += Math.cos(t * 6) * spiral * 0.4;
        g.position.copy(p);
        g.rotation.y = Math.atan2(hole.x - p.x, hole.z - p.z);
        g.rotation.x = 0.25 * (1 - u);
      } else if (t < B.air) {
        const u = smooth((t - B.lalatMasuk) / 0.55);
        const p = hole.clone().lerp(inside, u);
        if (u >= 1) { // berputar-putar di dalam botol, tidak bisa keluar
          const a = (t - B.lalatMasuk) * 9;
          p.x += Math.sin(a) * 0.07; p.z += Math.cos(a) * 0.07;
          p.y += Math.sin((t - B.lalatMasuk) * 13) * 0.05;
          g.rotation.y = a + Math.PI / 2;
        } else g.rotation.y = Math.PI;
        g.position.copy(p);
        g.rotation.x = 0;
      } else {
        const u = smooth((t - B.air) / 1.1);
        g.position.copy(inside.clone().lerp(water, u));
        g.position.y += Math.sin(t * 5) * 0.006 * u; // mengapung di air
        g.rotation.set(u * 0.5, 0.7, u * 0.35);
      }
      flapFly(g, t >= B.air + 1.1 ? 6 : 72);
      g.visible = light !== "night";
    }
    // lalat hinggap: di belimbing belah, lalu di belimbing hero (menusuk buah menitipkan telur)
    {
      const g = kb.perchedFly;
      if (t >= B.busuk && t < 13.6) {
        g.position.set(CUT_AT[0] - 0.14 + Math.sin(t * 2.2) * 0.05, CUT_AT[1] + 0.3, CUT_AT[2] + 0.14);
        g.rotation.set(-0.4, 0.6 + Math.sin(t * 2.2) * 0.5, 0);
        g.visible = true;
      } else if (t >= 13.6 && t < B.semprot) {
        const a = t * 0.9;
        g.position.set(HERO_FRUIT[0] + Math.sin(a) * 0.13, HERO_FRUIT[1] + 0.16 + Math.abs(Math.sin(t * 6)) * 0.012, HERO_FRUIT[2] + 0.13);
        g.rotation.set(-0.55, Math.cos(a) * 0.8, 0);
        g.visible = true;
      } else g.visible = false;
      flapFly(g, 26);
    }
    // kawanan lalat: mengerubungi buah busuk, lalu tertarik bau ke botol Tono
    kb.swarm.forEach((g, i) => {
      const ph = i * 1.7;
      if (t >= B.bau && t < B.air + 1) {
        const a = t * (1.6 + i * 0.22) + ph, rr = 0.55 + (i % 3) * 0.22;
        g.position.set(-1.35 + Math.sin(a) * rr, 1.93 + Math.sin(t * 4.2 + ph) * 0.22, 2.6 + Math.cos(a) * rr);
        g.rotation.y = a + Math.PI / 2;
        g.visible = true;
      } else if (t >= B.busuk && t < B.bau) {
        const a = t * (1.3 + i * 0.18) + ph;
        g.position.set(2.9 + Math.sin(a) * 0.6, 1.75 + Math.sin(t * 3.6 + ph) * 0.3, 1.9 + Math.cos(a) * 0.6);
        g.rotation.y = a + Math.PI / 2;
        g.visible = light !== "rain";
      } else g.visible = false;
      flapFly(g, 68);
    });
    // ulat menggeliat di belimbing belah
    kb.maggot.rotation.z = 0.15 + Math.sin(t * 5.2) * 0.16;
    kb.maggot.rotation.y = 0.4 + Math.sin(t * 3.7) * 0.22;
    kb.maggot.position.x = CUT_AT[0] + 0.16 + Math.sin(t * 2.6) * 0.025;
    // semprotan Giman + kabut berdenyut
    kb.spray.visible = t >= B.semprot && t < B.hujanEnd;
    kb.mist.visible = t >= B.semprot && t < B.hujan;
    (kb.mist.material as THREE.MeshLambertMaterial).opacity = 0.2 + Math.abs(Math.sin(t * 7)) * 0.1;
    const mistDrops = kb.spray.getObjectByName("mistDrops");
    if (mistDrops) mistDrops.visible = kb.mist.visible;
    // hujan sungguhan: garis jatuh rapat + cipratan cincin membesar + genangan
    const raining = t >= B.hujan && t < B.hujanEnd;
    kb.rain.visible = raining;
    if (raining) {
      kb.rain.position.y = -((t * 7.5) % 1.6);
      for (const ring of kb.splashes) {
        const u = (t * 1.9 + ring.userData.ph) % 1;
        const sc = 0.06 + u * 0.24;
        ring.scale.set(sc, 1, sc);
        (ring.material as THREE.MeshBasicMaterial).opacity = 0.75 * (1 - u);
      }
    }
    kb.puddles.visible = t >= B.hujan && t < B.petro;
    // gelombang bau pemikat mengembang dari botol
    for (const ring of kb.scent) {
      const u = (t * 0.42 + ring.userData.ph) % 1;
      const sc = 0.24 + u * 0.62;
      ring.scale.set(sc, sc, sc);
      ring.rotation.y = t * 0.7 + ring.userData.ph * 2;
      ring.rotation.x = Math.sin(t * 1.3 + ring.userData.ph * 6) * 0.35;
      (ring.material as THREE.MeshBasicMaterial).opacity = 0.38 * (1 - u);
      ring.visible = t >= B.bau && t < B.lalat + 1.5;
    }
    // tetesan petrogenol dari pipet ke kapas di dalam botol
    kb.dropper.visible = t >= B.petro && t < B.bau;
    if (kb.dropper.visible) {
      const u = (t * 0.85) % 1;
      kb.droplet.visible = u < 0.72;
      kb.droplet.position.set(-1.33, 2.4 - smooth(u / 0.72) * 0.38, 2.65);
    } else kb.droplet.visible = false;
    // panen: belimbing di tangan Bu Wati meluncur ke keranjang, berulang memetik
    if (t >= B.payoff && t < B.tiru) {
      const u = (t * 0.42) % 1;
      const from = V(-2.52, 1.32, 4.82), to = V(BASKET_AT[0], 0.62, BASKET_AT[2]);
      const p = from.lerp(to, smooth(u));
      p.y += Math.sin(u * Math.PI) * 0.22;
      kb.harvestFruit.position.copy(p);
      kb.harvestFruit.rotation.set(t * 1.4, t * 0.9, 0.3);
      kb.harvestFruit.visible = true;
    } else kb.harvestFruit.visible = false;
    kb.basket.visible = t >= B.payoff - 6;
    RIPPLE.uTime.value = t; // goyangan angin daun/rumput/bunga/buah
    // ---- foreground framing objects: inside their frames AND their own shot (so a crossfade layer never shows them) ----
    for (const g of this.fgs) g.o.visible = f >= g.a && f < g.b && g.a < s.b && g.b > s.a;
    // ---- cast + effects ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const st = stage(id, t, { pos: cam.position, right });
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    const tint = light === "golden" ? "#ffcf9e" : "#ffffff";
    let ai = 0;
    const used: Actor[] = [];
    for (const p of st.places) {
      const sc2 = p.scale ?? 1;
      if (p.geo !== "swing" && !this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y + 1.1 * sc2, p.z), 3.5))) continue;
      const a = this.actor(ai++);
      const [w, h, k] = p.size ?? [300, 500, 0.5];
      a.r = this.pool.req(p.key, w, h, k, p.draw);
      a.mesh.visible = true;
      a.mesh.position.set(p.x, p.y, p.z);
      a.mesh.rotation.set(0, p.yaw ?? Math.atan2(cam.position.x - p.x, cam.position.z - p.z), p.roll ?? 0);
      a.mesh.scale.set(p.mirror ? -sc2 : sc2, sc2, sc2);
      if (a.mat.emissiveMap) a.mat.emissive.set(tint); // legacy emissive card until the CHAR agent's cardShade lands
      a.mesh.castShadow = L.actorShadow;
      used.push(a);
    }
    for (let i = ai; i < this.actors.length; i++) this.actors[i].mesh.visible = false;
    let fi = 0;
    const fused: Fx[] = [];
    for (const p of st.fx) {
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y, p.z), Math.max(p.w, p.h)))) continue;
      const e = this.fx(fi++);
      e.r = this.pool.req(p.key, p.cw, p.ch, 1, p.draw);
      e.use(!!p.soft);
      e.mesh.visible = true;
      e.mesh.position.set(p.x, p.y, p.z);
      if (p.flat) e.mesh.rotation.set(-Math.PI / 2, 0, p.rot ?? 0);
      else { e.mesh.quaternion.copy(cam.quaternion); e.mesh.rotateZ(p.rot ?? 0); }
      e.mesh.scale.set(p.w, p.h, 1);
      fused.push(e);
    }
    for (let i = fi; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush();
    for (const a of used) a.bind();
    for (const e of fused) e.bind();
    return focus;
  }
}
