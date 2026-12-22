import json
from pathlib import Path
import subprocess

from model import command

ROOT = Path(__file__).resolve().parents[2]
SCALE = 650 / (738 - 54)

# character-base-turnaround.svg: row, half-width before the 0.81 transform,
# front and back in CAD's Y direction (the right view faces right).
TORSO = [
    (234, 22.7, -12.7, 28.2), (244, 23, -12.2, 28.4),
    (251, 30.7, -15.2, 31.3), (260, 57.4, -22.3, 36.6),
    (268, 69, -28.6, 42), (280, 71.7, -37, 45.8),
    (299, 68, -42.7, 46.1), (320, 60.2, -42.5, 42.7),
    (341, 54.5, -37.7, 37), (355, 53.2, -33.9, 34.2),
    (364, 54.7, -32.6, 34.1), (377, 56.7, -32.2, 35.9),
    (392, 65.9, -34, 40.4), (410, 76.9, -37.1, 45.9),
    (430, 84.3, -36.5, 36), (445, 86.2, -22, 20),
    (454, 86, -11, 12), (464, 86.6, -6, 6),
]

# row, inner and outer X, front and back Y
LEG = [
    (445, 1.5, 69.5, -33, 37.5), (454, 1.5, 86 * .81, -32.8, 37),
    (470, 3.8, 70.4, -33.6, 36.4),
    (490, 5.3, 70.3, -33.5, 35.1), (510, 8, 69.4, -32.3, 33.3),
    (535, 13, 67.4, -29.7, 30.4), (555, 15.8, 65.1, -26.9, 27.5),
    (568, 17.6, 63.1, -25, 25.1), (577, 19, 62.7, -23.7, 24.5),
    (586, 20.4, 63.2, -22.4, 24.6), (595, 21.9, 64, -21.3, 25),
    (615, 24.7, 65.3, -19.5, 25), (635, 27.1, 65.6, -17.9, 24.2),
    (655, 29, 65, -16.5, 22.8), (680, 31.4, 64.7, -15.1, 20.4),
    (705, 33.8, 64.3, -14, 17.4),
]


# Front and rear crests move away from the midline into the two thigh roots.
HIP_CRESTS = {
    430: (28, -36.8, 47),
    445: (33, -34, 41.5),
    454: (35.58, -32.8, 37),
    464: (36.5, -33.4, 36.7),
}


def quadrant(center, lateral, k, crest):
    x, y = center
    u, v = lateral
    if crest:
        x, y = crest
        yield [center, (x * .19, center[1]), (x * (1 - k), y), crest]
    yield [(x, y), (x + (u - x) * k, y), (u, v + (y - v) * k), lateral]


def loft(name, rows, profiles, *, guided=False):
    sections = []
    paths = [[], [], [], []] if guided else []
    for row, left, right, front, back in rows:
        z = (443 - row) * SCALE
        x, y = (left + right) / 2, (front + back) / 2
        hip = HIP_CRESTS.get(row) if name == 'Torso' else None
        if hip:
            width, low, high = hip
            y = (low + high) / 2
        outline = [(x, front), (right, y), (x, back), (left, y)]
        for path, (u, v) in zip(paths, outline):
            path.append([u * SCALE, v * SCALE, z])
        if row not in profiles:
            continue
        label, anterior, posterior = profiles[row]
        sketch = name + label
        yield command('sketch.create', name=sketch, plane='XY', offset=z)
        for side, lateral in [(1, outline[1]), (-1, outline[3])]:
            for center, k, rear in [(outline[0], anterior, False), (outline[2], posterior, True)]:
                crest = (side * width, high if rear else low) if hip else None
                for curve in quadrant(center, lateral, k, crest):
                    yield command('sketch.spline.control_point', points=[
                        [px * SCALE, py * SCALE] for px, py in curve])
        yield command('sketch.finish')
        sections.append({'sketch': sketch})

    sketches = [section['sketch'] for section in sections]
    loft_options = {}
    if guided:
        rails = []
        guides = name + 'Contours'
        sketches.append(guides)
        yield command('sketch.create3d', name=guides)
        for i, path in enumerate(paths, 1):
            yield command('sketch.spline3d', points=path)
            rails.append({'sketch': guides, 'curves': [f'w{i}']})
        yield command('sketch.finish')
        loft_options['rails'] = rails
    yield command('solid.loft', name=name + 'Shape', body_name=name,
                  operation='new', sections=sections, **loft_options)
    yield command('browser.visibility', visible=False, items=sketches)


def build():
    # First feature: split_body references the sketch by numeric feature ID.
    yield command('sketch.create', name='HipSeam', plane='XZ')
    half = [(0, 448), (4, 449.5), (8, 454), (24.5, 459.625),
            (43, 461.5), (63.5, 459.625), (86, 454), (95, 451)]
    seam = [(-x, h) for x, h in half[:0:-1]] + half
    yield command('sketch.spline.fit_point', points=[
        [x * .81 * SCALE, (h - 443) * SCALE] for x, h in seam])
    yield command('sketch.finish')

    # At the hips the depth extrema move off center. Midline rails would
    # pull the whole section inward as it separates into the thigh roots.
    torso = [(h, -w * .81, w * .81, f, b) for h, w, f, b in TORSO]
    yield from loft('Torso', torso, {
        234: ('Neck', .55, .55), 244: ('Collar', .55, .55),
        251: ('NeckBase', .56, .57), 260: ('Clavicle', .57, .61),
        268: ('Shoulders', .58, .65), 280: ('UpperChest', .6, .62),
        299: ('Chest', .61, .59), 320: ('Ribs', .58, .57),
        341: ('LowerRibs', .56, .56), 355: ('Waist', .55, .56), 364: ('LowerWaist', .55, .57),
        377: ('Abdomen', .55, .58), 392: ('Ilium', .55, .62),
        410: ('Pelvis', .55, .65), 430: ('Hip', .55, .58),
        445: ('Seat', .58, .58), 454: ('Roots', .60, .58), 464: ('LowerTrim', .60, .58),
    })
    yield from loft('Leg', LEG, {
        445: ('UpperTrim', .60, .58), 454: ('Root', .60, .58),
        510: ('Mid', .57, .54), 577: ('Knee', .52, .60),
        615: ('Calf', .43, .59), 705: ('Ankle', .55, .55),
    }, guided=True)
    for name in ['Torso', 'Leg']:
        yield command('solid.split_body', body=name, sketch=1, curves=['s1'])
    yield command('solid.remove', bodies=['Torso (1)', 'Leg'])
    yield command('body.rename', body='Leg (1)', name='Leg')
    yield command('browser.visibility', visible=False, items=['HipSeam'])
    yield command('solid.split_body', body='Leg', plane={
        'origin': [0, 0, (443 - 577) * SCALE], 'normal': [0, 0, 1]})
    yield command('body.rename', body='Leg', name='Thigh')
    yield command('body.rename', body='Leg (1)', name='Shin')
    legs = ['Thigh', 'Shin']
    yield command('solid.mirror', bodies=legs, plane='YZ')
    yield command('appearance.assign', bodies=['Torso', *legs, 'Thigh (2)', 'Shin (2)'], color='#ffeadf')


if __name__ == '__main__':
    subprocess.run(['solidcraft-cli', 'run', '-', '--param-check', 'strict', '--save',
                    ROOT / 'cad/base-body.sc'], input=json.dumps({'commands': list(build())}),
                   text=True, check=True)
