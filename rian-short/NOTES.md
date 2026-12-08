# Rian / Larangan Mandi Setelah Pukul 5 Sore — notes

## Facts / sources
- Script: `SCRIPT.md`, verbatim copy of the user's `1_1_40dl.txt` (Indonesian, 200 words).
  The story is the user's own: a village bans bathing after 5 p.m.; Rian dismisses it,
  bathes at 6 p.m., hears a woman's voice from the well, learns from the village head
  that a woman drowned in the well near nightfall, then always locks the bathroom door —
  until a voice speaks from inside the bucket.
- VO: `voice/voice.wav` — the user's uploaded
  `Generated_Audio_November_24__2026_-_1_39AM_4_ayk4.wav`, 108.76 s, 24 kHz mono,
  resampled to 48 kHz mono. Used exactly as supplied; never regenerated, never translated.
- Word timings: `voice/words.json` (207 words) from faster-whisper "small", language id,
  word_timestamps on, VAD on. Hand-fixed to the script spelling only (tahayul→takhayul,
  cam→jam, Kalo→Kalau, balam→malam, Kesokan→Keesokan; "malah petaka" merged to
  "malapetaka"). Timings are STT-measured, not invented. STT segment starts (s):
  0.00, 4.91, 9.57, 14.45, 19.72, 24.58, 28.14, 32.70, 37.64, 43.19, 48.14, 52.67,
  58.30, 60.94, 65.05, 69.63, 74.54, 77.15, 82.49, 89.47, 92.82, 97.42, 101.74, 106.92.
- Style: the `cartoon-3d-short` skill (three.js + Remotion, "2D characters in a colourful
  3D world"). The bridge project's town/river/sky/lighting/post chain is reused as the
  village; the well, bathroom hut, bucket and clock post are new. No captions, no labels.

## Shot list (15 shots, 3263 frames, 1080x1920, 30 fps)
| shot | frames | time | light | what |
|---|---|---|---|---|
| 1 | 0-147 | 0.0-4.9 | day | Village wide, hook: the strange rule |
| 2 | 147-287 | 4.9-9.6 | day | The rule: nobody bathes after 5 p.m. |
| 3 | 287-433 | 9.6-14.4 | day | Even visitors must obey; Rian introduced |
| 4 | 433-591 | 14.4-19.7 | day | Rian: it is only superstition (CU) |
| 5 | 591-737 | 19.7-24.6 | day | "How could an evening bath bring disaster?" |
| 6 | 737-981 | 24.6-32.7 | day | 16:50 rush; clock insert 16:50 (f 790-850) |
| 7 | 981-1129 | 32.7-37.6 | golden | Rian alone at dusk, waiting until 6 p.m. |
| 8 | 1129-1296 | 37.6-43.2 | golden | Bathroom: Rian pours water |
| 9 | 1296-1444 | 43.2-48.1 | golden | Voice from the well |
| 10 | 1444-1725 | 48.1-57.5 | golden | "Belum selesai mandinya?"; clock 18:05 (f 1580+) |
| 11 | 1725-1951 | 57.5-65.0 | golden | "Sekarang giliranku!"; Rian runs, sandals left |
| 12 | 1951-2236 | 65.0-74.5 | day | Next morning: the village head |
| 13 | 2236-2689 | 74.5-89.6 | golden | Flashback: the woman at the well (silhouette only) |
| 14 | 2689-3024 | 89.6-100.8 | day | Rian understands; locks the bathroom door |
| 15 | 3024-3263 | 100.8-108.8 | night | Voice from inside the bucket |

## Adaptations from the skill (and why)
- The skill says "English only" for the bridge videos. This video is Indonesian because
  the user supplied an Indonesian script and Indonesian VO; the narration is Indonesian.
  All on-screen rules still hold (no captions, no labels).
- The video is 108.76 s, longer than the skill's usual 55-70 s, because the VO is
  108.76 s; the full VO is kept, nothing is cut.
- New light preset "night" added (lights.ts / grade.ts / world.ts cloud maps): the skill
  only had day/golden, and the bucket scene is at night.
- The bridge world is reused as the village (town, houses, sky, river in the background);
  Rian's cameras look +z into the town so the bridge stays out of frame. The well,
  bathroom hut, bucket and clock post are new geometry in world.ts. The bridge's rule
  sign is hidden; the bridge snap/fall effects are unused.
- Characters use the skill's bean-head system (toon.ts): Rian is a new outfit (white
  tee, short black hair). All characters share the same head construction — Rian does
  NOT get the oversized round head of the user's earlier motion-graphic Rian clips;
  that is a different character system and is noted as a limitation below.
- The drowned woman is a dark silhouette at the well only, never a speaking character;
  no character speaks on screen (mouths closed, no lip-sync), per the narration-video rule.
- Sound is a new lightweight pipeline (rian-short/audio/mix.py) reusing the bridge
  dsp.py helpers, not the bridge's march music/timeline: original pentatonic pluck
  score, synthesized SFX (rush steps, pour, well echo, run steps, lock click, bucket
  knock, birds/crickets beds). Mix: music +3 dB, SFX -6 dB, voice unchanged; master
  -15 LUFS, true peak <= -1 dBTP (bridge-style look-ahead limiter).

## Fixes found in look checks
- Stills x_1200 (bathroom) and x_3200 (night) were a blurred wall: Rian and the bucket
  were placed at z = 51.8, inside the hut (front wall at z = 51.25). Moved to
  RIAN_HUT z = 50.4 / BUCKET z = 50.6, in front of the door. Cameras and DOF retargeted.
- Still x_70 (village wide): Rian at (0, 48) was hidden behind the well (3, 47). Moved
  Rian's square mark to (-2, 47) and retargeted shots 2-5 cameras to him.
- Shot 13: Rian at (0, 44) blocked the woman at the well from the camera; moved to (-2, 45).
- Clock inserts: the clock card sat at the same depth as its wooden post, so the post
  split the face, and the card (0.95 m) was far too big. Post moved to (2.0, 45.5) so
  its board never frames Rian's head; card moved 0.35 m in front of the board, shrunk
  to 0.70 m; insert cameras pulled back to 3.1 m.
- Shot 11 (run): Rian ran laterally across the street (x -6 to +6) and was metres
  outside the 9:16 frame's narrow horizontal fov — the still showed an empty street.
  A lateral run can never fit 9:16 from inside the street (half-width is only ~0.22x
  distance). Re-routed diagonally from the hut toward the street/camera, with the
  camera retreating as he approaches; viewOf picks the front view for a toward-camera run.
- Shot 13 (flashback): cameras were ~2-3 m from the woman — her head filled the frame
  and the well rim filled the bottom half. Pulled back to ~5 m. Then the woman stood at
  the well's near edge so the hanging bucket sat on her head like a hat, and Rian was
  out of frame: moved her beside the well and Rian into the foreground. Then shooting
  from behind the well hid Rian behind the rim and cut the woman at the frame edge.
  Final layout: street-side cameras, the woman standing in front of the well rim
  (3, 45.0) so nothing blocks her, Rian foreground-left (0.5, 44.5).
- Shot 8 (pour): S8b was a face-only close-up — no bucket, no water. Pulled back to
  ~3 m so Rian, the bucket and the splash are all in frame.
- Shot 15 (night): camera ~2 m from Rian — only his torso and legs were in frame.
  Pulled back to ~5 m.
- Shot 14 (lock): S14b was still only ~1.7 m from Rian — the still was a giant face
  cut off at every edge. Pulled back to ~4.3 m so Rian, the hut door and the lock
  are all in frame.
- Shot 11 (run): in front view the march lifts each foot ~4% of body height per step
  (bodyFront lift), so a run still reads as subtle bob + foot lift + approach + SFX
  footsteps, not a side-view stride. That is the skill's front-view march, not a bug.

## Verification
- `npx tsc --noEmit` in `remotion/`: passes.
- Stills QA (`python3 scripts/short_qa.py <still> out/rian/qa_stills/<frame>`): all 14
  checked stills pass (no black/white frames). Mean luma: x_70 0.588, x_350 0.529,
  x_820 0.554, x_1200 0.380, x_1250 0.303, x_1500 0.381, x_1650 0.369, x_1820 0.299,
  x_1900 0.304, x_2150 0.629, x_2300 0.301, x_2500 0.289, x_2950 0.479, x_3200 0.142
  (night); black fraction <= 0.062 everywhere, white fraction ~0.
- Audio: `mix.wav` 108.76 s, 48 kHz stereo; -15.02 LUFS integrated, true peak -1.20 dBTP
  (ffmpeg ebur128 cross-check -15.0 LUFS). Voice unchanged; music +3 dB, SFX -6 dB.
- Full-video QA (short_qa.py on video) could not run: no full video exists (see Render status).

## Render status (2026-11-24)
- All 15 shots verified as stills (see out/rian/x_*.jpg); `npx tsc --noEmit` passes.
- The full 2K render (1440x2560, 3263 frames) could NOT be completed on this machine:
  1. Attempt 1 (concurrency 2): page never became ready — `TimeoutError: waiting for
     the page to render the React component failed: timeout 33000ms exceeded` at frame 0.
     Fixed with `--concurrency 1 --timeout 120000`.
  2. Attempt 2: `TypeError: The "height" prop passed to stitchFramesToVideo() must be
     an integer, but is 2559.9359999999997` — `--scale 1.3333` gives 1920*1.3333 =
     2559.936, not an integer. Fixed with `--scale 1.3333333333333333` (= 4/3 exactly,
     1080*4/3 = 1440, 1920*4/3 = 2560). Note for the skill: `--scale 1.3333` is wrong
     by this exact amount; use the full 4/3.
  3. Attempt 3 (fixed flags): rendered, but ~15 s/frame at 2K in software WebGL
     (swangle) on this 1.5-CPU box — 22 frames in ~7 min, Remotion estimated 17 h
     for 3263 frames. A 30-frame test at 0.5 scale still took ~8 s/frame, so the
     cost is mostly fixed per-frame work (scene update + canvas character textures
     + post passes), not pixels; lowering the resolution does not save the render.
     Killed at frame 22.
- Proof segment rendered instead: `remotion/out/rian/proof_hook.mp4` (frames 0-149,
  the hook / village wide, 5 s at 1440x2560, 14.5 MB, PROOF_EXIT=0) + `proof_hook_final.mp4`
  (same, muxed with the first 5 s of the mix). It proves the 2K pipeline end-to-end.
  QA on it (`python3 scripts/short_qa.py out/rian/proof_hook_final.mp4 out/rian/qa_proof out/rian/shots.json`):
  SPECS 1440x2560 30 fps, 150 frames, 5.000 s, AAC 48 kHz stereo; loudness -15.0 LUFS,
  LRA 2.8, peak -1.0 dBFS; silences none; black [], unplanned white [], frozen spans [],
  pops []; motion mean diff 4.17, held frames 0%; shot 1 luma 0.581, flash frames
  147-149 luma 0.892 (planned flash). No issues found.
- To render the full video, run this on a machine with a real GPU (or much more CPU):
  `cd remotion && TEMP=$PWD/../../.remotion-tmp TMP=$PWD/../../.remotion-tmp npx remotion render src/index.ts RianShort out/rian/video.mp4 --codec h264 --crf 16 --scale 1.3333333333333333 --gl=swangle --concurrency 1 --timeout 120000`
  then mux: `ffmpeg -i out/rian/video.mp4 -i ../../rian-short/audio/mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -shortest out/rian/final.mp4`
  (Remotion writes a silent audio track; the mix is 48 kHz, exactly 108.76 s.)

## Still missing / imperfect
- Kenney CC0 GLB props are missing (official download blocked 403, as in the bridge
  project): lanterns, carts, stalls, windmill, canoe, flowers, grass, lilies are skipped
  (26 404s in the render log, handled gracefully). The well/hut/bucket are built from
  painted geometry instead.
- Villagers use the bridge's townsfolk outfits (top hats, bonnets) — European town folk,
  not Indonesian village dress. Rian and the village head are new outfits; the crowd
  was not re-dressed.
- The grass ground is bright green in the wide shot (bridge palette), more saturated
  than the skill's muted town look.
- The limiter works hard on the VO's loudest peaks (max gain reduction ~8.9 dB) to hold
  -15 LUFS with true peak -1.20 dBTP; loud words may sound slightly squashed.
- No full 2K render yet at the time of writing (see final report for the render status).
