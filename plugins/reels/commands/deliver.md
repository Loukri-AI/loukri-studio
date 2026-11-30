---
description: Export the 4K master, a phone preview and an optional iCloud copy of a finished reel
argument-hint: <reel-name> [icloud-folder]
---

Deliver the reel `$ARGUMENTS`.

1. Open its Edits project. Export the master with `setExportSettings(resolutionType='4K', aspectRatio='nineBySixteen', quality='High', frameRate=60)` to `~/Movies/LoukriStudio/<name>/output/<name>_4K.mp4`. If it has a Hyperframes overlay, make sure that overlay was rendered at 4K (2160×3840).
2. Run `/reels:check` on the master. Fix anything that fails before continuing.
3. Run `${CLAUDE_PLUGIN_ROOT}/skills/reels/scripts/deliver.sh <master> [icloud-folder]` to make the phone preview (and copy to iCloud Drive when a folder is given).
4. Tell the user where the files are, and offer `/reels:post <name>` to write the post.
