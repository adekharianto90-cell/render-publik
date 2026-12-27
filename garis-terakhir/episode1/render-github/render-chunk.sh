#!/usr/bin/env bash
# Render satu chunk frame Ep01. Usage: render-chunk.sh <chunk-index 0..17>
# 1776 frame dibagi 18 chunk; chunk terakhir menampung sisa.
set -euo pipefail
CHUNK="${1:?chunk index wajib}"
TOTAL=1776
NCHUNK=18
PER=$(( (TOTAL + NCHUNK - 1) / NCHUNK ))   # 99
START=$(( CHUNK * PER ))
END=$(( START + PER - 1 ))
if [ "$END" -ge "$TOTAL" ]; then END=$(( TOTAL - 1 )); fi
echo "chunk $CHUNK frame $START..$END"
mkdir -p frames
# Resume bersih: frame yang sudah ada tidak dirender ulang oleh script
# (animasi_ep01.py menulis f%04d.jpg; lewati yang sudah utuh).
MISSING=0
for ((i=START; i<=END; i++)); do
  printf -v F "frames/f%04d.jpg" "$i"
  [ -s "$F" ] || MISSING=$((MISSING+1))
done
echo "frame belum ada: $MISSING"
if [ "$MISSING" -gt 0 ]; then
  "$BLENDER" -b --factory-startup -P garis-terakhir/episode1/animasi_ep01.py -- \
    --frame "$START" "$END" --outdir "$PWD/frames"
fi
COUNT=$(ls frames/f*.jpg | wc -l)
EXPECT=$(( END - START + 1 ))
echo "hasil: $COUNT/$EXPECT frame"
[ "$COUNT" -eq "$EXPECT" ]
tar -cf "chunk-$(printf %02d "$CHUNK").tar" -C frames .
ls -lh "chunk-$(printf %02d "$CHUNK").tar"
