---
name: reels
description: Turn raw phone footage into a finished, beat-synced Instagram/TikTok/Shorts reel. Use when the user asks to make, edit or cut a reel, short or birthday/event video from their clips; to copy the editing style of a reference reel; to add a game-style HUD, loading bar, "Level N unlocked", text-behind-subject, captions or end card; to sync cuts to a song; or to write the post caption and hashtags. Drives the Edits app through its local MCP server, renders overlays with Hyperframes, and verifies every export with FFmpeg before showing it.
---

# Loukri Studio Reels

Raw footage in, checked reel out. Three engines, one workflow:

| Engine | Use it for |
|---|---|
| **Edits app** (local MCP, `scripts/edits_mcp.py`) | The edit itself: cuts, speed, transitions, effects, cutouts, licensed music, sound effects, 4K export |
| **Hyperframes** (`npx hyperframes`, Apache-2.0) | Animated overlays rendered as transparent 4K video: HUDs, loading bars, title and end cards, kinetic captions |
| **FFmpeg** | Surveying footage, mapping songs, verifying exports, compositing, delivery copies |
| **Higgsfield** (optional, user's credits) | One AI hero shot (e.g. a stadium ending). Only with explicit approval; see the credit rules |

## Folders

One folder per reel under `~/Movies/LoukriStudio/` (the Edits app can read `~/Movies`):

```
~/Movies/LoukriStudio/<reel-name>/
  input/clips/        raw videos + photos (the user drops them here)
  input/reference.txt optional reference reel link
  input/brief.md      optional song, names, theme, words to avoid
  work/               strips/, spec.json, timing.json, hud/  (yours; keep it tidy)
  output/             <reel-name>_4K.mp4, <reel-name>_preview.mp4, checks/, post.md
```

If the user gives clips somewhere else, copy them into `input/clips/` first. Name the Edits
project after the folder. Never write into `input/`.

## Workflow

1. **Brief.** Ask only what you can't see: the reference reel (style only, unless they say "don't change the concept"), the song, the person's name/age/theme, where it will be posted. Read `references/taste.md` before planning, and `~/Movies/LoukriStudio/insights/lessons.md` if it exists (what this user's viewers stay for and leave at, kept by the `reel-insights` skill).
2. **Survey.** `python3 scripts/scan_footage.py input/clips --out work/strips` and read every strip. Note for each clip: what action happens, where it starts and ends, talking windows (never use them), who is in frame, 60 fps or not.
3. **Map the song.** `python3 scripts/song_map.py <audioAssetId> --video <any clip>`. Put the biggest moment on the biggest hit.
4. **Plan the cut** as a table (time, clip, source in/out, speed, transition, why) and show it before building when the user is around.
5. **Build in Edits.** For the gear-up format use `scripts/build_level_up.py` with a spec (copy `templates/level-up/spec.example.json`). Otherwise script the Edits calls the same way (see `references/edits-recipes.md`). Name every project clearly; never overwrite a project the user approved, duplicate it.
6. **Overlay (optional).** Copy `templates/level-up/hud`, set `CONFIG` from the `timing.json` the build wrote, `scripts/render_overlay.sh <dir> hud_4k.mov`, then add it in Edits with `addOverlay` (alpha is kept) so the user can see and move it. See `references/hyperframes.md`.
7. **Verify.** `scripts/verify_export.sh output/<name>_4K.mp4 output/checks <key seconds...>` and actually look at the sheet and snapshots: faces not covered, no white flash frames, text fits on one line, audio present, the big moment on the beat.
8. **Deliver.** 4K master in `output/` (`resolutionType: '4K'`), `scripts/deliver.sh <master> [iCloud folder]` for the phone preview, and `output/post.md` written from `references/post.md`.

## Hard rules

- Every export gets verified before it is sent. Say what you checked.
- Licensed music must end exactly at the video end, or Edits exports with no audio.
- Never print or commit the Edits token; `edits_mcp.py` reads it from `~/.claude.json`.
- Higgsfield costs the user money: quote the price, get a yes, one render (`count: 1`), and write the prompt right the first time (full body, exact props, camera move). Never let an AI shot redraw a face up close: use only the wide part.
- Copy a reference's style, not its words, unless told to keep the concept.
- No bragging copy about the subject ("Champ", follower counts, medal counts) unless the user asks for it; use their name.
