import { Composition } from "remotion";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";
import { RianShort, RIAN_FRAMES } from "./videos/rian/Rian";
import { SerulingShort, SERULING_FRAMES } from "./videos/seruling/Seruling";
import { AyamShort, AYAM_FRAMES } from "./videos/ayam/Ayam";
import { PerahuShort, PERAHU_FRAMES } from "./videos/perahu/Perahu";
import { JendelaShort, JENDELA_FRAMES } from "./videos/jendela/Jendela";
import { SepedaShort, SEPEDA_FRAMES } from "./videos/sepeda/Sepeda";
import { BuTiniShort, BUTINI_FRAMES } from "./videos/butini/BuTini";
import { FPS } from "./videos/bridge/story";

// ADAPTATION (repo merge 2026-11-24): the repo's Bridge.tsx exports
// BridgeShort / BRIDGE_FRAMES (= TOTAL, 2025 frames), not the starter's
// Bridge / DURATION_FRAMES. This file is project glue, not repo code.
//
// STAGING FILE for the Sepeda render only: 8 compositions (7 already on
// GitHub + SepedaShort). Do NOT use the 13-composition Root.tsx yet — the
// 5 BuTini variant folders are not in the repo, so registering them would
// break tsc. Upload THIS file as remotion/src/Root.tsx.
export function RemotionRoot() {
  return (
    <>
    <Composition
      id="BridgeShort"
      component={BridgeShort}
      durationInFrames={BRIDGE_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="RianShort"
      component={RianShort}
      durationInFrames={RIAN_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="SerulingShort"
      component={SerulingShort}
      durationInFrames={SERULING_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="AyamShort"
      component={AyamShort}
      durationInFrames={AYAM_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="PerahuShort"
      component={PerahuShort}
      durationInFrames={PERAHU_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="JendelaShort"
      component={JendelaShort}
      durationInFrames={JENDELA_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="SepedaShort"
      component={SepedaShort}
      durationInFrames={SEPEDA_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    <Composition
      id="BuTiniShort"
      component={BuTiniShort}
      durationInFrames={BUTINI_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
    />
    </>
  );
}
