"""Build the "Level N Unlocked" gear-up reel in the Edits app from a spec file.

  python3 build_level_up.py <spec.json>

The spec (see templates/level-up/spec.example.json) lists the clips:
  intro          one clip of the subject before any gear (its length is solved so the
                 unlock lands exactly on `unlock_at`)
  items          each item is handed in and put on at 1x, then held at 0.5x
  blow           the slow-mo moment just before the freeze (candle, trophy, jump...)
  freeze         a still frame (JPG) of that moment; the big LEVEL word goes behind
                 the subject's head via a cutout
  after          clips after the freeze (candle out, final pose...)
  finale         optional hero shot (e.g. a Higgsfield stadium clip), played slow-mo
and the song (Edits audioAssetId + start offset) whose big hit lands on `unlock_at`.

Text, the loading bar and the HUD are separate: either set "edits_text": true for
the plain Edits text version, or render templates/level-up/hud with Hyperframes and
add it as an overlay (render_overlay.sh). Exports a 4K master when "export" is set.
"""
import json
import sys
import time

from edits_mcp import call, ok, rpc

spec = json.load(open(sys.argv[1]))
UNLOCK = spec['unlock_at']
LEAD = spec.get('freeze_lead', 0.8)
HOLD_SPEED = spec.get('hold_speed', 0.5)

call('saveProject')
pid = call('newProject')['id']; time.sleep(3)
rpc('tools/call', {'name': 'renameProject', 'arguments': {'id': pid, 'name': spec['project_name']}})
paths = {spec['intro']['file'], spec['blow']['file'], spec['freeze']['file']}
paths |= {i['file'] for i in spec['items']} | {a['file'] for a in spec.get('after', [])}
if spec.get('finale'):
    paths.add(spec['finale']['file'])
ids = {p: ok(call('importToMediaBin', path=p), p)['aliasId'] for p in sorted(paths)}

blow = spec['blow']
pre = sum((i['hold_in'] - i['action_in']) + (i['hold_out'] - i['hold_in']) / HOLD_SPEED for i in spec['items'])
pre += (blow['out'] - blow['in']) / blow['speed']
intro_len = round((UNLOCK - LEAD - pre) * 60) / 60
if intro_len < 0.5:
    sys.exit(f'items are {-intro_len:.2f}s too long for unlock_at={UNLOCK}: trim actions or move the unlock')

# (path, in, out, speed, effect, transition_into); speed None = photo
SPEC = [(spec['intro']['file'], spec['intro'].get('in', 0.0), spec['intro'].get('in', 0.0) + intro_len, 1, None, None)]
item_starts, hold_starts = [], []
for it in spec['items']:
    SPEC.append((it['file'], it['action_in'], it['hold_in'], 1, None, it.get('transition', 'transition_zoom_in')))
    item_starts.append(len(SPEC) - 1)
    SPEC.append((it['file'], it['hold_in'], it['hold_out'], HOLD_SPEED, None, None))
    hold_starts.append(len(SPEC) - 1)
SPEC.append((blow['file'], blow['in'], blow['out'], blow['speed'], None, None))
blow_idx = len(SPEC) - 1
SPEC.append((spec['freeze']['file'], 0, LEAD + spec['freeze'].get('after_unlock', 1.6), None, None, None))
freeze_idx = len(SPEC) - 1
for a in spec.get('after', []):
    SPEC.append((a['file'], a['in'], a['out'], a.get('speed', 1), a.get('effect'), a.get('transition')))
if spec.get('finale'):
    f = spec['finale']
    SPEC.append((f['file'], f['in'], f['out'], f.get('speed', 0.6), None, 'transition_dissolve'))

made = []
for n, (p, si, so, sp, fx, _) in enumerate(SPEC):
    e = ok(call('addMediaPanelItemsToTimeline', aliasIds=[ids[p]], atEnd=True, sourceIn=si, sourceOut=so), f'add {n}')['added'][0]['id']
    if sp is not None:
        ok(call('setVolume', id=e, volume=0), f'mute {n}')
        if sp != 1:
            ok(call('setSpeed', id=e, speed=sp), f'speed {n}')
    if fx:
        ok(call('applyEffect', id=e, effect=fx), f'fx {n}')
    made.append(e)
for n, s in enumerate(SPEC):
    if s[5]:
        ok(call('addTransition', fromId=made[n - 1], toId=made[n], filterId=s[5],
                durationSeconds=0.6 if s[5] == 'transition_dissolve' else 0.25), f'tr {n}')
ok(call('addTransition', fromId=made[-1], filterId='transition_fade', durationSeconds=0.6), 'end fade')
clips = {c['id']: c for c in call('clips')['clips']}
vid_end = max(c['endTime'] for c in clips.values())

fz = made[freeze_idx]; fz0, fzd = clips[fz]['startTime'], clips[fz]['duration']
ok(call('setTransformKeyframes', id=fz, keyframes=json.dumps([
    {'time': 0, 'x': 0.5, 'y': 0.5, 'scale': 1.0, 'rotationDegrees': 0},
    {'time': round(fzd - 0.05, 3), 'x': 0.5, 'y': 0.5, 'scale': 1.12, 'rotationDegrees': 0}])), 'freeze push-in')
if spec.get('finale'):
    st = made[-1]; std = clips[st]['duration']
    ok(call('setTransformKeyframes', id=st, keyframes=json.dumps([
        {'time': 0, 'x': 0.5, 'y': 0.5, 'scale': 1.08, 'rotationDegrees': 0},
        {'time': round(std - 0.05, 3), 'x': 0.5, 'y': 0.5, 'scale': 1.0, 'rotationDegrees': 0}])), 'finale zoom out')

# music: the big hit sits on UNLOCK; it must END BEFORE the video (a frame or two short):
# longer music drops the audio stream, and music exactly as long as the video exports silent
call('seek', seconds=0)
song = spec['song']
music = ok(call('addSongToComposition', audioAssetId=song['id']), 'song')['id']
if song.get('start'):
    ok(call('trim', id=music, side='left', deltaSeconds=song['start']), 'song in')
call('move', id=music, toSeconds=0)
mus = [e for e in call('elements', limit=300)['elements'] if e['id'] == music][0]
ok(call('trim', id=music, side='right', deltaSeconds=mus['endTime'] - vid_end + 0.05), 'music fit')

SFX = spec.get('sfx', {})
steps = [clips[made[k]]['startTime'] for k in item_starts] + [clips[made[blow_idx]]['startTime']]
cues = [(t, SFX.get('step'), 0.35) for t in steps] + [(fz0, SFX.get('freeze'), 0.5), (UNLOCK, SFX.get('unlock_boom'), 0.6),
        (UNLOCK, SFX.get('unlock_chime'), 0.55)]
if spec.get('finale'):
    cues.append((clips[made[-1]]['startTime'], SFX.get('finale'), 0.55))
for at, sfx, vol in cues:
    if not sfx:
        continue
    call('seek', seconds=at)
    r = ok(call('addSoundEffect', effect=sfx), f'sfx {sfx}')
    if isinstance(r, dict) and r.get('id'):
        call('setVolume', id=r['id'], volume=vol)

# the big word behind the subject's head on the freeze frame
big = spec['freeze']
tid = ok(call('addText', text=big['word'], atSeconds=UNLOCK, duration=fz0 + fzd - UNLOCK), 'big word')['id']
ok(call('setTextFont', id=tid, family=spec.get('font', 'InstagramPoster-Black')), 'font')
ok(call('setEmphasis', id=tid, style='outline', color='#000000'), 'outline')
ok(call('setTextStyle', id=tid, size=big.get('size', 66), color=spec.get('color', '#FFD60A'), alignment='center', boxWidth=1.0), 'style')
ok(call('setTextPosition', id=tid, x=0.5, y=big.get('y', 0.255)), 'pos')
ok(call('setTextAnimation', id=tid, animation='scaleIn'), 'anim')
co = ok(call('addStickerFromCutout', id=fz), 'cutout')['id']
kf = call('getTransformKeyframes', id=fz)
fr = [{'time': round(q['time'] - kf['start'], 3), 'x': q['x'], 'y': q['y'], 'scale': q['scale'], 'rotationDegrees': 0} for q in kf['keyframes']]
ok(call('setTransformKeyframes', id=co, keyframes=json.dumps(fr)), 'cutout kf')
ok(call('setMask', id=co, shape='rectangle', centerX=0.5, centerY=0.3, sizeW=1.0, sizeH=0.6, feather=0, rotation=0, cornerRadius=0), 'mask')
ok(call('moveToLayer', id=co, toLayer=len(call('tracks')['tracks']) - 1), 'cutout on top')

if spec.get('overlay'):
    r = ok(call('addOverlay', path=spec['overlay'], startSeconds=0, x=0.5, y=0.5, scale=1.0), 'hud overlay')
    call('setVolume', id=r['id'], volume=0)
    call('moveToLayer', id=r['id'], toLayer=len(call('tracks')['tracks']) - 1)

timing = {'item_start': [clips[made[k]]['startTime'] for k in item_starts],
          'item_equipped': [clips[made[k]]['startTime'] for k in hold_starts],
          'blow': clips[made[blow_idx]]['startTime'], 'freeze': fz0, 'unlock': UNLOCK,
          'after': [clips[made[k]]['startTime'] for k in range(freeze_idx + 1, len(made))],
          'end': vid_end}
json.dump({'project': pid, 'timing': timing}, open(spec.get('timing_out', 'timing.json'), 'w'), indent=1)
print(json.dumps(timing, indent=1))
ok(call('saveProject'), 'save')

if spec.get('export'):
    call('setExportSettings', resolutionType=spec.get('resolution', '4K'), aspectRatio='nineBySixteen',
         quality='High', dynamicRange='SDR', frameRate=60)
    call('export', path=spec['export'])
    while True:
        s = call('exportStatus')
        if s.get('state') in ('complete', 'failed', 'error'):
            print('export', s['state'], spec['export']); break
        time.sleep(3)
