#!/usr/bin/env bash
# Check an export before anyone sees it.
#   verify_export.sh <video.mp4> <out_dir> [seconds_to_snapshot...]
# Prints resolution / fps / duration, fails if there is no audio stream
# (Edits silently drops licensed music that runs past the last clip),
# writes a 2 fps contact sheet and optional full-size snapshots.
set -euo pipefail
f="$1"; out="$2"; shift 2
mkdir -p "$out"
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate:format=duration -of compact "$f"
if ! ffprobe -v error -show_entries stream=codec_type -of csv=p=0 "$f" | grep -q audio; then
  echo "FAIL: no audio stream (trim the music to the video end and re-export)"; exit 1
fi
base=$(basename "${f%.*}")
ffmpeg -v error -y -i "$f" -vf "fps=2,scale=-2:300,tile=12x6" -frames:v 1 "$out/${base}_sheet.jpg"
for t in "$@"; do
  ffmpeg -v error -y -ss "$t" -i "$f" -frames:v 1 -vf scale=540:-2 "$out/${base}_${t}s.jpg"
done
echo "OK: sheet at $out/${base}_sheet.jpg"
