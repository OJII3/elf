"""SolidCraft command script for the neutral lower-body assembly (mm)."""
import json
import subprocess

commands = []


def command(action, **params):
    commands.append({'command': action, 'params': params})


def solid(kind, name, color, op, **params):
    target = {'body_name': name} if op == 'new' else {'targets': [name]}
    command('solid.' + kind, operation=op, **target, **params)
    if color:
        command('appearance.assign', bodies=[name], color=color)


def box(name, center, size, color=None, op='new'):
    length, width, height = size
    solid('box', name, color, op, center=center, length=length, width=width, height=height)


# Common drill sizes are editable in the saved SolidCraft timeline.
DRILLS = {2.4: 'caseClearance', 4.5: 'caseCounterbore', 3.4: 'm3Clearance', 6.2: 'hornCounterbore'}
for diameter, parameter in DRILLS.items():
    command('parameters.add', name=parameter, expression=f'{diameter} mm')


def cylinder(name, base, axis, diameter, height, color=None, op='new'):
    if op == 'cut':
        diameter = DRILLS.get(diameter, diameter)
    solid('cylinder', name, color, op, base=base, axis=axis, diameter=diameter, height=height)


def build(path):
    subprocess.run(['solidcraft-cli', 'run', '-', '--save', path, '--param-check', 'strict', '--quiet'],
                   input=json.dumps({'commands': commands}), text=True, check=True)
