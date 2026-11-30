---
description: Check an exported reel frame by frame before anyone sees it
argument-hint: <video file or reel-name>
---

Check `$ARGUMENTS`. If it is a reel name, check the newest video in `~/Movies/LoukriStudio/<name>/output/`.

1. Run `${CLAUDE_PLUGIN_ROOT}/skills/reels/scripts/verify_export.sh <video> <reel>/output/checks <key seconds…>`: choose key seconds at each cut, the big moment and the ending.
2. Look at the contact sheet and every snapshot yourself. Report pass or fail on:
   - audio stream present, and the music ends with the video
   - resolution (4K master = 2160×3840) and duration
   - no white flash frames, no black frames except the final fade
   - text on one line, inside the frame, not over a face or body
   - the big moment lands on the song's hit; no clip lingers on someone waiting or talking
   - faces and feet are not cropped by zooms
3. For each failure, say which second, what's wrong, and the fix. Offer to apply the fixes.
