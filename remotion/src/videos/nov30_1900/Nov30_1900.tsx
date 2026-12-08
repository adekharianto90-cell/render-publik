// Nov30_1900Short — gardu ronda Pak Slamet rendered with code.
// RESTYLE 28 Nov 2026: karakter + kamera RianShort (bean-head toon dari
// rian/toon.ts, shot panjang ~7 dtk, crossfade/dip di ganti tempat/waktu,
// flash putih 4 frame setelah hook, kick 7 frame). Dunia, naskah, caption,
// VO, judul, durasi TETAP seperti versi 1 (gardu ronda malam (tiang kayu, atap seng, kentongan bambu gantung, lampu gantung hangat, papan "GARDU RONDA RT 03", papan sandi kentongan)). Mulut tetap
// tertutup — tanpa lip-sync.
// Story/prop/VO dari story.ts folder ini (nov30_1900/); dunia three.js
// disalin dari ../butini/butini.ts lalu diadaptasi jadi gardu ronda.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { BuTiniWorld } from "./butini";
import { FPS, TOTAL, STORY, sceneAt, captionAt } from "./story";

export const NOV30_1900_FRAMES = TOTAL;

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new BuTiniWorld(), []);
  if (scene.background !== world.background) scene.background = world.background;
  world.update(sceneAt(f), f, camera as THREE.PerspectiveCamera);
  return <primitive object={world.root} dispose={null} />;
};

export const Nov30_1900Short: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  // Rian grammar: flash putih 4 frame di akhir adegan 1 (frame 300–303),
  // dip ke warna latar 8 frame di pergantian tempat/waktu — adegan 7 (kebakaran pukul 02:00, frame 1800) dan adegan 8 (pagi, frame 2100).
  const FLASH = [1, 0.75, 0.45, 0.2];
  const flashOp = f >= 300 && f < 304 ? FLASH[f - 300] : 0;
  let dipOp = 0;
  for (const b of [1800, 2100]) {
    const k = f - (b - 4);
    if (k >= 0 && k < 4) dipOp = Math.max(dipOp, (k + 1) / 4);
    else if (k >= 4 && k < 8) dipOp = Math.max(dipOp, 1 - (k - 3) / 4);
  }
  return (
    <AbsoluteFill style={{ background: "#0d1830" }}>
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
        <AbsoluteFill style={{ background: "#0d1830", opacity: dipOp }} />
      )}
      <Audio src={staticFile(STORY.voFile)} />
    </AbsoluteFill>
  );
};
