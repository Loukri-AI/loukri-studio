---
description: Set up Loukri Studio Reels on this Mac and make a first test reel
---

Set up Loukri Studio Reels for this user, step by step. Report each check as ✅ or ❌ with the fix.

1. **Tools.** Run `ffmpeg -version`, `ffprobe -version`, `node -v` (needs 22.19+), `python3 --version`. For anything missing, give the one install command (`brew install ffmpeg node`) and wait.
2. **Edits app.** Ask the user to open Edits on this Mac and turn on its automation (MCP) server. Then check that the `edits` MCP server is in `~/.claude.json` (`claude mcp list`). If it is missing, ask them to run, in their own terminal:
   `claude mcp add --transport http edits http://127.0.0.1:19501/mcp --header "Authorization: Bearer <token from the Edits app>"`
   Never ask them to paste the token into chat.
3. **Connection.** Run `python3 ${CLAUDE_PLUGIN_ROOT}/skills/reels/scripts/edits_mcp.py appState`. Expect `"screen": "editor"` or `"home"`.
4. **Hyperframes.** Run `npx -y hyperframes@latest --version`. Mention that it sends usage telemetry with renders.
5. **Folders.** Create `~/Movies/LoukriStudio/` and explain the layout: one folder per reel with `input/clips/` (drop clips here), `work/` (Claude's files) and `output/` (the 4K master, preview, post).
6. **Taste.** Ask three quick questions and save the answers to a `loukri-reels-taste.md` memory: who appears in their reels; any fonts, colours or words to avoid; where they post.
7. **First reel.** Create `~/Movies/LoukriStudio/first-reel/input/clips/`, ask the user to drop 3–6 clips in it and name a song. Run the `reels` skill's workflow on them: survey, plan, build, verify, deliver. Keep it to about 15 seconds.
