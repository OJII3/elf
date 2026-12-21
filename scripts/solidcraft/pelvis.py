"""Neutral pelvis assembly in the original OpenSCAD world coordinates."""

from math import sqrt

import model


def pelvis():
    up = [0, 0, 1]
    yaw_height = 82.5

    def cylinder(name, base, *args, **kwargs):
        x, y, z = base
        model.cylinder(name, [x, y, z + yaw_height], *args, **kwargs)

    frame = "pelvic_frame"
    cap = "pelvic_cap"
    structure = "#a6bdce"
    carrier_color = "#72b4ac"
    servo_color = "#324153"

    def block(name, low, high, color=None, op="join"):
        center = [(a + b) / 2 for a, b in zip(low, high)]
        center[2] += yaw_height
        model.box(name, center,
            [b - a for a, b in zip(low, high)], color=color, op=op)

    def bore(name, x, y, bottom, top, diameter, op="cut", color=None):
        cylinder(name, [x, y, bottom], up, diameter, top - bottom,
                 color=color, op=op)

    block(frame, [-44, -32, -0.7], [44, 12, 3], structure, "new")
    block(frame, [-41, -32, -9.5], [41, -29, 0])
    block(frame, [-14, 9.5, -9.5], [14, 12, 0])
    block(frame, [-8, 11, -9.5], [8, 21, 3])
    block(frame, [-1.6, -30, -9.5], [1.6, 11, 0])

    block(cap, [-43, -30, 35.4], [43, 1, 38.2], "#7695ac", "new")
    block(cap, [-14, -2, 35.4], [14, 12, 38.2])
    for x in (-6.5, 6.5):
        for y in (-24, 6):
            bore(frame, x, y, 2, 35.4, 10.8, "join")
            bore(frame, x, y, -11, 37, 3.5)
            bore(cap, x, y, 34, 40, 3.5)
    for x in (-4, 4):
        cylinder(frame, [x, 13, -4], [0, 1, 0], 2.5, 9, op="cut")

    brace = 'rear_brace'
    block(brace, [-8, 21, -9.5], [8, 43, -0.7], structure, 'new')
    block(brace, [-8, 37, -78.5], [8, 43, -6])
    for x in (-4, 4):
        cylinder(brace, [x, 20, -4], [0, 1, 0], 3.4, 24, op='cut')
    cylinder(brace, [0, 36, -72.5], [0, 1, 0], 2.5, 8, op='cut')

    pattern_offset = 7 / sqrt(2)
    for sign, side in ((-1, "negative_x"), (1, "positive_x")):
        yaw_x = sign * 29
        roll_x = sign * 36 * 650 / 684

        def side_block(name, low, high, color=None, op="join"):
            if sign < 0:
                low, high = [-high[0], *low[1:]], [-low[0], *high[1:]]
            block(name, low, high, color, op)

        bore(frame, yaw_x, 6, -9.5, 3, 38.6, "join")
        side_block(frame, [42, -11, -0.7], [51, 11, 15])
        for y in (-6, 6):
            cylinder(frame, [sign * 43, y, 10], [sign, 0, 0], 2.5, 9, op="cut")
        for offset in (-1, 1):
            rail_x = yaw_x + offset * 13.85
            block(frame, [rail_x - 1.15, -32, 2], [rail_x + 1.15, -2, 13])
            rib_x = yaw_x + offset * 10.5
            block(frame, [rib_x - 1.5, -32, -9.5], [rib_x + 1.5, -7, 1])
        block(frame, [yaw_x - 15, -32, 2], [yaw_x + 15, -29.5, 13])
        bore(frame, yaw_x, 6, -7.5, 5, 32.15)
        bore(frame, yaw_x, 6, -11, -7, 29.4)
        block(frame, [yaw_x - 7.6, -29, 1.6], [yaw_x + 7.6, -4, 4], op="cut")
        block(cap, [yaw_x - 10.8, -31, 34], [yaw_x + 10.8, -11, 40], op="cut")
        for x in (yaw_x - 10.25, yaw_x + 10.25):
            bore(frame, x, -23, -11, -0.7, 6)
            bore(frame, x, -23, -1, 0.8, 4.5)
            bore(frame, x, -23, -0.2, 4, 2.4)
            for y in (-2.3, -26.75):
                bore(cap, x, y, 34.4, 38.6, 2.4)
                bore(cap, x, y, 37.6, 39, 4.5)

        bearing = f"yaw_bearing_{side}"
        bore(bearing, yaw_x, 6, -7.5, -0.5, 32, "new", "#89909c")
        bore(bearing, yaw_x, 6, -8, 0, 20)
        yaw_servo = f"yaw_servo_{side}"
        block(yaw_servo, [yaw_x - 12.365, -29.115, 3.2],
              [yaw_x + 12.365, 16.115, 35.2], servo_color, "new")
        bore(yaw_servo, yaw_x, 6, 2, 10, 3.2)
        block(f"yaw_connector_{side}", [yaw_x - 8.74, -23.2, 35.2],
              [yaw_x + 8.74, -13.77, 37.1], servo_color, "new")
        block(f"yaw_lower_cover_{side}", [yaw_x - 6.72, -27.67, 2.1],
              [yaw_x + 6.72, -3.57, 3.2], servo_color, "new")
        bore(f"yaw_lower_cover_{side}", yaw_x, 6, 2, 4, 20)
        bore(f"yaw_rear_shaft_{side}", yaw_x, 6, 35.2, 37.8, 5.5, "new", "#adb9c2")
        yaw_horn = f"yaw_horn_{side}"
        bore(yaw_horn, yaw_x, 6, 0, 3.2, 19.2, "new", "#9570b5")
        bore(yaw_horn, yaw_x, 6, -1, 4, 3.2)

        carrier = f"roll_carrier_{side}"
        block(carrier, [roll_x - 16, -19.9, -13.8],
              [roll_x + 16, 19, -10.5], carrier_color, "new")
        bore(carrier, yaw_x, 6, -10.6, -7.8, 22, "join")
        bore(carrier, yaw_x, 6, -10.5, 0, 19.9, "join")
        for x in (roll_x - 16, roll_x + 12.7):
            block(carrier, [x, -19.9, -32.5], [x + 3.3, 19, -12.5])
        block(carrier, [roll_x - 16, -19.9, -32.5],
              [roll_x + 16, -16.2, -12.5])
        block(carrier, [roll_x - 16, 16.2, -20.5],
              [roll_x + 16, 19, -12.5])
        bore(carrier, yaw_x, 6, -16, 1, 6.6)
        for dx in (-pattern_offset, pattern_offset):
            for dy in (-pattern_offset, pattern_offset):
                bore(carrier, yaw_x + dx, 6 + dy, -16, 1, 3.4)
                bore(carrier, yaw_x + dx, 6 + dy, -16, -8.5, 6.2)
                bore(yaw_horn, yaw_x + dx, 6 + dy, -1, 4, 2.5)
        block(carrier, [roll_x - 7.6, -17.6, -33.5],
              [roll_x + 7.6, -16, -15.9], op="cut")
        for direction, z in ((-1, -21.5), (1, -17.75)):
            for x in (roll_x - 10.25, roll_x + 10.25):
                cylinder(carrier, [x, direction * 15.2, z],
                         [0, direction, 0], 2.4, 5, op="cut")
                cylinder(carrier, [x, direction * 18.4, z],
                         [0, direction, 0], 4.5, 3, op="cut")

        roll_servo = f"roll_servo_{side}"
        block(roll_servo, [roll_x - 12.365, -16, -60.615],
              [roll_x + 12.365, 16, -15.385], servo_color, "new")
        cylinder(roll_servo, [roll_x, -17, -50.5], [0, 1, 0], 3.2, 5, op="cut")
        cylinder(f"roll_shaft_{side}", [roll_x, 16, -50.5],
                 [0, 1, 0], 5.5, 2.6, color="#adb9c2")
        for direction, face, kind in ((-1, 19.2, "idler"), (1, 18.05, "drive")):
            horn = f"roll_{kind}_horn_{side}"
            axis = [0, direction, 0]
            cylinder(horn, [roll_x, direction * 16, -50.5], axis,
                     19.2, face - 16, color="#0c9c94")
            cylinder(horn, [roll_x, direction * 15, -50.5], axis,
                     3.2 if direction < 0 else 6.05, 6, op="cut")
            for dx in (-pattern_offset, pattern_offset):
                for dz in (-pattern_offset, pattern_offset):
                    cylinder(horn, [roll_x + dx, direction * 15, -50.5 + dz],
                             axis, 2.5, 6, op="cut")
