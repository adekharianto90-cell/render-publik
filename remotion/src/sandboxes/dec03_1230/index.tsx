// Sandbox entry HANYA untuk stills lokal Dec031230Short (komposisi belum
// terdaftar di Root.tsx — koordinator yang menggabungkan registrasi).
// Dipakai via BRIDGE_ENTRY=src/sandboxes/dec03_1230/index.tsx oleh
// scripts/dec03-1230-stills.mjs. JANGAN di-push sebagai entry utama.
import { Composition, registerRoot } from "remotion";
import { Dec03_1230Short, DEC03_1230_FRAMES } from "../../videos/dec03_1230/Dec03_1230";

export function RemotionRoot() {
  return (
    <Composition
      id="Dec031230Short"
      component={Dec03_1230Short}
      durationInFrames={DEC03_1230_FRAMES}
      fps={30}
      width={1080}
      height={1920}
    />
  );
}

registerRoot(RemotionRoot);
