"""Map a licensed Edits song's loudness so cuts can land on its hits.

  python3 song_map.py <audioAssetId> --from 0 --to 72 [--video <any_clip_longer_than_24s>]

Licensed songs have no readable file, so this exports short probe renders from
Edits (music trimmed to the video length, or Edits drops the audio stream),
stitches their audio and prints a 0.5 s loudness curve. Look for the peaks: those
are the stabs and chorus hits to put the big moment on.
Creates a throwaway Edits project named "_song probe".
"""
import argparse
import math
import os
import struct
import subprocess
import tempfile
import time

from edits_mcp import call, rpc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('song')
    ap.add_argument('--from', dest='start', type=float, default=0.0)
    ap.add_argument('--to', type=float, default=72.0)
    ap.add_argument('--video', required=True, help='any local clip; its length sets the probe window')
    a = ap.parse_args()

    call('saveProject')
    pid = call('newProject')['id']; time.sleep(3)
    rpc('tools/call', {'name': 'renameProject', 'arguments': {'id': pid, 'name': '_song probe'}})
    alias = call('importToMediaBin', path=a.video)['aliasId']
    clip = call('addMediaPanelItemsToTimeline', aliasIds=[alias], atEnd=True)['added'][0]
    call('setVolume', id=clip['id'], volume=0)
    win = max(c['endTime'] for c in call('clips')['clips'])
    call('seek', seconds=0)
    m = call('addSongToComposition', audioAssetId=a.song)['id']
    if a.start:
        call('trim', id=m, side='left', deltaSeconds=a.start); call('move', id=m, toSeconds=0)

    # Edits can only write under ~/Movies (its sandbox), not the system temp folder
    tmp = tempfile.mkdtemp(prefix='.song_probe_', dir=os.path.expanduser('~/Movies'))
    parts, t = [], a.start
    while t < a.to:
        el = [e for e in call('elements', limit=50)['elements'] if e['id'] == m][0]
        if el['endTime'] > win + 0.01:
            call('trim', id=m, side='right', deltaSeconds=el['endTime'] - win)
        out = os.path.join(tmp, f'p{len(parts)}.mp4')
        call('export', path=out)
        while True:
            st = call('exportStatus').get('state', '')
            if st == 'complete':
                break
            if st.startswith(('failed', 'error')):
                raise SystemExit(f'export failed: {st}')
            time.sleep(3)
        parts.append(out)
        t += win
        call('trim', id=m, side='left', deltaSeconds=win); call('move', id=m, toSeconds=0)

    wav = os.path.join(tmp, 'song.raw')
    inputs = sum((['-i', p] for p in parts), [])
    fc = ''.join(f'[{i}:a]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=0:a=1,aresample=22050,pan=mono|c0=c0'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-f', 's16le', wav], check=True)
    data = open(wav, 'rb').read(); n = len(data) // 2
    s = struct.unpack(f'<{n}h', data[:n * 2]); h = 11025
    for i in range(0, n - h, h):
        rms = math.sqrt(sum(x * x for x in s[i:i + h]) / h) + 1e-9
        db = 20 * math.log10(rms / 32768)
        print(f'{a.start + i / 22050:6.1f} {db:6.1f} ' + '#' * int(max(0, db + 40)))


if __name__ == '__main__':
    main()
