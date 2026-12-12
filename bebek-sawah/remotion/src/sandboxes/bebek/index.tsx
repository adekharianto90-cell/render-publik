// Sandbox entry: ONLY BebekSawahShort, so stills iteration does not bundle the whole project.
import { registerRoot, Composition } from "remotion";
import { BebekSawahShort, BEBEK_FRAMES } from "../../videos/bebek-sawah/BebekSawah";
import { FPS } from "../../videos/bebek-sawah/story";

const Root: React.FC = () => (
  <Composition id="BebekSawahShort" component={BebekSawahShort} durationInFrames={BEBEK_FRAMES} fps={FPS} width={1080} height={1920} />
);
registerRoot(Root);
