// Dec04_1230Short — Kenapa Air di Kendi Tanah Liat Selalu Dingin, Padahal Tidak Ada Esnya? #viral
// 12:30 4 Des 2026. Gaya 2 Des: karakter RianShort flat; bengkel gerabah +
// beranda rumah desa siang bertekstur; cahaya siang -> terik menyengat ->
// sore hangat; kamera ganti tiap 2-4 detik (2 shot/adegan, hard cut);
// flash putih 4 frame di akhir adegan 13 (frame 2224-2227, transisi ke
// sore); kick 7 frame di kata KULKAS TANPA LISTRIK (66,08 dtk, KICKS di
// butini.ts) + di puncak uap (71,20 dtk). Mulut tetap tertutup — tanpa lip-sync.
// Caption LAPIS 1 (narasi bawah di kotak hitam semi-transparan, captions.ts,
// maks 28 karakter) + LAPIS 2 kata kunci kinetik BESAR di ATAS layar
// selama jendela keyword (fontSize menyesuaikan panjang kata supaya tidak
// terpotong di tepi, pop scale-in ~6 frame).
// VO asli di-mux belakangan; di repo hanya placeholder bisu
// public/vo-dec04-1230.mp3 (87 dtk).
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { BuTiniWorld } from "./butini";
import { FPS, TOTAL, STORY, sceneAt, captionAt, keywordAt } from "./story";

export const DEC04_1230_FRAMES = TOTAL;

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new BuTiniWorld(), []);
  if (scene.background !== world.background) scene.background = world.background;
  world.update(sceneAt(f), f, camera as THREE.PerspectiveCamera);
  return <primitive object={world.root} dispose={null} />;
};

export const Dec04_1230Short: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  const kw = keywordAt(t);
  // Flash putih 4 frame di akhir adegan 13 (frame 2224-2227, adegan 13
  // berakhir di frame 2227). Transisi cahaya terik -> sore.
  const FLASH = [1, 0.75, 0.45, 0.2];
  const flashOp = f >= 2224 && f < 2228 ? FLASH[f - 2224] : 0;
  // Lapis 2: kata kunci BESAR di ATAS layar (r1: di tengah layar ia
  // menutupi wajah Harto di f1990/f2510 + kendi di f370/f1270 — di atas,
  // daerahnya langit/atap di shot lebar dan dinding atas di close-up,
  // jauh dari kepala karakter yang puncaknya ~28% tinggi layar).
  // Pop scale-in selama 6 frame pertama jendela (1,15 -> 1,00).
  let kwFontSize = 165;
  let kwScale = 1;
  if (kw) {
    kwFontSize = Math.min(165, Math.floor(1000 / (kw.text.length * 0.86)));
    const k = Math.round((t - kw.start) * FPS);
    kwScale = k < 6 ? 1.15 - 0.15 * (k / 6) : 1;
  }
  return (
    <AbsoluteFill style={{ background: "#79b8e8" }}>
      <ThreeCanvas
        width={1080}
        height={1920}
        dpr={1}
        gl={{ antialias: true, powerPreference: "high-performance", toneMappingExposure: 1.0 }}
        camera={{ fov: 46, near: 0.2, far: 120 }}
      >
        <Inner />
      </ThreeCanvas>
      {kw && (
        <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 130 }}>
          <div
            style={{
              fontFamily: "'DejaVu Sans', Arial, sans-serif",
              fontWeight: 900,
              fontSize: kwFontSize,
              lineHeight: 1.05,
              color: "#ffffff",
              textAlign: "center",
              maxWidth: 1040,
              whiteSpace: "nowrap",
              transform: `scale(${kwScale})`,
              WebkitTextStroke: "4px #000000",
              textShadow:
                "0 6px 0 #000, 6px 0 0 #000, -6px 0 0 #000, 0 -6px 0 #000, 6px 6px 0 #000, -6px -6px 0 #000, 6px -6px 0 #000, -6px 6px 0 #000",
            }}
          >
            {kw.text}
          </div>
        </AbsoluteFill>
      )}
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
              background: "rgba(0,0,0,0.55)",
              padding: "10px 22px",
              borderRadius: 10,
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
      <Audio src={staticFile(STORY.voFile)} />
    </AbsoluteFill>
  );
};
