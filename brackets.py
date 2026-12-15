# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["build123d==0.14.0"]
# ///
"""DIN rail (TS35) brackets for the UniFi USW-Flex and Flex Mini 2.5G.

    uv run brackets.py        # writes STL + STEP into out/

Installed coordinates, origin on the rail centreline at the rail's front face:
    X = along the rail, Y = up, Z = out from the wall towards the switch.
All dimensions are in mm.
"""
from pathlib import Path

from build123d import *

# ---- Shared interface: matches the USW-Flex wall plate -----------------------
HOLE_SPACING = 40.0     # official guide: two holes, 40 mm apart, side by side
SCREW_D = 4.5           # M4 clearance
NUT_AF = 7.3            # M4 hex nut, 7.0 across flats + clearance
SHELF = 7.5             # plastic between the clip's front face and the nut

# ---- DIN rail ----------------------------------------------------------------
RAIL_H = 35.0
RAIL_T = 1.0            # lip thickness; use 1.5 for heavy 35x15 rail
RAIL_CLEAR = 0.25       # above and below the rail
LIP_GAP = RAIL_T + 0.4  # slot the rail lip sits in

# ---- Clip --------------------------------------------------------------------
CLIP_W = 54.0           # must stay under 60: the USW-Flex feet sit either side
CLIP_D = 18.0           # rail face to switch plate; also sets the spring length
FRONT_T = 3.5
SPRING_T = 1.4          # latch spring thickness: thinner = easier release
BITE = 1.8              # how far the latch reaches behind the rail lip
TAB_END = -60.0         # release tab, pokes out below both switches

# ---- Flex Mini 2.5G (measured from Ubiquiti's 3D model) ----------------------
MINI_W, MINI_D, MINI_H = 117.1, 90.0, 21.34
MINI_R = 9.0            # plan corner radius
# (height above feet, half width, half depth)
MINI_PROFILE = [
    (0.0, 43.7, 29.4), (0.55, 48.26, 36.56), (0.7, 49.43, 38.38),
    (1.2, 51.32, 41.16), (1.7, 52.55, 42.73), (2.2, 53.53, 43.62),
    (2.7, 54.36, 44.33), (3.7, 55.72, 45.0), (4.7, 56.79, 45.0),
    (5.7, 57.73, 45.0), (6.7, 58.55, 45.0), (15.7, 58.55, 45.0),
    (16.7, 58.22, 45.0), (17.7, 57.63, 45.0), (18.7, 56.46, 45.0),
    (19.2, 55.71, 45.0), (19.7, 54.81, 45.0), (20.2, 53.70, 45.0),
    (20.7, 52.21, 44.54), (21.2, 49.62, 44.04), (21.34, 48.0, 43.5),
]

# ---- Cradle ------------------------------------------------------------------
FIT = 0.3               # gap around the switch
PLATE_T = 4.0
RIM_T = 2.4
RIM_H = 14.0
PORT_OPEN = 51.5        # half width left open for ports, USB-C and LED
ARM_W, ARM_T = 30.0, 1.6
ARM_HOOK = 1.9          # inward reach of each snap arm
HOOK_START = 16.7


def rect(y0, y1, z0, z1):
    """Rectangle in the clip's side profile, given as Y and Z ranges."""
    return Pos((y0 + y1) / 2, (z0 + z1) / 2) * Rectangle(y1 - y0, z1 - z0)


def poly(*pts):
    return make_face(Polyline(*pts, close=True))


def clip_profile():
    top = RAIL_H / 2 + RAIL_CLEAR
    bot = -top
    spring_top = bot - 2.25 - 0.8
    spring_bot = spring_top - SPRING_T
    root = CLIP_D - FRONT_T
    nose = -RAIL_H / 2 + BITE
    back = -LIP_GAP - 3.4

    s = rect(spring_bot - 4.5, 23, root, CLIP_D)               # front plate
    s += rect(-7, 7, 0, CLIP_D)                                # screw rib
    s += rect(12.5, 23, 0, CLIP_D)                             # upper rail seat
    s += rect(top, 23, back, 0)                                # fixed hook
    s += poly((top, back), (top, -LIP_GAP), (top - 1.6, -LIP_GAP),
              (top - 3.0, -LIP_GAP - 0.8), (top - 3.0, back))
    s += rect(bot - 2.25, -12.5, 0, CLIP_D)                    # lower rail seat
    s += rect(bot - 2.25, bot, -RAIL_T + 0.1, 0)               # ledge: stops upward push
    s += rect(spring_bot, spring_top, back, root)              # latch spring
    s += poly((spring_bot, -LIP_GAP), (nose, -LIP_GAP), (nose, -LIP_GAP - 0.8),
              (nose - (-LIP_GAP - 0.8 - back), back), (spring_bot, back))
    s += rect(TAB_END, spring_bot, back, back + 2.5)           # release tab
    s += rect(TAB_END, TAB_END + 2.5, back, 1.0)               # finger lip

    def near(y, z):
        return s.vertices().sort_by_distance((y, z, 0))[0]

    for y, z, r in [
        (spring_bot, root, 2.0),             # spring root, outside
        (spring_top, root, 0.35),            # spring root, inside the slit
        (spring_top, -LIP_GAP, 0.8),         # spring to latch nose
        (spring_bot, back + 2.5, 1.5),       # spring to release tab
        (TAB_END + 2.5, back + 2.5, 1.5),
        (23, back, 1.5), (23, CLIP_D, 1.5),
        (7, root, 1.0), (-7, root, 1.0), (12.5, root, 1.0), (-12.5, root, 1.0),
    ]:
        s = fillet(near(y, z), r)
    return s


def clip(width=CLIP_W, holes=True):
    body = extrude(Plane.YZ * clip_profile(), width / 2, both=True)
    if holes:
        for x in (-HOLE_SPACING / 2, HOLE_SPACING / 2):
            body -= Pos(x, 0, CLIP_D / 2) * Cylinder(SCREW_D / 2, CLIP_D + 2)
            # Hex points face +/-X, so the pocket prints without support.
            hexagon = RegularPolygon(NUT_AF / 2, 6, major_radius=False)
            if hexagon.bounding_box().size.X < hexagon.bounding_box().size.Y:
                hexagon = Rot(0, 0, 30) * hexagon
            body -= Pos(x, 0, -1) * extrude(hexagon, CLIP_D - SHELF + 1)
    return body


def mini_outline(grow):
    return RectangleRounded(MINI_W + 2 * grow, MINI_D + 2 * grow, MINI_R + grow)


def cradle():
    """Snap-in tray. Local Z = 0 is the back; ports face -Y (down)."""
    outer = FIT + RIM_T
    tray = extrude(mini_outline(outer), PLATE_T + RIM_H)
    tray -= Pos(0, 0, PLATE_T) * extrude(mini_outline(FIT), RIM_H)

    # Leave the port face open between the two lower corners.
    tray -= Pos(0, -MINI_D / 2 - 5, PLATE_T + 25) * Box(2 * PORT_OPEN, 22, 50)

    inner = MINI_W / 2 + FIT
    for side in (-1, 1):
        # Clear the rim where the snap arm goes.
        tray -= Pos(side * (inner + 5 - 0.01), 0, PLATE_T + 25) * Box(10, ARM_W + 5, 50)
        z = PLATE_T
        arm = poly(
            (inner - 2, z - 1), (inner - 2, z), (inner, z + 2), (inner, z + HOOK_START),
            (inner - ARM_HOOK, z + HOOK_START + ARM_HOOK),
            (inner - ARM_HOOK, z + HOOK_START + ARM_HOOK + 0.8),
            (inner + 0.6, z + HOOK_START + ARM_HOOK + 4.0),
            (inner + ARM_T, z + HOOK_START + ARM_HOOK + 4.0),
            (inner + ARM_T, z + 0.6), (inner + RIM_T, z), (inner + RIM_T, z - 1),
        )
        solid = extrude(Plane.XZ * arm, ARM_W / 2, both=True)
        tray += solid if side > 0 else mirror(solid, Plane.YZ)

    # Windows: less plastic and some airflow. The 54 x 48 centre pad stays solid.
    for x in (-42, 42):
        tray -= Pos(x, 0, 0) * extrude(RectangleRounded(16, 62, 4), PLATE_T)
    tray -= Pos(0, 33, 0) * extrude(RectangleRounded(48, 10, 4), PLATE_T)
    tray -= Pos(0, -34, 0) * extrude(RectangleRounded(48, 8, 3.5), PLATE_T)

    for x in (-HOLE_SPACING / 2, HOLE_SPACING / 2):
        tray -= Pos(x, 0, PLATE_T / 2) * Cylinder(SCREW_D / 2, PLATE_T + 2)
        # 90 degree countersink, 9 mm across at the surface.
        tray -= Pos(x, 0, PLATE_T - 2.5 + 1.25) * Cone(2.0, 4.5, 2.5)
    return tray


def main():
    out = Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    upright = Rot(0, 90, 0)   # clip prints standing on its side
    parts = {
        "din-clip": upright * clip(),
        "din-clip-fit-test": upright * clip(width=12, holes=False),
        "flex-mini-2.5g-cradle": cradle(),
    }
    for name, part in parts.items():
        part = Pos(0, 0, -part.bounding_box().min.Z) * part
        assert part.is_valid and len(part.solids()) == 1, name
        export_stl(part, str(out / f"{name}.stl"), tolerance=0.02, angular_tolerance=0.15)
        export_step(part, str(out / f"{name}.step"))
        b = part.bounding_box().size
        print(f"{name:24} {b.X:6.1f} x {b.Y:5.1f} x {b.Z:5.1f} mm  {part.volume / 1000:5.1f} cm3")


if __name__ == "__main__":
    main()
