"""SolidCraft features, recorded per body in dependency order (mm)."""
from collections import defaultdict
import json
import subprocess


DRILLS = {2.4: 'caseClearance', 4.5: 'caseCounterbore', 3.4: 'm3Clearance', 6.2: 'hornCounterbore'}
operations = defaultdict(list)


def command(action, **params):
    return {'command': action, 'params': params}


def commands_for(body):
    def record(action, **params):
        operations[body].append(command(action, **params))
    return record


def solid(kind, name, color, op, **params):
    record = commands_for(name)
    target = {'body_name': name} if op == 'new' else {'targets': [name]}
    record('solid.' + kind, operation=op, **target, **params)
    if color:
        record('appearance.assign', bodies=[name], color=color)


def box(name, center, size, color=None, op='new'):
    length, width, height = size
    solid('box', name, color, op, center=center, length=length, width=width, height=height)


def cylinder(name, base, axis, diameter, height, color=None, op='new'):
    if op == 'cut':
        diameter = DRILLS.get(diameter, diameter)
    solid('cylinder', name, color, op, base=base, axis=axis, diameter=diameter, height=height)


def feature_name(body, number, kind, params):
    if kind == 'cylinder':
        diameter = params['diameter']
        kind = diameter if isinstance(diameter, str) else f'cylinder_D{diameter}'
    op = params.get('operation', 'finish')
    return f'{body}_{number:02}_{op}_{kind}'


def timeline(groups):
    for diameter, parameter in DRILLS.items():
        yield command('parameters.add', name=parameter, expression=f'{diameter} mm')

    # Never sort features within a body: a cut may intentionally precede a join.
    remaining = dict(operations)
    for group, bodies in groups:
        features = []
        for body in bodies:
            number = 0
            for step in remaining.pop(body):
                action, params = step['command'], step['params']
                if action.startswith('solid.'):
                    number += 1
                    name = feature_name(body, number, action.removeprefix('solid.'), params)
                    step = command(action, name=name, **params)
                    features.append(name)
                elif action == 'sketch.create':
                    features.append(params['name'])
                yield step
        yield command('timeline.group', name=group, features=features)
    if remaining:
        raise ValueError(f'Bodies missing from timeline: {list(remaining)}')
    yield command('browser.visibility', folder='sketches', visible=False)


def build(path, groups):
    subprocess.run(['solidcraft-cli', 'run', '-', '--save', path, '--param-check', 'strict', '--quiet'],
                   input=json.dumps({'commands': list(timeline(groups))}), text=True, check=True)
