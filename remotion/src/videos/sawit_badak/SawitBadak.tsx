// SawitBadakShort — Sawit vs Badak Sumatera, video Shorts baru.
// Gaya 30 Nov 2026: karakter + kamera RianShort (bean-head toon dari
// rian/toon.ts, shot panjang ~7 dtk, crossfade/dip di ganti tempat/waktu,
// flash putih 4 frame setelah hook, kick 7 frame di beat twist).
// Tiga dunia: hutan hujan Sumatera (x=0) -> kebun sawit (x=48) -> suaka
// margasatwa Rawa Singkil (x=96). VO suara bawaan 86,33 dtk (file VO
// asli di-mux lokal saat assembly; di repo hanya placeholder bisu
// public/vo-sawit-badak.mp3). Mulut tetap tertutup — tanpa lip-sync.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { BuTiniWorld } from "./butini";
import { FPS, TOTAL, STORY, sceneAt, captionAt } from "./story";

export const SAWIT_BADAK_FRAMES = TOTAL;

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new BuTiniWorld(), []);
  if (scene.background !== world.background) scene.background = world.background;
  world.update(sceneAt(f), f, camera as THREE.PerspectiveCamera);
  return <primitive object={world.root} dispose={null} />;
};

export const SawitBadakShort: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  // Rian grammar: flash putih 4 frame di akhir adegan 1 (frame 300–303),
  // dip ke warna latar di tiap ganti zona — frame 300 (hutan -> sawit),
  // 600 (sawit -> hutan), 1200 (hutan -> sawit/fragmentasi), 1500
  // (sawit -> suaka), 2100 (suaka -> hutan/foto).
  const FLASH = [1, 0.75, 0.45, 0.2];
  const flashOp = f >= 300 && f < 304 ? FLASH[f - 300] : 0;
  const DIPS: { at: number; color: string }[] = [
    { at: 300, color: "#a8d8e8" }, // siang kebun sawit
    { at: 600, color: "#d8e8c8" }, // pagi hutan
    { at: 1200, color: "#a8d8e8" }, // siang fragmentasi
    { at: 1500, color: "#d8e8c8" }, // pagi suaka
    { at: 2100, color: "#ffe9b8" }, // hangat foto kenangan
  ];
  let dipOp = 0;
  let dipColor = "#f2e8d0";
  for (const d of DIPS) {
    const k = f - (d.at - 4);
    if (k >= 0 && k < 4) { dipOp = Math.max(dipOp, (k + 1) / 4); dipColor = d.color; }
    else if (k >= 4 && k < 8) { dipOp = Math.max(dipOp, 1 - (k - 3) / 4); dipColor = d.color; }
  }
  return (
    <AbsoluteFill style={{ background: "#f2e8d0" }}>
      <ThreeCanvas
        width={1080}
        height={1920}
        dpr={1}
        gl={{ antialias: true, powerPreference: "high-performance", toneMappingExposure: 1.0 }}
        camera={{ fov: 46, near: 0.2, far: 120 }}
      >
        <Inner />
      </ThreeCanvas>
      {cap && (
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 120 }}>
          <div
            style={{
              fontFamily: "'DejaVu Sans', Arial, sans-serif",
              fontWeight: 900,
              fontSize: 52,
              lineHeight: 1.18,
              color: "#ffffff",
              textAlign: "center",
              maxWidth: 1020,
              whiteSpace: "nowrap",
              WebkitTextStroke: "2px #000000",
              textShadow:
                "0 3px 0 #000, 3px 0 0 #000, -3px 0 0 #000, 0 -3px 0 #000, 3px 3px 0 #000, -3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000",
            }}
          >
            {cap.segs.map((s, i) => (
              <span key={i} style={s.yellow ? { color: "#FFD21F" } : undefined}>
                {s.text}
              </span>
            ))}
          </div>
        </AbsoluteFill>
      )}
      {flashOp > 0 && (
        <AbsoluteFill style={{ background: "#ffffff", opacity: flashOp }} />
      )}
      {dipOp > 0 && (
        <AbsoluteFill style={{ background: dipColor, opacity: dipOp }} />
      )}
      <Audio src={staticFile(STORY.voFile)} />
    </AbsoluteFill>
  );
};
