---
description: Add the Hyperframes game HUD (or another overlay) on top of a reel in Edits, in 4K
argument-hint: <reel-name> [hud text, e.g. "LEVEL 9, name ALEX"]
---

Add an animated Hyperframes overlay to the reel `$ARGUMENTS` (see the skill's `references/hyperframes.md`).

1. Open the reel's Edits project and read its clip timings (or `work/timing.json` if the build wrote one).
2. Copy the skill's `${CLAUDE_PLUGIN_ROOT}/skills/reels/templates/level-up/hud/` into `work/hud/`. Set `CONFIG` from the brief and the user's words: name, levels, one item card per gear step, end title, player-card stats. Set the timings from the timeline and `data-duration` to the reel length.
3. Layout rules: nothing over faces or bodies; cards sit in the slim line under the top bar; the screen stays clear for the emotional peak; one font, one colour; no emoji icon rows.
4. Render with `${CLAUDE_PLUGIN_ROOT}/skills/reels/scripts/render_overlay.sh work/hud work/hud_4k.mov` (4K, transparent).
5. Add it in Edits as an overlay on the top layer (`addOverlay`, then `moveToLayer`), replacing any older HUD overlay.
6. Export a preview, verify it with `/reels:check`, and show it.
