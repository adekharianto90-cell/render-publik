// Sandbox entry: ONLY RubuhaTytoShort, so stills iteration does not bundle the whole project.
import { registerRoot, Composition } from "remotion";
import { RubuhaTytoShort, RUBUHATYTO_FRAMES } from "../../videos/rubuha-tyto/RubuhaTyto";
import { FPS } from "../../videos/rubuha-tyto/story";

const Root: React.FC = () => (
  <Composition id="RubuhaTytoShort" component={RubuhaTytoShort} durationInFrames={RUBUHATYTO_FRAMES} fps={FPS} width={1080} height={1920} />
);
registerRoot(Root);
