// Dec02_0700Short — Putri Malu, Rabu 2 Desember 2026, 07:00 WIB.
// 111 dtk = 3330 frame, 1080x1920, 30 fps. VO Bodi (placeholder bisu
// public/vo-dec02-0700.mp3; VO asli di-mux belakangan).
// Caption LAPIS 1 (narasi bawah, gaya SawitBadak: putih tebal, outline
// hitam, kata kunci kuning) + LAPIS 2 kata kunci kinetik BESAR di tengah
// layar (fontSize menyesuaikan panjang kata supaya tidak terpotong di
// tepi: min(160, 980 / (0.62 * panjang)), pop scale-in ~6 frame),
// hanya selama jendela keyword.
// Grammar Rian: flash putih 4 frame di akhir adegan 1 (frame 282-285),
// dip 8 frame di batas adegan 4 (pagi -> sore, frame 726-733), kick
// 7 frame di awal beat 7 (di butini.ts KICKS).
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { BuTiniWorld } from "./butini";
import { FPS, TOTAL, STORY, sceneAt, captionAt, keywordAt } from "./story";

export const DEC02_0700_FRAMES = TOTAL;

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new BuTiniWorld(), []);
  if (scene.background !== world.background) scene.background = world.background;
  world.update(sceneAt(f), f, camera as THREE.PerspectiveCamera);
  return <primitive object={world.root} dispose={null} />;
};

export const Dec02_0700Short: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  const kw = keywordAt(t);
  // flash putih 4 frame di akhir adegan 1 (adegan 1 berakhir frame 286)
  const FLASH = [1, 0.75, 0.45, 0.2];
  const flashOp = f >= 282 && f < 286 ? FLASH[f - 282] : 0;
  // dip 8 frame di batas adegan 4 (frame 730): pagi cerah -> sore keemasan
  let dipOp = 0;
  const k = f - 726;
  if (k >= 0 && k < 4) dipOp = (k + 1) / 4;
  else if (k >= 4 && k < 8) dipOp = 1 - (k - 3) / 4;
  // kata kunci kinetik: pop scale-in 6 frame pertama jendela.
  // Kata kunci dua kata dipecah jadi DUA BARIS (font tetap besar) —
  // satu baris "JANGAN DISENTUH" pada 105px terbukti terpotong di kedua
  // tepi (lebar huruf DejaVu 900 ~0,86 em/karakter, bukan 0,62).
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
    <AbsoluteFill style={{ background: "#a8d8e8" }}>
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
      {kw && (
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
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
      {flashOp > 0 && (
        <AbsoluteFill style={{ background: "#ffffff", opacity: flashOp }} />
      )}
      {dipOp > 0 && (
        <AbsoluteFill style={{ background: "#ffd9a0", opacity: dipOp }} />
      )}
      <Audio src={staticFile(STORY.voFile)} />
    </AbsoluteFill>
  );
};
