// MataAirShort — "Kenapa Mata Air di Lereng Gunung Tidak Pernah Kering,
// Padahal Kemarau Sudah 8 Bulan? #viral" — VIDEO BARU gaya cartoon 3D
// (karakter FLAT 2D di dunia 3D, three.js + Remotion). 92,92 dtk VO Bodi
// = 2790 frame, 1080x1920, 30 fps. VO Bodi (placeholder bisu
// public/vo-mata-air.mp3; VO asli di-mux belakangan).
// Caption LAPIS 1 (narasi bawah, putih tebal outline hitam, kata kunci
// kuning, maks 28 karakter/kelompok) + LAPIS 2 kata kunci kinetik BESAR
// di tengah (aturan font template: min(160, 980 / (0.86 * panjang)), dua
// baris bila dua kata, pop scale-in 6 frame pertama jendela). Selama
// ONE-TAKE (38,00–61,04 dtk) LAPIS 2 hanya SATU KATA per beat (Mina Padi).
// Beat 7: kartu payoff "40 KELUARGA / 1.200 LITER SEHARI / 8 BULAN"
// sebagai overlay DOM. Saat kamera DI DALAM AIR (57,2–59,4 dtk): tint
// biru + gelembung DOM. Dip 8 frame di awal kilas balik (frame 1831).
// TIDAK ada HUD timer / rewind / SFX komik.
import React, { useEffect, useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, useCurrentFrame } from "remotion";
import { staticFile } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { MataAirWorld } from "./world";
import { FPS, TOTAL, STORY, captionAt, keywordAt, PAYOFF_CARD, payoffCardAt, UNDERWATER } from "./story";

export const MATA_AIR_FRAMES = TOTAL;

const Inner: React.FC<{ world: MataAirWorld }> = ({ world }) => {
  const f = useCurrentFrame();
  const { camera, scene, gl } = useThree();
  useEffect(() => {
    const handle = delayRender("mata-air-assets", { timeoutInMilliseconds: 25000 });
    gl.shadowMap.enabled = true;
    gl.shadowMap.type = THREE.PCFSoftShadowMap;
    world.setScene(scene);
    Promise.all([world.loadAssets(), world.loadEnv(gl)])
      .catch(() => undefined)
      .finally(() => continueRender(handle));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  world.update(f, camera as THREE.PerspectiveCamera);
  return <primitive object={world.root} dispose={null} />;
};

export const MataAirShort: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  const kw = keywordAt(t);
  const showPayoff = payoffCardAt(t);
  const underwater = t >= UNDERWATER.start && t < UNDERWATER.end;
  const world = useMemo(() => new MataAirWorld(), []);
  // dip 8 frame di awal kilas balik 1998 (frame 1831 = 61,04 dtk)
  let dipOp = 0;
  const dipColor = "#3a2a1a";
  {
    const k = f - 1831;
    if (k >= 0 && k < 4) dipOp = (k + 1) / 4;
    else if (k >= 4 && k < 8) dipOp = 1 - (k - 3) / 4;
  }
  // kata kunci kinetik: pop scale-in 6 frame pertama jendela
  let kwScale = 1;
  let kwFont = 160;
  let kwLines: string[] = [];
  if (kw) {
    const into = (t - kw.start) * FPS;
    kwScale = into < 6 ? 1.22 - (0.22 * into) / 6 : 1;
    const words = kw.text.split(" ");
    if (words.length > 1) {
      const half = Math.ceil(words.length / 2);
      kwLines = [words.slice(0, half).join(" "), words.slice(half).join(" ")];
    } else {
      kwLines = [kw.text];
    }
    const longest = Math.max(...kwLines.map((l) => l.length));
    kwFont = Math.min(160, Math.floor(980 / (0.86 * longest)));
  }
  return (
    <AbsoluteFill style={{ background: "#7ec8f0" }}>
      <ThreeCanvas
        width={1080}
        height={1920}
        dpr={1}
        gl={{ antialias: true, powerPreference: "high-performance", toneMappingExposure: 1.0 }}
        camera={{ fov: 46, near: 0.2, far: 140 }}
      >
        <Inner world={world} />
      </ThreeCanvas>
      {underwater && (
        <AbsoluteFill style={{ background: "rgba(20,90,160,0.32)" }} />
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
      {kw && (
        <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: (kw.top ?? 0.42) * 1920 }}>
          <div
            style={{
              fontFamily: "'DejaVu Sans', Arial, sans-serif",
              fontWeight: 900,
              fontSize: kwFont,
              lineHeight: 1.05,
              color: "#ffffff",
              textAlign: "center",
              maxWidth: 1000,
              whiteSpace: "nowrap",
              transform: `scale(${kwScale})`,
              WebkitTextStroke: "3px #000000",
              textShadow:
                "0 5px 0 #000, 5px 0 0 #000, -5px 0 0 #000, 0 -5px 0 #000, 5px 5px 0 #000, -5px -5px 0 #000, 5px -5px 0 #000, -5px 5px 0 #000, 0 10px 24px rgba(0,0,0,0.45)",
            }}
          >
            {kwLines.map((line, i) => (
              <div key={i}>{line}</div>
            ))}
          </div>
        </AbsoluteFill>
      )}
      {showPayoff && (
        <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 480 }}>
          <div
            style={{
              fontFamily: "'DejaVu Sans', Arial, sans-serif",
              fontWeight: 900,
              textAlign: "center",
              background: "rgba(10,16,48,0.85)",
              border: "6px solid #ffd21f",
              borderRadius: 28,
              padding: "28px 44px",
            }}
          >
            {PAYOFF_CARD.lines.map((line, i) => (
              <div
                key={i}
                style={{
                  fontSize: i === 1 ? 72 : 96,
                  lineHeight: 1.15,
                  color: i === 1 ? "#ffffff" : "#ffd21f",
                  WebkitTextStroke: "2px #000000",
                  textShadow: "0 4px 0 #000, 4px 0 0 #000, -4px 0 0 #000, 0 -4px 0 #000",
                  whiteSpace: "nowrap",
                }}
              >
                {line}
              </div>
            ))}
          </div>
        </AbsoluteFill>
      )}
      {dipOp > 0 && (
        <AbsoluteFill style={{ background: dipColor, opacity: dipOp }} />
      )}
      <Audio src={staticFile(STORY.voFile)} />
    </AbsoluteFill>
  );
};
