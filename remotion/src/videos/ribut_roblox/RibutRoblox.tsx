// RibutRobloxShort — "Semua Dapat Kekuatan Hebat, Aku Cuma Bisa
// Mengulang 10 Detik #viral" — VIDEO TEST gaya RibutApaSih.
// 98 dtk = 2940 frame, 1080x1920, 30 fps. VO Bodi (placeholder bisu
// public/vo-ribut-roblox.mp3; VO asli di-mux belakangan).
// Caption LAPIS 1 (narasi bawah, putih tebal outline hitam, kata kunci
// kuning, maks 28 karakter/kelompok) + LAPIS 2 kata kunci kinetik BESAR
// di tengah (aturan font Beringin: min(160, 980 / (0.86 * panjang)),
// dua baris bila dua kata, pop scale-in 6 frame pertama jendela).
// HUD timer "0:10" kiri atas (merah "0:01" beat 6). Efek suara komik
// bentuk bintang: "BYUR!" (beat 4), "HONK! HONK!" (beat 5).
// Dip 8 frame di batas beat 6 (siang -> malam api, frame 1716) dan
// kembali siang (frame 2301).
import React, { useEffect, useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, useCurrentFrame } from "remotion";
import { staticFile } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { RibutWorld } from "./world";
import { FPS, TOTAL, STORY, captionAt, keywordAt, timerAt, inRewind } from "./story";

export const RIBUT_ROBLOX_FRAMES = TOTAL;

const Inner: React.FC<{ world: RibutWorld }> = ({ world }) => {
  const f = useCurrentFrame();
  const { camera, scene, gl } = useThree();
  useEffect(() => {
    const handle = delayRender("ribut-assets", { timeoutInMilliseconds: 25000 });
    // bayangan lembut PCFSoft (poles) — diaktifkan sekali di renderer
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

export const RibutRobloxShort: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  const kw = keywordAt(t);
  const timer = timerAt(t);
  const rw = inRewind(t);
  const world = useMemo(() => new RibutWorld(), []);
  // dip 8 frame di batas beat 6 (frame 1716) dan kembali siang (2301)
  let dipOp = 0;
  let dipColor = "#1a0a04";
  for (const [start, color] of [[1716, "#1a0a04"], [2301, "#ffe9b0"]] as const) {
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
  // efek suara komik bentuk bintang
  const sfx = t >= 39.4 && t < 42.6 ? "BYUR!" : t >= 47.0 && t < 52.0 ? "HONK! HONK!" : null;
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
      {/* HUD timer kiri atas */}
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "flex-start", paddingTop: 48, paddingLeft: 44 }}>
        <div
          style={{
            fontFamily: "'DejaVu Sans', Arial, sans-serif",
            fontWeight: 900,
            fontSize: 64,
            lineHeight: 1,
            color: timer.red ? "#ff2a1a" : "#ffffff",
            background: "rgba(10,10,10,0.72)",
            border: `5px solid ${timer.red ? "#ff2a1a" : "#ffd21f"}`,
            borderRadius: 18,
            padding: "14px 26px",
            WebkitTextStroke: "2px #000000",
            textShadow: "0 3px 0 #000, 3px 0 0 #000, -3px 0 0 #000, 0 -3px 0 #000",
          }}
        >
          {timer.text}
        </div>
      </AbsoluteFill>
      {sfx && (
        <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 300 }}>
          <div
            style={{
              fontFamily: "'DejaVu Sans', Arial, sans-serif",
              fontWeight: 900,
              fontSize: sfx.length > 6 ? 64 : 84,
              color: "#ffffff",
              background: "#ff7a1a",
              border: "5px solid #000000",
              borderRadius: 24,
              padding: "10px 30px",
              transform: "rotate(-4deg)",
              WebkitTextStroke: "2px #000000",
              textShadow: "0 3px 0 #000, 3px 0 0 #000, -3px 0 0 #000, 0 -3px 0 #000",
            }}
          >
            {sfx}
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
      {rw > 0 && (
        <AbsoluteFill style={{ background: "#3a9bff", opacity: rw * 0.22 }} />
      )}
      {dipOp > 0 && (
        <AbsoluteFill style={{ background: dipColor, opacity: dipOp }} />
      )}
      <Audio src={staticFile(STORY.voFile)} />
    </AbsoluteFill>
  );
};
