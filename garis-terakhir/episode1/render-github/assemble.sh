#!/usr/bin/env bash
# Gabung semua chunk tar -> frame lengkap -> pasca (label/hook/subtitle)
# -> MP4 senyap 74 dtk. VO+sound design di-mux lokal sesudahnya.
set -euo pipefail
mkdir -p frames
for t in chunk-*.tar; do tar -xf "$t" -C frames; done
COUNT=$(ls frames/f*.jpg | wc -l)
echo "total frame: $COUNT/1776"
[ "$COUNT" -eq 1776 ]
python3 garis-terakhir/episode1/pasca_ep01.py frames ep01-senyap.mp4
ffprobe -v error -show_entries format=duration,size \
  -show_entries stream=width,height,r_frame_rate,nb_frames \
  -of default=noprint_wrappers=1 ep01-senyap.mp4
