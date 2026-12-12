// Sandbox entry: ONLY the BenihPadiShort composition, so stills iteration does not bundle
// the ~40 videos in src/Root.tsx (webpack was the bottleneck on the shared-CPU box).
import { registerRoot, Composition } from "remotion";
import { BenihPadiShort, BENIH_FRAMES } from "../../videos/benih-padi/BenihPadi";
import { FPS } from "../../videos/benih-padi/story";

const Root: React.FC = () => (
  <Composition id="BenihPadiShort" component={BenihPadiShort} durationInFrames={BENIH_FRAMES} fps={FPS} width={1080} height={1920} />
);
registerRoot(Root);
