from pathlib import Path

from joints import joints
from model import build
from pelvis import pelvis
from shells import leg_mounts, leg_shells, waist


def assembly_order():
    yield 'Pelvis', ['pelvic_frame', 'pelvic_cap', 'rear_brace']
    for side, axis in [('Left', 'positive_x'), ('Right', 'negative_x')]:
        yield side + ' Yaw', [f'yaw_{part}_{axis}' for part in (
            'bearing', 'servo', 'connector', 'lower_cover', 'rear_shaft', 'horn')]
        yield side + ' Roll', [f'roll_{part}_{axis}' for part in (
            'carrier', 'servo', 'shaft', 'idler_horn', 'drive_horn')]
        for joint, link in [('Pitch', 'Thigh'), ('Knee', 'Shin')]:
            prefix = f'{side.lower()}_{joint.lower()}_'
            parts = ['servo', 'horn_idle', 'horn_drive']
            if joint == 'Pitch':
                parts.insert(0, 'bracket')
            yield f'{side} {joint}', [prefix + part for part in parts]
            suffixes = ('', 'CapPositive', 'CapNegative') if link == 'Thigh' else ('',)
            yield f'{side} {link}', [side + link + suffix for suffix in suffixes]
    yield 'Waist', ['WaistFront', 'WaistBack']


if __name__ == '__main__':
    pelvis()
    joints()
    leg_shells()
    waist()
    leg_mounts()
    build(Path(__file__).resolve().parents[2] / 'cad' / 'direct-knee.sc', assembly_order())
