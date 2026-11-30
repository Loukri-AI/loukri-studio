"""Survey raw footage before choosing shots.

  python3 scan_footage.py <folder_or_files...> --out <dir> [--fps 2]

For every video it writes <out>/<name>_strip.jpg (a frame strip at --fps, for
eyeballing the action) and prints:
  - duration, resolution, frame rate (60 fps sources can go to 0.5x cleanly)
  - "talking" windows: 0.25 s steps whose 250-3500 Hz voice band is loud.
    Never use those ranges for silent B-roll: the subject is speaking or chewing.
Photos are listed with their dimensions so they can join the timeline.
Needs ffmpeg/ffprobe on PATH. No Python packages required.
"""
import argparse
import json
import math
import os
import struct
import subprocess
import tempfile

VIDEO = ('.mov', '.mp4', '.m4v')
PHOTO = ('.jpg', '.jpeg', '.png', '.heic')


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=width,height,r_frame_rate:format=duration', '-of', 'json', path],
                         capture_output=True, text=True).stdout
    d = json.loads(out)
    st = d['streams'][0]
    num, den = st['r_frame_rate'].split('/')
    return float(d['format']['duration']), st['width'], st['height'], round(float(num) / float(den), 2)


def talking_windows(path, hop=0.25, loud_db=-42.0):
    with tempfile.NamedTemporaryFile(suffix='.raw') as tmp:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-vn', '-ac', '1', '-ar', '16000',
                            '-af', 'highpass=f=250,lowpass=f=3500', '-f', 's16le', tmp.name])
        if r.returncode or not os.path.getsize(tmp.name):
            return []
        data = open(tmp.name, 'rb').read()
    n = len(data) // 2
    samples = struct.unpack(f'<{n}h', data[:n * 2])
    step = int(16000 * hop)
    loud = []
    for i in range(0, n - step, step):
        chunk = samples[i:i + step]
        rms = math.sqrt(sum(x * x for x in chunk) / step) + 1e-9
        if 20 * math.log10(rms / 32768) > loud_db:
            loud.append(i / 16000)
    spans, start, prev = [], None, None
    for t in loud:
        if start is None:
            start = prev = t
        elif t - prev > hop * 1.5:
            spans.append((start, prev + hop)); start = t
        prev = t
    if start is not None:
        spans.append((start, prev + hop))
    return [(round(a, 2), round(b, 2)) for a, b in spans if b - a >= 0.5]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inputs', nargs='+')
    ap.add_argument('--out', required=True)
    ap.add_argument('--fps', type=float, default=2.0)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    files = []
    for p in a.inputs:
        files += sorted(os.path.join(p, f) for f in os.listdir(p)) if os.path.isdir(p) else [p]
    for f in files:
        name, ext = os.path.splitext(os.path.basename(f))
        if ext.lower() in VIDEO:
            dur, w, h, fps = probe(f)
            cols = 16
            n = max(1, math.ceil(dur * a.fps))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf',
                            f'fps={a.fps},scale=-2:220,tile={cols}x{math.ceil(n / cols)}', '-frames:v', '1',
                            os.path.join(a.out, f'{name}_strip.jpg')])
            talk = talking_windows(f)
            print(f'{name}{ext}  {dur:.2f}s  {w}x{h}  {fps}fps  voice-band sound (talking, blowing, cheering; check by eye): {talk or "none"}')
        elif ext.lower() in PHOTO:
            print(f'{name}{ext}  photo')


if __name__ == '__main__':
    main()
