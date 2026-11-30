<p align="center">
  <img src="assets/hero.png" alt="Loukri AI Studio: raw phone footage in, a beat-synced, verified reel out" width="100%" />
</p>

<p align="center">
  <b>Claude Code plugins that turn raw phone footage into finished Instagram Reels.</b><br/>
  Works with <b>Edits by Instagram</b> · Animated overlays with <b>Hyperframes</b> · Every export checked with <b>FFmpeg</b>
</p>

<p align="center">
  <a href="#quick-start-10-minutes">Quick start</a> ·
  <a href="#how-to-use-it">How to use it</a> ·
  <a href="#folder-layout">Folder layout</a> ·
  <a href="#try-the-demo-no-edits-needed">Demo</a> ·
  <a href="#faq">FAQ</a>
</p>

---

## What it does

You drop your clips in a folder and tell Claude what you want. Loukri AI Studio:

- **Watches your footage:** frame strips of every clip, and it skips any part where someone is talking.
- **Listens to the song:** maps its loud hits so the big moment lands on the beat.
- **Builds the edit in the Edits app:** cuts, slow-mo, freeze frames, text behind the subject, licensed music, sound effects, 4K export.
- **Adds motion graphics:** game HUDs, loading bars, item cards, end cards, rendered with Hyperframes as a transparent 4K layer you can still move in Edits.
- **Checks every export** before you see it: contact sheets, key frames, audio present.
- **Writes the post:** caption, the 5 best hashtags, and a posting checklist.

<p align="center">
  <img src="assets/demo.gif" alt="Level-up HUD demo" width="270" />
  &nbsp;&nbsp;
  <img src="assets/frame1.jpg" alt="Freeze frame with LEVEL 9" width="270" />
</p>
<p align="center"><sub>The "Level Up" template's HUD over placeholder clips. Your clips go where it says "YOUR CLIP".</sub></p>

<p align="center">
  <img src="assets/pipeline.png" alt="Brief, survey, map song, build, overlay, verify, deliver" width="100%" />
</p>

## Divisions

| Division | Plugin | Status |
|---|---|---|
| 🎬 **Reels** | `reels` | **v0.1, available now** |
| 🖼 Thumbnails | `thumbnails` | planned |
| 📣 Ads | `ads` | planned |

---

## Quick start (10 minutes)

### What you need
- A **Mac** with **[Claude Code](https://claude.com/claude-code)**
- **Edits by Instagram** installed, with its automation (MCP) server switched on
- **FFmpeg**, **Node 22.19+**, **Python 3.9+**: `brew install ffmpeg node python`

### 1. Install the plugin
In your terminal:
```bash
claude plugin marketplace add Loukri-AI/loukri-studio
claude plugin install reels@loukri-studio
```

### 2. Connect the Edits app to Claude
Open **Edits**, turn on its automation server, and copy the token it shows. Then, in your own terminal (don't paste the token into a chat):
```bash
claude mcp add --transport http edits http://127.0.0.1:19501/mcp \
  --header "Authorization: Bearer <your-edits-token>"
```

### 3. Run the setup
Start Claude Code and type:
```
/reels:start
```
It checks your tools, confirms Edits is connected, installs Hyperframes, creates your
`~/Movies/LoukriStudio/` folder, asks three questions about your style, and makes a first
15-second reel with you.

---

## How to use it

Talk to Claude in plain words. The `reels` skill kicks in on its own when you ask for a reel.

```text
Make a reel from ~/Movies/LoukriStudio/beach-day/input/clips.
Song: something upbeat from the Edits library. Keep it under 20 seconds.
```

```text
Level-up reel: she puts on shades, takes the bottle, the racket, then blows the candle.
Song: Hall of Fame. Add the game HUD and give me the 4K.
```

```text
Copy the editing style of this reel: https://www.instagram.com/reel/...
```

```text
Write the post for it.
```

Claude shows you a **cut plan** (which clip, which seconds, which beat) before building, and a
**preview** after every version. Say what to change ("hold the last shot longer", "the text covers
her face") and it fixes it. Your feedback is remembered for next time.

---

## Folder layout

One folder per reel, inside `~/Movies/LoukriStudio/` (the Edits app can read from `~/Movies`):

```text
~/Movies/LoukriStudio/
└── beach-day/                    ← one folder per reel
    ├── input/
    │   ├── clips/                ← raw videos and photos straight from your phone
    │   ├── reference.txt         ← optional: link to a reel whose style you like
    │   └── brief.md              ← optional: song, names, theme, words to avoid
    ├── work/                     ← Claude's working files (you can ignore these)
    │   ├── strips/               ← frame strips of every clip
    │   ├── spec.json             ← the cut plan
    │   └── hud/                  ← the Hyperframes overlay project
    └── output/
        ├── beach-day_4K.mp4      ← the master to post
        ├── beach-day_preview.mp4 ← small copy for your phone
        ├── checks/               ← contact sheets Claude reviewed
        └── post.md               ← caption + hashtags
```

You only ever touch `input/` and `output/`. The editable project also lives in the **Edits app**,
named after the folder, so you can open it and tweak anything by hand.

---

## Try the demo (no Edits needed)

The demo renders the Level-Up HUD over placeholder scenes using only Hyperframes, so you can
see it work before connecting anything:

```bash
git clone https://github.com/Loukri-AI/loukri-studio
cd loukri-studio/examples/level-up-demo
npx hyperframes@latest render -o renders/demo.mp4
```

Open `renders/demo.mp4`. To make it yours, change the `CONFIG` block in `index.html`
(name, levels, items, timings) and render again. See
[`examples/level-up-demo/README.md`](examples/level-up-demo/README.md).

---

## What's inside

```text
plugins/reels/
├── commands/start.md                 /reels:start onboarding
└── skills/reels/
    ├── SKILL.md                      the workflow Claude follows
    ├── references/
    │   ├── taste.md                  editing rules learned from real client feedback
    │   ├── edits-recipes.md          Edits app calls that work (music, cutouts, overlays, export)
    │   ├── hyperframes.md            rendering overlays + where they may sit on screen
    │   └── post.md                   caption, the 5-hashtag rule, reach checklist
    ├── scripts/
    │   ├── edits_mcp.py              Edits connector (reads your token from your Claude config)
    │   ├── scan_footage.py           frame strips + voice-band scan per clip
    │   ├── song_map.py               loudness map of a library song
    │   ├── build_level_up.py         builds the Level-Up reel in Edits from one JSON spec
    │   ├── render_overlay.sh         Hyperframes → transparent 4K overlay
    │   ├── verify_export.sh          contact sheet, snapshots, audio check
    │   └── deliver.sh                phone preview + iCloud copy
    └── templates/level-up/           example spec + the 4K game-HUD composition
```

## Roadmap

1. **Now:** Reels with the Edits app. Level-Up template, game HUD, verification, posting help.
2. **Next:** more Reels templates (meme format, "POV" walk reel, party montage) and a
   **no-Edits mode** that cuts and renders the whole reel with Hyperframes + FFmpeg, for
   Windows and Linux users too.
3. **Later:** Thumbnails and Ads divisions.

## FAQ

**Do I need Edits?** For full reels today, yes: Edits does the cutting, licensed music and 4K export.
The overlay demo runs without it, and a no-Edits mode is next on the roadmap.

**Does it work on Windows?** Not yet: the Edits connection is Mac-only. The no-Edits mode will be.

**Is my Edits token safe?** It stays in your own Claude config (`~/.claude.json`). Nothing in this
repo contains or sends it anywhere except your local Edits app.

**Does it use paid AI?** No. Optional AI hero shots (e.g. Higgsfield) only run if you ask, and
Claude tells you the price first.

**What about music rights?** Songs come from your own Edits library and stay attached when you post
from Edits. No music is shipped here.

## Credits

- [Hyperframes](https://github.com/heygen-com/hyperframes) by HeyGen (Apache-2.0), installed on demand.
- [GSAP](https://gsap.com) for overlay animation, [Bungee](https://fonts.google.com/specimen/Bungee) and Rajdhani fonts via Google Fonts.
- Edits is a trademark of Instagram (Meta). Loukri AI Studio is an independent project that works with it.

---

<p align="center">
  <img src="assets/loukri-ai-badge.png" alt="Loukri AI" width="64" /><br/>
  <b>Made by <a href="https://loukriai.com">Loukri AI</a></b> · Apache-2.0
</p>
