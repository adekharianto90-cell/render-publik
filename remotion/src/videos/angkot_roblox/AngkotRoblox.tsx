// AngkotRobloxShort — "Kenapa Ada Sopir Angkot yang Kelamaan Nunggu
// Penumpang? #viral" — VIDEO BARU gaya Roblox-blocky (three.js +
// Remotion). 98,22 dtk = 2947 frame, 1080x1920, 30 fps. VO Bodi
// (placeholder bisu public/vo-angkot-roblox.mp3; VO asli di-mux belakangan).
// Caption LAPIS 1 (narasi bawah, putih tebal outline hitam, kata kunci
// kuning, maks 28 karakter/kelompok, TIMING KATA ASLI faster-whisper) +
// LAPIS 2 kata kunci kinetik BESAR di tengah (aturan font template:
// min(160, 980 / (0.86 * panjang)), dua baris bila dua kata, pop scale-in
// 6 frame pertama jendela). Scene 10: kartu stat "Rp12.000.000" +
// "rugi 30 rb × 400 malam" sebagai overlay DOM (bukan keyword).
// TIDAK ada HUD timer, TIDAK ada efek rewind, TIDAK ada SFX burst komik
// (nada video ini HARU, bukan komik).
// Dip 8 frame di batas siang -> malam (frame 501) dan malam -> fajar
// (frame 2684).
import React, { useEffect, useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, useCurrentFrame } from "remotion";
import { staticFile } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { AngkotWorld } from "./world";
import { FPS, TOTAL, STORY, captionAt, keywordAt, STAT_CARD, statCardAt } from "./story";

export const ANGKOT_ROBLOX_FRAMES = TOTAL;

const Inner: React.FC<{ world: AngkotWorld }> = ({ world }) => {
  const f = useCurrentFrame();
  const { camera, scene, gl } = useThree();
  useEffect(() => {
    const handle = delayRender("angkot-assets", { timeoutInMilliseconds: 25000 });
    // bayangan lembut PCFSoft — diaktifkan sekali di renderer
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

export const AngkotRobloxShort: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  const kw = keywordAt(t);
  const showStat = statCardAt(t);
  const world = useMemo(() => new AngkotWorld(), []);
  // dip 8 frame di batas siang -> malam (frame 501) dan malam -> fajar (2684)
  let dipOp = 0;
  let dipColor = "#0a1030";
  for (const [start, color] of [[501, "#0a1030"], [2684, "#ffe9b0"]] as const) {
    const k = f - start;
    if (k >= 0 && k < 4) { dipOp = (k + 1) / 4; dipColor = color; }
    else if (k >= 4 && k < 8) { dipOp = 1 - (k - 3) / 4; dipColor = color; }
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
        camera={{ fov: 46, near: 0.2, far: 120 }}
      >
        <Inner world={world} />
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
      {showStat && (
        <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 520 }}>
          <div
            style={{
              fontFamily: "'DejaVu Sans', Arial, sans-serif",
              fontWeight: 900,
              textAlign: "center",
              background: "rgba(10,16,48,0.85)",
              border: "6px solid #ffd21f",
              borderRadius: 28,
              padding: "28px 48px",
            }}
          >
            <div
              style={{
                fontSize: 110,
                lineHeight: 1.05,
                color: "#ffd21f",
                WebkitTextStroke: "2px #000000",
                textShadow: "0 4px 0 #000, 4px 0 0 #000, -4px 0 0 #000, 0 -4px 0 #000",
                whiteSpace: "nowrap",
              }}
            >
              {STAT_CARD.value}
            </div>
            <div
              style={{
                fontSize: 52,
                lineHeight: 1.2,
                color: "#ffffff",
                WebkitTextStroke: "2px #000000",
                textShadow: "0 3px 0 #000, 3px 0 0 #000, -3px 0 0 #000, 0 -3px 0 #000",
                whiteSpace: "nowrap",
              }}
            >
              {STAT_CARD.text}
            </div>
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
