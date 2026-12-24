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
    (445, 1.5, 69.5, -36.5, 41), (454, 1.5, 86 * .81, -35.2, 38),
    (470, 3.8, 70.4, -33.6, 36.4),
    (490, 5.3, 70.3, -33.5, 35.1), (510, 8, 69.4, -32.3, 33.3),
    (535, 13, 67.4, -29.7, 30.4), (555, 15.8, 65.1, -26.9, 27.5),
    (568, 17.6, 63.1, -25, 25.1), (577, 19, 62.7, -23.7, 24.5),
    (586, 20.4, 63.2, -22.4, 24.6), (595, 21.9, 64, -21.3, 25),
    (615, 24.7, 65.3, -19.5, 25), (635, 27.1, 65.6, -17.9, 24.2),
    (655, 29, 65, -16.5, 22.8), (680, 31.4, 64.7, -15.1, 20.4),
    (705, 33.8, 64.3, -14, 17.4), (710, 34.3, 64.3, -15, 17),
    (720, 35.2, 64.1, -17, 15.8), (728, 36, 64, -21.6, 12.8),
    (731, 36.6, 63.6, -22.5, 10.8), (734, 38.3, 62, -22.3, 8.1),
    (736, 40.7, 59.7, -20.9, 4.3), (737, 42.8, 57.5, -19, 1.2),
    (738, 46, 54, -14, -3),
]


# Front and rear crests move away from the midline into the two thigh roots.
HIP_CRESTS = {
    430: (28, -38.2, 47),
    445: (33, -36.3, 43.2),
    454: (35.58, -35, 38.3),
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


def hip_seam():
    sections = []
    # The two views disagree at the outer thigh. Blend their seam heights
    # across the depth rather than extruding the front outline straight back.
    for depth, middle, flank, outer in [(-48, 456, 454, 453), (-32, 458, 456, 455),
                                        (0, 461, 459, 457), (30, 461, 459, 458),
                                        (48, 460, 459, 458)]:
        sketch = f'HipSeamY{depth}'
        yield command('sketch.create', name=sketch, plane='XZ', offset=depth * SCALE)
        half = [(0, 448), (4, 449.5), (8, 454), (24.5, 459),
                (43, middle), (63.5, flank), (86, outer), (95, outer)]
        seam = [(-x, h) for x, h in half[:0:-1]] + half
        points = [[x * .81 * SCALE, (h - 443) * SCALE] for x, h in seam]
        yield command('sketch.spline.fit_point', points=points)
        yield command('sketch.line', points=[points[-1], [points[-1][0], 300],
                                            [points[0][0], 300], points[0]])
        yield command('sketch.finish')
        sections.append({'sketch': sketch})
    yield command('solid.loft', body_name='HipSeam', operation='new', sections=sections)
    yield command('browser.visibility', visible=False, items=[s['sketch'] for s in sections])


def upper_body():
    # Turnaround coordinates: row, inner/outer X, anterior/posterior Y.
    def outline(name, rows):
        profiles = {r: (f'Row{r}', .56, .56) for r, *_ in rows}
        yield from loft(name, rows, profiles)

    head = [(54, 3, -2, 6), (56, 21, -22, 29), (65, 44, -48, 55),
            (82, 62, -69, 76), (108, 71, -81, 88), (135, 73, -85, 91),
            (159, 70, -82, 87), (176, 65, -80, 79), (191, 60, -84, 67),
            (205, 55, -78, 49), (215, 48, -73, 27), (220, 41, -69, -8),
            (228, 23, -60, -35), (234, 3, -54, -49)]
    yield from outline('Head', [(r, -w, w, f, b) for r, w, f, b in head])
    yield from outline('Ear', [(163, 68, 75, 1, 12), (169, 64, 80, -2, 17),
                               (181, 61, 80, -1, 18), (191, 58, 73, 1, 14),
                               (195, 60, 65, 2, 8)])
    yield command('solid.mirror', bodies=['Ear'], plane='YZ')
    yield command('solid.combine', target='Head', tools=['Ear', 'Ear (2)'], operation='join')
    yield from outline('NeckExtension', [(200, -18, 18, -13, 28), (234, -18.387, 18.387, -12.7, 28.2)])
    yield command('solid.combine', target='NeckExtension', tools=['Head'], operation='cut', keep_tools=True)

    elbow = (346, 66, 103, -18, 16)
    yield from outline('UpperArm', [(261, 44, 53, -6, 6), (270, 39, 63, -17, 16),
                                    (282, 36, 70, -22, 20), (302, 39, 81, -21, 18),
                                    (322, 48, 91, -19, 17), (337, 60, 99, -18, 16), elbow])
    yield command('solid.combine', target='UpperArm', tools=['Torso'], operation='cut', keep_tools=True)
    yield from outline('ForearmHand', [elbow, (362, 78, 113, -20, 18),
                                       (380, 90, 122, -20, 17), (395, 103, 130, -18, 13),
                                       (409, 116, 136, -16, 10), (423, 125, 142, -15, 11),
                                       (437, 131, 148, -14, 11), (446, 137, 152, -12, 9),
                                       (450, 141, 146, -6, 5)])
    yield from outline('Thumb', [(406, 129, 135, -15, -7), (414, 131, 147, -21, -6),
                                       (426, 142, 154, -23, -11), (433, 150, 157, -23, -15),
                                       (435, 153, 156, -21, -17)])
    yield command('solid.combine', target='ForearmHand', tools=['Thumb'], operation='join')
    arms = ['UpperArm', 'ForearmHand']
    yield command('solid.mirror', bodies=arms, plane='YZ')
    yield command('appearance.assign', bodies=['Head', 'NeckExtension', *arms,
                  'UpperArm (2)', 'ForearmHand (2)'], color='#ffeadf')


def build():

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
        720: ('Instep', .57, .56), 731: ('Toe', .6, .56), 738: ('Sole', .58, .56),
    }, guided=True)
    yield from hip_seam()
    yield command('solid.combine', target='Torso', tools=['HipSeam'], operation='cut', keep_tools=True)
    yield command('solid.combine', target='Leg', tools=['HipSeam'], operation='intersect')
    yield command('solid.split_body', body='Leg', plane={
        'origin': [0, 0, (443 - 577) * SCALE], 'normal': [0, 0, 1]})
    yield command('body.rename', body='Leg', name='Thigh')
    yield command('body.rename', body='Leg (1)', name='Shin')
    legs = ['Thigh', 'Shin']
    yield command('solid.mirror', bodies=legs, plane='YZ')
    yield command('appearance.assign', bodies=['Torso', *legs, 'Thigh (2)', 'Shin (2)'], color='#ffeadf')
    yield from upper_body()


if __name__ == '__main__':
    subprocess.run(['solidcraft-cli', 'run', '-', '--quiet', '--param-check', 'strict', '--save',
                    ROOT / 'cad/base-body.sc'], input=json.dumps({'commands': list(build())}),
                   text=True, check=True)
