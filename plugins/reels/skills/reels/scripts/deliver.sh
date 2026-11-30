#!/usr/bin/env bash
# Hand over a finished reel.
#   deliver.sh <master.mp4> [icloud_folder_name]
# Writes <master>_send.mp4 (1080p, ~8 Mbps, under 30 MB for phone previews)
# and copies the master to iCloud Drive/<folder> when a folder is given.
set -euo pipefail
m="$1"; folder="${2:-}"
send="${m%.*}_send.mp4"
ffmpeg -v error -y -i "$m" -vf "scale=1080:-2:flags=lanczos" -c:v libx264 -b:v 8M -maxrate 9M -bufsize 16M \
  -c:a aac -b:a 192k -movflags +faststart "$send"
ls -la "$send"
if [ -n "$folder" ]; then
  dest="$HOME/Library/Mobile Documents/com~apple~CloudDocs/$folder"
  mkdir -p "$dest" && cp "$m" "$dest/" && echo "copied to iCloud Drive/$folder"
fi
