"""Read the "How long people watched your reel" graph from a screenshot.

  python3 watch_curve.py <screenshot> --out curve.csv (--length 0:24 | --video <reel.mp4>)
      [--check check.jpg] [--graph X0 Y100 X1 Y0] [--seen-width 1000] [--top Y]

Finds the graph by its grid lines (the top one is 100%, the bottom one 0%),
follows the line and writes one row per second: second,percent still watching.
--length is the time written at the right end of the graph (0:24 or 24). The
graph has one point per whole second, so --video rounds the length down.
--check draws what was read on top of the screenshot: red points on the line, a
blue frame at the corners. Look at it before you trust the numbers.

If the graph is partly scrolled out of sight, or the grid is not found, give
its corners with --graph: the column of 0:00, the row of 100%, the column of
the end and the row of 0%. Is the 100% line hidden? Its row is 2 x the row of
50% minus the row of 0%; it may be negative. Read off a picture that was shown
to you smaller than it is? Say how wide it was with --seen-width. An app header
lying over the graph is left out by itself; --top sets its lower edge by hand.

Needs ffmpeg/ffprobe on PATH. No Python packages required.
"""
import argparse
import csv
import os
import subprocess
from collections import Counter
from statistics import median


def clock(text):
    """24, 24.5 or 0:24 -> seconds."""
    seconds = 0.0
    for part in text.split(':'):
        seconds = seconds * 60 + float(part)
    return seconds


def probe(path, entries):
    try:
        out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', entries,
                              '-of', 'default=nw=1:nk=1', path], capture_output=True, text=True)
    except FileNotFoundError:
        raise SystemExit('ffprobe was not found. Install FFmpeg first.')
    if out.returncode or not out.stdout.strip():
        raise SystemExit(f'cannot read {path}: {out.stderr.strip() or "no picture in it"}')
    return out.stdout.split()


def video_length(path):
    """Seconds of picture; the sound may run on a little longer."""
    try:
        return float(probe(path, 'stream=width,duration')[1])
    except (IndexError, ValueError):            # some formats only know the length of the whole file
        return float(probe(path, 'format=duration')[0])


def ready(path):
    """The same path, with its folder in place."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    return path


def load(path):
    w, h = (int(v) for v in probe(path, 'stream=width,height')[:2])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-frames:v', '1', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    if not raw or len(raw) != w * h * 3:
        raise SystemExit(f'cannot read {path} as a picture. Is it a HEIC file? Convert it first: '
                         f'sips -s format png {path} --out graph.png')
    return raw, w, h


def background(raw, w, h):
    return Counter(raw[i:i + 3] for i in range(0, w * h * 3, 21)).most_common(1)[0][0]


def contrast(raw, i, bg):
    return max(abs(raw[i] - bg[0]), abs(raw[i + 1] - bg[1]), abs(raw[i + 2] - bg[2]))


def longest_run(raw, w, y, bg, faint=10):
    best, start, last = (0, 0), None, None
    for x in range(w):
        if contrast(raw, (y * w + x) * 3, bg) > faint:
            start = x if start is None else start
            last = x
        elif start is not None and x - last > 2:
            best = max(best, (start, last), key=lambda r: r[1] - r[0])
            start = None
    if start is not None:
        best = max(best, (start, last), key=lambda r: r[1] - r[0])
    return best


def find_graph(raw, w, h, bg):
    """The grid: three or more thin, evenly spaced lines that start and end in the same columns."""
    sample = range(0, w, max(1, w // 160))
    groups = []                                 # neighbouring rows: [(row, start, end), ...]
    for y in range(h):
        if sum(contrast(raw, (y * w + x) * 3, bg) > 10 for x in sample) < 0.5 * len(sample):
            continue
        a, b = longest_run(raw, w, y, bg)
        if not 0.5 * w < b - a < 0.95 * w:      # full width = a divider of the app, not the graph
            continue
        if groups and y - groups[-1][-1][0] <= 2:
            groups[-1].append((y, a, b))
        else:
            groups.append([(y, a, b)])
    lines = []                                  # (first row, last row, start, end)
    for g in groups:                            # shorter rows: torn by compression, or the watch line lying on the grid
        whole = max(b - a for _, a, b in g) - 0.012 * w
        g = [r for r in g if r[2] - r[1] >= whole]
        if g[-1][0] - g[0][0] < max(4, 0.006 * w):                    # thicker = a bar, not a grid line
            lines.append((g[0][0], g[-1][0], median(r[1] for r in g), median(r[2] for r in g)))
    families = []                               # lines with the same start and end belong to one graph
    for l in lines:
        for f in families:
            if abs(l[2] - f[0][2]) <= 0.015 * w and abs(l[3] - f[0][3]) <= 0.015 * w:
                f.append(l)
                break
        else:
            families.append([l])
    graphs = []
    for f in families:
        g = []
        for l in f:
            if len(g) >= 2 and abs((l[0] - g[-1][0]) - (g[1][0] - g[0][0])) > 0.05 * (g[1][0] - g[0][0]) + 2:
                graphs.append(g)                # uneven step: another graph starts here
                g = []
            g.append(l)
        graphs.append(g)
    full = [g for g in graphs if len(g) >= 3]
    if len(full) != 1:
        seen = '; '.join(f'row {(l[0] + l[1]) / 2:.0f} from column {l[2]:.0f} to {l[3]:.0f}' for g in graphs for l in g) or 'none'
        two = [g for g in graphs if len(g) == 2]
        hint = ''
        if not full and len(two) == 1:          # the 100% line is probably out of sight
            (a, b, x0, x1), (c, d, _, _) = two[0]
            hint = f'. If the 100% line is out of sight and those two are 50% and 0%: --graph {x0:.0f} {a + b - (c + d) / 2:.0f} {x1:.0f} {(c + d) / 2:.0f}'
        raise SystemExit(f'{len(full)} graphs with a full grid found, 1 needed. Give the corners of the watch graph with '
                         f'--graph (column of 0:00, row of 100%, column of the end, row of 0%). Thin lines seen: {seen}{hint}')
    g = full[0]
    # the watch line has round ends that stick out of one grid line at each side: the middle one is right
    return median(l[2] for l in g), (g[0][0] + g[0][1]) / 2, median(l[3] for l in g), (g[-1][0] + g[-1][1]) / 2


def header_edge(raw, w, h, bg, x0, y100, x1, y0):
    """Last row of a full-width divider inside the graph: an app header lies over everything above it."""
    near = 0.02 * (y0 - y100) + 1
    for y in range(max(0, int(y100 - near)), min(h, int(y100 + near) + 1)):
        a, b = longest_run(raw, w, y, bg)
        if 0.5 * (x1 - x0) < b - a < 0.95 * w:
            return 0                            # the 100% line can be seen, so nothing lies over the top
    edge = 0
    for y in range(int(max(0, y100)), int(y0)):
        if all(contrast(raw, (y * w + x) * 3, bg) > 10 for x in range(0, w, max(1, w // 40))):
            edge = y + 1
    return edge


def follow(raw, w, h, bg, x0, y100, x1, y0, top):
    """Row of the line in every column. The line is by far the strongest thing in the graph; the grid is faint.

    Everything strong is joined into chains from column to column, and only long chains count: the letters of a
    header or the icons of a bar that lies over the graph are short.
    """
    tall, wide = y0 - y100, x1 - x0
    lo, hi = int(max(0, top, y100 - 0.04 * tall - 6)), int(min(h - 1, y0 + 0.03 * tall + 6))
    end = int(0.006 * wide) + 1                 # the round ends of the line stick out a little
    cols = range(max(0, int(round(x0)) - end), min(w, int(round(x1)) + end + 1))
    seen = sorted(contrast(raw, (y * w + x) * 3, bg) for x in cols[::3] for y in range(lo, hi + 1, 2))
    strong = 0.5 * seen[int(len(seen) * 0.998)]
    if strong < 25:
        raise SystemExit('no line found inside the graph; check the corners you gave')

    def edges(x, a, b):
        """First and last row of the line. If the area under it is coloured too, only the strong upper part is the line."""
        if b >= y0 - 3 and b - a > 0.05 * tall:
            ink = [contrast(raw, (y * w + x) * 3, bg) for y in range(a, b + 1)]
            level = (max(ink) + median(ink)) / 2
            if max(ink) - median(ink) > 20:
                top_of_line = next(i for i, v in enumerate(ink) if v > level)
                b = a + next((i for i in range(top_of_line, len(ink)) if ink[i] <= level), len(ink)) - 1
                a += top_of_line
        return a, b

    chains = []                                 # [last column, first and last row there, {column: edges}]
    for x in cols:
        runs, start = [], None
        for y in range(lo, hi + 2):
            on = y <= hi and contrast(raw, (y * w + x) * 3, bg) > strong
            if on and start is None:
                start = y
            elif not on and start is not None:
                if runs and start - runs[-1][1] <= 4:           # a compressed picture tears thin lines apart
                    start = runs.pop()[0]
                runs.append((start, y - 1))
                start = None
        for a, b in runs:
            if a <= lo and (top or y100 < 0):   # still half hidden at the upper edge
                continue
            near = [c for c in chains if 0 < x - c[0] <= 3 and a - c[2] <= 3 and c[1] - b <= 3]
            chain = max(near, key=lambda c: len(c[3]), default=None)
            if chain is None:
                chain = [x, a, b, {}]
                chains.append(chain)
            chain[:3] = x, a, b
            chain[3][x] = edges(x, a, b)

    parts = [c[3] for c in chains if len(c[3]) >= 0.08 * wide]
    heights = sorted(b - a + 1 for part in parts for a, b in part.values())
    pen = heights[len(heights) // 10] / 2 if heights else 0
    reach = [(d, (pen * pen - d * d) ** 0.5) for d in range(-int(pen), int(pen) + 1)]

    def centre(part):
        """The line was drawn with a round pen. The path of its centre: the pen never went past the edges seen."""
        path, odd = {}, []                      # odd: [first, last, how many] columns with much more dark than the pen explains
        for x, (a, b) in part.items():
            near = [(part[x + d], s) for d, s in reach if x + d in part]
            highest, lowest = max(e[0] - 0.5 + s for e, s in near), min(e[1] + 0.5 - s for e, s in near)
            path[x] = (highest + lowest) / 2
        for x, (a, b) in part.items():
            near = [(path[x + d], s) for d, s in reach if x + d in path]
            slack = 5 + max((abs(path[x + d] - path[x]) for d in (-1, 1) if x + d in path), default=0)
            if min(y - s for y, s in near) - a > slack or b - max(y + s for y, s in near) > slack:
                if odd and x - odd[-1][1] <= 3:
                    odd[-1][1:] = x, odd[-1][2] + 1
                else:
                    odd.append([x, x, 1])
        buttons = [(a - pen, b + pen) for a, b, n in odd if n > 0.015 * wide]
        return {x: y for x, y in path.items() if not any(a <= x <= b for a, b in buttons)}

    line = {}
    for part in sorted(map(centre, parts), key=len, reverse=True):
        twice = [x for x in part if x in line]
        if len(twice) >= 0.5 * len(part):
            continue                            # above or below the line, not a piece of it
        for x in twice:                         # an icon ran along beside the line for a moment: which is which?
            del part[x]
        a, b = min(part), max(part)
        left, right = [x for x in line if x < a], [x for x in line if x > b]
        if (left and part[a] < line[max(left)] - 0.05 * tall) or (right and part[b] > line[min(right)] + 0.05 * tall):
            continue                            # viewers who left do not come back
        line.update(part)
        for x in twice:
            del line[x]
    columns = sorted(line)
    for p, q in zip(columns, columns[1:]):
        if q - p > 3:                           # next to a hole only half of the pen is seen
            for d in range(int(pen) + 1):
                line.pop(p - d, None)
                line.pop(q + d, None)
    return line


def halfway(rows):
    """In words: when half of the viewers are gone."""
    if rows[0][1] <= 50:
        return 'half gone before the visible part'
    for (t, p), (u, q) in zip(rows, rows[1:]):
        if q <= 50:
            return f'half gone after {t + (u - t) * (p - 50) / (p - q):.1f}s'
    return 'more than half stay to the end'


def main():
    ap = argparse.ArgumentParser(description='Read the watch graph of a reel from a screenshot.')
    ap.add_argument('screenshot')
    ap.add_argument('--out', required=True, help='csv to write')
    ap.add_argument('--length', type=clock, help='the time at the right end of the graph: 0:24 or 24')
    ap.add_argument('--video', help='the finished reel, if you cannot read that time')
    ap.add_argument('--check', help='picture to write: the screenshot with the read points on it')
    ap.add_argument('--graph', type=float, nargs=4, metavar=('X0', 'Y100', 'X1', 'Y0'))
    ap.add_argument('--seen-width', type=float, help='width of the picture your --graph and --top numbers were read from')
    ap.add_argument('--top', type=float, default=0.0)
    ap.add_argument('--step', type=float, default=1.0)
    a = ap.parse_args()
    if a.length is None and not a.video:
        ap.error('give --length or --video')
    length = a.length if a.length is not None else float(int(video_length(a.video) + 0.01))
    if length <= 0 or a.step <= 0:
        ap.error('--length and --step must be more than 0')

    raw, w, h = load(a.screenshot)
    bg = background(raw, w, h)
    k = w / a.seen_width if a.seen_width else 1.0
    x0, y100, x1, y0 = [v * k for v in a.graph] if a.graph else find_graph(raw, w, h, bg)
    if not (0 <= x0 < x1 < w and y100 < y0 < h):
        raise SystemExit(f'the corners do not fit a {w}x{h} picture: 0:00 at x={x0:.0f}, end at x={x1:.0f}, '
                         f'100% at y={y100:.0f}, 0% at y={y0:.0f}')
    print(f'graph: 0:00 at x={x0:.0f}, {length:.1f}s at x={x1:.0f}, 100% at y={y100:.0f}, 0% at y={y0:.0f} (of {w}x{h})')
    top = a.top * k or header_edge(raw, w, h, bg, x0, y100, x1, y0)
    if top >= y0:
        raise SystemExit(f'--top is row {top:.0f}, but the graph already ends at row {y0:.0f}')
    line = follow(raw, w, h, bg, x0, y100, x1, y0, top)

    def percent(t):
        x = x0 + (x1 - x0) * t / length
        left, right = max((c for c in line if c <= x + 0.5), default=None), min((c for c in line if c >= x - 0.5), default=None)
        if left is None or right is None or right - left > 0.02 * (x1 - x0):
            return None
        y = line[left] if right == left else line[left] + (line[right] - line[left]) * (x - left) / (right - left)
        return max(0.0, (y0 - y) / (y0 - y100) * 100)

    seconds = [round(i * a.step, 3) for i in range(int(length / a.step + 1e-6) + 1)]
    rows = [(t, percent(t)) for t in seconds]
    rows = [(t, round(p, 1)) for t, p in rows if p is not None]
    if not rows:
        raise SystemExit('no line found inside the graph; check the corners you gave')
    first, last, found = rows[0][0], rows[-1][0], dict(rows)
    if first > 0 and not top and y100 >= 0:
        raise SystemExit(f'no line inside the corners before {first:g}s, and no app header found over it. Is the row of 100% '
                         f'right? If something does cover the line, give its lower edge with --top.')
    gaps = [t for t in seconds if first < t < last and t not in found]
    if len(gaps) > 0.3 * len(seconds):
        raise SystemExit(f'the line has holes at {len(gaps)} seconds: this is not the watch graph, the corners are wrong, or too much lies over it')
    with open(ready(a.out), 'w', newline='') as f:
        out = csv.writer(f)
        out.writerow(['second', 'percent'])
        out.writerows(rows)
    if first > 0:
        print(f'the graph is hidden before {first:g}s: those seconds are not in the file')
    if (x1 - x0) / length < 6:
        print(f'NOTE one second is only {(x1 - x0) / length:.1f} pixels wide in this picture, so single seconds are rough. '
              'Trust stretches of a few seconds, or take a larger screenshot.')
    if first == 0 and rows[0][1] < 85:
        print(f'WARNING the line starts at {rows[0][1]:.0f}%, but every watch graph starts near 100%. Is the row of 100% right?')
    if gaps:
        print('NOTE no line at ' + ', '.join(f'{t:g}' for t in gaps) + 's: something lies over it')
    if last < seconds[-1]:
        print(f'NOTE no line after {last:g}s: it is covered, or the column of the end is too far right')
    print(f'{len(rows)} points -> {a.out}; ' + (f'{found[3.0]:.0f}% still there at 3s; ' if 3.0 in found else '')
          + f'{halfway(rows)}; {rows[-1][1]:.0f}% at {last:g}s')

    if a.check:
        pad = int(0.12 * (x1 - x0))
        cx, cy = max(0, int(x0) - pad), max(0, int(max(y100, top)) - pad)
        cw, ch = min(w, int(x1) + pad) - cx, min(h, int(y0) + pad) - cy
        crop = bytearray(b''.join(raw[((cy + r) * w + cx) * 3:((cy + r) * w + cx + cw) * 3] for r in range(ch)))

        def dot(x, y, color, size):
            x, y = int(round(x)) - cx, int(round(y)) - cy
            for yy in range(max(0, y - size), min(ch, y + size + 1)):
                for xx in range(max(0, x - size), min(cw, x + size + 1)):
                    crop[(yy * cw + xx) * 3:(yy * cw + xx) * 3 + 3] = color
        frame = [(x, y) for x in range(int(x0), int(x1) + 1) for y in (y100, y0)]
        for x, y in frame + [(x, y) for y in range(int(y100), int(y0) + 1) for x in (x0, x1)]:
            dot(x, y, b'\x20\x60\xff', 1)      # the corners that were used
        for t, p in rows:
            dot(x0 + (x1 - x0) * t / length, y0 - (y0 - y100) * p / 100, b'\xff\x20\x20', 3)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{cw}x{ch}',
                        '-i', '-', '-q:v', '2', '-pix_fmt', 'yuvj444p', ready(a.check)], input=bytes(crop), check=True)
        print(f'look at {a.check}: the red points must sit on the line, and the blue frame must run along the 100% line, '
              'the 0% line and the two ends of the graph')


if __name__ == '__main__':
    main()
