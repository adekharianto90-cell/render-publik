// Sandbox entry: ONLY KambingManggaShort, so stills iteration does not bundle the whole project.
import { registerRoot, Composition } from "remotion";
import { KambingManggaShort, KAMBINGMANGGA_FRAMES } from "../../videos/kambing-mangga/KambingMangga";
import { FPS } from "../../videos/kambing-mangga/story";

const Root: React.FC = () => (
  <Composition id="KambingManggaShort" component={KambingManggaShort} durationInFrames={KAMBINGMANGGA_FRAMES} fps={FPS} width={1080} height={1920} />
);
registerRoot(Root);
