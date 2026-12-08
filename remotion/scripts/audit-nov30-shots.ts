// Audit the Rian camera planner over all 5 Nov 30 stories (28 Nov 2026).
// For every scene: which shot does planShots pick as shot 2, is it risky,
// and did the planner fall back to a single wide (no reframe)?
// Usage: ./node_modules/.bin/esbuild scripts/audit-nov30-shots.ts --bundle --platform=node --format=esm --outfile=/tmp/audit-nov30-shots.mjs && node /tmp/audit-nov30-shots.mjs
import { planShots, shotRisky } from "../src/videos/nov30_rian/rianCam";
import { STORY as S0700, SCENE_FRAMES as F0700, TOTAL as T0700 } from "../src/videos/nov30_0700/story";
import { STORY as S1230, SCENE_FRAMES as F1230, TOTAL as T1230 } from "../src/videos/nov30_1230/story";
import { STORY as S1600, SCENE_FRAMES as F1600, TOTAL as T1600 } from "../src/videos/nov30_1600/story";
import { STORY as S1900, SCENE_FRAMES as F1900, TOTAL as T1900 } from "../src/videos/nov30_1900/story";
import { STORY as S2200, SCENE_FRAMES as F2200, TOTAL as T2200 } from "../src/videos/nov30_2200/story";

const WORLDS = [
  ["0700", S0700, F0700, T0700],
  ["1230", S1230, F1230, T1230],
  ["1600", S1600, F1600, T1600],
  ["1900", S1900, F1900, T1900],
  ["2200", S2200, F2200, T2200],
] as const;

let riskyPicked = 0, noReframe = 0, total = 0;
for (const [w, story, SF, TOT] of WORLDS) {
  console.log(`\n########## ${w} ##########`);
  for (const scene of story.scenes) {
    total++;
    const sceneLen = Math.min(SF, TOT - (scene.id - 1) * SF);
    const plan = planShots(scene as never, sceneLen);
    const shots = scene.shots ?? [scene.cam];
    if (plan.length === 1) {
      noReframe++;
      const riskyList = shots.slice(1).map((s, i) => `shots[${i + 1}]${shotRisky(s, scene.chars) ? "=RISKY" : "=safe"}`).join(", ");
      console.log(`  scene ${scene.id} "${scene.name}": NO-REFRAME (single wide) — later shots: ${riskyList}`);
      continue;
    }
    const shot2 = plan[1].shot;
    const idx = shots.findIndex((s) => s.pos === shot2.pos && s.target === shot2.target);
    const risky = shotRisky(shot2, scene.chars);
    const shot1Risky = shotRisky(plan[0].shot, scene.chars);
    if (risky) riskyPicked++;
    console.log(`  scene ${scene.id} "${scene.name}": shot2=shots[${idx}]${risky ? " *** RISKY ***" : ""}${shot1Risky ? " (shot1 RISKY too)" : ""} glide=${plan[1].glideLen ?? 0}f`);
  }
}
console.log(`\nTOTAL scenes: ${total} | risky shot2 picked: ${riskyPicked} | no-reframe fallbacks: ${noReframe}`);
if (riskyPicked > 0) process.exit(1);
