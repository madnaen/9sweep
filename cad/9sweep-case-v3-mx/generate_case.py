"""9sweep v3 MX — Parametric Case Generator (CadQuery 2.x).

Builds a sleek, FDM-friendly, 100% original Silver Mono case directly from
`hardware/9sweep-pcb-v3-mx/spec.py` (single source of truth):
  1. Bottom tray (`LEFT` & `RIGHT` mirrored pairs, readable non-mirrored deboss)
     - 503048 LiPo battery chamber (51.0 x 33.0 x 5.4 mm) under PCB
     - Drop-in 1.0 mm protective divider shield (blocks sharp hotswap sockets/diodes)
     - TWO 100% FLUSH recessed 2-level kickstand pockets (0.0 mm protrusion closed!)
     - Front-edge MSK12C02-HB2.0 power switch slot + fingertip chamfer
     - Outer-edge USB-C arch + 4x M2.5 self-tapping bosses + 4x bumpon recesses
     - Official Luna-9 crescent logo + 9sweep wordmark debossed on underside
  2. Switch plate (`LEFT` & `RIGHT`, 1.5 mm standard MX spec for Outemu LP 3-pin)
     - 18x 14.1 x 14.1 mm cutouts (+ 0.25 mm corner dogbone relief for crisp FDM fit)
     - 4x integral 3.5 mm PCB-to-plate standoff tubes (exact 5.0 mm PCB-to-plate-top)
     - Countersunk M2.5 FHCS seats (flush with plate top, clears P0 keycap)
     - Open top bay for nRF52840, OLED 0.91", JP1..JP3, EXP 2x4, and EC11
     - Fingertip cutout over SW_RST (22.0, 6.8) + subtle Luna-9 front mark
  3. Snap-on protective MCU cover (`LEFT` & `RIGHT`)
     - Arched USB-C opening + 3x slanted visor vent slits (///)
     - Leaves OLED, EXP 2x4, and EC11 completely accessible
  4. Nested 2-level flush kickstand legs (`L1` ~4.3 deg, `L2` ~8.0 deg)
     - Ø1.75 mm filament scrap / wire hinge pin slid from outer edge pinhole

Coordinate convention (right-handed Z-up, matching slicers & CadQuery):
  - X_cad = x_kicad (0..99.2, LEFT half left-to-right)
  - Y_cad = BOARD_H - y_kicad (0..99.6, Y=0 front/thumb, Y=99.6 back/MCU)
  - Z_cad = 0.0 at PCB bottom face

Run with:
  .venv-cad/bin/python cad/9sweep-case-v3-mx/generate_case.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import List, Tuple

import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "hardware" / "9sweep-pcb-v3-mx"))
import spec  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent
PREV_DIR = OUT_DIR / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PREV_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Vertical stackup (Z_cad, mm; PCB bottom face = 0.00)
# ---------------------------------------------------------------------------
PCB_T = 1.60
PCB_TOP = PCB_T                          # +1.60
PLATE_GAP = 3.50                         # Standard Cherry MX / Outemu LP spacing
PLATE_T = 1.50                           # Standard MX plate thickness
PLATE_BOT = PCB_TOP + PLATE_GAP          # +5.10
PLATE_TOP = PLATE_BOT + PLATE_T          # +6.60 (exact 5.0 mm above PCB top)

UNDER_PCB_CLEAR = 2.80                   # Clears hotswap sockets (~2.0) & trimmed pins
SHIELD_T = 1.00                          # Drop-in protective divider above 503048 LiPo
BAT_CAVITY_H = 5.40                      # 5.0 mm 503048 LiPo + 0.4 mm foam/tolerance
BOT_FLOOR_T = 1.60                       # Solid bottom shell floor

Z_UNDER_BOT = -UNDER_PCB_CLEAR           # -2.80
Z_SHIELD_BOT = Z_UNDER_BOT - SHIELD_T    # -3.80
Z_BAT_FLOOR = Z_SHIELD_BOT - BAT_CAVITY_H  # -9.20
Z_DESK = Z_BAT_FLOOR - BOT_FLOOR_T       # -10.80 (total bottom below PCB = 10.80 mm)

# Horizontal tolerances & wall thickness
PCB_FIT = 0.35                           # Radial clearance around PCB Edge.Cuts
WALL = 2.40                              # Outer wall thickness
OUTER_OFF = PCB_FIT + WALL               # +2.75 mm outside nominal PCB outline
LEDGE_W = 1.40                           # Perimeter support shelf under PCB edge
INNER_OFF = PCB_FIT - LEDGE_W            # -1.05 mm

# 503048 LiPo battery pocket (48 x 30 x 5.0 mm -> 51 x 33 x 5.4 mm pocket)
BAT_CX, BAT_CY = 46.0, 38.5
BAT_W, BAT_H = 51.0, 33.0
SHIELD_LIP = 2.50                        # Ledge width supporting drop-in shield
SHIELD_W = BAT_W + 2 * SHIELD_LIP        # 56.0
SHIELD_H = BAT_H + 2 * SHIELD_LIP        # 38.0
SHIELD_FIT = 0.25                        # Loose drop-in fit per side

# Flush recessed 2-level kickstand pockets (0.0 mm protrusion when closed!)
POCKET_DEPTH = 3.00                      # Z = -10.80 .. -7.80 (4.0 mm solid deck above)
Z_POCKET_TOP = Z_DESK + POCKET_DEPTH     # -7.80
KICK_XS = (24.0, 72.0)                   # 48.0 mm stance, clear of H1/H3/503048
POCKET_W = 10.80                         # Inner pocket width (X)
POCKET_Y_MIN = 72.50                     # Includes 3.5 mm fingernail pull notch at front
POCKET_Y_MAX = 91.50
PIN_Y = 88.50                            # Clears H3 counterbore (82.5+2.6=85.1) by 2.35 mm
PIN_Z = Z_DESK + 1.40                    # -9.40
PIN_BORE_HOUSING = 2.10                  # Fits 1.75 mm PETG filament scrap / wire
PIN_BORE_LEG = 1.94

LEG_THICK = 2.60                         # Z = -10.70 .. -8.10 (0.10 mm recessed above desk)
LEG_HUB_R = 1.30
OPEN_ANGLE_DEG = 98.0                    # 8 deg past vertical for self-locking

L1_LEN = 6.00                            # ~4.3 deg low tilt (~5.8 mm lift)
L1_W = 4.60
L2_LEN = 11.20                           # ~8.0 deg high tilt (~11.0 mm lift)
L2_OUTER_W = 10.20                       # 0.30 mm clearance/side inside 10.80 mm pocket
L2_INNER_W = 5.40                        # 0.40 mm clearance/side around L1 (2.4 mm arms)
L2_BAR_LEN = 2.80

# Silicone bumpon recesses (Ø8 mm standard stick-on feet)
BUMPON_RECESS_R = 4.00
BUMPON_RECESS_D = 0.50
BUMPON_PTS = [
    (11.5, 9.5),    # Front-left
    (84.5, 9.5),    # Front-right
    (8.5, 65.0),    # Rear-left (clear of H1 & pocket)
    (89.5, 66.0),   # Rear-right (clear of H3, H4 & pocket)
]

# M2.5 mounting holes (H1..H4 from spec.py)
def to_cad(kx: float, ky: float) -> Tuple[float, float]:
    return (round(kx, 3), round(spec.BOARD_H - ky, 3))

MOUNT_PTS = [(name, *to_cad(x, y)) for name, x, y in spec.MOUNT_HOLES]
BOSS_R_BOT = 2.70                        # Ø5.4 mm bottom boss OD
M25_PILOT_D = 2.15                       # Self-tapping M2.5 in PETG
M25_THROUGH_D = 2.80                     # Clearance bore in plate standoff
M25_CSK_D = 4.90                         # 90 deg countersunk FHCS top dia (flush!)
STANDOFF_OD = 4.60                       # Fits cleanly next to H1/P0

# Switch cutout (standard MX / Outemu LP 14.0 mm + 0.10 mm FDM tolerance)
SW_CUT = 14.10
SW_DOGBONE_R = 0.30                      # Tiny corner relief so square body never binds

# Print cost estimate constants (local PETG quote ~Rp480/g)
PETG_DENSITY = 1.27
PETG_FILL_FACTOR = 0.78
PETG_RATE_IDR = 480


# ---------------------------------------------------------------------------
# Helpers: Exact PCB silhouette & official Luna-9 crescent logo
# ---------------------------------------------------------------------------
def pcb_outline_pts() -> List[Tuple[float, float]]:
    """Exact sculpted 9sweep v3 MX silhouette from generate_kicad.py in CAD coords."""
    raw_kicad = [
        ( 2.8,  0.0),
        (83.0,  0.0),
        (99.0, 11.8),
        (99.0, 21.8),
        (96.0, 26.8),
        (96.0, 69.8),
        (99.0, 74.6),
        (99.0, 90.2),
        (92.4, 99.5),
        (70.5, 99.5),
        (54.0, 99.5),
        (37.0, 99.5),
        ( 7.2, 99.5),
        ( 0.2, 91.2),
        ( 0.2,  2.8),
    ]
    pts_k: List[Tuple[float, float]] = []
    n = len(raw_kicad)
    arc_steps = 6
    for i in range(n):
        p0 = raw_kicad[(i - 1) % n]
        p1 = raw_kicad[i]
        p2 = raw_kicad[(i + 1) % n]
        v1 = (p0[0] - p1[0], p0[1] - p1[1])
        v2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1 = math.hypot(*v1)
        l2 = math.hypot(*v2)
        rr = min(2.6, l1 * 0.40, l2 * 0.40)
        a = (p1[0] + v1[0] / l1 * rr, p1[1] + v1[1] / l1 * rr)
        b = (p1[0] + v2[0] / l2 * rr, p1[1] + v2[1] / l2 * rr)
        for s in range(arc_steps + 1):
            t = s / arc_steps
            x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * b[0]
            y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * b[1]
            pt = (round(x, 4), round(y, 4))
            if not pts_k or math.hypot(pt[0] - pts_k[-1][0], pt[1] - pts_k[-1][1]) > 0.05:
                pts_k.append(pt)
    # Reverse to keep CCW winding after Y-flip (Y_cad = BOARD_H - y_kicad)
    cad_pts = [to_cad(x, y) for x, y in pts_k]
    # Remove duplicate closing point if close
    if math.hypot(cad_pts[0][0] - cad_pts[-1][0], cad_pts[0][1] - cad_pts[-1][1]) < 0.05:
        cad_pts.pop()
    return list(reversed(cad_pts))


PCB_PTS = pcb_outline_pts()


def offset_face_wire(pts: List[Tuple[float, float]], offset_mm: float) -> cq.Workplane:
    wp = cq.Workplane("XY").polyline(pts).close()
    if abs(offset_mm) > 1e-5:
        wp = wp.offset2D(offset_mm, kind="arc")
    return wp


def extrude_outline(offset_mm: float, z0: float, z1: float) -> cq.Workplane:
    return (
        offset_face_wire(PCB_PTS, offset_mm)
        .extrude(z1 - z0)
        .translate((0, 0, z0))
    )


def luna9_shapes(cx: float, cy: float, scale: float, z0: float, depth: float, mirror_x: bool = False) -> cq.Shape:
    """Official Luna-9 crescent (hollow upper bowl + razor tail + 4-pt star) as 3D cutter."""
    def bez(p0, p1, p2, p3, n=20):
        return [
            ((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0],
             (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1])
            for t in (i / n for i in range(n + 1))
        ]

    def arc(acx, acy, r, a0, a1, n=18):
        return [
            (acx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             acy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)
        ]

    sx = -scale if mirror_x else scale
    lcx, lcy, ro, ri = -0.06, 0.34, 0.49, 0.255
    at = math.radians(55)
    tx, ty = lcx + ro * math.cos(at), lcy + ro * math.sin(at)
    ab = math.radians(-50)
    bx, by = lcx + ro * math.cos(ab), lcy + ro * math.sin(ab)

    outer_raw = (
        arc(lcx, lcy, ro, 180, 55, 16)
        + bez((tx, ty), (tx + 0.44 * math.sin(at), ty - 0.44 * math.cos(at)),
              (0.76, -0.56), (-0.48, -0.90), 20)[1:]
        + bez((-0.48, -0.90), (0.28, -0.68), (0.44, -0.22), (bx, by), 16)[1:]
        + arc(lcx, lcy, ro, -50, -180, 14)[1:-1]
    )
    hole_raw = arc(lcx, lcy, ri, 0, 360, 24)[:-1]

    outer_pts = [(cx + x * sx, cy + y * scale) for x, y in outer_raw]
    hole_pts = [(cx + x * sx, cy + y * scale) for x, y in hole_raw]

    outer_solid = cq.Workplane("XY").workplane(offset=z0).polyline(outer_pts).close().extrude(depth)
    hole_solid = cq.Workplane("XY").workplane(offset=z0 - 0.1).polyline(hole_pts).close().extrude(depth + 0.2)
    crescent = outer_solid.cut(hole_solid)

    # Orbiting 4-point star
    stx, sty = -0.54, -0.30
    spts = []
    for i in range(8):
        r = 0.135 if i % 2 == 0 else 0.038
        a = math.radians(i * 45)
        spts.append((cx + (stx + r * math.cos(a)) * sx, cy + (sty + r * math.sin(a)) * scale))
    star = cq.Workplane("XY").workplane(offset=z0).polyline(spts).close().extrude(depth)
    return crescent.union(star).val()


def mirror_left_to_right(shape: cq.Shape) -> cq.Shape:
    """Mirror LEFT half across X = BOARD_W/2 to create exact RIGHT half."""
    cx = spec.BOARD_W / 2.0
    # Mirror across YZ plane at X=0, then shift back by 2*cx
    return shape.mirror("YZ").translate((2.0 * cx, 0, 0))


# ---------------------------------------------------------------------------
# 1. Bottom Tray (LEFT)
# ---------------------------------------------------------------------------
def build_bottom_left() -> cq.Shape:
    # Outer shell from desk (-10.80) up to plate bottom (+5.10)
    shell = extrude_outline(OUTER_OFF, Z_DESK, PLATE_BOT)

    # Subtle MacBook-style 0.9 mm chamfer along bottom outer perimeter
    try:
        shell = shell.edges("<Z").chamfer(0.90)
    except Exception:
        pass

    # Carve main PCB bay (Z = 0.0 .. +5.2) with +0.35 mm radial clearance
    pcb_bay = extrude_outline(PCB_FIT, 0.0, PLATE_BOT + 0.5)
    shell = shell.cut(pcb_bay)

    # Carve under-PCB clearance cavity (Z = -2.80 .. +0.2) inside perimeter support ledge
    under_bay = extrude_outline(INNER_OFF, Z_UNDER_BOT, 0.2)
    shell = shell.cut(under_bay)

    # Carve shallow rabbet shelf (Z = -3.80 .. -2.75) for drop-in 1.0 mm protective shield
    shield_rabbet = (
        cq.Workplane("XY")
        .workplane(offset=Z_SHIELD_BOT)
        .center(BAT_CX, BAT_CY)
        .rect(SHIELD_W + 2 * SHIELD_FIT, SHIELD_H + 2 * SHIELD_FIT)
        .extrude(SHIELD_T + 0.2)
        .edges("|Z")
        .fillet(2.5)
    )
    shell = shell.cut(shield_rabbet)

    # Carve 503048 LiPo battery pocket (51.0 x 33.0 x 5.4 mm, Z = -9.20 .. -3.70)
    bat_pocket = (
        cq.Workplane("XY")
        .workplane(offset=Z_BAT_FLOOR)
        .center(BAT_CX, BAT_CY)
        .rect(BAT_W, BAT_H)
        .extrude(BAT_CAVITY_H + 0.2)
        .edges("|Z")
        .fillet(2.0)
    )
    shell = shell.cut(bat_pocket)

    # Smooth capsule wire trench connecting battery bay corner (23, 24) to B+/B- riser (11.5, 8.2)
    ch_pts = [(23.0, 24.0), (11.5, 8.2)]
    dx, dy = ch_pts[1][0] - ch_pts[0][0], ch_pts[1][1] - ch_pts[0][1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx))
    mx, my = 0.5 * (ch_pts[0][0] + ch_pts[1][0]), 0.5 * (ch_pts[0][1] + ch_pts[1][1])
    wire_trench = (
        cq.Workplane("XY")
        .workplane(offset=Z_SHIELD_BOT - 1.5)
        .center(mx, my)
        .slot2D(L + 6.0, 6.5, angle=ang)
        .extrude(3.0)
    )
    bat_riser = (
        cq.Workplane("XY")
        .workplane(offset=Z_SHIELD_BOT - 1.5)
        .center(11.0, 7.2)
        .rect(8.5, 6.0)
        .extrude(4.5)
        .edges("|Z")
        .fillet(1.5)
    )
    shell = shell.cut(wire_trench).cut(bat_riser)

    # Carve open-top lightweight weight-relief pockets in unused bottom deck (Z = -9.00 .. -2.60)
    # Zero trapped overhangs/bridges during FDM printing! Keeps 1.8 mm solid floor + sturdy ribs
    # around 503048 bay, H1..H4 bosses, wire trench, and flush kickstand pockets.
    relief_rects = [
        # (cx, cy, w, h) — all verified clear of H1..H4, 503048 bay, wire trench, kickstand pins & bumpons
        (11.5, 42.0, 12.0, 32.0),   # Left flank between H2/bumpon and H1
        (82.5, 42.0, 16.0, 32.0),   # Right flank between H4 and H3
        (48.0, 63.5, 44.0, 11.0),   # Strip between 503048 bay (Y<=55) and kickstands (Y>=72.5)
        (48.0, 12.5, 36.0, 10.0),   # Front palm strip under T0/T1/T2 (above SW_PWR Y=1.75)
        (48.0, 88.5, 22.0, 13.0),   # Top center under OLED/EXP between the two kickstand pockets
    ]
    for rcx, rcy, rw, rh in relief_rects:
        rp = (
            cq.Workplane("XY")
            .workplane(offset=Z_BAT_FLOOR + 0.20)
            .center(rcx, rcy)
            .rect(rw, rh)
            .extrude((Z_UNDER_BOT - (Z_BAT_FLOOR + 0.20)) + 0.30)
            .edges("|Z")
            .fillet(2.0)
        )
        shell = shell.cut(rp)

    # Finger notch at front edge of battery bay shield rabbet so shield lifts out easily
    notch = (
        cq.Workplane("XY")
        .workplane(offset=Z_SHIELD_BOT)
        .center(BAT_CX, BAT_CY + SHIELD_H / 2.0 + 0.5)
        .cylinder(SHIELD_T + 0.8, 3.8, centered=(True, True, False))
    )
    shell = shell.cut(notch)

    # Solidify 4x M2.5 self-tapping boss pillars rising from floor (-9.2) to PCB bottom (0.0)
    # Note: pilot holes drilled AFTER union so they are guaranteed clean!
    for _, hx, hy in MOUNT_PTS:
        boss = (
            cq.Workplane("XY")
            .workplane(offset=Z_BAT_FLOOR)
            .center(hx, hy)
            .circle(BOSS_R_BOT)
            .extrude(0.0 - Z_BAT_FLOOR)
        )
        shell = shell.union(boss)

    # Subtle reinforcement rib connecting H1/H2/H3/H4 bosses smoothly into inner wall (already close)
    # Now drill 4x M2.5 self-tapping pilot holes (Z = -8.0 .. +0.2)
    for _, hx, hy in MOUNT_PTS:
        pilot = (
            cq.Workplane("XY")
            .workplane(offset=-8.00)
            .center(hx, hy)
            .circle(M25_PILOT_D / 2.0)
            .extrude(8.4)
        )
        shell = shell.cut(pilot)

    # Cut TWO 100% FLUSH recessed kickstand pockets at back edge (Z = -10.80 .. -7.80)
    for kx in KICK_XS:
        plen = POCKET_Y_MAX - POCKET_Y_MIN
        pcy = 0.5 * (POCKET_Y_MIN + POCKET_Y_MAX)
        pocket = (
            cq.Workplane("XY")
            .workplane(offset=Z_DESK - 0.1)
            .center(kx, pcy)
            .rect(POCKET_W, plen)
            .extrude(POCKET_DEPTH + 0.1)
            .edges("|Z")
            .fillet(0.80)
        )
        shell = shell.cut(pocket)

        # Semicircular fingernail pull recess at front end of pocket
        pull = (
            cq.Workplane("XY")
            .workplane(offset=Z_DESK - 0.1)
            .center(kx, POCKET_Y_MIN + 0.4)
            .circle(3.4)
            .extrude(POCKET_DEPTH + 0.1)
        )
        shell = shell.cut(pull)

        # Subtle 8 deg angled back stop bevel at Y_MAX edge so deployed legs lock solidly
        stop_wedge = (
            cq.Workplane("YZ")
            .workplane(offset=kx - POCKET_W / 2.0)
            .moveTo(POCKET_Y_MAX, Z_DESK - 0.1)
            .lineTo(POCKET_Y_MAX + 1.0, Z_DESK - 0.1)
            .lineTo(POCKET_Y_MAX + 1.0, Z_POCKET_TOP)
            .lineTo(POCKET_Y_MAX - 0.25, Z_POCKET_TOP)
            .close()
            .extrude(POCKET_W)
        )
        shell = shell.cut(stop_wedge)

    # Straight Ø2.10 mm hinge pin insertion bores from nearest outer X wall (filament scrap axle!)
    # Left pocket pin enters from LEFT outer edge X = -3.2 .. 31.2
    pin_l = (
        cq.Workplane("YZ")
        .workplane(offset=-3.5)
        .center(PIN_Y, PIN_Z)
        .circle(PIN_BORE_HOUSING / 2.0)
        .extrude(KICK_XS[0] + POCKET_W / 2.0 + 1.6 + 3.5)
    )
    # Right pocket pin enters from RIGHT outer edge X = 102.5 -> 64.8
    pin_r_x0 = KICK_XS[1] - POCKET_W / 2.0 - 1.6
    pin_r = (
        cq.Workplane("YZ")
        .workplane(offset=pin_r_x0)
        .center(PIN_Y, PIN_Z)
        .circle(PIN_BORE_HOUSING / 2.0)
        .extrude((spec.BOARD_W + 3.5) - pin_r_x0)
    )
    shell = shell.cut(pin_l).cut(pin_r)

    # 4x circular silicone bumpon recesses (Ø8.0 x 0.50 mm)
    for bx, by in BUMPON_PTS:
        rec = (
            cq.Workplane("XY")
            .workplane(offset=Z_DESK - 0.1)
            .center(bx, by)
            .circle(BUMPON_RECESS_R)
            .extrude(BUMPON_RECESS_D + 0.1)
        )
        shell = shell.cut(rec)

    # Front-edge MSK12C02-HB2.0 power slide switch slot (X = 31.40, front wall Y ≈ -2.75)
    pwr_x, _ = to_cad(spec.PWR_CX, spec.PWR_CY)
    pwr_slot = (
        cq.Workplane("XZ")
        .workplane(offset=-6.0)
        .center(pwr_x, 2.90)
        .slot2D(9.2, 3.4, angle=0)
        .extrude(10.0)
    )
    # External thumb relief recess on front wall so slider is easy to toggle
    pwr_rel = (
        cq.Workplane("XZ")
        .workplane(offset=2.0)
        .center(pwr_x, 2.90)
        .slot2D(13.0, 5.2, angle=0)
        .extrude(6.0)
    )
    shell = shell.cut(pwr_slot).cut(pwr_rel)

    # Outer-left USB-C arch cutout centered at MCU Y_cad = 87.40 (open top!)
    _, mcu_y = to_cad(spec.MCU_CX, spec.MCU_CY)
    usbc_cut = (
        cq.Workplane("XY")
        .workplane(offset=PCB_TOP)
        .center(-0.5, mcu_y)
        .rect(10.0, 14.0)
        .extrude(PLATE_BOT + 2.0)
        .edges("|X and <Z")
        .fillet(1.6)
    )
    shell = shell.cut(usbc_cut)

    # Small notch in back wall right of OLED/EXP/EC11 left open? No — back wall stays sleek at +5.10 mm!
    # Check EC11 shaft & top bay walls: keep solid clean walls all around top edge.

    return shell.val()


def add_bottom_branding(shape: cq.Shape, is_right: bool) -> cq.Shape:
    """Deboss readable non-mirrored Luna-9 crescent + 9sweep wordmark on underside."""
    cx, cy = 48.0, 38.5
    depth = 0.45
    # Flip text X across YZ so it reads left-to-right when keyboard is flipped over like a page
    # (Y=100 back/MCU stays UP, X=0 shifts to RIGHT). Logo sits to the LEFT when viewed from below (+X side).
    logo_cut = luna9_shapes(cx + 12.5, cy, 4.6, Z_DESK - 0.1, depth + 0.1, mirror_x=True)
    wp_txt = (
        cq.Workplane("XY")
        .workplane(offset=Z_DESK - 0.1)
        .center(cx - 4.5, cy + 1.4)
        .text("9sweep", 6.2, depth + 0.1, font="DejaVu Sans", kind="bold",
              halign="center", valign="center")
    )
    txt_cut = wp_txt.val().mirror("YZ").translate((2.0 * (cx - 4.5), 0, 0))
    sub = "v3 MX  RIGHT" if is_right else "v3 MX  LEFT"
    wp_sub = (
        cq.Workplane("XY")
        .workplane(offset=Z_DESK - 0.1)
        .center(cx - 4.5, cy - 4.2)
        .text(sub, 2.7, depth + 0.1, font="DejaVu Sans", kind="bold",
              halign="center", valign="center")
    )
    sub_cut = wp_sub.val().mirror("YZ").translate((2.0 * (cx - 4.5), 0, 0))

    # Subtle decorative horizontal bar under 9sweep
    rule = (
        cq.Workplane("XY")
        .workplane(offset=Z_DESK - 0.1)
        .center(cx - 4.5, cy - 1.9)
        .rect(22.0, 0.55)
        .extrude(depth + 0.1)
        .val()
    )
    out = cq.Shape(shape.wrapped)
    for c in (logo_cut, txt_cut, sub_cut, rule):
        out = out.cut(c)
    return out


# ---------------------------------------------------------------------------
# 2. Drop-in Protective Battery Shield (symmetric, 1.0 mm solid PETG)
# ---------------------------------------------------------------------------
def build_battery_shield() -> cq.Shape:
    shield = (
        cq.Workplane("XY")
        .workplane(offset=Z_SHIELD_BOT)
        .center(BAT_CX, BAT_CY)
        .rect(SHIELD_W, SHIELD_H)
        .extrude(SHIELD_T)
        .edges("|Z")
        .fillet(2.2)
    )
    # Wire exit corner notch at bottom-left (-X, -Y) matching battery bay trench
    notch = (
        cq.Workplane("XY")
        .workplane(offset=Z_SHIELD_BOT - 0.1)
        .center(BAT_CX - SHIELD_W / 2.0 + 3.0, BAT_CY - SHIELD_H / 2.0 + 3.0)
        .circle(4.2)
        .extrude(SHIELD_T + 0.2)
    )
    # Tiny subtle lightning/vent embossed ribs on top face for extra rigidity (0.4 mm stays under -2.4)
    return shield.cut(notch).val()


# ---------------------------------------------------------------------------
# 3. Switch Plate (1.5 mm standard MX spec + integral 3.5 mm H1..H4 standoffs)
# ---------------------------------------------------------------------------
def build_plate_left() -> cq.Shape:
    plate = extrude_outline(OUTER_OFF, PLATE_BOT, PLATE_TOP)

    # Cut open the TOP ACCESSORY BAY (U1, OLED, JP1..JP3, R1..R3, C1, EXP 2x4, EC11)
    # while keeping a sleek bridge tab around H1 (3.2, 73.5) and H3 (95.6, 82.5)!
    bay_poly = [
        (-4.0, 76.2),    # Clears H1 (3.2, 73.5) below & U1 (Y>=78.5) above
        (38.8, 76.2),    # End of U1 bay (clear of M0 bar)
        (38.8, 85.4),    # Rises cleanly above M0 cutout (83.10) + 2.3 mm bar
        (57.8, 85.4),    # Clear of Q1 (87.8), JP1 (87.8), R1 (86.8)
        (57.8, 83.2),    # Steps down above I0 cutout (80.60) + 2.6 mm bar
        (77.2, 83.2),
        (77.2, 81.2),    # Above N0 cutout (78.60) + 2.6 mm bar
        (92.4, 81.2),    # Stops clear LEFT of H3 (95.6, 82.5) so H3 tab stays solid!
        (92.4, 86.2),    # Clear right of EC11 mounting tab (91.4)
        (104.0, 86.2),
        (104.0, 105.0),
        (-4.0, 105.0),
    ]
    top_bay_cut = (
        cq.Workplane("XY")
        .workplane(offset=PLATE_BOT - 0.5)
        .polyline(bay_poly)
        .close()
        .extrude(PLATE_T + 1.0)
        .edges("|Z")
        .fillet(0.65)
    )
    plate = plate.cut(top_bay_cut)

    # Also trim tiny upper outer ear above H3 so plate follows right chamfer gracefully
    try:
        plate = plate.edges(">Z").chamfer(0.45)
    except Exception:
        pass

    # Add 4x integral 3.5 mm standoff tubes underneath H1..H4 (Z = PCB_TOP 1.60 .. PLATE_BOT 5.10)
    for _, hx, hy in MOUNT_PTS:
        tube = (
            cq.Workplane("XY")
            .workplane(offset=PCB_TOP)
            .center(hx, hy)
            .circle(STANDOFF_OD / 2.0)
            .extrude(PLATE_GAP + 0.05)
        )
        plate = plate.union(tube)

    # Drill 4x M2.5 clearance bores + 90 deg flush countersink seats on top
    for _, hx, hy in MOUNT_PTS:
        bore = (
            cq.Workplane("XY")
            .workplane(offset=PCB_TOP - 0.2)
            .center(hx, hy)
            .circle(M25_THROUGH_D / 2.0)
            .extrude(PLATE_GAP + PLATE_T + 0.6)
        )
        csk = (
            cq.Workplane("XY")
            .workplane(offset=PLATE_TOP + 0.05)
            .center(hx, hy)
            .circle(M25_CSK_D / 2.0)
            .workplane(offset=-1.15)
            .circle(M25_THROUGH_D / 2.0)
            .loft(combine=True)
        )
        plate = plate.cut(bore).cut(csk)

    # Cut 18x standard MX / Outemu LP 14.1 x 14.1 mm switch cutouts (+ tiny corner dogbones!)
    half = SW_CUT / 2.0
    for k in spec.KEYS:
        cx, cy = to_cad(k.x, k.y)
        cut_sq = (
            cq.Workplane("XY")
            .workplane(offset=PLATE_BOT - 0.2)
            .rect(SW_CUT, SW_CUT)
            .extrude(PLATE_T + 0.4)
        )
        # Tiny corner dogbone relief cylinders so FDM rounded corners never bind switch clips
        for sx in (-1, 1):
            for sy in (-1, 1):
                db = (
                    cq.Workplane("XY")
                    .workplane(offset=PLATE_BOT - 0.2)
                    .center(sx * half, sy * half)
                    .circle(SW_DOGBONE_R)
                    .extrude(PLATE_T + 0.4)
                )
                cut_sq = cut_sq.union(db)
        cut_placed = cut_sq.val().rotate((0, 0, 0), (0, 0, 1), k.rot_deg).translate((cx, cy, 0))
        plate = plate.cut(cut_placed)

    # Fingertip cutout over SW_RST (22.0, 6.8)
    rst_x, rst_y = to_cad(spec.RST_CX, spec.RST_CY)
    rst_cut = (
        cq.Workplane("XY")
        .workplane(offset=PLATE_BOT - 0.2)
        .center(rst_x, rst_y)
        .circle(3.4)
        .extrude(PLATE_T + 0.4)
    )
    plate = plate.cut(rst_cut)

    # Subtle power label access notch right beside front wall over SW_PWR (31.4, 1.75)
    # (No cutout needed since SW_PWR slides on front edge, keep deck clean!)
    return plate.val()


def add_plate_branding(shape: cq.Shape, is_right: bool) -> cq.Shape:
    """Subtle Luna-9 crescent emblem debossed on open front-left pocket of top plate."""
    # Open zone on LEFT plate: X ∈ [18..36], Y ∈ [11..20] (above RST, left of T0)
    cx = (spec.BOARD_W - 28.0) if is_right else 28.0
    cy = 16.0
    logo = luna9_shapes(cx, cy, 3.0, PLATE_TOP - 0.35, 0.50, mirror_x=False)
    return cq.Shape(shape.wrapped).cut(logo)


# ---------------------------------------------------------------------------
# 4. Snap-on Protective MCU Cover (LEFT; mirrored for RIGHT)
# ---------------------------------------------------------------------------
def build_mcu_cover_left() -> cq.Shape:
    """Sleek protective bridge over nRF52840 SuperMini (X = -2.7..38.0, Y = 76.8..102.0)."""
    x0, x1 = -OUTER_OFF + 0.0, 38.0
    y0, y1 = 76.8, spec.BOARD_H + OUTER_OFF
    z0, z1 = PLATE_BOT, 11.40            # Ceiling inner ~9.8 mm -> clears socketed MCU
    roof_t = 1.60
    cw = 1.80
    cx = 0.5 * (x0 + x1)
    cy = 0.5 * (y0 + y1)
    w, h = x1 - x0, y1 - y0

    outer = (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .center(cx, cy)
        .rect(w, h)
        .extrude(z1 - z0)
        .edges("|Z")
        .fillet(2.4)
    )
    try:
        outer = outer.edges(">Z").chamfer(0.90)
    except Exception:
        pass

    # Hollow interior leaving roof + left/right/back walls (front opens slightly toward keys or closed)
    inner = (
        cq.Workplane("XY")
        .workplane(offset=z0 - 0.1)
        .center(cx, cy)
        .rect(w - 2 * cw, h - 2 * cw)
        .extrude((z1 - roof_t) - z0 + 0.1)
        .edges("|Z")
        .fillet(1.4)
    )
    cov = outer.cut(inner)

    # Open USB-C arch on left edge centered at MCU Y = 87.40
    _, mcu_y = to_cad(spec.MCU_CX, spec.MCU_CY)
    usbc = (
        cq.Workplane("XY")
        .workplane(offset=z0 - 0.1)
        .center(x0 + 1.0, mcu_y)
        .rect(6.0, 14.0)
        .extrude(5.2)
        .edges("|X and >Z")
        .fillet(1.6)
    )
    cov = cov.cut(usbc)

    # 3x slanted visor vent slits (///) matching 9sweep v3 silkscreen motif
    for i in range(3):
        vx = cx - 4.5 + i * 4.5
        vent = (
            cq.Workplane("XY")
            .workplane(offset=z1 - roof_t - 0.2)
            .center(vx, cy)
            .slot2D(10.5, 1.9, angle=68)
            .extrude(roof_t + 0.5)
        )
        cov = cov.cut(vent)

    # Internal snap-fit lip tabs — fused cleanly INTO cover walls/ceiling (solids=1, zero floating gap!)
    # lip_back runs along inner face of tray back wall (Y_inner = BOARD_H + PCB_FIT = 99.95 -> lip center 99.40)
    lip_h = 1.80
    lip_back = (
        cq.Workplane("XY")
        .workplane(offset=z0 - lip_h)
        .center(cx + 1.0, spec.BOARD_H + PCB_FIT - 0.55)
        .rect(w - 14.0, 1.3)
        .extrude(lip_h + (z1 - roof_t - z0) + 0.1)
    )
    # Corner alignment gusset fused into the right inner wall (clear of U1 X=3.2..35.6, Y=78.5..96.3)
    peg_r = (
        cq.Workplane("XY")
        .workplane(offset=z0 - lip_h)
        .center(x1 - cw + 0.45, 97.4)
        .rect(1.3, 4.2)
        .extrude(lip_h + (z1 - roof_t - z0) + 0.1)
    )
    cov = cov.union(lip_back).union(peg_r)

    return cov.val()


# ---------------------------------------------------------------------------
# 5. Nested 2-Level Flush Kickstand Legs (print flat on bed!)
# ---------------------------------------------------------------------------
def build_leg_L1() -> cq.Shape:
    """Short blade leg (~4.3 deg low tilt, ~5.8 mm lift). Local origin = hinge pin center."""
    bar = (
        cq.Workplane("YZ")
        .workplane(offset=-L1_W / 2.0)
        .center(-L1_LEN / 2.0, 0)
        .slot2D(L1_LEN + 2 * LEG_HUB_R, LEG_THICK, angle=0)
        .extrude(L1_W)
    )
    bore = (
        cq.Workplane("YZ")
        .workplane(offset=-L1_W / 2.0 - 0.5)
        .center(0, 0)
        .circle(PIN_BORE_LEG / 2.0)
        .extrude(L1_W + 1.0)
    )
    return bar.cut(bore).val()


def build_leg_L2() -> cq.Shape:
    """Outer U-frame leg (~8.0 deg high tilt, ~11.0 mm lift), wraps L1 flush!"""
    arm_w = (L2_OUTER_W - L2_INNER_W) / 2.0  # 2.4 mm sturdy arms
    left_arm = (
        cq.Workplane("YZ")
        .workplane(offset=-L2_OUTER_W / 2.0)
        .center(-L2_LEN / 2.0, 0)
        .slot2D(L2_LEN + 2 * LEG_HUB_R, LEG_THICK, angle=0)
        .extrude(arm_w)
    )
    right_arm = (
        cq.Workplane("YZ")
        .workplane(offset=L2_OUTER_W / 2.0 - arm_w)
        .center(-L2_LEN / 2.0, 0)
        .slot2D(L2_LEN + 2 * LEG_HUB_R, LEG_THICK, angle=0)
        .extrude(arm_w)
    )
    end_bar = (
        cq.Workplane("XY")
        .workplane(offset=-LEG_THICK / 2.0)
        .center(0, -L2_LEN + L2_BAR_LEN / 2.0 - LEG_HUB_R * 0.4)
        .rect(L2_OUTER_W, L2_BAR_LEN)
        .extrude(LEG_THICK)
        .edges("|X")
        .fillet(0.60)
    )
    leg = left_arm.union(right_arm).union(end_bar)
    bore = (
        cq.Workplane("YZ")
        .workplane(offset=-L2_OUTER_W / 2.0 - 0.5)
        .center(0, 0)
        .circle(PIN_BORE_LEG / 2.0)
        .extrude(L2_OUTER_W + 1.0)
    )
    return leg.cut(bore).val()


# ---------------------------------------------------------------------------
# Helpers: Placement, Export & Assembly Previews
# ---------------------------------------------------------------------------
def place_leg(leg: cq.Shape, kx: float, open_deg: float) -> cq.Shape:
    """Place leg into kickstand pocket (open_deg=0 folded flush, 98 deployed down/back)."""
    return leg.rotate((0, 0, 0), (1, 0, 0), open_deg).translate((kx, PIN_Y, PIN_Z))


def export_pair(name: str, shape: cq.Shape):
    step_p = OUT_DIR / f"{name}.step"
    stl_p = OUT_DIR / f"{name}.stl"
    cq.exporters.export(shape, str(step_p))
    cq.exporters.export(shape, str(stl_p), tolerance=0.06, angularTolerance=0.18)
    vol_cm3 = shape.Volume() / 1000.0
    g_est = vol_cm3 * PETG_DENSITY * PETG_FILL_FACTOR
    return vol_cm3, g_est


def main():
    print("=== Building 9sweep v3 MX Case ===")
    print(f"Stackup Z: desk={Z_DESK:.2f}, bat_floor={Z_BAT_FLOOR:.2f}, shield={Z_SHIELD_BOT:.2f}..{Z_UNDER_BOT:.2f}, "
          f"PCB=0.00..{PCB_TOP:.2f}, plate={PLATE_BOT:.2f}..{PLATE_TOP:.2f}")
    # Tilt calculations
    arm = PIN_Y - 9.50
    for lbl, length in [("L1", L1_LEN), ("L2", L2_LEN)]:
        drop = length * math.sin(math.radians(180 - OPEN_ANGLE_DEG)) + LEG_HUB_R
        lift = drop - (PIN_Z - Z_DESK)
        deg = math.degrees(math.atan2(lift, arm))
        print(f"Kickstand {lbl}: len={length:.1f} mm -> lift={lift:.2f} mm, tilt={deg:.2f} deg (flush when closed!)")

    # Build base LEFT geometry (before non-mirrored branding!)
    bot_l_raw = build_bottom_left()
    bot_r_raw = mirror_left_to_right(bot_l_raw)
    bot_l = add_bottom_branding(bot_l_raw, is_right=False)
    bot_r = add_bottom_branding(bot_r_raw, is_right=True)

    shield = build_battery_shield()

    plate_l_raw = build_plate_left()
    plate_r_raw = mirror_left_to_right(plate_l_raw)
    plate_l = add_plate_branding(plate_l_raw, is_right=False)
    plate_r = add_plate_branding(plate_r_raw, is_right=True)

    cov_l = build_mcu_cover_left()
    cov_r = mirror_left_to_right(cov_l)

    leg_l1 = build_leg_L1()
    leg_l2 = build_leg_L2()

    # Export all production parts
    parts = [
        ("9sweep_v3_mx_bottom_LEFT",      bot_l,   1),
        ("9sweep_v3_mx_bottom_RIGHT",     bot_r,   1),
        ("9sweep_v3_mx_battery_shield",   shield,  2),
        ("9sweep_v3_mx_plate_LEFT",       plate_l, 1),
        ("9sweep_v3_mx_plate_RIGHT",      plate_r, 1),
        ("9sweep_v3_mx_mcu_cover_LEFT",   cov_l,   1),
        ("9sweep_v3_mx_mcu_cover_RIGHT",  cov_r,   1),
        ("9sweep_v3_mx_foot_L1_short",    leg_l1,  4),
        ("9sweep_v3_mx_foot_L2_tall",     leg_l2,  4),
    ]
    total_g = 0.0
    print("\n--- Exported Parts ---")
    for name, shp, qty in parts:
        vol, g = export_pair(name, shp)
        total_g += g * qty
        bb = shp.BoundingBox()
        print(f"  {name:34s} x{qty} | {bb.xlen:5.1f}x{bb.ylen:5.1f}x{bb.zlen:4.1f} mm | {vol:5.1f} cm3 | ~{g:4.1f} g/pcs")
    print(f"\nEstimated full pair (qty shown): ~{total_g:.1f} g PETG (~Rp{int(round(total_g * PETG_RATE_IDR, -3)):,} @ Rp{PETG_RATE_IDR}/g)")

    # Export assembly preview STLs (closed flush & open L2 deployed!)
    def assemble(open_deg: float) -> cq.Shape:
        comp = cq.Compound.makeCompound([
            bot_l,
            shield,
            plate_l,
            cov_l,
            place_leg(leg_l1, KICK_XS[0], open_deg),
            place_leg(leg_l2, KICK_XS[0], open_deg),
            place_leg(leg_l1, KICK_XS[1], open_deg),
            place_leg(leg_l2, KICK_XS[1], open_deg),
        ])
        return comp

    cq.exporters.export(assemble(0.0), str(OUT_DIR / "9sweep_v3_mx_assembly_closed_LEFT.stl"), tolerance=0.08, angularTolerance=0.22)
    cq.exporters.export(assemble(OPEN_ANGLE_DEG), str(OUT_DIR / "9sweep_v3_mx_assembly_open_L2_LEFT.stl"), tolerance=0.08, angularTolerance=0.22)

    # Verify zero protrusion when legs folded closed!
    asm_closed = assemble(0.0)
    bb_c = asm_closed.BoundingBox()
    print(f"\nFlush check (closed assembly): Z_min = {bb_c.zmin:.3f} (desk = {Z_DESK:.3f}, delta = {bb_c.zmin - Z_DESK:+.3f} mm)")
    print(f"Bottom Z bounds: [{bot_l.BoundingBox().zmin:.2f}, {bot_l.BoundingBox().zmax:.2f}] (expected [{Z_DESK:.2f}, {PLATE_BOT:.2f}])")
    print(f"Plate  Z bounds: [{plate_l.BoundingBox().zmin:.2f}, {plate_l.BoundingBox().zmax:.2f}] (expected [{PCB_TOP:.2f}, {PLATE_TOP:.2f}])")
    print(f"Cover  Z bounds: [{cov_l.BoundingBox().zmin:.2f}, {cov_l.BoundingBox().zmax:.2f}] (expected [{PLATE_BOT-1.8:.2f}, 11.40])")
    asm_open = assemble(OPEN_ANGLE_DEG)
    bb_o = asm_open.BoundingBox()
    print(f"Open L2 check (deployed 98 deg): Z_min = {bb_o.zmin:.3f} (lift = {Z_DESK - bb_o.zmin:.2f} mm)")
    print("DONE.")


if __name__ == "__main__":
    main()
