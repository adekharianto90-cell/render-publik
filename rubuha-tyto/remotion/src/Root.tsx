import { Composition } from "remotion";
import { RubuhaTytoShort, RUBUHATYTO_FRAMES } from "./videos/rubuha-tyto/RubuhaTyto";
import { FPS } from "./videos/rubuha-tyto/story";

export function RemotionRoot() {
  return (
    <Composition id="RubuhaTytoShort" component={RubuhaTytoShort} durationInFrames={RUBUHATYTO_FRAMES} fps={FPS} width={1080} height={1920} />
  );
}
