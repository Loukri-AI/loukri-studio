"""Line the watch curve up with the reel: which shots lose people, which hold them?

  python3 watch_map.py <reel.mp4> curve.csv --out map.jpg [--cuts 3.2,6.5,...]
      [--from 0] [--to 40] [--step 1] [--columns 10]

Writes a sheet with one picture per second. Under each picture: the second, how
many of 100 viewers are still there, and which share of them leaves before the
next one (green = few, amber, red = many). Prints the same per shot, then names
the stretch where people left fastest and the one that held them best, compared
with a usual second of the same reel, because every reel loses people all the
time. The first 3 seconds are steep in every reel: they get a line of their own.
Under 5% the numbers are noise: no share and no colour there.

Hard cuts are found by themselves, but not dissolves or cuts between two similar
pictures; pass your own cut list with --cuts for exact ones.
The graph has about one point per second, so shots shorter than a second are
judged together.
Needs ffmpeg/ffprobe on PATH. No Python packages required.
"""
import argparse
import csv
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from statistics import median

from watch_curve import clock, halfway, ready, video_length

TILE_W, TILE_H, LABEL_H = 240, 426, 40
FONT = {                                        # 5x7 letters, so that no font or drawtext filter is needed
    '0': '0E11131519110E', '1': '040C040404040E', '2': '0E11010204081F', '3': '1F02040201110E',
    '4': '02060A121F0202', '5': '1F101E0101110E', '6': '0608101E11110E', '7': '1F010204080808',
    '8': '0E11110E11110E', '9': '0E11110F01020C', '%': '18190204081303', '.': '00000000000C0C',
    's': '00000E100E011E', '-': '0000001F000000', '?': '0E110102040004', ' ': '00000000000000',
}
WHITE, GREY, GREEN, AMBER, RED = (255, 255, 255), (170, 170, 170), (90, 220, 110), (255, 190, 60), (255, 80, 80)


def curve_from(path):
    try:
        with open(path, newline='', encoding='utf-8-sig') as f:
            rows = [r for r in csv.reader(f) if any(cell.strip() for cell in r)]
        if rows and not rows[0][0].strip()[:1].isdigit():
            rows = rows[1:]                     # the header
        points = sorted({float(r[0]): float(r[1]) for r in rows}.items())
    except (OSError, ValueError, IndexError) as problem:
        raise SystemExit(f'cannot read {path} ({problem}). It needs two columns: second,percent')
    if len(points) < 2:
        raise SystemExit(f'{path} needs at least two rows: second,percent')

    def still(t):
        """Percent still watching at second t, None where the graph shows nothing."""
        if not points[0][0] - 1e-6 <= t <= points[-1][0] + 1e-6:
            return None
        for (a, p), (b, q) in zip(points, points[1:]):
            if t <= b:
                return p + (q - p) * max(0.0, t - a) / (b - a)
        return points[-1][1]
    return points, still


def find_cuts(video, length):
    log = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-an', '-vf',
                          "scale=320:-2,select='gt(scene,0.25)',metadata=print:file=-", '-f', 'null', '-'],
                         capture_output=True, text=True).stdout
    cuts = []
    for t in (float(m) for m in re.findall(r'pts_time:([\d.]+)', log)):
        if 0.2 < t < length - 0.2 and (not cuts or t - cuts[-1] > 0.2):
            cuts.append(round(t, 2))
    return cuts


def shots_from(cuts, length, seen_to):
    """[from, to, how many shots]: what is on screen for less than a second is judged together with its neighbour."""
    edges, shots = [0.0, *cuts, length], []
    for s, e in zip(edges, edges[1:]):
        if shots and shots[-1][1] - shots[-1][0] < 1.0:
            shots[-1][1], shots[-1][2] = e, shots[-1][2] + 1
        else:
            shots.append([s, e, 1])
    while len(shots) > 1 and min(length, seen_to) - shots[-1][0] < 1.0:      # the graph ends at the last whole second
        s, e, n = shots.pop()
        shots[-1][1], shots[-1][2] = e, shots[-1][2] + n
    return shots


NOISE = 5                                       # percent still watching: below this, one viewer more or less is a jump


def pace(p, q, seconds):
    """Share of the people still there who leave, per second."""
    if not p or seconds <= 0:
        return 0.0
    return max(0.0, 1 - (min(q, p) / p) ** (1 / seconds))


def stretches(still, end):
    """The usual loss of one second, the run that lost people much faster and the run that held them much better.

    The first 3 seconds are left out, and so is the noise under 5%. Late viewers rarely leave, so the best hold
    is looked for only while 1 in 5 viewers is still there. One second alone counts only when it is a cliff.
    """
    loss = {}
    for t in range(3, int(end)):
        p, q = still(t), still(t + 1)
        if p is not None and q is not None and p >= NOISE:
            loss[t] = pace(p, q, 1)
    many = {t: v for t, v in loss.items() if still(t) >= 20}

    def widest(seconds, stands_out, cliff):
        if len(seconds) < 3:
            return None
        usual, runs = median(seconds.values()), []
        for t in sorted(t for t, v in seconds.items() if stands_out(v, usual)):
            if runs and runs[-1][1] == t:
                runs[-1][1] = t + 1
            else:
                runs.append([t, t + 1])
        return max((r for r in runs if r[1] - r[0] >= 2 or cliff(seconds[r[0]], usual)), default=None,
                   key=lambda r: abs(sum(seconds[t] - usual for t in range(*r))))
    return (median(loss.values()) if len(loss) >= 3 else None,
            widest(loss, lambda v, usual: v >= max(1.5 * usual, usual + 0.02), lambda v, usual: v >= max(3 * usual, usual + 0.1)),
            widest(many, lambda v, usual: v <= min(0.7 * usual, usual - 0.01), lambda v, usual: False))


def picture(video, t):
    size = TILE_W * TILE_H * 3
    for at in (t + 0.03, t - 0.1, t - 0.5):     # the very last moment may have no picture of its own
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0.0, at):.3f}', '-i', video, '-frames:v', '1', '-vf',
                              f'scale={TILE_W}:{TILE_H}:force_original_aspect_ratio=decrease,'
                              f'pad={TILE_W}:{TILE_H}:(ow-iw)/2:(oh-ih)/2', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                             capture_output=True).stdout
        if len(raw) >= size:
            return raw[:size]
    return bytes(size)


def write(tile, text, x, y, color, scale):
    for letter in text:
        for r, bits in enumerate(bytes.fromhex(FONT[letter])):
            for c in range(5):
                if bits >> (4 - c) & 1 and x + (c + 1) * scale <= TILE_W:
                    for yy in range(scale):
                        i = ((y + r * scale + yy) * TILE_W + x + c * scale) * 3
                        tile[i:i + 3 * scale] = bytes(color) * scale
        x += 6 * scale


def labels(times, still, step):
    """The strip under each picture: second, percent still there, share that leaves before the next picture."""
    words = []
    for t in times:
        p, q = still(t), still(t + step)
        known = p is not None and q is not None and p >= NOISE
        words.append((f'{t:g}s', p, '?' if p is None else f'{p:.0f}%', round(100 * pace(p, q, step)) if known else None,
                      f'-{100 * pace(p, q, 1):.0f}%' if known else ''))
    longest = [max(len(w[i]) for w in words) for i in (0, 2, 4)]
    scale = 3 if 6 * 3 * sum(longest) + 36 <= TILE_W else 2
    second_column = 6 + 6 * scale * longest[0] + 14
    strips = []
    for time, p, percent, a_second, left in words:      # the colour goes by the loss per second, whatever the step
        strip = bytearray(TILE_W * LABEL_H * 3)
        color = GREY if a_second is None else GREEN if a_second < 6 else AMBER if a_second < 12 else RED
        bar = 0 if p is None else max(1, int(TILE_W * min(100.0, p) / 100))
        for y in range(6):
            strip[y * TILE_W * 3:(y * TILE_W + bar) * 3] = bytes(color) * bar
        write(strip, time, 6, 13, WHITE, scale)
        write(strip, percent, second_column, 13, GREY if p is None else WHITE, scale)
        write(strip, left, TILE_W - 8 - 6 * scale * len(left), 13, color, scale)
        strips.append(bytes(strip))
    return strips


def main():
    ap = argparse.ArgumentParser(description='Line the watch curve up with the reel.')
    ap.add_argument('video')
    ap.add_argument('curve')
    ap.add_argument('--out', required=True, help='sheet to write (jpg)')
    ap.add_argument('--cuts', help='seconds of the cuts, separated by commas')
    ap.add_argument('--from', dest='start', type=clock, default=0.0)
    ap.add_argument('--to', type=clock)
    ap.add_argument('--step', type=float, default=1.0)
    ap.add_argument('--columns', type=int, default=10)
    a = ap.parse_args()

    length = video_length(a.video)
    points, still = curve_from(a.curve)
    seen_from, seen_to = points[0][0], points[-1][0]
    if a.step <= 0 or a.columns < 1:
        ap.error('--step and --columns must be more than 0')
    if not 0 <= a.start < length or (a.to is not None and a.to <= a.start):
        ap.error(f'--from and --to must lie inside the video (0 to {length:.1f}s), --from first')
    if a.cuts:
        try:
            cuts = sorted({clock(c) for c in a.cuts.split(',') if c.strip()})
        except ValueError:
            ap.error(f'--cuts needs seconds separated by commas, like 3.2,6.5 (got {a.cuts})')
        outside = [c for c in cuts if not 0 < c < length]
        cuts = [c for c in cuts if 0 < c < length]
        if outside:
            print('NOTE cuts outside the video are left out: ' + ', '.join(f'{c:g}' for c in outside))
    else:
        cuts = find_cuts(a.video, length)
    if abs(length - seen_to) > 1.5:
        print(f'WARNING the graph ends at {seen_to:g}s, the video at {length:.1f}s. Is this the version that was posted, '
              f'and was the whole graph visible?')

    usual_gap = median(b - a for (a, _), (b, _) in zip(points, points[1:]))
    holes = [f'{a:g} and {b:g}s' for (a, _), (b, _) in zip(points, points[1:]) if b - a > 1.5 * usual_gap]
    if holes:
        print('NOTE no numbers between ' + ', '.join(holes) + ': a straight line is drawn there, so single seconds in it are a guess')

    shots = shots_from(cuts, length, seen_to)
    print(f'{length:.1f}s, {len(cuts) + 1} shots' + ('' if a.cuts else ' (cuts found by picture change: some between two similar '
                                                       'pictures may be missing, --cuts is exact)'))
    print('  seconds        shots   still watching    left meanwhile   per second')
    for s, e, n in shots:
        b, c = max(s, seen_from), min(e, seen_to)
        name = f'  {s:5.1f} - {e:5.1f}   {n:3d}   '
        if c - b < 0.5:
            print(name + '   not visible in the graph')
            continue
        p, q = still(b), still(c)               # a graph cannot show less than about 1 viewer in 100
        a_second = f'{100 * pace(p, max(q, 1), c - b):4.1f}%' if p >= NOISE else '   -'
        print(name + f'   {p:3.0f}% -> {q:3.0f}%      {100 * pace(p, q, 1):3.0f}%            {a_second}'
              + (f'   (seen only from {b:g}s on)' if b > s else '') + (f'   (seen only up to {c:g}s)' if e - c >= 1 else ''))

    if seen_from > 0:
        print(f'opening: not visible before {seen_from:g}s; {halfway(points)}')
    else:
        print('opening: ' + (f'{100 - still(3):.0f}% gone after 3s; ' if seen_to >= 3 else '') + halfway(points))
    usual, *runs = stretches(still, seen_to)
    if usual is None:
        print('too short to compare its seconds with each other: read the sheet')
    else:
        print(f'usual second after the first 3s: {100 * usual:.0f}% of the people still there leave')
        for title, run in zip(('left fastest after that', 'held best after that'), runs):
            if not run:
                print(f'{title}: no stretch stands out')
                continue
            s, e = run
            on = [f'{x:.1f}-{y:.1f}s' for x, y, _ in shots if x < e - 0.25 and y > s + 0.25]
            print(f'{title}: {s}-{e}s ({still(s):.0f}% -> {still(e):.0f}%), {100 * pace(still(s), still(e), e - s):.0f}% a second. '
                  f'Shots on screen: {", ".join(on)}')

    stop = min(length - 0.05, a.to if a.to is not None else a.start + 40 * a.step)
    times = [a.start + i * a.step for i in range(int((stop - a.start) / a.step + 1e-6) + 1)]
    with ThreadPoolExecutor(6) as pool:
        pictures = list(pool.map(lambda t: picture(a.video, t), times))
    tiles = [image + strip for image, strip in zip(pictures, labels(times, still, a.step))]
    tall, line = TILE_H + LABEL_H, TILE_W * 3
    tiles += [bytes(line * tall)] * (-len(tiles) % a.columns)
    sheet = b''.join(tile[y * line:(y + 1) * line] for i in range(0, len(tiles), a.columns)
                     for y in range(tall) for tile in tiles[i:i + a.columns])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s',
                    f'{TILE_W * a.columns}x{tall * (len(tiles) // a.columns)}', '-i', '-', '-q:v', '3', ready(a.out)],
                   input=sheet, check=True)
    more = a.to is None and times[-1] + a.step < length - 0.1
    print(f'sheet: {a.out} ({a.start:g}s to {times[-1]:g}s' + (', use --from and --to for the rest)' if more else ')'))


if __name__ == '__main__':
    main()
