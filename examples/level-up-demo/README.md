# Level-Up demo

A 12-second, 1080×1920 preview of the **Level-Up** template's game HUD over four
code-drawn illustrations (party backdrop, gear, candle, stadium). It needs only Node 22.19+ and FFmpeg: no Edits app, no media files,
no accounts.

```bash
npx hyperframes@latest render -o renders/demo.mp4
```

## The two layers

The same composition also renders as the two layers a real reel uses:

```bash
npx hyperframes@latest render -c plain.html -o renders/scenes.mp4                  # what your clips would be
npx hyperframes@latest render -c hud-only.html -o renders/hud.mov --format mov     # the transparent HUD overlay
```

In a real reel, Edits holds your clips and `hud.mov` goes on top as one overlay clip.

## Make it yours

Everything that changes per reel is in the `CONFIG` block near the bottom of `index.html`:

| Field | What it controls |
|---|---|
| `name` | the player name in the top bar |
| `levelFrom`, `levelTo` | the level badge, e.g. `LV 8` → `LV 9` |
| `items` | one card per item: `icon`, `label`, `stat`; `popup: false` keeps that moment clear |
| `wish` | the line shown on the freeze frame |
| `endTitle`, `cardName`, `cardClass`, `stats` | the ending title and player card |
| `popHold` | how long each item card stays up |
| `t` | timings in seconds: `equipped`, `blow`, `freeze`, `unlock`, `out`, `hudOut`, `endCard`, `end` |

## From demo to a real reel

In a real reel your clips replace the placeholder scenes. The reel is built in the Edits app
(`scripts/build_level_up.py`), which writes the exact timings to `timing.json`. The 4K HUD
template (`plugins/reels/skills/reels/templates/level-up/hud`) is rendered as a transparent
overlay and added on top in Edits. Ask Claude:

```text
Level-up reel from ~/Movies/LoukriStudio/my-reel/input/clips, with the game HUD, 4K.
```
