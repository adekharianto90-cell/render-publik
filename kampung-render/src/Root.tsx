import { Composition } from "remotion";
import { KampungWorld, KAMPUNG_FRAMES } from "./videos/kampung/Kampung";

export function RemotionRoot() {
  return (
    <Composition
      id="KampungWorld"
      component={KampungWorld}
      durationInFrames={KAMPUNG_FRAMES}
      fps={30}
      width={1080}
      height={1920}
    />
  );
}
