// Sandbox entry: ONLY AyamCabaiShort, so stills iteration does not bundle the whole project.
import { registerRoot, Composition } from "remotion";
import { AyamCabaiShort, AYAMCABAI_FRAMES } from "../../videos/ayam-cabai/AyamCabai";
import { FPS } from "../../videos/ayam-cabai/story";

const Root: React.FC = () => (
  <Composition id="AyamCabaiShort" component={AyamCabaiShort} durationInFrames={AYAMCABAI_FRAMES} fps={FPS} width={1080} height={1920} />
);
registerRoot(Root);
