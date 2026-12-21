# /// script
# dependencies = ["numpy", "python-fcl"]
# ///
"""Check the complete assembly in the seated pose and along sampled motion paths."""
import json
from itertools import product
from math import cos, radians, sin
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import fcl
import numpy as np


DESIGN = Path(__file__).resolve().parents[2] / 'cad' / 'direct-knee.sc'
SCALE = 650 / 684


def leg_groups(side):
    prefix = side.lower() + '_'
    shin = {side + 'Shin', side + 'ShinCapPositive', side + 'ShinCapNegative',
            prefix + 'knee_horn_idle', prefix + 'knee_horn_drive'}
    thigh = {side + 'Thigh', side + 'ThighCapPositive', side + 'ThighCapNegative',
             prefix + 'knee_servo', prefix + 'pitch_horn_idle', prefix + 'pitch_horn_drive'}
    return shin, thigh


def seated_pose(degrees=90):
    commands = []
    for side, sign in [('Left', 1), ('Right', -1)]:
        shin, thigh = leg_groups(side)
        for bodies, pivot, angle in [
            (shin, [sign * 40.5 * SCALE, 0, -135 * SCALE], f'{degrees} deg'),
            (shin | thigh, [sign * 36 * SCALE, 0, 0], f'-{degrees} deg'),
        ]:
            commands.append(dict(command='solid.move', params=dict(
                bodies=sorted(bodies), axis=[1, 0, 0], origin=pivot, angle=angle)))
    return commands


def check_seated():
    commands = seated_pose()
    commands.append(dict(command='inspect.interference', params={}))
    result = subprocess.run(['solidcraft-cli', 'run', '-', '--in', DESIGN, '--results'],
                            input=json.dumps(dict(commands=commands)), text=True,
                            stdout=subprocess.PIPE, check=True)
    report = json.loads(result.stdout)[-1]
    if report['pairs_not_checked'] or report['count']:
        raise RuntimeError(report)
    print('Seated: no interference')


def meshes():
    with TemporaryDirectory() as directory:
        path = Path(directory) / 'mesh.json'
        subprocess.run(['solidcraft-cli', 'export-snapshot', DESIGN, '--out', path,
                        '--tolerance', '0.05'], check=True)
        data = json.loads(path.read_text())
    for body in data['bodies']:
        mesh = fcl.BVHModel()
        triangles = [t for face in body['faces'] for t in face['triangles']]
        mesh.beginModel(len(triangles), len(body['positions']))
        mesh.addSubModel(np.array(body['positions']), np.array(triangles))
        mesh.endModel()
        yield body['name'], fcl.CollisionObject(mesh)


def check_sitting_path(parts):
    shins, thighs = map(set.union, leg_groups('Left'), leg_groups('Right'))
    fixed = parts.keys() - shins - thighs
    # Equal, opposite rotations leave both shins upright. Single-axis sweeps
    # already cover thigh vs pelvis and each shin vs its own thigh.
    pairs = list(product(shins, fixed | thighs))
    for angle in range(1, 91):
        c, s = cos(radians(angle)), sin(radians(angle))
        hip = fcl.Transform(np.array([[1., 0, 0], [0, c, s], [0, -s, c]]), np.zeros(3))
        shift = fcl.Transform(np.array([0., -135 * SCALE * s, 135 * SCALE * (1 - c)]))
        for name in thighs:
            parts[name].setTransform(hip)
        for name in shins:
            parts[name].setTransform(shift)
        for a, b in pairs:
            if 'knee_horn' in a and b == a.split('_horn')[0] + '_servo':
                continue
            if fcl.collide(parts[a], parts[b], fcl.CollisionRequest(), fcl.CollisionResult()):
                raise RuntimeError(f'Sitting at {angle}°: {a} touches {b}')
    print('Sitting path: no mesh contact at 1° intervals')


def sweep(parts, moving, origin, axis, angles):
    fixed = parts.keys() - moving
    origin = np.array(origin)
    # The horn and its own servo share a mating face, not a running clearance.
    interfaces = {
        'left_pitch_horn_drive': 'left_pitch_servo', 'left_pitch_horn_idle': 'left_pitch_servo',
        'left_knee_horn_drive': 'left_knee_servo', 'left_knee_horn_idle': 'left_knee_servo',
        'roll_drive_horn_positive_x': 'roll_servo_positive_x',
        'roll_idler_horn_positive_x': 'roll_servo_positive_x',
        'yaw_horn_positive_x': 'yaw_servo_positive_x',
    }
    pairs = [(a, b) for a, b in product(sorted(moving), sorted(fixed)) if interfaces.get(a) != b]
    hits = {}
    for angle in angles:
        theta = radians(angle)
        matrix = np.eye(3)
        i, j = (axis + 1) % 3, (axis + 2) % 3
        matrix[i, i] = matrix[j, j] = cos(theta)
        matrix[j, i], matrix[i, j] = sin(theta), -sin(theta)
        transform = fcl.Transform(matrix, origin - matrix @ origin)
        for name in moving:
            parts[name].setTransform(transform)
        for a, b in pairs:
            if (a, b) not in hits and fcl.collide(parts[a], parts[b], fcl.CollisionRequest(), fcl.CollisionResult()):
                hits[a, b] = angle
    for name in moving:
        parts[name].setTransform(fcl.Transform())
    return hits


if __name__ == '__main__':
    check_seated()
    parts = dict(meshes())
    hip = 36 * SCALE
    knee, thigh = leg_groups('Left')
    pitch = knee | thigh
    roll = pitch | {'left_pitch_servo', 'left_pitch_bracket', 'roll_drive_horn_positive_x',
                    'roll_idler_horn_positive_x'}
    yaw = roll | {'roll_shaft_positive_x', 'roll_servo_positive_x', 'roll_carrier_positive_x',
                  'yaw_horn_positive_x'}
    for label, group, pivot, axis, angles in [
        ('knee', knee, [40.5 * SCALE, 0, -135 * SCALE], 0, range(1, 96)),
        ('pitch', pitch, [hip, 0, 0], 0, range(-1, -92, -1)),
        ('extension', pitch, [hip, 0, 0], 0, range(1, 21)),
        ('roll', roll, [hip, 0, 32], 1, range(-1, -33, -1)),
        ('yaw', yaw, [29, 6, 82.5], 2, range(1, 31)),
        ('yaw inward', yaw, [29, 6, 82.5], 2, range(-1, -31, -1)),
    ]:
        hits = sweep(parts, group, pivot, axis, angles)
        print(label, hits)
        if any(label != 'knee' or angle < 95 for angle in hits.values()):
            raise RuntimeError(f'{label}: {hits}')
    check_sitting_path(parts)
