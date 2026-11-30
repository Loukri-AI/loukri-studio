# Edits app recipes

All calls go through `scripts/edits_mcp.py` (`from edits_mcp import call, ok, rpc`).
The app must be open on the editor screen. Imports must come from a folder the app can
read (copy sources into `~/Movies/<project>/`). The first import may trigger a macOS
permission prompt that the user must click.

## Project
```python
call('saveProject'); pid = call('newProject')['id']
rpc('tools/call', {'name': 'renameProject', 'arguments': {'id': pid, 'name': 'Client - Reel v1'}})
alias = call('importToMediaBin', path='/Users/me/Movies/Shoot/IMG_1.MOV')['aliasId']
clip = call('addMediaPanelItemsToTimeline', aliasIds=[alias], atEnd=True, sourceIn=1.3, sourceOut=4.0)['added'][0]['id']
call('setVolume', id=clip, volume=0); call('setSpeed', id=clip, speed=0.5)
```

## Music (licensed library)
- Find: `call('listMusicTracks', query='Hall of Fame')` → `audioAssetId`, `highlights`.
- Add at 0: `call('seek', seconds=0); m = call('addSongToComposition', audioAssetId=ID)['id']`
- Start later in the song: `call('trim', id=m, side='left', deltaSeconds=start); call('move', id=m, toSeconds=0)`
- **Always** end the music 0.05 s *before* the video end. Longer music means no audio stream in the export, and music exactly as long as the video exports **silent** (only sound effects survive). Check loudness at a few points after every export.
- Edits can only export under `~/Movies` (its sandbox). Exports to `/tmp` fail with a permission error.
- Loudness map: `scripts/song_map.py`. Known maps:
  - Feeling Good (Michael Bublé, 1676881169062625) from 0 s: horn stabs at 2.0 / 5.75 / 11.0 / **14.25** / 20.0, a pause at 23.75.
  - Hall of Fame (The Script, 1607998330300516) from 1.5 s: chorus hit at **20.0**.
  - Konte Chooputho (700300733685657) from 32 s: beats every ~1.14 s.

## Transitions and effects
- `call('addTransition', fromId=a, toId=b, filterId='transition_zoom_in', durationSeconds=0.25)`
- Good: `transition_zoom_in`, `transition_zoom_bounce`, `transition_shake_zoom`, `transition_dissolve` (0.6 s into a finale).
- `call('applyEffect', id=clip, effect='video_sparkle')`; `'none'` clears it.
- Full lists: `listTransitionsCatalog`, `listEffects`, `listTextAnimations`, `listFonts`.

## Freeze frame + text behind the subject
1. Extract the frame: `ffmpeg -ss 0.875 -i clip.MOV -frames:v 1 -q:v 1 freeze.jpg`, import it, add it with a duration.
2. Push-in: `setTransformKeyframes` (times are relative to the clip start; fields: time, x, y, scale, rotationDegrees).
3. Big word: `addText` → `setTextFont` → `setEmphasis(outline)` → `setTextStyle` → `setTextPosition(y≈0.255)` → `setTextAnimation('scaleIn')`. Avoid `fligBlowUp`: it animates out early.
4. `co = addStickerFromCutout(id=freeze)`, copy the photo's keyframes to it (convert `getTransformKeyframes` times to relative, drop easing), `setMask` a rectangle over the upper body, and `moveToLayer` it to the top.

## Sound effects
`call('seek', seconds=t); r = call('addSoundEffect', effect=ID); call('setVolume', id=r['id'], volume=0.4)`
Useful IDs: coin collect 1475414710349897 · camera shutter burst 1042976182083882 · icy freeze 1178693137096307 ·
bass boom 1333431328486613 · achievement unlocked 3488001794692343 · stadium cheer 1408799140870375 ·
whoosh 2398146380920271.

## Overlays and shapes
- Transparent video (a Hyperframes HUD): `call('addOverlay', path=mov, startSeconds=0, x=0.5, y=0.5, scale=1.0)`, then `moveToLayer` to the top.
- Bars: `call('addShape', x=, y=, width=, height=, color='#FFD60A', cornerRadius=0.5, startSeconds=, duration=)`.

## Export
```python
call('setExportSettings', resolutionType='4K', aspectRatio='nineBySixteen', quality='High', dynamicRange='SDR', frameRate=60)
call('export', path=out)   # poll exportStatus until 'complete'
```
