"""Where every part sits on the board: ref -> (x mm, y mm, rotation). Origin = centre of the mounting holes."""

EDGE = (-22.5, -20.5, 22.5, 24.0)      # left, top, right, bottom
HOLE = 15.25                            # 30.5 mm pattern

P = {
    # the antenna hangs over the top edge, with no copper or board beneath it
    "U4": (0, -13.75, 0), "C13": (-10.6, -18.0, 90), "C14": (-10.6, -15.9, 270), "R3": (-10.6, -13.8, 90),
    "C12": (-10.8, -10.9, 90),
    # USB on the left edge
    "J1": (-18.85, -5.3, 270), "U1": (-11.65, -5.3, 90), "R19": (-13.0, -1.79, 270), "R1": (-11.2, -1.7, 0), "R2": (-11.2, -0.5, 0),
    # buttons, buzzer driver and GPS on the right
    "SW1": (12.8, -9.5, 0), "SW2": (12.8, -5.9, 0), "R4": (15.0, -2.2, 90), "Q1": (12.0, -1.95, 0),
    "J4": (19.15, -6.55, 90), "J5": (19.15, 1.6, 90), "D4": (14.6, 3.0, 90), "R14": (15.0, 6.5, 0), "R15": (15.0, 7.7, 0),
    "TP1": (10.9, -19.35, 0), "TP2": (13.1, -19.35, 0),
    # sensors near the centre, away from the inductors
    "U5": (-4.0, 4.4, 0), "C15": (-1.3, 5.2, 90), "C17": (-4.9, 6.9, 0), "C16": (-2.4, 7.2, 0),
    "U6": (0.6, 8.9, 0), "C18": (-2.4, 8.9, 0), "R5": (-5.2, 9.2, 0), "R6": (-7.6, 9.2, 0),
    # bottom edge: battery and motor connector, receiver
    "J2": (-5.6, 20.65, 0), "J3": (4.7, 20.65, 0), "D3": (-7.4, 15.3, 0), "D1": (0, 15.3, 0), "D2": (7.4, 15.3, 0),
    "R9": (-8.9, 12.6, 0), "R10": (-6.6, 12.6, 0), "R11": (-4.3, 12.6, 0), "R12": (-2.0, 12.6, 0), "R13": (0.4, 12.6, 0),
    "C21": (2.8, 12.6, 0), "R7": (5.2, 12.6, 0), "R8": (7.6, 12.6, 0), "C20": (10.0, 12.6, 0),
    # lights
    "R16": (17.6, 7.2, 180), "R17": (17.6, 9.0, 180), "R18": (17.6, 10.8, 180),
    "D5": (20.4, 7.2, 180), "D6": (20.4, 9.0, 180), "D7": (20.4, 10.8, 180),
    "H1": (-HOLE, -HOLE, 0), "H2": (HOLE, -HOLE, 0), "H3": (-HOLE, HOLE, 0), "H4": (HOLE, HOLE, 0),
}


def buck(x, y, u, cin, cin2, cb, l, co1, co2):
    """Compact buck layout: input capacitors right at the IN and GND pins, short switch node."""
    P.update({u: (x, y, 0), cin2: (x, y + 2.35, 0), cin: (x, y + 4.15, 0), cb: (x + 1.6, y - 2.4, 0),
              l: (x + 5.2, y, 0), co1: (x + 5.4, y + 3.4, 180), co2: (x + 5.4, y + 5.5, 180)})


buck(-18.2, 3.6, "U2", "C1", "C2", "C3", "L1", "C4", "C5")
buck(5.5, 3.6, "U3", "C6", "C7", "C8", "L2", "C9", "C10")

# nets that carry real current get wide tracks
WIDE = ["VBAT", "VIN", "VBUS", "+5V", "SW5", "SW3"]
