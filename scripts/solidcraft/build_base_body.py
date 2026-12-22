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
    (430, 84.3, -38.3, 47), (445, 86.2, -36.8, 43.5),
    (454, 86, -35, 39.3),
]

# row, inner and outer X, front and back Y
LEG = [
    (454, 3.4, 69.7, -32.8, 37), (470, 3.8, 70.4, -33.6, 36.4),
    (490, 5.3, 70.3, -33.5, 35.1), (510, 8, 69.4, -32.3, 33.3),
    (535, 13, 67.4, -29.7, 30.4), (555, 15.8, 65.1, -26.9, 27.5),
    (577, 19, 62, -23.2, 24), (595, 21.9, 64, -21.3, 25),
    (615, 24.7, 65.3, -19.5, 25), (635, 27.1, 65.6, -17.9, 24.2),
    (655, 29, 65, -16.5, 22.8), (680, 31.4, 64.7, -15.1, 20.4),
    (705, 33.8, 64.3, -14, 17.4),
]


def loft(name, rows, profiles):
    sections = []
    paths = [[], [], [], []]
    for row, left, right, front, back in rows:
        z = (443 - row) * SCALE
        x, y = (left + right) / 2, (front + back) / 2
        outline = [(x, front), (right, y), (x, back), (left, y)]
        for path, (u, v) in zip(paths, outline):
            path.append([u * SCALE, v * SCALE, z])
        if row not in profiles:
            continue
        label, anterior, posterior = profiles[row]
        sketch = name + label
        yield command('sketch.create', name=sketch, plane='XY', offset=z)
        # Cubic Bezier quadrants share axis-aligned tangents at the four rails.
        for i, (u, v) in enumerate(outline):
            a, b = outline[(i + 1) % 4]
            k = anterior if i in (0, 3) else posterior
            du, dv = (a - u) * k, (b - v) * k
            handles = [(u, v + dv), (a - du, b)] if i % 2 else [(u + du, v), (a, b - dv)]
            yield command('sketch.spline.control_point', points=[
                [px * SCALE, py * SCALE] for px, py in [(u, v), *handles, (a, b)]])
        yield command('sketch.finish')
        sections.append({'sketch': sketch})

    guides = name + 'Contours'
    yield command('sketch.create3d', name=guides)
    for path in paths:
        yield command('sketch.spline3d', points=path)
    yield command('sketch.finish')
    rails = [{'sketch': guides, 'curves': [f'w{i}']} for i in range(1, 5)]
    yield command('solid.loft', name=name + 'Shape', body_name=name,
                  operation='new', sections=sections, rails=rails)
    yield command('browser.visibility', visible=False,
                  items=[guides, *(section['sketch'] for section in sections)])


def build():
    torso = [(h, -w * .81, w * .81, f, b) for h, w, f, b in TORSO]
    yield from loft('Torso', torso, {
        234: ('Neck', .55, .55), 268: ('Shoulders', .58, .65),
        299: ('Chest', .61, .59), 355: ('Waist', .55, .56),
        410: ('Pelvis', .55, .65), 454: ('Hip', .62, .73),
    })
    knee = ('Knee', .52, .60)
    yield from loft('Thigh', [row for row in LEG if row[0] <= 577], {
        454: ('Root', .66, .62), 510: ('Mid', .57, .54), 577: knee,
    })
    yield from loft('Shin', [row for row in LEG if row[0] >= 577], {
        577: knee, 615: ('Calf', .43, .59), 705: ('Ankle', .55, .55),
    })
    legs = ['Thigh', 'Shin']
    yield command('solid.mirror', bodies=legs, plane='YZ')
    yield command('appearance.assign', bodies=['Torso', *legs, 'Thigh (2)', 'Shin (2)'], color='#ffeadf')


if __name__ == '__main__':
    subprocess.run(['solidcraft-cli', 'run', '-', '--param-check', 'strict', '--save',
                    ROOT / 'cad/base-body.sc'], input=json.dumps({'commands': list(build())}),
                   text=True, check=True)
