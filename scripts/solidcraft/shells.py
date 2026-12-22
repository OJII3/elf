from math import cos, pi, sin, sqrt

from model import box, commands_for, cylinder, solid

SKIN = '#ffeadf'
WALL = 2.4


def skin(name, rows, waist_side=None, side_walls=()):
    command = commands_for(name)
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
            elif inset:
                wall = side_walls[i] if i < len(side_walls) else WALL
                command('sketch.ellipse', center=[x, y], major=[x, y + ry - WALL],
                        minor_radius=rx - wall, axes=False)
            else:
                fullness = 0.38 * max(0, 1 - abs(z - rows[1][0]) / 76)**2
                for s in (-1, 1):
                    points = []
                    for j in range(17):
                        a = pi * j / 16
                        u, v = sin(a), cos(a)
                        k = fullness if v > 0 else 0
                        points.append([x + s * rx * u * (1 + k * v**2),
                                       y - ry * v * (1 + k * u**2)])
                    command('sketch.spline.fit_point', points=points)
        if waist_side:
            for sign in (-1, 1):
                command('sketch.line', points=[[sign * rx, waist_side * 0.2],
                                               [sign * (rx - WALL), waist_side * 0.2]])
        command('sketch.finish')
        sections.append({'sketch': sketch})
    solid('loft', name, SKIN, 'new', sections=sections)


def joint_shield(body, x, z, width, outer, inner, start, end, section='shield'):
    # A concentric shield follows the upstream link, inside the moving fork.
    command = commands_for(body)
    sketch = body + '_' + section
    command('sketch.create', name=sketch, plane='YZ', offset=x - width / 2)

    def point(radius, angle):
        return [-radius * cos(angle), z + radius * sin(angle)]

    for r, a, b, other in [(outer, start, end, inner), (inner, end, start, outer)]:
        command('sketch.arc.three_point', start=point(r, a), end=point(r, b),
                through=point(r, (a + b) / 2))
        command('sketch.line', points=[point(r, b), point(other, b)])
    command('sketch.finish')
    solid('extrude', body, None, 'join', sketch=sketch, distance=width)


def hip_fairing(bracket, hip):
    # Each meridian runs from the waist under the pitch axis. Shorter side
    # meridians clear the fork and soften the transition into the thigh.
    command = commands_for(bracket)
    sections = []
    for i, u in enumerate((-1, -0.65, 0, 0.65, 1)):
        sketch = f'{bracket}_meridian_{i}'
        command('sketch.create', name=sketch, plane='YZ', offset=hip + 18.5 * u)
        w = u * u
        outside = [(-29.3 + 5.8 * w, 34 - 6 * w), (-31.5 + 7.5 * w, 18 - 3 * w),
                   (-32 + 9 * w, 0), (-31 + 10 * w, -17 + 4 * w),
                   (-24 + 9 * w, -29 + 5 * w), (-10 + 4 * w, -34 + 4 * w)]
        offsets = [(2.6, 0), (2.6, 0), (2.6, 0), (2.3, 1.2), (1.6, 2.1), (0.6, 2.6)]
        inside = [[y + dy, z + dz] for (y, z), (dy, dz) in zip(outside, offsets)]
        command('sketch.spline.fit_point', points=outside)
        command('sketch.spline.fit_point', points=inside)
        for end in (0, -1):
            command('sketch.line', points=[outside[end], inside[end]])
        command('sketch.finish')
        sections.append({'sketch': sketch})
    for s, section in [(-1, 'negative_cheek'), (1, 'positive_cheek')]:
        joint_shield(bracket, hip + s * 17.5, 0, 2, 22.5, 11.5, -1.39, 0.7, section)
    solid('loft', bracket, None, 'join', sections=sections)


def hip_openings(name):
    # Narrow at the inseam, wider on the outside for abduction.
    command = commands_for(name)
    command('sketch.create', name='LegOpenings', plane='XZ', offset=-65)
    for s in (-1, 1):
        arch = [(1.8, -23), (1.6, 0), (4, 16), (16, 30),
                (35, 36), (55, 35), (78, 25)]
        points = [[s * x, -z] for x, z in arch]
        command('sketch.spline.fit_point', points=points)
        command('sketch.line', points=[points[-1], [78 * s, 23], points[0]])
    command('sketch.finish')
    solid('extrude', name, None, 'cut', sketch='LegOpenings', distance=65)


def waist():
    for s, name in [(-1, 'WaistFront'), (1, 'WaistBack')]:
        rows = [(123.7, 0, 0, 56, 42 if s < 0 else 34),
                (92.5, 0, 0, 56, 43),
                (72, 0, 0, 64, 50 if s < 0 else 48),
                (36, 0, 0, 68, 44 if s < 0 else 51),
                (9, 0, 0, 69, 36 if s < 0 else 53),
                (-6 if s < 0 else -16, 0, 0, 66, 32 if s < 0 else 52)]
        skin(name, rows, s)
        if s < 0:
            hip_openings(name)
        else:
            cylinder(name, [-80, 6, 2], [1, 0, 0], 87, 160, op='cut')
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


def thigh_rim(name, x):
    # Keep the cheeks outside the 48 mm bracket while the middle sweeps past it.
    command = commands_for(name)
    sketch = name + '_saddle'
    command('sketch.create', name=sketch, plane='XZ', offset=-45)
    half = [(0, 31.7), (12, 31), (19, 29.8), (24, 22), (25, 13), (25, -5)]
    points = [[x - u, v] for u, v in reversed(half[1:])] + [[x + u, v] for u, v in half]
    command('sketch.spline.fit_point', points=points)
    command('sketch.line', points=[points[-1], points[0]])
    command('sketch.finish')
    solid('extrude', name, None, 'cut', sketch=sketch, distance=90)
    cylinder(name, [x - 35, 0, 0], [1, 0, 0], 25.6, 70, op='cut')


def shin_rim(name, x, z):
    command = commands_for(name)
    sketch = name + '_rim'
    command('sketch.create', name=sketch, plane='XZ', offset=-35)
    half = [(0, -16), (9, -14), (15, -9), (18, -4), (19.4, 0)]
    points = [[x - u, -z - h] for u, h in reversed(half[1:])] + [[x + u, -z - h] for u, h in half]
    command('sketch.spline.fit_point', points=points)
    cap = [points[-1], [x + 19.4, -z - 8], [x + 20.9, -z - 23],
           [x - 20.9, -z - 23], [x - 19.4, -z - 8], points[0]]
    for a, b in zip(cap, cap[1:]):
        command('sketch.line', points=[a, b])
    command('sketch.finish')
    solid('extrude', name, None, 'cut', sketch=sketch, distance=70)
    cylinder(name, [x - 14, 0, z], [1, 0, 0], 38, 28, op='cut')
    cylinder(name, [x - 19.4, 0, z], [1, 0, 0], 36.4, 38.8, op='cut')
    box(name, [x, 15, z], [38.6, 34, 59], op='cut')

    sketch = name + '_crown'
    command('sketch.create', name=sketch, plane='YZ', offset=x - 30)
    command('sketch.arc.three_point', start=[-16, z + 4], through=[-1, z + 19], end=[14, z + 4])
    front = [[y, z + h] for y, h in [(-32, -19), (-23, -14), (-18, -8), (-16.5, -3), (-16, 4)]]
    command('sketch.spline.fit_point', points=front)
    back = [[y, z + h] for y, h in [(14, 4), (14, -5), (12, -14), (12, -23),
                                      (16, -28), (25, -30), (32, -31)]]
    command('sketch.spline.fit_point', points=back)
    points = [back[-1], [32, z + 24], [-32, z + 24], front[0]]
    for a, b in zip(points, points[1:]):
        command('sketch.line', points=[a, b])
    command('sketch.finish')
    solid('extrude', name, None, 'cut', sketch=sketch, distance=60)


def hip_cap(name, x, z, sign):
    # The lip lands outside the four screw heads. The pilot fits the central bore.
    command = commands_for(name)
    axis = [sign, 0, 0]
    face = x + sign * 23.6
    cylinder(name, [face, 0, z], axis, 24, 2.5, SKIN)
    command('solid.fillet', body=name, radius=1.4, edges=[[face + sign * 2.5, 12, z]])
    cylinder(name, [face - sign, 0, z], axis, 20.8, 2, op='cut')
    cylinder(name, [face - 2 * sign, 0, z], axis, 6.4, 3.5, op='join')


def hip_fork(name, x, z, depth, brace_x, ear_half_width):
    box(name, [brace_x, 0, z - depth], [57, 12, 6], op='join')
    for s in (-1, 1):
        axis = [s, 0, 0]
        root_z = z - depth + ear_half_width
        cylinder(name, [x + s * 19.4, 0, root_z], axis, 2 * ear_half_width, 4.2, op='join')
        box(name, [x + s * 21.5, 0, (z + root_z) / 2],
            [4.2, 2 * ear_half_width, z - root_z], op='join')


def horn_mounts(name, x, z, *, capped):
    offset = 7 / sqrt(2)
    for s in (-1, 1):
        if capped:
            hip_cap(name + ('CapPositive' if s > 0 else 'CapNegative'), x, z, s)
        axis = [s, 0, 0]
        if capped:
            cylinder(name, [x + s * 19.4, 0, z], axis, 22, 4.2, op='join')
        else:
            box(name, [x + s * (19.4 + WALL + 5), 0, z], [10, 60, 50], op='cut')
        cylinder(name, [x + s * 19, 0, z], axis, 6.6, 6, op='cut')
        for y in (-offset, offset):
            for dz in (-offset, offset):
                cylinder(name, [x + s * 19, y, z + dz], axis, 3.4, 6, op='cut')
                if capped:
                    cylinder(name, [x + s * 22.6, y, z + dz], axis, 6.2, 2, op='cut')


def thigh_front(height):
    # Side view in character-base-turnaround.svg: M23 578 Q40 485 30 433.
    scale = 650 / 684
    t = (186 - sqrt(186**2 - 164 * height / scale)) / 82
    return -scale * (23 + 34 * t - 27 * t**2)


def thigh_shell(name, hip, x, knee, sign):
    command = commands_for(name)
    sections = []
    # Sampled from the 650 mm turnaround; taper inside the moving shin at the knee.
    rows = [(-3, hip, 30, thigh_front(-3 - knee), 33, 0),
            (-22, hip + sign * 0.9, 31.6, thigh_front(-22 - knee), 34.7, 0),
            (-40, hip + sign * 1.55, 31.1, thigh_front(-40 - knee), 33.7, 0),
            (-76, hip + sign * 3.25, 27.6, thigh_front(-76 - knee), 30.3, 0.05),
            (knee + 36, x - 0.2 * sign, 25.2, thigh_front(36), 28.2, 0.1),
            (knee + 24, x, 22.1, thigh_front(24), 26.5, 0.15),
            (knee + 15, x, 19.2, thigh_front(15), 25.1, 0.25),
            (knee + 6, x, 18.5, thigh_front(6), 23.7, 0.35),
            (knee, x, 18.4, thigh_front(0), 22.6, 0.5),
            (knee - 6, x, 18, -19.8, 20, 0.58),
            (knee - 10.5, x, 16.7, -16.3, 16, 0.65),
            (knee - 13.5, x, 13.5, -11.8, 10, 0.68),
            (knee - 16, x, 9, -8, 6, 0.35),
            (knee - 17.2, x, 5, -5, 4, 0.12)]
    for i, (z, cx, rx, front, back, shape) in enumerate(rows):
        sketch = f'{name}_section_{i}'
        command('sketch.create', name=sketch, plane='XY', offset=z)
        cy, ry = (front + back) / 2, (back - front) / 2
        front_shape = min(shape, max(0, 0.5 - 0.005 * (z - knee)))
        for inset in (0, WALL if z > knee + 24 else 3.8):
            for side in (-1, 1):
                points = []
                for j in range(17):
                    a = pi * j / 16
                    curve = front_shape if j < 8 else shape
                    u = sin(a) / sqrt(1 - curve * cos(a)**2)
                    v = cos(a) / sqrt(1 - curve * sin(a)**2)
                    points.append([cx + side * (rx - inset) * u, cy - (ry - inset) * v])
                command('sketch.spline.fit_point', points=points)
        command('sketch.finish')
        sections.append({'sketch': sketch})
    solid('loft', name, SKIN, 'new', sections=sections)


def knee_seat(name, x, z, sign):
    box(name, [x, 0, z + 12.4], [32.5, 25.3, 46], op='cut')
    cylinder(name, [x - 24, 0, z], [1, 0, 0], 22, 48, op='cut')
    for s in (-1, 1):
        direction = s * sign
        axis = [direction, 0, 0]
        box(name, [x + direction * 17.8, 0, z + 31], [3.2, 26, 18], op='join')
        height = z + (29 if s > 0 else 32.75)
        for y in (-10.25, 10.25):
            cylinder(name, [x + direction * 15, y, height], axis, 2.4, 14, op='cut')
            cylinder(name, [x + direction * 18.4, y, height], axis, 4.5, 12, op='cut')


def leg_shells():
    scale = 650 / 684
    knee = -135 * scale
    sole = -295 * scale
    for sign, side in [(1, 'Left'), (-1, 'Right')]:
        hip = sign * 36 * scale
        x = sign * 40.5 * scale
        thigh = side + 'Thigh'
        thigh_shell(thigh, hip, x, knee, sign)
        thigh_rim(thigh, hip)
        hip_fairing(side.lower() + '_pitch_bracket', hip)
        foot = sign * 50 * scale
        skin(side + 'Shin', [(knee + 21, x, 0, 23.8, 24.5),
                             (knee, x, 0, 24, 24.5),
                             (knee - 19, x + sign * 0.8, 1.9, 21.4, 21.9),
                             (knee - 38, x + sign * 3, 2.7, 19.5, 21),
                             (knee - 72, sign * 44.6, 3, 17.2, 18.7),
                             (knee - 100, sign * 45.8, 2.4, 15.6, 16.6),
                             (sole + 28, sign * 46.8, 1.5, 14.3, 14.7),
                             (sole + 10, foot, -3, 13.5, 18),
                             (sole + 4, foot, -5, 12, 17),
                             (sole, foot, -5, 8, 12)], side_walls=(4.6, 4.8))
        shin_rim(side + 'Shin', x, knee)
        command = commands_for(side + 'Shin')
        command('sketch.create', name=side + 'Sole', plane='XY', offset=sole)
        command('sketch.ellipse', center=[foot, -5], major=[foot, 6.5], minor_radius=7.5)
        command('sketch.finish')
        solid('extrude', side + 'Shin', None, 'join', sketch=side + 'Sole', distance=2)


def leg_mounts():
    scale = 650 / 684
    for sign, side in [(1, 'Left'), (-1, 'Right')]:
        hip, x, knee = sign * 36 * scale, sign * 40.5 * scale, -135 * scale
        thigh = side + 'Thigh'
        hip_fork(thigh, hip, 0, 44, hip + 1.25 * sign, 7.5)
        horn_mounts(thigh, hip, 0, capped=True)
        knee_seat(thigh, x, knee, sign)
        horn_mounts(side + 'Shin', x, knee, capped=False)
