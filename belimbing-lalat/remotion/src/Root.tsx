import { Composition } from "remotion";
import { BelimbingLalatShort, BELIMBINGLALAT_FRAMES } from "./videos/belimbing-lalat/BelimbingLalat";
import { FPS } from "./videos/belimbing-lalat/story";

export const Root: React.FC = () => (
  <Composition
    id="BelimbingLalatShort"
    component={BelimbingLalatShort}
    durationInFrames={BELIMBINGLALAT_FRAMES}
    fps={FPS}
    width={1080}
    height={1920}
  />
);
