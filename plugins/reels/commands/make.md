---
description: Turn the clips in a reel folder into a finished, checked reel in the Edits app
argument-hint: <reel-name> [extra instructions]
---

Make the reel for `$ARGUMENTS` using the `reels` skill.

- The first word is the reel name: work in `~/Movies/LoukriStudio/<name>/` (follow the skill's folder rules). Anything after it is extra direction from the user.
- Read `input/brief.md` and `input/reference.txt` if present, and the skill's `references/taste.md`.
- Read `~/Movies/LoukriStudio/insights/lessons.md` if it exists: what this user's viewers stay for and leave at. Use it in the cut plan, and say where you did.
- Follow the skill's workflow: survey `input/clips` → map the song → show a cut plan table and wait for an OK if the user is here → build in Edits (project named after the folder) → verify → export a preview to `output/<name>_preview.mp4`.
- Send or show the preview and list what you checked. Ask what to change. Do not render the 4K master until the user is happy; that is `/reels:deliver`.
