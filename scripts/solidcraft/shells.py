from math import cos, pi, sin, sqrt

from model import box, command, cylinder, solid

SKIN = '#ffeadf'
WALL = 2.4


def skin(name, rows, waist_side=None):
    sections = []
    for i, (z, x, y, rx, ry) in enumerate(rows):
        sketch = f'{name}_section_{i}'
        command('sketch.create', name=sketch, plane='XY', offset=z)
        for inset in (0, WALL):
            if waist_side:
                # Broader corners clear the rectangular frame without widening the waist.
                points = []
                for j in range(17):
                    a = pi * (j / 16 - 0.5)
                    points.append([(rx - inset) * sin(a) * (1 + 0.32 * cos(a)**2),
                                   waist_side * (0.2 + (ry - inset) * cos(a) * (1 + 0.32 * sin(a)**2))])
                command('sketch.spline.fit_point', points=points)
            else:
                command('sketch.ellipse', center=[x, y], major=[x, y + ry - inset],
                        minor_radius=rx - inset, axes=False)
        if waist_side:
            for sign in (-1, 1):
                command('sketch.line', points=[[sign * rx, waist_side * 0.2],
                                               [sign * (rx - WALL), waist_side * 0.2]])
        command('sketch.finish')
        sections.append({'sketch': sketch})
    solid('loft', name, SKIN, 'new', sections=sections)


def apron():
    # The standing cover must come off before either leg is raised.
    skin('HipApron', [(35.8, 0, 0, 68, 44), (6, 0, 0, 69, 40),
                      (-32, 0, 0, 67, 35)], -1)
    for x in (-63.5, 63.5):
        for name, bottom, pocket in [('WaistFront', 36, 35), ('HipApron', 30.8, 33.7)]:
            cylinder(name, [x, -9, bottom], [0, 0, 1], 8, 5, op='join')
            cylinder(name, [x, -9, pocket], [0, 0, 1], 4.2, 3.1, op='cut')


def waist():
    for s, name in [(-1, 'WaistFront'), (1, 'WaistBack')]:
        rows = [(123.7, 0, 0, 56, 42 if s < 0 else 34),
                (92.5, 0, 0, 56, 43),
                (72, 0, 0, 64, 50 if s < 0 else 48),
                (36, 0, 0, 68, 44 if s < 0 else 51)]
        if s > 0:
            rows.extend([(9, 0, 0, 69, 53), (-11, 0, 0, 68, 52)])
        skin(name, rows, s)
        if s > 0:
            box(name, [0, -9, 5], [160, 104, 64], op='cut')
            cylinder(name, [0, 43, 10], [0, 1, 0], 12, 9, op='join')
            cylinder(name, [0, 42, 10], [0, 1, 0], 3.4, 24, op='cut')
            cylinder(name, [0, 49, 10], [0, 1, 0], 6.6, 18, op='cut')
        for direction in (-1, 1):
            axis = [direction, 0, 0]
            for start, diameter, length, op in [(51, 10, 4, 'join'), (50, 3.4, 10, 'cut'),
                                                (54, 6.6, 6, 'cut')]:
                cylinder(name, [direction * start, s * 6, 92.5], axis, diameter, length, op=op)
        box(name, [0, 17 if s > 0 else -30, 122.2], [24, 33 if s > 0 else 23, 3], op='join')
        for x in (-6.5, 6.5):
            cylinder(name, [x, 6 if s > 0 else -24, 120], [0, 0, 1], 3.4, 5, op='cut')
    apron()


def fork(name, x, z, depth, span):
    box(name, [x, 0, z - depth], [span, 12, 6], op='join')
    offset = 7 / sqrt(2)
    for s in (-1, 1):
        axis = [s, 0, 0]
        box(name, [x + s * 21.5, 0, z - depth / 2], [4.2, 15, depth], op='join')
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
        thigh = side + 'Thigh'
        skin(thigh, [(-15, hip, 0, 31.3, 33), (-40, hip + sign, 0, 31, 32.5),
                     (-82, hip + 2.5 * sign, 0, 26.8, 28.5),
                     (knee + 24, x, 0, 24.5, 25), (knee + 1, x, 0, 23, 23.5)])
        box(thigh, [hip, -23, -15], [66, 46, 38], op='cut')
        box(thigh, [hip, 23, -15], [66, 46, 27], op='cut')
        box(thigh, [x, 11, knee], [60, 48, 38], op='cut')
        fork(thigh, hip, 0, 40, 59)
        knee_seat(thigh, x, knee, sign)
        foot = sign * 50 * scale
        skin(side + 'Shin', [(knee - 1, x, 0, 23, 23.5),
                             (knee - 32, x + sign, 0.5, 22.5, 23.5),
                             (knee - 72, sign * 46 * scale, 2, 17.5, 19),
                             (sole + 28, sign * 49 * scale, 1, 14.5, 15.5),
                             (sole + 10, foot, -3, 13.5, 18),
                             (sole + 4, foot, -5, 12, 17),
                             (sole, foot, -5, 8, 12)])
        box(side + 'Shin', [x, 10, knee], [60, 48, 54], op='cut')
        cylinder(side + 'Shin', [x - 35, 0, knee], [1, 0, 0], 34, 70, op='cut')
        fork(side + 'Shin', x, knee, 34, 43)
        command('sketch.create', name=side + 'Sole', plane='XY', offset=sole)
        command('sketch.ellipse', center=[foot, -5], major=[foot, 6.5], minor_radius=7.5)
        command('sketch.finish')
        solid('extrude', side + 'Shin', None, 'join', sketch=side + 'Sole', distance=2)
