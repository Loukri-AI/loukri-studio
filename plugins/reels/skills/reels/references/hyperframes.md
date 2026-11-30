# Hyperframes overlays

Hyperframes (HeyGen, Apache-2.0) renders HTML + GSAP into video. Loukri Studio Reels uses it for
overlays only, so the Edits edit stays editable underneath.

Needs Node 22.19+ and FFmpeg. First run: `npx -y hyperframes@latest --version`.
Hyperframes sends usage telemetry with renders; tell the user.

## The level-up HUD
`templates/level-up/hud/index.html` is a 4K (2160×3840) composition laid out at 1080×1920
and drawn at 2x. Everything per-reel is in the `CONFIG` block:

- `name`, `levelFrom`, `levelTo`
- `items`: icon, label, stat. Set `popup: false` on the emotional-peak item to keep the frame clear.
- `wish`, `endTitle`, `cardName`, `cardClass`, `stats`
- `t`: timings in seconds. Copy them from the `timing.json` that `build_level_up.py` writes:
  - `equipped` = `timing.item_equipped`, `blow`, `freeze`, `unlock`
  - `out` = the moment the action completes (the flame goes out). Confetti and LEVEL UP fire here.
  - `hudOut` = just before the finale; `endCard` ≈ finale start + 0.4; `end` = `timing.end`
- Also set `data-duration` on `#root` and `#stage` to `t.end`.

Render and add it:
```bash
scripts/render_overlay.sh <hud_dir> hud_4k.mov     # ~30 s, ProRes 4444 with alpha
```
```python
r = call('addOverlay', path='.../hud_4k.mov', startSeconds=0, x=0.5, y=0.5, scale=1.0)
call('moveToLayer', id=r['id'], toLayer=len(call('tracks')['tracks']) - 1)
```

## Layout rules
- Top bar at y 56–226 (in 1080×1920 units). Item cards appear just under it at y 248, 84 px tall.
- Nothing below y 250 while the subject is on screen, except the end card over the finale.
- Confetti only along the left and right edges (x < 230 or x > 830).
- Fonts: Bungee for display and Rajdhani 700 for small text, loaded from Google Fonts.

## Gotchas
- The CLI keeps running after "Render complete" while it searches for the desktop app. `render_overlay.sh` stops it.
- System fonts like Arial Black may not load in the headless renderer; use web fonts.
- Use `-webkit-text-stroke` sparingly; a stacked text-shadow outline reads better on video.
