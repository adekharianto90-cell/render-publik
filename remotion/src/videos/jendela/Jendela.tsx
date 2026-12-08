// JendelaShort — "Kenapa Jendela Rumah Mbah Sastro Selalu Terbuka Setiap
// Pagi, Padahal Rumahnya Kosong? #viral" rendered with code.
// Mango style (NOT the bridge bean-head look): big round heads + dome bodies
// built from three.js primitives, thin black inverted-hull outlines, flat
// colours, a wooden house with a hinged window that opens, captions in the
// mango style (bold white, black outline, yellow keyword). Captions are an
// explicit user requirement here — the uploaded mango video has them — even
// though the bridge skill says "no captions".
// Movement is posed in code from the frame number (JendelaWorld.update), so
// the characters genuinely move; nothing here is a still image with a zoom.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { JendelaWorld } from "./jendela";
import { FPS, TOTAL, sceneAt, captionAt } from "./story";

export const JENDELA_FRAMES = TOTAL;

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new JendelaWorld(), []);
  // update FIRST: JendelaWorld switches sky/fog/lights per scene (dawn/night/
  // warm), and the background/fog copy below must see the switched
  // values — otherwise a single-frame still renders with the previous scene's
  // sky (the Ayam lesson).
  world.update(sceneAt(f), f, camera as THREE.PerspectiveCamera);
  // background + fog live on the R3F scene (a nested THREE.Scene would not apply them)
  if (scene.background !== world.background) scene.background = world.background;
  if (scene.fog !== world.fog) scene.fog = world.fog;
  return <primitive object={world.root} dispose={null} />;
};

export const JendelaShort: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  return (
    <AbsoluteFill style={{ background: "#0a1730" }}>
      <ThreeCanvas
        width={1080}
        height={1920}
        dpr={1}
        gl={{ antialias: true, powerPreference: "high-performance", toneMappingExposure: 1.0 }}
        camera={{ fov: 40, near: 0.2, far: 120 }}
      >
        <Inner />
      </ThreeCanvas>
      {cap && (
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 120 }}>
          <div
            style={{
              fontFamily: "'DejaVu Sans', Arial, sans-serif",
              fontWeight: 900,
              fontSize: 56,
              lineHeight: 1.18,
              color: "#ffffff",
              textAlign: "center",
              maxWidth: 960,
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
      <Audio src={staticFile("vo-jendela.mp3")} />
    </AbsoluteFill>
  );
};
