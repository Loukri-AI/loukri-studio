"""Check both insight scripts on made-up data. Run it after every change:

  python3 selftest.py

Draws screenshots of a watch graph with a known line (light, dark, compressed,
coloured underneath, half hidden under an app header, with a button or a bar
over it), reads them back and compares. Then makes a 12.5 second test reel of four coloured shots, lets the
third one lose people, and checks that the map says so. Wrong input has to end
in a clear message. Needs ffmpeg/ffprobe on PATH. No Python packages.
"""
import csv
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def viewers(t):
    """Made-up reel: a steep opening, a slow loss, and a sudden fall between 12 and 15 seconds."""
    p = 100 * math.exp(-0.10 * min(t, 3) - 0.045 * max(0, t - 3))
    return p * (1 - 0.45 * min(1, max(0, t - 12) / 3))


def draw(path, length, w=1179, h=2556, dark=False, area=None, cut_above=None, divider=True, icons=False, soft=0,
         shift=0, button=None, bar=False, quality=4):
    back, grid, ink, grey = ((0, 0, 0), (38, 38, 38), (245, 245, 245), (120, 120, 120)) if dark else \
                            ((255, 255, 255), (214, 214, 214), (12, 16, 20), (142, 142, 142))
    img = bytearray(bytes(back) * (w * h))

    def box(x0, y0, x1, y1, color):
        for y in range(max(0, int(y0)), min(h, int(y1))):
            img[(y * w + int(x0)) * 3:(y * w + int(x1)) * 3] = bytes(color) * (int(x1) - int(x0))

    x0, x1, y100, y0 = 150 + shift, 1125 + shift, 960 + shift, 1292 + shift
    faint = tuple(round(b + (g - b) * soft) for b, g in zip(back, grid))
    for y in (y100, (y100 + y0) // 2, y0):
        box(x0, y, x1, y + 2, grid)
        if soft:                                                # grid lines that lie between two rows of pixels
            box(x0, y, x1, y + 1, faint)
        box(55, y - 12, 135, y + 12, grey)                      # stands in for the 100% / 50% / 0% labels
    box(165, y0 + 25, 230, y0 + 50, grey)                       # 0:00
    box(1040, y0 + 25, 1110, y0 + 50, grey)                     # end time
    for i, share in enumerate((0.75, 0.2, 0.05)):               # bars of another chart further down
        box(55, 1650 + i * 135, 965, 1672 + i * 135, grid)
        box(55, 1650 + i * 135, 55 + 910 * share, 1672 + i * 135, ink)

    def row(x):
        t = min(length, max(0.0, (x - x0) / (x1 - x0) * length))
        a = int(t)                                              # straight from one second to the next, as in the app
        p = viewers(a) + (viewers(min(a + 1, length)) - viewers(a)) * (t - a)
        return y0 - (y0 - y100) * p / 100
    pen = 4                                                     # a round pen: as thick on a cliff as on a flat piece
    for x in range(x0 - pen, x1 + pen + 1):
        dots = [(row(u), math.sqrt(pen * pen - (u - x) ** 2)) for u in (x + i / 4 for i in range(-4 * pen, 4 * pen + 1))
                if x0 <= u <= x1]
        if area:                                                # colour from the line down to 0%
            box(x, row(x), x + 1, y0, area)
        box(x, min(y - s for y, s in dots), x + 1, max(y + s for y, s in dots) + 1, ink)
    if cut_above:
        box(0, 0, w, cut_above, back)                           # an app header lies over the top of the graph
        if divider:
            box(0, cut_above - 2, w, cut_above, grid)
            box(55, cut_above - 8, 220, cut_above - 2, ink)
        for i in range(9):                                      # the title in the header
            box(400 + i * 40, cut_above - 70, 425 + i * 40, cut_above - 40, ink)
    if icons:                                                   # a floating bar lies over the end of the line
        box(900, 1100, 1150, 1290, back)
        for i in range(3):
            box(925 + i * 75, 1170, 965 + i * 75, 1210, ink)
    if button:                                                  # a round button, darker than the picture, over the line
        middle, r = row(600), 80
        for x in range(600 - r, 600 + r + 1):
            half = math.sqrt(r * r - (x - 600) ** 2)
            box(x, middle - half, x + 1, middle + half + 1, button)
    if bar:                                                     # the app's bottom bar, with a border, over the lower part
        box(0, 1160, w, 1400, back)
        box(0, 1160, w, 1162, grid)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-i', '-',
                    '-q:v', str(quality), path], input=bytes(img), check=True)
    return x0, y100, x1, y0


def run(script, *args, fails=False):
    r = subprocess.run([sys.executable, os.path.join(HERE, script), *map(str, args)], capture_output=True, text=True)
    if fails != (r.returncode != 0) or 'Traceback' in r.stderr:
        raise SystemExit(f'FAIL {script} {args}\n{r.stdout}{r.stderr}')
    return r.stdout + r.stderr


def ffmpeg(*args):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *args], check=True)


def curve(path, *percents, start=0):
    with open(path, 'w') as f:
        f.write('second,percent\n' + ''.join(f'{start + i},{p}\n' for i, p in enumerate(percents)))
    return path


def read(path):
    with open(path, newline='') as f:
        return {float(r['second']): float(r['percent']) for r in csv.DictReader(f)}


def error(got):
    """The largest distance to the line that was drawn."""
    return max(abs(got[t] - viewers(t)) for t in got)


def expect(name, ok, detail=''):
    print(('ok    ' if ok else 'FAIL  ') + name + (f' ({detail})' if detail else ''))
    if not ok:
        raise SystemExit(1)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        at = lambda name: os.path.join(tmp, name)
        for name, file, options in (('light screenshot', 'light.png', {}), ('dark screenshot', 'dark.png', {'dark': True}),
                                    ('compressed, small screenshot', 'small.jpg', {'w': 1125, 'h': 2436})):
            draw(at(file), 25, **options)
            run('watch_curve.py', at(file), '--length', 25, '--out', at('c.csv'), '--check', at('check.jpg'))
            got = read(at('c.csv'))
            worst = error(got)
            expect(name, len(got) == 26 and worst < 1.2, f'{len(got)} seconds, largest error {worst:.1f} points')

        for name, options in (('dark', {'dark': True, 'soft': 0.4, 'quality': 8, 'shift': 6}), ('light', {'soft': 0.3, 'quality': 3, 'shift': 5})):
            draw(at('soft.jpg'), 60, **options)
            run('watch_curve.py', at('soft.jpg'), '--length', 60, '--out', at('s.csv'))
            got = read(at('s.csv'))
            expect(f'soft grid lines, compressed, {name}', len(got) == 61 and error(got) < 1.5, f'largest error {error(got):.1f} points')

        corners = draw(at('area.png'), 25, area=(150, 175, 245))
        run('watch_curve.py', at('area.png'), '--length', '0:25', '--out', at('new folder/a.csv'), '--graph', *corners)
        got = read(at('new folder/a.csv'))
        worst = error(got)
        expect('colour under the line', len(got) == 26 and worst < 1.2, f'largest error {worst:.1f} points')
        x0, y100, x1, y0 = corners
        expect('mixed-up corners are refused', 'row of 100% right?' in
               run('watch_curve.py', at('light.png'), '--length', 25, '--out', at('x.csv'), '--graph', x0, x1, y100, y0, fails=True))

        draw(at('hidden.png'), 25, cut_above=1130)
        half_hidden = [at('hidden.png'), '--length', 25, '--out', at('h.csv')]
        expect('half hidden graph is refused without corners', 'give the corners' in
               run('watch_curve.py', *half_hidden, fails=True).lower())
        run('watch_curve.py', *half_hidden, '--graph', *[round(v / 2) for v in corners], '--seen-width', 1179 / 2)
        got = read(at('h.csv'))
        worst = error(got)
        expect('half hidden graph with corners', min(got) > 3 and max(got) == 25 and worst < 1.5,
               f'seconds {min(got):g} to {max(got):g}, largest error {worst:.1f} points')
        draw(at('hidden.png'), 25, cut_above=1050)              # the 50% line can be seen, the 100% line cannot
        said = run('watch_curve.py', *half_hidden, fails=True)
        guess = [float(v) for v in said.split('--graph ')[-1].split()]
        expect('it works out where the hidden 100% line is', all(abs(g - c) < 6 for g, c in zip(guess, corners)), f'{guess}')

        draw(at('icons.png'), 25, icons=True)
        said = run('watch_curve.py', at('icons.png'), '--length', 25, '--out', at('i.csv'), '--graph', *corners)
        got = read(at('i.csv'))
        worst = error(got)
        expect('icons over the end are not read as the line', max(got) == 19 and worst < 1.2 and 'no line after 19s' in said,
               f'seconds {min(got):g} to {max(got):g}, largest error {worst:.1f} points')
        for name, color, dark in (('blue', (0, 149, 246), False), ('dark', (30, 30, 30), False), ('white', (255, 255, 255), True)):
            draw(at('button.png'), 25, button=color, dark=dark)
            said = run('watch_curve.py', at('button.png'), '--length', 25, '--out', at('b.csv'))
            got = read(at('b.csv'))
            expect(f'a {name} button over the line is left out', 'no line at 10, 11, 12, 13s: something lies over it' in said and
                   len(got) == 22 and error(got) < 1.5, f'largest error {error(got):.1f} points')
        draw(at('bar.png'), 25, bar=True)
        said = run('watch_curve.py', at('bar.png'), '--length', 25, '--out', at('b.csv'), '--graph', *corners)
        got = read(at('b.csv'))
        expect('a bar over the lower part leaves the rest readable', min(got) == 0 and max(got) == 13 and error(got) < 1.2 and
               'no line after 13s' in said, f'seconds {min(got):g} to {max(got):g}, largest error {error(got):.1f} points')
        draw(at('title.png'), 25, cut_above=1130, divider=False)
        run('watch_curve.py', at('title.png'), '--length', 25, '--out', at('t.csv'), '--graph', *corners, '--top', 1130)
        said = run('watch_curve.py', at('title.png'), '--length', 25, '--out', at('t.csv'), '--graph', *corners, fails=True)
        expect('a header title is not read as the line', '--top' in said and min(read(at('t.csv'))) > 3)
        x0, y100, x1, y0 = corners
        expect('a wrong 100% row is noticed', 'WARNING the line starts at' in
               run('watch_curve.py', at('light.png'), '--length', 25, '--out', at('x.csv'), '--graph', x0, y100 - 300, x1, y0))

        parts = [x for c, d in (('red', 3), ('blue', 3), ('green', 3), ('white', 3.5))
                 for x in ('-f', 'lavfi', '-i', f'color={c}:s=270x480:r=30:d={d}')]
        reel = at('reel.mp4')
        ffmpeg(*parts, '-filter_complex', 'concat=n=4', '-pix_fmt', 'yuv420p', reel)
        slow_third = curve(at('reel.csv'), 100, 90, 82, 76, 72, 68, 65, 50, 38, 29, 28.6, 28.2, 27.8)
        said = run('watch_map.py', reel, slow_third, '--out', at('map.jpg'))
        expect('cuts are found', '4 shots (cuts found' in said)
        expect('the shot that loses people is named', 'left fastest after that: 6-9s (65% -> 29%)' in said and 'screen: 6.0-9.0s' in said)
        expect('the shot that holds people is named', 'held best after that: 9-12s' in said)
        size = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', at('map.jpg')],
                              capture_output=True, text=True).stdout.strip().strip(',')
        expect('the sheet has a picture for every second', size == '2400,932', size)

        cliff = curve(at('cliff.csv'), 100, 93, 85, 80, 77, 74, 71, 40, 38, 36, 35, 33, 32)
        expect('one single bad second is named', 'left fastest after that: 6-7s (71% -> 40%), 44% a second' in
               run('watch_map.py', reel, cliff, '--out', at('map.jpg')))
        steady = curve(at('steady.csv'), *[100 * 0.93 ** t for t in range(13)])
        said = run('watch_map.py', reel, steady, '--out', at('map.jpg'), '--cuts', '9, 3,0:06,3,')
        expect('the last shot is not flattered, cuts may come in any order', said.count(' 7.0%\n') == 4)
        empty = curve(at('empty.csv'), 100, 70, 50, 35, 24, 16, 10, 7, 5.5, 4, 2, 1, 0)
        said = run('watch_map.py', reel, empty, '--out', at('map.jpg'), '--cuts', '3,6,9')
        expect('the last few viewers are not called a cliff', '9.0 -  12.5     1        4% ->   0%      100%               -' in said)
        with open(at('hole.csv'), 'w') as f:
            f.write('second,percent\n' + ''.join(f'{t},{p}\n' for t, p in ((0, 100), (1, 90), (2, 80), (3, 74), (7, 60), (8, 57), (9, 55), (10, 53), (11, 51), (12, 50))))
        expect('a hole in the curve is named', 'NOTE no numbers between 3 and 7s' in run('watch_map.py', reel, at('hole.csv'), '--out', at('map.jpg')))
        late = curve(at('late.csv'), 60, 50, 45, 44, 43, 42, start=7)
        expect('a half visible shot is marked', '6.0 -   9.0     1       60% ->  45%' in run('watch_map.py', reel, late, '--out', at('map.jpg'))
               and '(seen only from 7s on)' in run('watch_map.py', reel, late, '--out', at('map.jpg')))

        ffmpeg('-f', 'lavfi', '-i', 'sine=d=12', at('sound.m4a'))
        short = curve(at('short.csv'), 100, 80, 70, 60, 50, 45)
        with open(at('bad.csv'), 'w') as f:
            f.write('second,percent\n0,all\n')
        said = run('watch_map.py', reel, short, '--out', at('map.jpg'), '--cuts', '3,8,12.1')
        expect('a curve of another version is noticed', 'WARNING the graph ends at 5s' in said and '(seen only up to 5s)' in said)
        for name, args, says in (('sound without a picture', [at('sound.m4a'), steady], 'no picture'), ('no such curve', [reel, at('no.csv')], 'cannot read'),
                                 ('unreadable curve', [reel, at('bad.csv')], 'two columns'), ('unreadable cuts', [reel, steady, '--cuts', '3;6'], '--cuts needs'),
                                 ('times the wrong way round', [reel, steady, '--from', 9, '--to', 3], '--from first')):
            expect(name + ' is refused', says in run('watch_map.py', *args, '--out', at('x.jpg'), fails=True))
    print('all good')


if __name__ == '__main__':
    main()
