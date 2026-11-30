#!/usr/bin/env bash
# Render a Hyperframes composition as a transparent overlay (ProRes 4444 + alpha).
#   render_overlay.sh <hyperframes_project_dir> <out.mov>
# Then either add it in Edits as a top-layer overlay (addOverlay keeps the alpha),
# or composite it with: ffmpeg -i base.mp4 -i out.mov -filter_complex \
#   "[1:v]fps=60,format=yuva420p[o];[0:v][o]overlay=0:0:format=auto:shortest=1,format=yuv420p" -map 0:a ...
# The hyperframes CLI keeps running after "Render complete" (it looks for its desktop
# app), so this script waits for the log line and stops it.
set -euo pipefail
dir="$1"; out="$2"
cd "$dir"
log=$(mktemp)
HYPERFRAMES_SKIP_SKILLS=1 npx -y hyperframes@latest render -o "$out" --format mov --fps 30 --quality standard >"$log" 2>&1 &
for _ in $(seq 1 300); do
  grep -q -E "Render complete|Error:" "$log" && break
  sleep 2
done
sleep 2
pkill -f "hyperframes render -o $out" 2>/dev/null || true
pkill -f "mdfind kMDItemCFBundleIdentifier == 'dev.hyperframes.desktop'" 2>/dev/null || true
grep -E "Render complete|Error" "$log" || true
ffprobe -v error -show_entries stream=width,height,pix_fmt:format=duration -of compact "$out"
