"""Neutral-pose hip Pitch assemblies and knee servos for direct-knee.scad."""

from math import sqrt

from model import box, cylinder


def joints():
    scale = 650 / 684
    horn_offset = 7 / sqrt(2)

    for side, mirror in (("left", 1), ("right", -1)):
        hip_x = 36 * scale

        def block(name, low, high, color=None, op="new"):
            center = [(a + b) / 2 for a, b in zip(low, high)]
            center[0] = mirror * (center[0] + hip_x)
            box(f"{side}_{name}", center, [b - a for a, b in zip(low, high)], color, op)

        def bore(name, base, axis, diameter, height, color=None, op="new"):
            x, y, z = base
            dx, dy, dz = axis
            cylinder(
                f"{side}_{name}", [mirror * (hip_x + x), y, z],
                [mirror * dx, dy, dz], diameter, height, color, op,
            )

        bracket = "pitch_bracket"
        block(bracket, [-19, -29, 12.65], [19, 38.5, 15.7], "#83b2c6")
        for low, high in (
            ([-19, 35.5, -13.8], [19.9, 38.5, 15.7]),
            ([-19, 30, -13.8], [-16.2, 36, 15.7]),
            ([16.2, 18, -13.8], [19.9, 36, 15.7]),
            ([-24, -13, 13], [-17, -8, 20]),
            ([17, -13, 13], [24, -8, 20]),
            ([-24, 19, -8], [-18, 36, -2]),
            ([18, 19, -8], [24, 36, -2]),
        ):
            block(bracket, low, high, op="join")

        for sign, face in ((-1, 19.2), (1, 18.05)):
            seat = face + 0.15
            low_y, high_y = sorted((sign * seat, sign * (seat + 4.2)))
            block(bracket, [-10, low_y, 15], [10, high_y, 31], op="join")
            roll_axis = [0, sign, 0]
            bore(bracket, [0, sign * seat, 32], roll_axis, 21.6, 4.2, op="join")
            bore(bracket, [0, sign * (seat - 1), 32], roll_axis, 6.6, 6.2, op="cut")

            for x in (-horn_offset, horn_offset):
                for z in (32 - horn_offset, 32 + horn_offset):
                    bore(bracket, [x, sign * (seat - 1), z], roll_axis, 3.4, 6.2, op="cut")
                    bore(bracket, [x, sign * (seat + 3.2), z], roll_axis, 6.2, 2, op="cut")


            pitch_y = 29 if sign > 0 else 32.75
            for z in (-10.25, 10.25):
                bore(bracket, [sign * 15.2, pitch_y, z], [sign, 0, 0], 2.4, 4.2, op="cut")
                bore(bracket, [sign * 18.4, pitch_y, z], [sign, 0, 0], 4.5, 3, op="cut")

        block(bracket, [15, 17, -7.5], [17.5, 35.5, 7.5], op="cut")
        block(bracket, [-3.15, 18, 32], [3.15, 18.95, 45], op="cut")

        knee_x = 4.5 * scale
        knee_z = -135 * scale
        block("pitch_servo", [-16, -10.115, -12.365], [16, 35.115, 12.365], "#324153")
        block("knee_servo", [knee_x - 16, -12.365, knee_z - 10.115],
              [knee_x + 16, 12.365, knee_z + 35.115], "#324153")
        for sign, label in ((-1, "idle"), (1, "drive")):
            axis = [sign, 0, 0]
            for joint, x, z, color in [('pitch', 0, 0, '#4572cf'),
                                       ('knee', knee_x, knee_z, '#db8837')]:
                horn = f'{joint}_horn_{label}'
                bore(horn, [x + sign * 16, 0, z], axis, 20, 3.2 if sign > 0 else 2.05, color)
                bore(horn, [x + sign * 15.9, 0, z], axis, 3.2, 3.4, op='cut')
                for y in (-horn_offset, horn_offset):
                    for dz in (-horn_offset, horn_offset):
                        bore(horn, [x + sign * 15.9, y, z + dz], axis, 2.5, 3.4, op='cut')
