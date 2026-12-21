from math import sqrt

from model import box, command, cylinder, solid

SKIN = '#ffdfca'
WALL = 2.4


def skin(name, rows):
    sections = []
    for i, (z, x, y, rx, ry) in enumerate(rows):
        sketch = f'{name}_section_{i}'
        command('sketch.create', name=sketch, plane='XY', offset=z)
        for inset in (0, WALL):
            major = [x + rx - inset, y] if rx > ry else [x, y + ry - inset]
            command('sketch.ellipse', center=[x, y], major=major,
                    minor_radius=min(rx, ry) - inset, axes=False)
        command('sketch.finish')
        sections.append({'sketch': sketch})
    solid('loft', name, SKIN, 'new', sections=sections)


def waist():
    for s, name in [(-1, 'WaistFront'), (1, 'WaistBack')]:
        rows = [(123.7, 0, -3, 61, 45), (92.5, 0, 0, 65, 48), (22, 0, 4, 75, 53)]
        if s > 0:
            rows.append((0, 0, 5, 72, 52))
        skin(name, rows)
        box(name, [0, -s * 49.8, 60], [180, 100, 160], op='cut')
        if s > 0:
            box(name, [0, -6, 1], [180, 96, 44], op='cut')
            cylinder(name, [0, 43, 10], [0, 1, 0], 12, 13, op='join')
            cylinder(name, [0, 42, 10], [0, 1, 0], 3.4, 18, op='cut')
            cylinder(name, [0, 49, 10], [0, 1, 0], 6.6, 12, op='cut')
        for direction in (-1, 1):
            axis = [direction, 0, 0]
            for start, diameter, length, op in [(51, 10, 13, 'join'), (50, 3.4, 18, 'cut'),
                                                (56, 6.6, 12, 'cut')]:
                cylinder(name, [direction * start, s * 6, 92.5], axis, diameter, length, op=op)
        box(name, [0, 21 if s > 0 else -33, 122.2], [24, 41 if s > 0 else 29, 3], op='join')
        for x in (-6.5, 6.5):
            cylinder(name, [x, 6 if s > 0 else -24, 120], [0, 0, 1], 3.4, 5, op='cut')


def fork(name, x, z, depth, span):
    box(name, [x, 0, z - depth], [span, 12, 6], op='join')
    offset = 7 / sqrt(2)
    for s in (-1, 1):
        axis = [s, 0, 0]
        box(name, [x + s * 21.5, 0, z - depth / 2], [4.2, 20, depth], op='join')
        cylinder(name, [x + s * 19.4, 0, z], axis, 22, 4.2, op='join')
        cylinder(name, [x + s * 19, 0, z], axis, 6.6, 6, op='cut')
        for y in (-offset, offset):
            for dz in (-offset, offset):
                cylinder(name, [x + s * 19, y, z + dz], axis, 3.4, 6, op='cut')
                cylinder(name, [x + s * 22.6, y, z + dz], axis, 6.2, 2, op='cut')


def knee_seat(name, x, z, sign):
    for s in (-1, 1):
        direction = s * sign
        axis = [direction, 0, 0]
        box(name, [x + direction * 19, 0, z + 31], [5.6, 26, 18], op='join')
        height = z + (29 if s > 0 else 32.75)
        for y in (-10.25, 10.25):
            cylinder(name, [x + direction * 15, y, height], axis, 2.4, 14, op='cut')
            cylinder(name, [x + direction * 18.4, y, height], axis, 4.5, 12, op='cut')


def legs():
    scale = 650 / 684
    knee = -135 * scale
    sole = -295 * scale
    for sign, side in [(1, 'Left'), (-1, 'Right')]:
        hip = sign * 36 * scale
        x = sign * 40.5 * scale
        skin(side + 'Thigh', [(-20, hip, 0, 30.5, 32),
                              (-72, hip + 2 * sign, 0, 28, 29),
                              (knee + 15, x, 0, 24.8, 25.8)])
        fork(side + 'Thigh', hip, 0, 40, 59)
        knee_seat(side + 'Thigh', x, knee, sign)
        skin(side + 'Shin', [(knee - 16, x, 0, 26, 27),
                             (knee - 64, x + 3 * sign, 2, 21, 22),
                             (sole + 28, x + 4 * sign, 0, 14, 15),
                             (sole + 8, x + 4 * sign, -5, 14, 20),
                             (sole, x + 4 * sign, -6, 14, 21)])
        fork(side + 'Shin', x, knee, 34, 48)
        command('sketch.create', name=side + 'Sole', plane='XY', offset=sole)
        foot = x + 4 * sign
        command('sketch.ellipse', center=[foot, -6], major=[foot, 13], minor_radius=12.8)
        command('sketch.finish')
        solid('extrude', side + 'Shin', None, 'join', sketch=side + 'Sole', distance=4)
