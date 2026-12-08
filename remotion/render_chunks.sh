#!/bin/bash
# RianShort full 2K render — chunked per shot, resumable.
# Re-running this script skips chunks already completed (progress.json + ffprobe check).
# Run detached: setsid nohup bash render_chunks.sh > driver.log 2>&1 < /dev/null &
# Started: user said "Render" 2026-11-24 after being told ~17 h on this machine.
# SPEED SWITCH 2026-11-25 02:44 WIB (user: "kebut terus, gunakan sumber daya yang
# bisa proses cepat"): shots are now rendered at 1080p (scale 1.0) and upscaled
# to 1440x2560 with ffmpeg lanczos. Final chunks are still 1440x2560, so
# chunk_ok and the concat/mux steps are unchanged. Shot 01 stays native 2K.
# Why: this VM has no GPU and only 1.5 shared CPUs; even a 0.5-scale test took
# ~8 s/frame, and --concurrency 2 already failed (page never ready). 1080p is
# the fastest local path (~13 h est. vs ~17 h at native 2K); a GPU machine is
# the only real fix (see rian-short/NOTES.md).
# PARTS SWITCH 2026-11-25 ~05:50 WIB (user: "jika ada masalah, langsung saja
# perbaiki tanpa harus menunggu saya"): each shot is now rendered in 35-frame
# parts (shotNN.p<startframe>.mp4, 1080p) that are saved as they finish, then
# concatenated and upscaled. Why: the machine keeps restarting and drivers
# launched from background runs die in ~1 min while main-chat drivers survive
# only ~9-22 min, but one shot needs ~35-45 min continuous — so shot 02 kept
# restarting from frame 0 (best run only 63/140, then killed). A 35-frame part
# takes ~11-13 min, fits inside a survival window, and a death now loses at
# most one part instead of the whole shot. Re-running the script skips parts
# already on disk (part_ok). Nothing else changed: same scale, same upscale,
# same final 1440x2560 output.
set -u
cd ~/workspace/cartoon-3d-short-project/remotion || exit 1
export TEMP="$PWD/../../.remotion-tmp" TMP="$PWD/../../.remotion-tmp"
CHUNK_DIR="$PWD/out/rian/chunks"
mkdir -p "$CHUNK_DIR"
LOG="$CHUNK_DIR/render.log"
PROGRESS="$CHUNK_DIR/progress.json"
[ -f "$PROGRESS" ] || echo '{"started": "2026-11-24", "chunks": {}}' > "$PROGRESS"

log() { echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $*" | tee -a "$LOG"; }

# shot:id start end(frames, inclusive) — from rian-short/NOTES.md shot list
SHOTS="01 0 146
02 147 286
03 287 432
04 433 590
05 591 736
06 737 980
07 981 1128
08 1129 1295
09 1296 1443
10 1444 1724
11 1725 1950
12 1951 2235
13 2236 2688
14 2689 3023
15 3024 3262"

mark_done() { # shot start end file size secs
  python3 - "$PROGRESS" "$1" "$2" "$3" "$4" "$5" "$6" <<'PY'
import json, sys
p, shot, start, end, f, size, secs = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], int(sys.argv[6]), float(sys.argv[7])
d = json.load(open(p))
d.setdefault("chunks", {})[shot] = {"start": start, "end": end, "frames": end - start + 1,
  "file": f, "size": size, "render_seconds": round(secs, 1), "status": "done",
  "finished_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()}
json.dump(d, open(p, "w"), indent=1)
PY
}
mark_failed() { # shot start end error
  python3 - "$PROGRESS" "$1" "$2" "$3" "$4" <<'PY'
import json, sys
p, shot, start, end, err = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
d = json.load(open(p))
d.setdefault("chunks", {})[shot] = {"start": start, "end": end, "frames": end - start + 1,
  "status": "failed", "error": err[-500:],
  "finished_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()}
json.dump(d, open(p, "w"), indent=1)
PY
}
chunk_ok() { # file expected_frames -> 0/1
  local f="$1" exp="$2"
  [ -f "$f" ] || return 1
  local dur w h
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" 2>/dev/null) || return 1
  w=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$f" 2>/dev/null)
  [ "$w" = "1440,2560" ] || return 1
  python3 -c "import sys; sys.exit(0 if abs(float('$dur') - $exp/30.0) <= 0.12 else 1)" 2>/dev/null
}

part_ok() { # file expected_frames (1080p part) -> 0/1
  local f="$1" exp="$2"
  [ -f "$f" ] || return 1
  local dur w
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" 2>/dev/null) || return 1
  w=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$f" 2>/dev/null)
  [ "$w" = "1080,1920" ] || return 1
  python3 -c "import sys; sys.exit(0 if abs(float('$dur') - $exp/30.0) <= 0.12 else 1)" 2>/dev/null
}

log "driver started pid $$"

echo "$SHOTS" | while read -r shot start end; do
  frames=$((end - start + 1))
  out="out/rian/chunks/shot${shot}.mp4"
  if chunk_ok "$out" "$frames"; then
    log "shot $shot ($start-$end, $frames frames): already done, skipping"
    continue
  fi
  log "shot $shot ($start-$end, $frames frames): rendering in 35-frame parts"
  t0=$(date +%s)
  ok=0
  parts_ok=1; have1080=0
  if part_ok "$out.1080.mp4" "$frames"; then
    log "shot $shot 1080p file already complete, upscaling only"
    have1080=1
  else
    p=$start
    while [ $p -le $end ]; do
      pend=$((p + 34)); [ $pend -gt $end ] && pend=$end
      pframes=$((pend - p + 1))
      part="$CHUNK_DIR/shot${shot}.p${p}.mp4"
      if part_ok "$part" "$pframes"; then
        log "shot $shot part $p-$pend: already done"
      else
        patt=0; pok=0
        while [ $patt -lt 2 ]; do
          patt=$((patt + 1))
          if npx remotion render src/index.ts RianShort "$part" --codec h264 --crf 16 \
              --scale 1.0 --gl=swangle --concurrency 1 --timeout 120000 \
              --frames "${p}-${pend}" --muted >> "$CHUNK_DIR/shot${shot}.log" 2>&1 \
              && part_ok "$part" "$pframes"; then
            pok=1; break
          fi
          log "shot $shot part $p-$pend attempt $patt failed, tail: $(tail -5 "$CHUNK_DIR/shot${shot}.log" | tr '\n' ' ' | cut -c1-300)"
          sleep 20
        done
        if [ $pok -ne 1 ]; then parts_ok=0; break; fi
      fi
      p=$((pend + 1))
    done
  fi
  if [ $parts_ok -eq 1 ] && [ $have1080 -eq 0 ]; then
    : > "$CHUNK_DIR/parts_${shot}.txt"
    p=$start
    while [ $p -le $end ]; do
      pend=$((p + 34)); [ $pend -gt $end ] && pend=$end
      echo "file '$CHUNK_DIR/shot${shot}.p${p}.mp4'" >> "$CHUNK_DIR/parts_${shot}.txt"
      p=$((pend + 1))
    done
    if ! ffmpeg -y -v error -f concat -safe 0 -i "$CHUNK_DIR/parts_${shot}.txt" -c copy "$out.1080.mp4" >> "$CHUNK_DIR/shot${shot}.log" 2>&1 \
        || ! part_ok "$out.1080.mp4" "$frames"; then
      log "shot $shot stream-copy concat failed, retrying with re-encode"
      if ! ffmpeg -y -v error -f concat -safe 0 -i "$CHUNK_DIR/parts_${shot}.txt" -c:v libx264 -crf 16 -pix_fmt yuv420p "$out.1080.mp4" >> "$CHUNK_DIR/shot${shot}.log" 2>&1 \
          || ! part_ok "$out.1080.mp4" "$frames"; then
        log "shot $shot concat failed, tail: $(tail -5 "$CHUNK_DIR/shot${shot}.log" | tr '\n' ' ' | cut -c1-300)"
        parts_ok=0
      fi
    fi
  fi
  if [ $parts_ok -eq 1 ]; then
    if ffmpeg -y -v error -i "$out.1080.mp4" -vf scale=1440:2560:flags=lanczos -c:v libx264 -crf 16 -pix_fmt yuv420p "$out" >> "$CHUNK_DIR/shot${shot}.log" 2>&1 \
       && chunk_ok "$out" "$frames"; then
      rm -f "$out.1080.mp4" "$CHUNK_DIR"/shot${shot}.p*.mp4
      ok=1
    else
      log "shot $shot upscale failed, tail: $(tail -5 "$CHUNK_DIR/shot${shot}.log" | tr '\n' ' ' | cut -c1-300)"
    fi
  fi
  t1=$(date +%s)
  if [ $ok -eq 1 ]; then
    sz=$(stat -c%s "$out")
    mark_done "$shot" "$start" "$end" "$out" "$sz" "$((t1 - t0))"
    log "shot $shot DONE in $((t1 - t0))s ($frames frames, $sz bytes)"
  else
    mark_failed "$shot" "$start" "$end" "$(tail -20 "$CHUNK_DIR/shot${shot}.log" | tr '\n' ' ')"
    log "shot $shot FAILED after 2 attempts, moving on"
  fi
done

log "all shots attempted, checking completeness"
done_count=$(python3 -c "import json; d=json.load(open('$PROGRESS')); print(sum(1 for c in d['chunks'].values() if c.get('status')=='done'))" 2>/dev/null)
log "completed chunks: $done_count / 15"
if [ "$done_count" = "15" ]; then
  log "concatenating chunks (stream copy)"
  : > "$CHUNK_DIR/concat.txt"
  for n in 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15; do echo "file '$PWD/out/rian/chunks/shot${n}.mp4'" >> "$CHUNK_DIR/concat.txt"; done
  if ffmpeg -y -v error -f concat -safe 0 -i "$CHUNK_DIR/concat.txt" -c copy out/rian/concatenated.mp4 \
     && ffprobe -v error -show_entries format=duration -of csv=p=0 out/rian/concatenated.mp4; then
    log "concat ok, muxing with full mix"
    if ffmpeg -y -v error -i out/rian/concatenated.mp4 -i ../../rian-short/audio/mix.wav \
        -map 0:v:0 -map 1:a:0 -c:v copy -shortest out/rian/final.mp4; then
      log "final.mp4 written"
      ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate,codec_type -of default=noprint_wrappers=1 out/rian/final.mp4 | tee -a "$LOG"
      log "running short_qa on final.mp4"
      python3 scripts/short_qa.py out/rian/final.mp4 out/rian/qa_final out/rian/shots.json 2>&1 | tee -a "$LOG"
      echo "DONE $(date -u +%Y-%m-%dT%H:%M:%SZ) final.mp4 complete" > "$CHUNK_DIR/DONE.txt"
      log "ALL DONE"
    else
      log "mux FAILED"; echo "FAILED mux $(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$CHUNK_DIR/DONE.txt"
    fi
  else
    log "concat FAILED"; echo "FAILED concat $(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$CHUNK_DIR/DONE.txt"
  fi
else
  log "NOT all chunks done ($done_count/15) — final.mp4 NOT built; re-run this script to resume"
  echo "PARTIAL $done_count/15 $(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$CHUNK_DIR/DONE.txt"
fi
log "driver finished"
